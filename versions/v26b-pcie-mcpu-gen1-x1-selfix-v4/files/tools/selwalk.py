"""Trace, in V24's routed.json, the full branch of the GND/VCC trees that ends at
GTXE2_CHANNEL_X0Y3 CPLLREFCLKSEL0/1/2, then check those wires are free in a target design."""
import json, sys
v24 = json.load(open(sys.argv[1]))["modules"]["top"]
tgt = json.load(open(sys.argv[2]))["modules"]["top"] if len(sys.argv) > 2 else None

def tree(info):
    parts = info.get("attributes", {}).get("ROUTING", "").split(";")
    return {parts[i]: parts[i + 1] for i in range(0, len(parts) - 2, 3)}  # wire -> pip

def pip_src(pip):
    # pip naming: TILE/DST/SRC ; src wire lives in same tile
    t, dst, src = pip.split("/")
    return t + "/" + src

chains = {}
for netname in ("$PACKER_GND_NET", "$PACKER_VCC_NET"):
    tr = tree(v24["netnames"][netname])
    for k in (0, 1, 2):
        sink = "SITEWIRE/GTXE2_CHANNEL_X0Y3/CPLLREFCLKSEL%d" % k
        if sink not in tr:
            continue
        chain = []
        w = sink
        while w in tr and tr[w]:
            p = tr[w]
            chain.append((w, p))
            nw = pip_src(p) if not w.startswith("SITEWIRE") else p.split(".")[0] if False else None
            # site pin entry: pip like X219Y162/GTXE2_CHANNEL_X0Y0.CPLLREFCLKSEL0/GTXE2_CHANNEL_CPLLREFCLKSEL0
            t, a, b = p.split("/")
            nw = t + "/" + b
            if nw == w or len(chain) > 40:
                break
            w = nw
        chain.append((w, tr.get(w, "<root>")))
        chains[(netname, k)] = chain
        print("== %s -> CPLLREFCLKSEL%d (%d hops)" % (netname, k, len(chain)))
        for w, p in chain:
            print("   %-48s via %s" % (w, p))

if tgt:
    used = {}
    for n, info in tgt["netnames"].items():
        for w in tree(info):
            used[w] = n
    print("== conflicts in target design")
    bad = 0
    for key, chain in chains.items():
        for w, p in chain[:-1]:
            if w in used:
                print("   USED", w, "by", used[w]); bad += 1
    print("   conflicts:", bad)
