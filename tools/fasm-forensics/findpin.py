import sys,re,json
exec(open(__file__.replace("findpin.py","pinmap_lib.py")).read())
F=load_fasm(sys.argv[1]); want=sys.argv[2:]
pcie_tile="PCIE_BOT_X189Y167"
for n in [n for n in _grid if n.startswith("PCIE_") and not n.startswith("PCIE_INT") and _grid[n]["grid_x"]==_grid[pcie_tile]["grid_x"]]:
    T=json.load(open(_db+"/tile_type_%s.json"%_grid[n]["type"]))
    for p in T["pips"].values():
        pin=re.sub(r"^PCIE_(TOP_)?","",p["dst_wire"])
        if "IMUX" in p["src_wire"] and pin in want:
            for t2,w2 in node(n,p["src_wire"]):
                mm=re.match(r"PCIE_INT_INTERFACE_IMUX(_L)?_OUT(\d+)$",w2)
                if t2.startswith("PCIE_INT_INTERFACE") and mm:
                    base=re.sub(r"_OUT(\d+)$",r"\1",w2)
                    for a,b in node(t2,base):
                        if a.startswith("INT_"): print(pin, t2, w2, "->", a, b, "src:", F.get(a,{}).get(b))
