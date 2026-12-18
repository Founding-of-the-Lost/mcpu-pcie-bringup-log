"""Per-pin constant-tie comparison of GTXE2_CHANNEL input pins between decoded FASMs.
For each GTX channel tile, map every input pin -> its interconnect IMUX (via tile pseudo-pips and
tileconn nodes), then classify what drives that IMUX in each design:
  GND (IMUX<-GFANx<-GND_WIRE), VCC (IMUX<-VCC_WIRE), DEFAULT (no pip; reads 1), LOGIC (anything else).
usage: pinties.py A.fasm B.fasm [names]"""
import json, sys, re, collections
db = "/opt/mcpu-toolchain-source/prjxray-db/kintex7"
grid = json.load(open(db + "/xc7k325t/tilegrid.json"))
conn = json.load(open(db + "/xc7k325t/tileconn.json"))
bypos = {(t["grid_x"], t["grid_y"]): (n, t["type"]) for n, t in grid.items()}
rules = collections.defaultdict(list)
for r in conn:
    a, b = r["tile_types"]; dx, dy = r["grid_deltas"]
    for wa, wb in r["wire_pairs"]:
        rules[(a, wa)].append((dx, dy, b, wb)); rules[(b, wb)].append((-dx, -dy, a, wa))
def node(tile, wire):
    seen = set(); todo = [(tile, wire)]
    while todo:
        t, w = todo.pop()
        if (t, w) in seen: continue
        seen.add((t, w)); g = grid[t]
        for dx, dy, tb, wb in rules[(g["type"], w)]:
            n = bypos.get((g["grid_x"] + dx, g["grid_y"] + dy))
            if n and n[1] == tb: todo.append((n[0], wb))
    return seen

def load(path):
    feats = collections.defaultdict(dict)  # tile -> dst -> src
    for line in open(path):
        line = line.strip()
        m = re.match(r"^(INT_[LR]_X\d+Y\d+|GTX_INT_INTERFACE_X\d+Y\d+)\.([A-Z0-9_]+)\.([A-Z0-9_]+)$", line)
        if m: feats[m.group(1)][m.group(2)] = m.group(3)
    return feats
A, B = load(sys.argv[1]), load(sys.argv[2])
names = sys.argv[3:5] if len(sys.argv) > 4 else ["A", "B"]

def classify(F, inttile, imux):
    src = F.get(inttile, {}).get(imux)
    if src is None: return "DEFAULT1"
    if src == "VCC_WIRE": return "VCC"
    if src.startswith("GFAN"):
        g = F.get(inttile, {}).get(src)
        return "GND" if g == "GND_WIRE" else "LOGIC(%s<-%s)" % (src, g)
    return "LOGIC"

for chan in sorted(t for t in grid if t.startswith("GTX_CHANNEL_") and grid[t]["grid_x"] == grid["GTX_CHANNEL_3_X219Y202"]["grid_x"]
                   and 150 <= int(re.search(r"Y(\d+)$", t).group(1)) <= 215):
    ttype = grid[chan]["type"]
    tt = json.load(open(db + "/tile_type_%s.json" % ttype))
    pinmap = {}
    for p in tt["pips"].values():
        dst, src = p["dst_wire"], p["src_wire"]
        if dst.startswith("GTXE2_CHANNEL_") and re.match(r"GTXE2_IMUX\d+_\d+$", src):
            pinmap[dst[len("GTXE2_CHANNEL_"):]] = src
    diffs = []; summary = collections.Counter()
    for pin, imw in sorted(pinmap.items()):
        nd = node(chan, imw)
        ints = [(t, w) for t, w in nd if t.startswith("INT_")]
        if not ints:
            for t, w in nd:
                m = re.match(r"GTXE2_INT_INTERFACE_IMUX_OUT(\d+)$", w)
                if t.startswith("GTX_INT_INTERFACE") and m:
                    nd2 = node(t, "GTXE2_INT_INTERFACE_IMUX" + m.group(1))
                    ints = [(t2, w2) for t2, w2 in nd2 if t2.startswith("INT_")]
        if not ints: continue
        it, iw = ints[0]
        a, b = classify(A, it, iw), classify(B, it, iw)
        summary[(a == b)] += 1
        if a != b and not (a.startswith("LOGIC") and b.startswith("LOGIC")):
            diffs.append((pin, a, b, it + "." + iw))
    print("== %s: pins=%d same=%d differ=%d" % (chan, len(pinmap), summary[True], summary[False]))
    for pin, a, b, w in diffs:
        print("   %-26s %s=%-10s %s=%-10s (%s)" % (pin, names[0], a, names[1], b, w))
