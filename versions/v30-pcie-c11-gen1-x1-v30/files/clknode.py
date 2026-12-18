import sys,re
exec(open(__file__.replace("clknode.py","pinmap_lib.py")).read())
tile=sys.argv[1]
for f in sys.argv[2:]:
    F=load_fasm(f); print("==",f.split('/')[2])
    for w in ["BRAM_CLK0_0","BRAM_CLK0_1","BRAM_CLK1_0","BRAM_CLK1_1"]:
        drv=[]
        for t2,w2 in node(tile,w):
            src=F.get(t2,{}).get(w2)
            if src: drv.append("%s.%s<-%s"%(t2,w2,src))
        print("  %-12s driven by: %s"%(w, drv or "NOTHING"))
