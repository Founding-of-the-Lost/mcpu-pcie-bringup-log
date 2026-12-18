import json,copy,hashlib
from pathlib import Path
r=Path('/opt/mcpu-pcie-jtag-status-v3')
base=json.loads(Path('/opt/mcpu-pcie-mcpu-gen1-refclk1-v2/artifacts/endpoint-pack-input.json').read_text()); m=next(v for v in base['modules'].values() if v.get('attributes',{}).get('top') in ['00000000000000000000000000000001',1]); original=copy.deepcopy(m)
p=json.loads((r/'artifacts/probe-mapped.json').read_text())['modules']['mcpu_pcie_status_probe']
a=json.loads((r/'artifacts/PROBE-MERGE-AUDIT.json').read_text()); bindings=a['bindings']
used=set()
for n in m['netnames'].values():used.update(b for b in n['bits'] if isinstance(b,int))
for c in m['cells'].values():
 for bits in c['connections'].values():used.update(b for b in bits if isinstance(b,int))
for port in m['ports'].values():used.update(b for b in port['bits'] if isinstance(b,int))
nextbit=max(used)+1; remap={}
for name,bits in bindings.items():
 for old,new in zip(p['ports'][name]['bits'],bits):remap[old]=new
allprobe=set()
for n in p['netnames'].values():allprobe.update(b for b in n['bits'] if isinstance(b,int))
for c in p['cells'].values():
 for bits in c['connections'].values():allprobe.update(b for b in bits if isinstance(b,int))
for b in sorted(allprobe):
 if b not in remap:remap[b]=nextbit;nextbit+=1
added=[]
for name,c in p['cells'].items():
 c=copy.deepcopy(c)
 for port,bits in c['connections'].items():c['connections'][port]=[remap.get(b,b) for b in bits]
 if c['type']=='BSCANE2':c.setdefault('attributes',{})['BEL']='BSCAN_X0Y1/BSCAN'
 name='jtag_status.'+name;assert name not in m['cells'];m['cells'][name]=c;added.append(name)
for name,n in p['netnames'].items():
 n=copy.deepcopy(n);n['bits']=[remap.get(b,b) for b in n['bits']];m['netnames']['jtag_status.'+name]=n
check=copy.deepcopy(m)
for name in added:del check['cells'][name]
for name in list(check['netnames']):
 if name.startswith('jtag_status.'):del check['netnames'][name]
assert check==original
newbits=set(remap.values())-set(b for bits in bindings.values() for b in bits);assert not newbits.intersection(used)
(r/'artifacts/endpoint-collision-free.json').write_text(json.dumps(base))
(r/'artifacts/COLLISION-FREE-MERGE-AUDIT.json').write_text(json.dumps({'functional_original_exactly_preserved':True,'original_max_bit':max(used),'added_bit_min':min(newbits),'added_bit_max':max(newbits),'added_cells':len(added),'bindings':bindings},indent=2))
print('Collision-free merge and exact inverse audit passed',len(added),min(newbits),max(newbits))
