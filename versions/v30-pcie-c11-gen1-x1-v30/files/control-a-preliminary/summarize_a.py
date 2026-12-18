"""Summarize Control A (filter ON vs OFF on the same MCPU) from control-a.jsonl."""
import json,sys,statistics as st,collections
rows=[json.loads(l) for l in open(sys.argv[1])]
hw_vs_model=sum(1 for r in rows if (r['evaluations'],r['suppressed'],r['kernel_cycles'],r['bulk_ticks'],r['ticks'])!=(r['model_evaluations'],r['model_suppressed'],r['model_cycles'],r['model_bulk_ticks'],r['model_ticks']))
print("runs",len(rows),"| hardware counters != golden model:",hw_vs_model)
g=collections.defaultdict(list)
for r in rows: g[(r['case'],r['rows'],r['arm'])].append(r)
print("%-22s %6s | %-10s %-10s %-9s | %-10s %-10s | %-8s | %s"%("case","rows","evals ON","evals OFF","work cut","cycles ON","cycles OFF","speedup","PCIe RTT ON/OFF (us, median)"))
for (case,n,arm) in sorted({(k[0],k[1],'x') for k in g}, key=lambda x:(x[0],x[1])):
    on,off=g[(case,n,'filter_on')],g[(case,n,'filter_off')]
    e1,e0=st.median(r['evaluations'] for r in on),st.median(r['evaluations'] for r in off)
    c1,c0=st.median(r['kernel_cycles'] for r in on),st.median(r['kernel_cycles'] for r in off)
    t1,t0=st.median(r['pcie_round_trip_s'] for r in on)*1e6,st.median(r['pcie_round_trip_s'] for r in off)*1e6
    cut="%.1fx"%(e0/e1) if e1 else ("all" if e0 else "-")
    sp="%.1fx"%(c0/c1) if c1 else "-"
    print("%-22s %6d | %-10d %-10d %-9s | %-10d %-10d | %-8s | %.1f / %.1f"%(case,n,e1,e0,cut,c1,c0,sp,t1,t0))
