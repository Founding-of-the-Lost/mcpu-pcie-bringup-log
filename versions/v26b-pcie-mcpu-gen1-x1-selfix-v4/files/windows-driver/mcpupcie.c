/* mcpupcie.exe - Windows user-mode client for mcpubar.sys.
 *   mcpupcie info            identity, ABI, state, BAR address
 *   mcpupcie query [N]       run C11 query (opcode 0) N times, verify, time it
 *   mcpupcie read OFF [N]    raw 32-bit register dump
 * Same mailbox protocol as pcie-bringup-v1/host (MCP1 ABI 1, MCN8/ABI10 snapshot).
 */
#include <windows.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define FILE_DEVICE_MCPU 0x8337
#define IOCTL_MCPU_READ32  CTL_CODE(FILE_DEVICE_MCPU, 0x800, METHOD_BUFFERED, FILE_READ_DATA)
#define IOCTL_MCPU_WRITE32 CTL_CODE(FILE_DEVICE_MCPU, 0x801, METHOD_BUFFERED, FILE_READ_DATA | FILE_WRITE_DATA)
#define IOCTL_MCPU_INFO    CTL_CODE(FILE_DEVICE_MCPU, 0x802, METHOD_BUFFERED, FILE_READ_DATA)

typedef struct { unsigned long long PhysBase; unsigned long Length; unsigned long Mapped; } MCPU_INFO;

static HANDLE h;

static void die(const char *m) { fprintf(stderr, "ERROR: %s (win32 %lu)\n", m, GetLastError()); exit(1); }

static int rd(unsigned off, unsigned n, unsigned *out)
{
    unsigned req[2] = { off, n }; DWORD got = 0;
    unsigned buf[1024];
    if (n > 1024) return 0;
    memcpy(buf, req, sizeof req);
    if (!DeviceIoControl(h, IOCTL_MCPU_READ32, buf, sizeof req, buf, n * 4, &got, NULL) || got != n * 4) return 0;
    memcpy(out, buf, n * 4);
    return 1;
}
static unsigned r32(unsigned off) { unsigned v; if (!rd(off, 1, &v)) die("read32"); return v; }
static void w32(unsigned off, unsigned v)
{
    unsigned req[3] = { off, 1, v }; DWORD got = 0;
    if (!DeviceIoControl(h, IOCTL_MCPU_WRITE32, req, sizeof req, NULL, 0, &got, NULL)) die("write32");
}
static void wN(unsigned off, unsigned n, const unsigned *v)
{
    unsigned buf[2 + 8]; DWORD got = 0;
    buf[0] = off; buf[1] = n; memcpy(buf + 2, v, n * 4);
    if (!DeviceIoControl(h, IOCTL_MCPU_WRITE32, buf, 8 + n * 4, NULL, 0, &got, NULL)) die("writeN");
}

/* returns 0 ok; fills snapshot[158] and status */
static int mailbox(unsigned seq, unsigned op, unsigned flags, const unsigned args[4],
                   unsigned char snap[158], unsigned *status, unsigned polls)
{
    unsigned st = r32(8);
    if ((st & 3) || !(st & 4)) return 1;                 /* busy / pending / not ready */
    unsigned stage[5] = { op | (flags << 8), args[0], args[1], args[2], args[3] };
    wN(0x20, 5, stage);
    r32(8);                                               /* flush posted writes before doorbell */
    w32(0x34, seq);
    for (unsigned p = 0; p < polls; p++) {
        if (!(r32(8) & 2)) continue;
        if (r32(0x0c) != seq) return 2;
        *status = r32(0x10) & 0xff;
        unsigned words[40];
        if (!rd(0x100, 40, words)) die("snapshot");
        memcpy(snap, words, 158);
        if (memcmp(snap, "MCN8", 4) || snap[7] != 10) return 3;
        w32(0x38, seq);
        if (r32(8) & 2) return 4;
        return 0;
    }
    return 5;                                             /* timeout: never resubmitted */
}

int main(int argc, char **argv)
{
    if (argc < 2) { printf("usage: mcpupcie info | query [N] | read OFF [N]\n"); return 2; }
    h = CreateFileW(L"\\\\.\\McpuBar0", GENERIC_READ | GENERIC_WRITE, 0, NULL, OPEN_EXISTING, 0, NULL);
    if (h == INVALID_HANDLE_VALUE) die("open \\\\.\\McpuBar0 (driver not installed/started?)");

    MCPU_INFO inf; DWORD got;
    if (!DeviceIoControl(h, IOCTL_MCPU_INFO, NULL, 0, &inf, sizeof inf, &got, NULL)) die("info");
    unsigned magic = r32(0), abi = r32(4), state = r32(8);
    printf("BAR0 phys=0x%llx len=%lu  magic=0x%08x(%.4s) abi=%u state=0x%x\n",
           inf.PhysBase, inf.Length, magic, (char *)&magic, abi, state);
    if (magic != 0x3150434d || abi != 1) { printf("not an MCP1 ABI1 mailbox\n"); return 1; }

    if (!strcmp(argv[1], "info")) return 0;

    if (!strcmp(argv[1], "read")) {
        unsigned off = argc > 2 ? strtoul(argv[2], 0, 0) : 0, n = argc > 3 ? strtoul(argv[3], 0, 0) : 16;
        unsigned v[1024];
        if (!rd(off, n, v)) die("read");
        for (unsigned i = 0; i < n; i++) printf("%03x: %08x\n", off + i * 4, v[i]);
        return 0;
    }

    if (!strcmp(argv[1], "query")) {
        unsigned n = argc > 2 ? strtoul(argv[2], 0, 0) : 1;
        unsigned args[4] = { 0, 0, 0, 0 }, status = 0;
        unsigned char snap[158], first[158];
        LARGE_INTEGER f, t0, t1; QueryPerformanceFrequency(&f);
        unsigned seq0 = (unsigned)GetTickCount() | 1u;
        double best = 1e9, total = 0;
        for (unsigned i = 0; i < n; i++) {
            QueryPerformanceCounter(&t0);
            int rc = mailbox(seq0 + i, 0, 0, args, snap, &status, 1000000);
            QueryPerformanceCounter(&t1);
            if (rc) { printf("command %u failed rc=%d\n", i, rc); return 1; }
            if (status) { printf("command %u engine status %u\n", i, status); return 1; }
            if (i == 0) memcpy(first, snap, 158);
            else if (memcmp(first, snap, 158)) { printf("query %u snapshot changed\n", i); }
            double us = (double)(t1.QuadPart - t0.QuadPart) * 1e6 / f.QuadPart;
            total += us; if (us < best) best = us;
        }
        printf("query OK x%u: mean %.1f us, best %.1f us per full command+158-byte reply\n", n, total / n, best);
        printf("snapshot: ");
        for (int i = 0; i < 32; i++) printf("%02x", snap[i]);
        printf("...\n");
        return 0;
    }
    printf("unknown command\n");
    return 2;
}
