"""Compare the PCIe buffer BRAMs (cells driving/driven by PCIE_2_1 MIMRX*/MIMTX* pins) between two routed netlists."""
import json,sys,collections
def load(path):
    m=json.load(open(path))["modules"]; top=[k for k,v in m.items() if v.get("attributes",{}).get("top")] or list(m)
    cs=m[top[0]]["cells"]
    pc=[c for c in cs.values() if c["type"].startswith("PCIE_2_1")][0]
    mimbits=collections.defaultdict(set)
    for p,bits in pc["connections"].items():
        if p.startswith("MIM"):
            for b in bits:
                if not isinstance(b,str): mimbits[b].add(p)
    rams={}
    for n,c in cs.items():
        if "RAMB" in c["type"]:
            hit=set()
            for p,bits in c["connections"].items():
                for b in bits:
                    if b in mimbits: hit|=mimbits[b]
            if hit: rams[n]=(c,hit)
    return rams,pc
for path in sys.argv[1:]:
    rams,pc=load(path)
    print("=====",path,"buffer RAMs:",len(rams))
    print("  PCIE MIM ports:",sorted((p,len(v)) for p,v in pc["connections"].items() if p.startswith("MIM"))[:12])
    for n,(c,hit) in sorted(rams.items(), key=lambda x:sorted(x[1][1])):
        P=c["parameters"]; keys=[k for k in sorted(P) if not k.startswith(("INIT_","INITP_","SRVAL","INIT"))]
        print("  %-10s %s"%(c["type"],sorted(set(h[:8] for h in hit))))
        print("     "+", ".join("%s=%s"%(k,P[k] if len(str(P[k]))<20 else hex(int(P[k],2)) if set(str(P[k]))<=set('01') else P[k]) for k in keys))
        bel=c["attributes"].get("NEXTPNR_BEL","?"); print("     BEL",bel)
