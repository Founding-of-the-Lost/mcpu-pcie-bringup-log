import json,sys,collections
exec(open(__file__.replace('clkcmp.py','bramcmp.py')).read().split('for path in sys.argv')[0])
for path in sys.argv[1:]:
    m=json.load(open(path))["modules"]; top=[k for k,v in m.items() if v.get("attributes",{}).get("top")] or list(m)
    mod=m[top[0]]; cs=mod["cells"]; nets=mod["netnames"]
    name={}
    for n,v in nets.items():
        for b in v["bits"]:
            if not isinstance(b,str) and (b not in name or len(n)<len(name[b])): name[b]=n
    drv={}
    for cn,c in cs.items():
        for p,bits in c["connections"].items():
            if c["port_directions"].get(p)=="output":
                for b in bits: drv[b]=(cn,p,c["type"])
    def src(b):
        d=drv.get(b); 
        if not d: return name.get(b,'?')
        cn,p,t=d
        if t.startswith('BUFG'):
            i=cs[cn]['connections'].get('I',cs[cn]['connections'].get('I0'))[0]; dd=drv.get(i,('?','?','?'))
            return "%s <- BUFG(%s) <- %s.%s[%s]"%(name.get(b,'?')[:40],cn[:20],dd[0][:50],dd[1],dd[2])
        return "%s <- %s.%s[%s]"%(name.get(b,'?')[:40],cn[:40],p,t)
    print("=====",path)
    pc=[c for c in cs.values() if c["type"].startswith("PCIE_2_1")][0]
    for p in ["PIPECLK","USERCLK","USERCLK2","DRPCLK"]:
        if p in pc["connections"]: print("  PCIE.%-9s"%p, src(pc["connections"][p][0]))
    rams,_=load(path)
    seen=collections.Counter()
    for n,(c,hit) in rams.items():
        for p in [q for q in c["connections"] if "CLK" in q and not q.startswith(("CASCADE",))]:
            seen[(p,src(c["connections"][p][0]))]+=1
    for k,v in seen.items(): print("  RAM.%-9s x%d"%(k[0],v), k[1])
    mm=[c for c in cs.values() if c["type"].startswith("MMCME2")][0]; P=mm["parameters"]
    print("  MMCM", {k:(int(P[k],2) if set(str(P[k]))<=set('01') and len(str(P[k]))>4 else P[k]) for k in P if k.startswith(("CLKFBOUT_MULT","DIVCLK","CLKOUT0_DIV","CLKOUT1_DIV","CLKOUT2_DIV","CLKOUT3_DIV","CLKOUT4_DIV","CLKIN1_PERIOD"))})
