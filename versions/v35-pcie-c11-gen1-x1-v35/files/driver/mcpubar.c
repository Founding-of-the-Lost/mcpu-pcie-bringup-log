/* mcpubar.sys - minimal WDM function driver for the MCPU PCIe endpoint.
 *
 * Exposes exactly one thing: aligned 32-bit reads/writes inside the device's
 * own BAR0 (4 KiB), via \\.\McpuBar0 and buffered IOCTLs.  No DMA, no
 * interrupts, no access to any other physical address.
 *
 * v35: IOCTL_MCPU_READWIDE reads with 8/16/32-byte CPU loads (one PCIe read
 * request per load) inside BAR0 0x600-0xFFF only (side-effect-free list/data
 * windows), and only when the card reports multi-DWORD read support
 * (SCN1 magic at 0x400 and bit 1 of 0x404, both read with 32-bit loads).
 * Older images answer multi-DWORD reads with an error completion, so the
 * check runs before every wide read.
 */
#include <ntddk.h>

#define MCPU_BAR_BYTES 4096u
#define FILE_DEVICE_MCPU 0x8337
#define IOCTL_MCPU_READ32  ((ULONG)CTL_CODE(FILE_DEVICE_MCPU, 0x800, METHOD_BUFFERED, FILE_READ_DATA))
#define IOCTL_MCPU_WRITE32 ((ULONG)CTL_CODE(FILE_DEVICE_MCPU, 0x801, METHOD_BUFFERED, FILE_READ_DATA | FILE_WRITE_DATA))
#define IOCTL_MCPU_INFO    ((ULONG)CTL_CODE(FILE_DEVICE_MCPU, 0x802, METHOD_BUFFERED, FILE_READ_DATA))
#define IOCTL_MCPU_READWIDE ((ULONG)CTL_CODE(FILE_DEVICE_MCPU, 0x803, METHOD_BUFFERED, FILE_READ_DATA))
#define MCPU_POOL_TAG      0x7570634Du /* 'Mcpu' */
#define MAX_WORDS 1024u
#define WIDE_MIN_OFFSET 0x600u
#define SCN1_MAGIC 0x314e4353u
#define MCPU_XS_LEGACY 0x3ull  /* XSTATE_MASK_LEGACY (x87 + SSE) */
#define MCPU_XS_AVX    0x4ull  /* XSTATE_MASK_AVX */

typedef struct { ULONG Offset; ULONG Count; } MCPU_READ_REQ;            /* out: Count ULONGs */
typedef struct { ULONG Offset; ULONG Count; ULONG Width; } MCPU_READWIDE_REQ; /* Width 4/8/16/32 bytes */
typedef struct { ULONG Offset; ULONG Count; ULONG Data[1]; } MCPU_WRITE_REQ;
typedef struct { ULONGLONG PhysBase; ULONG Length; ULONG Mapped; } MCPU_INFO;

typedef struct {
    PDEVICE_OBJECT Self;
    PDEVICE_OBJECT Lower;
    PDEVICE_OBJECT Pdo;
    volatile ULONG *Bar;
    PHYSICAL_ADDRESS BarPhys;
    ULONG BarLen;
    BOOLEAN LinkMade;
    BOOLEAN Removed;
    IO_REMOVE_LOCK RemoveLock;
    FAST_MUTEX Lock;
} DEV_EXT;

static UNICODE_STRING g_DevName, g_LinkName;
static LONG g_Instances = 0;

DRIVER_INITIALIZE DriverEntry;

static NTSTATUS complete(PIRP irp, NTSTATUS st, ULONG_PTR info)
{
    irp->IoStatus.Status = st;
    irp->IoStatus.Information = info;
    IoCompleteRequest(irp, IO_NO_INCREMENT);
    return st;
}

static NTSTATUS sync_done(PDEVICE_OBJECT d, PIRP irp, PVOID ctx)
{
    UNREFERENCED_PARAMETER(d); UNREFERENCED_PARAMETER(irp);
    KeSetEvent((PKEVENT)ctx, IO_NO_INCREMENT, FALSE);
    return STATUS_MORE_PROCESSING_REQUIRED;
}

static NTSTATUS forward_sync(DEV_EXT *x, PIRP irp)
{
    KEVENT ev;
    KeInitializeEvent(&ev, NotificationEvent, FALSE);
    IoCopyCurrentIrpStackLocationToNext(irp);
    IoSetCompletionRoutine(irp, sync_done, &ev, TRUE, TRUE, TRUE);
    NTSTATUS st = IoCallDriver(x->Lower, irp);
    if (st == STATUS_PENDING) {
        KeWaitForSingleObject(&ev, Executive, KernelMode, FALSE, NULL);
        st = irp->IoStatus.Status;
    }
    return st;
}

static void unmap_bar(DEV_EXT *x)
{
    ExAcquireFastMutex(&x->Lock);
    if (x->Bar) {
        MmUnmapIoSpace((PVOID)x->Bar, x->BarLen);
        x->Bar = NULL;
    }
    ExReleaseFastMutex(&x->Lock);
}

static NTSTATUS start_device(DEV_EXT *x, PIRP irp)
{
    PIO_STACK_LOCATION s = IoGetCurrentIrpStackLocation(irp);
    PCM_RESOURCE_LIST tr = s->Parameters.StartDevice.AllocatedResourcesTranslated;
    if (!tr || tr->Count < 1)
        return STATUS_DEVICE_CONFIGURATION_ERROR;
    PCM_PARTIAL_RESOURCE_LIST pl = &tr->List[0].PartialResourceList;
    for (ULONG i = 0; i < pl->Count; i++) {
        PCM_PARTIAL_RESOURCE_DESCRIPTOR d = &pl->PartialDescriptors[i];
        if (d->Type == CmResourceTypeMemory && d->u.Memory.Length == MCPU_BAR_BYTES) {
            PVOID va = MmMapIoSpace(d->u.Memory.Start, MCPU_BAR_BYTES, MmNonCached);
            if (!va)
                return STATUS_INSUFFICIENT_RESOURCES;
            ExAcquireFastMutex(&x->Lock);
            x->Bar = (volatile ULONG *)va;
            x->BarPhys = d->u.Memory.Start;
            x->BarLen = MCPU_BAR_BYTES;
            ExReleaseFastMutex(&x->Lock);
            return STATUS_SUCCESS;
        }
    }
    return STATUS_DEVICE_CONFIGURATION_ERROR;
}

static NTSTATUS dispatch_pnp(PDEVICE_OBJECT dev, PIRP irp)
{
    DEV_EXT *x = (DEV_EXT *)dev->DeviceExtension;
    PIO_STACK_LOCATION s = IoGetCurrentIrpStackLocation(irp);
    NTSTATUS st = IoAcquireRemoveLock(&x->RemoveLock, irp);
    if (!NT_SUCCESS(st))
        return complete(irp, st, 0);

    switch (s->MinorFunction) {
    case IRP_MN_START_DEVICE:
        st = forward_sync(x, irp);
        if (NT_SUCCESS(st))
            st = start_device(x, irp);
        complete(irp, st, 0);
        IoReleaseRemoveLock(&x->RemoveLock, irp);
        return st;

    case IRP_MN_QUERY_STOP_DEVICE:
    case IRP_MN_QUERY_REMOVE_DEVICE:
    case IRP_MN_CANCEL_STOP_DEVICE:
    case IRP_MN_CANCEL_REMOVE_DEVICE:
        irp->IoStatus.Status = STATUS_SUCCESS;
        break;

    case IRP_MN_STOP_DEVICE:
    case IRP_MN_SURPRISE_REMOVAL:
        unmap_bar(x);
        irp->IoStatus.Status = STATUS_SUCCESS;
        break;

    case IRP_MN_REMOVE_DEVICE:
        x->Removed = TRUE;
        IoReleaseRemoveLockAndWait(&x->RemoveLock, irp);
        unmap_bar(x);
        if (x->LinkMade)
            IoDeleteSymbolicLink(&g_LinkName);
        irp->IoStatus.Status = STATUS_SUCCESS;
        IoSkipCurrentIrpStackLocation(irp);
        st = IoCallDriver(x->Lower, irp);
        IoDetachDevice(x->Lower);
        IoDeleteDevice(dev);
        InterlockedDecrement(&g_Instances);
        return st;
    default:
        break;
    }
    IoSkipCurrentIrpStackLocation(irp);
    st = IoCallDriver(x->Lower, irp);
    IoReleaseRemoveLock(&x->RemoveLock, irp);
    return st;
}

static NTSTATUS dispatch_power(PDEVICE_OBJECT dev, PIRP irp)
{
    DEV_EXT *x = (DEV_EXT *)dev->DeviceExtension;
    PoStartNextPowerIrp(irp);
    IoSkipCurrentIrpStackLocation(irp);
    return PoCallDriver(x->Lower, irp);
}

static NTSTATUS dispatch_passthru(PDEVICE_OBJECT dev, PIRP irp)
{
    DEV_EXT *x = (DEV_EXT *)dev->DeviceExtension;
    IoSkipCurrentIrpStackLocation(irp);
    return IoCallDriver(x->Lower, irp);
}

static NTSTATUS dispatch_create_close(PDEVICE_OBJECT dev, PIRP irp)
{
    DEV_EXT *x = (DEV_EXT *)dev->DeviceExtension;
    if (IoGetCurrentIrpStackLocation(irp)->MajorFunction == IRP_MJ_CREATE && (x->Removed || !x->Bar))
        return complete(irp, STATUS_DEVICE_NOT_READY, 0);
    return complete(irp, STATUS_SUCCESS, 0);
}

static BOOLEAN range_ok(ULONG off, ULONG count)
{
    if (off & 3u || count == 0 || count > MAX_WORDS)
        return FALSE;
    if (off >= MCPU_BAR_BYTES)
        return FALSE;
    return (ULONGLONG)off + (ULONGLONG)count * 4u <= MCPU_BAR_BYTES;
}

static ULONG bswap32(ULONG v)
{
    return (v >> 24) | ((v >> 8) & 0xff00u) | ((v << 8) & 0xff0000u) | (v << 24);
}

/* Card must say SCN1 + multi-DWORD capable, using only single-DWORD reads. */
static BOOLEAN wide_capable(DEV_EXT *x)
{
    ULONG m = READ_REGISTER_ULONG((PULONG)(x->Bar + 0x400u / 4u));
    ULONG p = READ_REGISTER_ULONG((PULONG)(x->Bar + 0x404u / 4u));
    if (m == bswap32(SCN1_MAGIC))
        p = bswap32(p);
    else if (m != SCN1_MAGIC)
        return FALSE;
    return (p >> 16) == 0x1004u && (p & 2u) != 0;
}

static NTSTATUS read_wide(DEV_EXT *x, ULONG off, ULONG count, ULONG width, ULONG *out)
{
    volatile UCHAR *src = (volatile UCHAR *)x->Bar + off;
    UCHAR *dst = (UCHAR *)out;
    ULONG bytes = count * 4u;
    if (width == 4u) {
        for (ULONG k = 0; k < count; k++)
            out[k] = READ_REGISTER_ULONG((PULONG)(src + 4u * k));
        return STATUS_SUCCESS;
    }
    if (width == 8u) {
        for (ULONG b = 0; b < bytes; b += 8u) {
            ULONG64 v;
            __asm__ __volatile__("movq (%1), %0" : "=r"(v) : "r"(src + b) : "memory");
            *(ULONG64 *)(dst + b) = v;
        }
        return STATUS_SUCCESS;
    }
    if (width == 32u && (RtlGetEnabledExtendedFeatures(MCPU_XS_AVX) & MCPU_XS_AVX) == 0)
        return STATUS_NOT_SUPPORTED;
    XSTATE_SAVE save;
    NTSTATUS st = KeSaveExtendedProcessorState(MCPU_XS_LEGACY | MCPU_XS_AVX, &save);
    if (!NT_SUCCESS(st))
        return st;
    if (width == 16u) {
        for (ULONG b = 0; b < bytes; b += 16u)
            __asm__ __volatile__("movdqa (%1), %%xmm0\n\tmovdqu %%xmm0, (%0)"
                                 : : "r"(dst + b), "r"(src + b) : "xmm0", "memory");
    } else {
        for (ULONG b = 0; b < bytes; b += 32u)
            __asm__ __volatile__("vmovdqa (%1), %%ymm0\n\tvmovdqu %%ymm0, (%0)"
                                 : : "r"(dst + b), "r"(src + b) : "xmm0", "memory");
        __asm__ __volatile__("vzeroupper" ::: "memory");
    }
    KeRestoreExtendedProcessorState(&save);
    return STATUS_SUCCESS;
}

static NTSTATUS dispatch_ioctl(PDEVICE_OBJECT dev, PIRP irp)
{
    DEV_EXT *x = (DEV_EXT *)dev->DeviceExtension;
    PIO_STACK_LOCATION s = IoGetCurrentIrpStackLocation(irp);
    ULONG code = s->Parameters.DeviceIoControl.IoControlCode;
    ULONG inLen = s->Parameters.DeviceIoControl.InputBufferLength;
    ULONG outLen = s->Parameters.DeviceIoControl.OutputBufferLength;
    PVOID buf = irp->AssociatedIrp.SystemBuffer;
    NTSTATUS st = IoAcquireRemoveLock(&x->RemoveLock, irp);
    ULONG_PTR info = 0;
    if (!NT_SUCCESS(st))
        return complete(irp, st, 0);

    ExAcquireFastMutex(&x->Lock);
    if (!x->Bar) {
        st = STATUS_DEVICE_NOT_READY;
    } else if (code == IOCTL_MCPU_INFO) {
        if (outLen < sizeof(MCPU_INFO)) {
            st = STATUS_BUFFER_TOO_SMALL;
        } else {
            MCPU_INFO *i = (MCPU_INFO *)buf;
            i->PhysBase = (ULONGLONG)x->BarPhys.QuadPart;
            i->Length = x->BarLen;
            i->Mapped = 1;
            info = sizeof(MCPU_INFO);
            st = STATUS_SUCCESS;
        }
    } else if (code == IOCTL_MCPU_READ32) {
        MCPU_READ_REQ r;
        if (inLen < sizeof(r)) {
            st = STATUS_INVALID_PARAMETER;
        } else {
            RtlCopyMemory(&r, buf, sizeof(r));
            if (!range_ok(r.Offset, r.Count) || outLen < r.Count * 4u) {
                st = STATUS_INVALID_PARAMETER;
            } else {
                ULONG *out = (ULONG *)buf;
                for (ULONG k = 0; k < r.Count; k++)
                    out[k] = READ_REGISTER_ULONG((PULONG)(x->Bar + (r.Offset / 4u) + k));
                info = r.Count * 4u;
                st = STATUS_SUCCESS;
            }
        }
    } else if (code == IOCTL_MCPU_READWIDE) {
        MCPU_READWIDE_REQ r;
        if (inLen < sizeof(r)) {
            st = STATUS_INVALID_PARAMETER;
        } else {
            RtlCopyMemory(&r, buf, sizeof(r));
            if (!range_ok(r.Offset, r.Count) || outLen < r.Count * 4u || r.Offset < WIDE_MIN_OFFSET ||
                !(r.Width == 4u || r.Width == 8u || r.Width == 16u || r.Width == 32u) ||
                (r.Offset % r.Width) != 0 || ((r.Count * 4u) % r.Width) != 0) {
                st = STATUS_INVALID_PARAMETER;
            } else if (r.Width > 4u && !wide_capable(x)) {
                st = STATUS_NOT_SUPPORTED;
            } else {
                st = read_wide(x, r.Offset, r.Count, r.Width, (ULONG *)buf);
                if (NT_SUCCESS(st))
                    info = r.Count * 4u;
            }
        }
    } else if (code == IOCTL_MCPU_WRITE32) {
        MCPU_WRITE_REQ *w = (MCPU_WRITE_REQ *)buf;
        if (inLen < 8u) {
            st = STATUS_INVALID_PARAMETER;
        } else {
            ULONG off = w->Offset, cnt = w->Count;
            if (!range_ok(off, cnt) || inLen < 8u + cnt * 4u) {
                st = STATUS_INVALID_PARAMETER;
            } else {
                for (ULONG k = 0; k < cnt; k++)
                    WRITE_REGISTER_ULONG((PULONG)(x->Bar + (off / 4u) + k), w->Data[k]);
                st = STATUS_SUCCESS;
            }
        }
    } else {
        st = STATUS_INVALID_DEVICE_REQUEST;
    }
    ExReleaseFastMutex(&x->Lock);
    IoReleaseRemoveLock(&x->RemoveLock, irp);
    return complete(irp, st, info);
}

static NTSTATUS add_device(PDRIVER_OBJECT drv, PDEVICE_OBJECT pdo)
{
    PDEVICE_OBJECT dev = NULL;
    if (InterlockedIncrement(&g_Instances) != 1) {   /* one board only */
        InterlockedDecrement(&g_Instances);
        return STATUS_TOO_MANY_NODES;
    }
    NTSTATUS st = IoCreateDevice(drv, sizeof(DEV_EXT), &g_DevName, FILE_DEVICE_MCPU,
                                 FILE_DEVICE_SECURE_OPEN, TRUE /* exclusive */, &dev);
    if (!NT_SUCCESS(st)) {
        InterlockedDecrement(&g_Instances);
        return st;
    }
    DEV_EXT *x = (DEV_EXT *)dev->DeviceExtension;
    RtlZeroMemory(x, sizeof(*x));
    x->Self = dev;
    x->Pdo = pdo;
    IoInitializeRemoveLock(&x->RemoveLock, MCPU_POOL_TAG, 0, 0);
    ExInitializeFastMutex(&x->Lock);
    x->Lower = IoAttachDeviceToDeviceStack(dev, pdo);
    if (!x->Lower) {
        IoDeleteDevice(dev);
        InterlockedDecrement(&g_Instances);
        return STATUS_NO_SUCH_DEVICE;
    }
    st = IoCreateSymbolicLink(&g_LinkName, &g_DevName);
    x->LinkMade = NT_SUCCESS(st);
    dev->Flags |= DO_POWER_PAGABLE;
    dev->Flags &= ~DO_DEVICE_INITIALIZING;
    return STATUS_SUCCESS;
}

static void driver_unload(PDRIVER_OBJECT drv)
{
    UNREFERENCED_PARAMETER(drv);
}

NTSTATUS DriverEntry(PDRIVER_OBJECT drv, PUNICODE_STRING reg)
{
    UNREFERENCED_PARAMETER(reg);
    RtlInitUnicodeString(&g_DevName, L"\\Device\\McpuBar0");
    RtlInitUnicodeString(&g_LinkName, L"\\DosDevices\\McpuBar0");
    for (int i = 0; i <= IRP_MJ_MAXIMUM_FUNCTION; i++)
        drv->MajorFunction[i] = dispatch_passthru;
    drv->MajorFunction[IRP_MJ_CREATE] = dispatch_create_close;
    drv->MajorFunction[IRP_MJ_CLOSE] = dispatch_create_close;
    drv->MajorFunction[IRP_MJ_CLEANUP] = dispatch_create_close;
    drv->MajorFunction[IRP_MJ_DEVICE_CONTROL] = dispatch_ioctl;
    drv->MajorFunction[IRP_MJ_PNP] = dispatch_pnp;
    drv->MajorFunction[IRP_MJ_POWER] = dispatch_power;
    drv->DriverExtension->AddDevice = add_device;
    drv->DriverUnload = driver_unload;
    return STATUS_SUCCESS;
}
