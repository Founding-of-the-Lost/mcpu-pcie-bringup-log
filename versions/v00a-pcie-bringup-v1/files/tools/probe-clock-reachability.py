from collections import deque
from pathlib import Path
import json

def dst(p):
 if '->' in p:return p.split('->',1)[1]
 return ctx.getPipDstWire(p)
def eligible(w):
 return any(k in w.split('/')[-1] for k in ['CLK','CMT','MMCM','PLL','HROW','CK_']) or w.startswith('SITEWIRE/BUFG')

targets={ctx.getBelPinWire('BUFGCTRL_X0Y%d/BUFGCTRL'%y,'I0'):y for y in range(32)}
rows=[]
for out in range(4):
 source=ctx.getBelPinWire('MMCME2_ADV_X0Y4/MMCME2_ADV','CLKOUT%d'%out)
 q=deque([source]);seen={source:None};found=[];errors=[]
 while q and len(seen)<150000:
  w=q.popleft()
  if w in targets:
   path=[];z=w
   while seen[z] is not None:
    old,pip=seen[z];path.append(pip);z=old
   found.append({'bufg_y':targets[w],'path':list(reversed(path))})
  for alias in ctx.getWireAliases(w):
   if alias not in seen and eligible(alias):seen[alias]=(w,'ALIAS');q.append(alias)
  for pip in ctx.getPipsDownhill(w):
   try:d=dst(pip)
   except Exception as e:
    if len(errors)<4:errors.append([pip,str(e)])
    continue
   if d not in seen and eligible(d):seen[d]=(w,pip);q.append(d)
 row={'output':out,'visited':len(seen),'bounded':bool(q),'targets':found,'errors':errors,'visited_wires':list(seen) if len(seen)<40 else []};rows.append(row)
 print('MMCM',out,'visited',len(seen),'BUFG targets',[v['bufg_y'] for v in found], 'errors',errors)
Path('/opt/mcpu-pcie-bringup-v1/artifacts/CLOCK-REACHABILITY.json').write_text(json.dumps(rows,indent=2))
raise SystemExit(0)
