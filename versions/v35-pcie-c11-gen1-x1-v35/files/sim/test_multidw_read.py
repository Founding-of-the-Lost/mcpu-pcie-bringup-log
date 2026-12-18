# v35 simulation: LitePCIe host/chipset model -> LitePCIeEndpoint -> MCPUWishboneMaster -> Wishbone slave model.
# Checks multi-DWORD reads against memory and PCIe completion rules; checks writes and errors still behave.
import random, sys
from pathlib import Path

G = Path(sys.argv[1])          # generator dir containing build-deps/ and mcpu_wishbone_control.py under test
for name in ['migen', 'litex', 'litepcie']:
    sys.path.insert(0, str(G / 'build-deps' / name))
sys.path.insert(0, str(G / 'build-deps' / 'litepcie'))
sys.path.insert(0, str(Path(sys.argv[2]).resolve()))   # dir holding the module under test

from migen import *
from migen.sim import run_simulation, passive
from litex.gen import LiteXModule
from litepcie.core import LitePCIeEndpoint
from test.model.host import Host
from test.model.tlp import RD32, CPLD, CPL, parse_dwords
from mcpu_wishbone_control import MCPUWishboneMaster

WORDS = 1024                      # 4 KB BAR
ERR_WORDS = set(range(700, 704))  # slave answers err here
random.seed(1234)
MEM = [random.getrandbits(32) for _ in range(WORDS)]
fails = []

class DUT(LiteXModule):
    def __init__(self):
        self.host = Host(64, root_id=0x100, endpoint_id=0x400, bar0_size=4096)
        self.endpoint = LitePCIeEndpoint(self.host.phy, endianness="little", max_pending_requests=4)
        self.bridge = MCPUWishboneMaster(self.endpoint)

@passive
def wb_slave(dut):
    bus = dut.bridge.bus
    while True:
        yield bus.ack.eq(0); yield bus.err.eq(0)
        yield
        if (yield bus.cyc) and (yield bus.stb):
            for _ in range(random.choice([0, 0, 1, 3])):
                yield
            a = (yield bus.adr) % WORDS
            if a in ERR_WORDS:
                yield bus.err.eq(1)
            else:
                if (yield bus.we):
                    sel = yield bus.sel; d = yield bus.dat_w; v = MEM[a]
                    for b in range(4):
                        if sel >> b & 1:
                            v = (v & ~(0xff << 8*b)) | (d & (0xff << 8*b))
                    MEM[a] = v
                yield bus.dat_r.eq(MEM[a])
                yield bus.ack.eq(1)
            yield
            yield bus.ack.eq(0); yield bus.err.eq(0)

def rd(dut, word, length, first_be=0xf, last_be=None):
    """Issue one Memory Read and collect all completions (stops on error status)."""
    phy = dut.host.phy
    r = RD32()
    r.fmt = 0; r.type = 0; r.tc = 0; r.attr = 0
    r.length = length % 1024
    r.first_be = first_be
    r.last_be = (0 if length == 1 else 0xf) if last_be is None else last_be
    r.address = word << 2
    r.requester_id = 0x100
    r.tag = 0x2a
    yield from phy.send_blocking(r.encode_dwords())
    cpls = []
    for _ in range(200000):
        d = phy.receive()
        if d is None:
            yield
            continue
        c = CPLD(d)
        cpls.append(c)
        if c.status != 0:
            return cpls
        if c.byte_count <= 4*len(c.data) - (c.lower_address & 3):
            return cpls
        yield
    fails.append("timeout word=%d len=%d" % (word, length))
    return cpls

def popc(x): return bin(x).count("1")

def check(tag, word, length, cpls, first_be=0xf, last_be=None, swap=None):
    last_be = (0 if length == 1 else 0xf) if last_be is None else last_be
    data = [x for c in cpls for x in c.data[:c.length]]
    exp = MEM[word:word+length]
    got = [swap(x) for x in data]
    if got != exp:
        fails.append("%s data mismatch word=%d len=%d" % (tag, word, length)); return
    # byte count of the whole request
    if length == 1:
        bc = popc(first_be) or 1
    else:
        bc = popc(first_be) + popc(last_be) + 4*(length - 2)
    dw = 0
    for i, c in enumerate(cpls):
        if c.length > 32: fails.append("%s cpl over 128B" % tag)
        if c.byte_count != bc: fails.append("%s byte_count %d != %d (cpl %d)" % (tag, c.byte_count, bc, i))
        if i < len(cpls) - 1 and ((word + dw + c.length) % 32) != 0:
            fails.append("%s split not on 128B boundary (cpl %d)" % (tag, i))
        if i > 0 and (c.lower_address & 0x7f) != (((word + dw) * 4) & 0x7f):
            fails.append("%s lower_address wrong (cpl %d)" % (tag, i))
        if c.tag != 0x2a or c.requester_id != 0x100: fails.append("%s tag/req id" % tag)
        # bytes carried by this completion
        nb = 0
        for k in range(c.length):
            j = dw + k
            nb += popc(first_be) if j == 0 else (popc(last_be) if j == length - 1 else 4)
        bc -= nb
        dw += c.length
    if dw != length: fails.append("%s total dwords %d != %d" % (tag, dw, length))
    if (cpls[0].lower_address & 0x7f) != (((word*4) + [0,0,1,0,2,0,1,0,3,0,1,0,2,0,1,0][first_be]) & 0x7f) and first_be:
        fails.append("%s first lower_address 0x%x" % (tag, cpls[0].lower_address))

def main(dut):
    for _ in range(50): yield
    # Learn the byte-lane convention from single-DW reads (same path v34 uses).
    c = yield from rd(dut, 5, 1)
    v = c[0].data[0]
    bs = lambda x: int.from_bytes(x.to_bytes(4, 'little'), 'big')
    swap = (lambda x: x) if v == MEM[5] else (bs if bs(v) == MEM[5] else None)
    if swap is None:
        fails.append("single read does not match memory either way"); return
    print("lane convention:", "identity" if v == MEM[5] else "byteswap")
    n = 0
    cases = [(w, l) for l in [1, 2, 3, 4, 8, 16, 17, 31, 32, 33, 64, 100] for w in [0, 1, 7, 15, 16, 30, 31, 33, 95]]
    cases += [(512, 512), (0, 600)]
    for w, l in cases:
        if w + l > WORDS or any(x in ERR_WORDS for x in range(w, w+l)): continue
        cp = yield from rd(dut, w, l)
        check("rd", w, l, cp, swap=swap); n += 1
    # Partial byte enables.
    for w, l, fb, lb in [(40, 4, 0xe, 0x3), (41, 2, 0xc, 0x1), (64, 33, 0x8, 0x7), (3, 1, 0x6, 0)]:
        cp = yield from rd(dut, w, l, fb, lb); check("be", w, l, cp, fb, lb, swap=swap); n += 1
    # Zero-length read.
    cp = yield from rd(dut, 9, 1, 0x0, 0x0)
    if not cp or cp[0].byte_count != 1 or cp[0].status != 0: fails.append("zero-length read");
    n += 1
    # Writes still single-DW, then read back multi-DW.
    for k in range(8):
        yield from dut.host.chipset.wr32(200 + k, [0x11111111 * (k + 1)])
    for _ in range(200): yield
    cp = yield from rd(dut, 200, 8); check("wr-rd", 200, 8, cp, swap=swap); n += 1
    # Error inside a multi-block read: must end with one error completion, nothing after.
    cp = yield from rd(dut, 690, 40)
    if not cp or cp[-1].status == 0: fails.append("error completion missing")
    for c in cp[:-1]:
        if c.status != 0: fails.append("error before last completion")
    n += 1
    for _ in range(300): yield
    extra = dut.host.phy.receive()
    if extra is not None: fails.append("unexpected completion after error")
    # Back-to-back reads after the error still work.
    cp = yield from rd(dut, 0, 64); check("after-err", 0, 64, cp, swap=swap); n += 1
    print("cases:", n)

dut = DUT()
gens = {"sys": [main(dut), wb_slave(dut),
                dut.host.phy.phy_sink.generator(), dut.host.phy.phy_source.generator()]}
run_simulation(dut, gens, {"sys": 10})
if fails:
    print("FAIL", len(fails)); [print(" ", f) for f in fails[:30]]
    sys.exit(1)
print("MULTIDW_READ_TB_PASS")
