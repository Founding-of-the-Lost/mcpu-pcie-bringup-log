from pathlib import Path
import json,collections
p=Path('/opt/mcpu-pcie-gen1-x4-v24-selector-fix');m=json.loads((p/'build/routed.json').read_text())['modules']['top'];mm=next(c for c in m['cells'].values() if c['type'].startswith('MMCME2_ADV'));checks={}
for port,buffers in [('CLKOUT0',[16,18]),('CLKOUT2',[19]),('CLKOUT3',[20])]:
 net=next(v for v in m['netnames'].values() if v['bits']==mm['connections'][port] and v['attributes'].get('ROUTING'));parts=net['attributes']['ROUTING'].split(';');assert len(parts)%3==0;edges=collections.defaultdict(list);endpoints=set()
 for i in range(0,len(parts),3):
  pip=parts[i+1]
  if not pip:continue
  src=ctx.getPipSrcWire(pip);dst=ctx.getPipDstWire(pip);assert src and dst
  edges[src].append(dst);endpoints.update([src,dst])
 starts=[n for n in endpoints if 'MMCME2_ADV' in n and n.endswith('.'+port)];assert len(starts)==1,(port,starts,sorted(endpoints))
 for buf in buffers:
  ends=[ctx.getPipDstWire(parts[i+1]) for i in range(0,len(parts),3) if parts[i]=='SITEWIRE/BUFGCTRL_X0Y'+str(buf)+'/I0'];assert len(ends)==1,(buf,sorted(endpoints))
  q=collections.deque([(starts[0],[starts[0]])]);seen={starts[0]};found=None
  while q:
   n,path=q.popleft()
   if n==ends[0]:found=path;break
   for nxt in edges[n]:
    if nxt not in seen:seen.add(nxt);q.append((nxt,path+[nxt]))
  assert found and not any('IMUX' in n or '/FAN' in n for n in found),(port,buf,found,sorted(edges.items()))
  checks[port+'->BUFG'+str(buf)]=found
(p/'artifacts/CANONICAL-CLOCK-ROUTES.json').write_text(json.dumps({'pass':True,'routed_sha256':__import__('hashlib').sha256((p/'build/routed.json').read_bytes()).hexdigest(),'paths':checks},indent=2));print(checks)
