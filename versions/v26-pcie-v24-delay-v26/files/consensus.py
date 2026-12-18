"""Bits where two Vivado references agree but a candidate disagrees, per tile.
usage: consensus.py REF1.bits REF2.bits CAND.bits [CAND2.bits] -- TILE..."""
import json, sys, re, glob
db = "/opt/mcpu-toolchain-source/prjxray-db/kintex7"
grid = json.load(open(db + "/xc7k325t/tilegrid.json"))
args = sys.argv[1:]; k = args.index("--"); files, tiles = args[:k], args[k + 1:]
def load(p):
    s = set()
    for line in open(p):
        _, a, w, b = line.strip().split("_"); s.add((int(a, 16), int(w), int(b)))
    return s
R1, R2 = load(files[0]), load(files[1]); cands = [(f, load(f)) for f in files[2:]]
def seg(ttype):
    m = {}
    for p in glob.glob(db + "/segbits_%s.db" % ttype.lower()) + glob.glob(db + "/segbits_%s.*.db" % ttype.lower()):
        for line in open(p):
            parts = line.split()
            for tok in parts[1:]:
                mm = re.fullmatch(r"!?(\d+)_(\d+)", tok)
                if mm: m.setdefault((int(mm.group(1)), int(mm.group(2))), []).append(parts[0])
    return m
for tile in tiles:
    t = grid[tile]; info = t["bits"]["CLB_IO_CLK"]; base = int(info["baseaddr"], 16)
    names = seg(t["type"])
    feat_frames = {fr for fr, _ in names} if names else set(range(info["frames"]))
    # restrict to frames holding this block's own settings and the tile's own words
    keys = [(base + f, info["offset"] + w, b) for f in sorted(feat_frames) if f < info["frames"]
            for w in range(info["words"]) for b in range(32)]
    print("   (feature frames: %d..%d)" % (min(feat_frames), max(feat_frames)))
    agree = [x for x in keys if (x in R1) == (x in R2)]
    print("== %s [%s] bits=%d refs-agree=%d refs-disagree=%d" % (tile, t["type"], len(keys), len(agree), len(keys) - len(agree)))
    for fname, C in cands:
        bad = [x for x in agree if (x in C) != (x in R1)]
        print("   %s: differs from BOTH Vivado refs on %d bits" % (fname.split("/")[-1], len(bad)))
        for x in bad:
            fr = x[0] - base; bit = (x[1] - info["offset"]) * 32 + x[2]
            nm = names.get((fr, bit), ["UNNAMED"])
            print("      %02d_%03d refs=%d cand=%d %s" % (fr, bit, x in R1, x in C, ",".join(sorted(set(n.split(".", 1)[1] for n in nm if "." in n)))[:110] or nm[0]))
