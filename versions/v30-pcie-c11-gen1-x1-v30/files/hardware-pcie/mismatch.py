import json,sys,collections
F=[('magic',0,4),('seq/op/status',4,3),('abi',7,1),('epoch',8,4),('generation',12,4),('ticks',16,8),('evaluations',24,8),('suppressed',32,8),
   ('published',40,4),('count',44,1),('popped',45,74),('read_value',119,4),('cycles',123,8),('stalls',131,4),('active',135,4),('remaining',139,2),
   ('row_offset',141,2),('bulk_ticks',143,8),('source_skips',151,4),('popped_hi',155,1),('p_next',156,1),('last_context',157,1)]
def le(b): return int.from_bytes(b,'little')
for camp in sys.argv[1:]:
    rec=[json.loads(l) for l in open('/mnt/c/Users/<user>/MCPU-driver/campaigns/restored-c11-%s-raw.jsonl'%camp)]
    got=[json.loads(l) for l in open('/mnt/c/Users/<user>/MCPU-driver/results/pcie-%s-replies.jsonl'%camp)]
    fc=collections.Counter(); ops=collections.Counter(); first=None; ex=[]
    for g in got:
        r=bytes.fromhex(rec[g['line']-1]['response'])[:158]; p=bytes.fromhex(g['reply'])
        if p==r: continue
        diff=[n for n,o,w in F if p[o:o+w]!=r[o:o+w]]; fc[tuple(diff)]+=1; ops[g['op']]+=1
        if first is None: first=g['line']
        if len(ex)<6: ex.append((g['line'],g['op'],{n:(le(p[o:o+w]),le(r[o:o+w])) for n,o,w in F if n in diff and w<=8}))
    print('==',camp,'first mismatch line',first,'ops',dict(ops))
    for k,v in fc.most_common(6): print('  ',v,'cmds differ in',k)
    for e in ex: print('   e.g. line',e[0],'op',e[1],'(pcie, uart):',e[2])
