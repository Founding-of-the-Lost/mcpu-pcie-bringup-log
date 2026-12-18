"""Follow a tile wire through prjxray tileconn to all tiles/wires in the same node."""
import json, sys, collections
db = "/opt/mcpu-toolchain-source/prjxray-db/kintex7"
grid = json.load(open(db + "/xc7k325t/tilegrid.json"))
conn = json.load(open(db + "/xc7k325t/tileconn.json"))
bypos = {(t["grid_x"], t["grid_y"]): (n, t["type"]) for n, t in grid.items()}
rules = collections.defaultdict(list)
for r in conn:
    a, b = r["tile_types"]; dx, dy = r["grid_deltas"]
    for wa, wb in r["wire_pairs"]:
        rules[(a, wa)].append((dx, dy, b, wb))
        rules[(b, wb)].append((-dx, -dy, a, wa))
def node(tile, wire):
    seen = set(); todo = [(tile, wire)]
    while todo:
        t, w = todo.pop()
        if (t, w) in seen: continue
        seen.add((t, w))
        g = grid[t]
        for dx, dy, tb, wb in rules[(g["type"], w)]:
            n = bypos.get((g["grid_x"] + dx, g["grid_y"] + dy))
            if n and n[1] == tb:
                todo.append((n[0], wb))
    return seen
for spec in sys.argv[1:]:
    t, w = spec.split(".", 1)
    print("==", spec)
    for tt, ww in sorted(node(t, w)):
        print("   ", tt, ww)

