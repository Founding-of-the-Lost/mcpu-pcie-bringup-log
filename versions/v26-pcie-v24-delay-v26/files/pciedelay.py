"""Map PCIE_INT_INTERFACE delayed IMUX outputs to PCIE_2_1 pin names, and compare with
which of those inputs a candidate design actually uses.
usage: pciedelay.py vendor.fasm candidate.fasm"""
import sys, re, json, collections
exec(open(__file__.replace("pciedelay.py", "pinmap_lib.py")).read())
vend, cand = sys.argv[1], sys.argv[2]
pcie_tile = "PCIE_BOT_X189Y167"
tt = json.load(open(_db + "/tile_type_PCIE_BOT.json"))
# PCIE_BOT pin wires: pseudo-pips  PCIE_<PIN> <- PCIE_BOT_IMUX..._x  or similar; just use node membership
src2pin = {}
for p in tt["pips"].values():
    if p["dst_wire"].startswith("PCIE_") and "IMUX" in p["src_wire"] and "IMUX" not in p["dst_wire"]:
        src2pin.setdefault(p["src_wire"], p["dst_wire"])
pcie_tiles = [n for n in _grid if n.startswith("PCIE_") and not n.startswith("PCIE_INT") and _grid[n]["grid_x"] == _grid[pcie_tile]["grid_x"]]
tts = {n: json.load(open(_db + "/tile_type_%s.json" % _grid[n]["type"])) for n in pcie_tiles}
s2p = {}
for n, T in tts.items():
    for p in T["pips"].values():
        if "IMUX" in p["src_wire"] and "IMUX" not in p["dst_wire"]:
            s2p[(n, p["src_wire"])] = p["dst_wire"]
def pcie_pin_of(it, w):
    for t, ww in node(it, w):
        if (t, ww) in s2p: return s2p[(t, ww)]
    for t, ww in node(it, w):
        if t in pcie_tiles: return t + ":" + ww
    return None
delayed = []
for line in open(vend):
    m = re.match(r"^(PCIE_INT_INTERFACE_[LR]_X\d+Y\d+)\.(PCIE_INT_INTERFACE_IMUX(?:_L)?_OUT(\d+))\.", line)
    if m: delayed.append((m.group(1), m.group(2), int(m.group(3))))
groups = collections.Counter(); pinlist = []
for t, w, n in delayed:
    pin = pcie_pin_of(t, w) or "?"
    pinlist.append((t, w, pin))
    groups[re.sub(r"\d+", "N", pin)] += 1
print("vendor delayed inputs by PCIE pin group:")
for g, c in groups.most_common(40): print("  %4d %s" % (c, g))
# candidate usage: does the candidate route anything into the INT IMUX feeding that interface output?
F = load_fasm(cand)
def int_of(t, w):
    m = re.search(r"OUT(\d+)$", w)
    inw = w.replace("_OUT", "_DELAY")  # not used; find INT IMUX by node of interface input wire
    base = re.sub(r"_OUT(\d+)$", r"\1", w)  # PCIE_INT_INTERFACE_IMUX_L3
    for t2, w2 in node(t, base):
        if t2.startswith("INT_"): return t2, w2
    return None
used = 0; used_pins = collections.Counter()
for t, w, pin in pinlist:
    iw = int_of(t, w)
    if iw and iw[1] in F.get(iw[0], {}):
        used += 1; used_pins[re.sub(r"\d+", "N", pin)] += 1
print("of the vendor-delayed inputs, candidate drives %d (by group):" % used)
for g, c in used_pins.most_common(40): print("  %4d %s" % (c, g))
