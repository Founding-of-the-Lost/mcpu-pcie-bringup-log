from pathlib import Path
import json,collections,re,subprocess,time,hashlib
r=Path('/opt/mcpu-pcie-bringup-v1');p=r/'artifacts/endpoint-hybrid-mapped.json';j=json.loads(p.read_text());m=j['modules']['mcpu_pcie_endpoint'];c=collections.Counter(v['type'] for v in m['cells'].values());assert c['PCIE_2_1']==1 and c['GTXE2_CHANNEL']==4 and c['GTXE2_COMMON']==1 and c['RAMB36E1']==40 and c['MMCME2_ADV']==1 and c['IBUFDS_GTE2']==1;assert sum(len(v['bits']) for v in m['ports'].values())==20
pcie=next(v for v in m['cells'].values() if v['type']=='PCIE_2_1');want={'BAR0':0xfffff000,'LINK_CAP_MAX_LINK_SPEED':2,'LINK_CAP_MAX_LINK_WIDTH':4,'LINK_CTRL2_TARGET_LINK_SPEED':2}
for k,v in want.items():assert int(pcie['parameters'][k],2)==v,k
text=(r/'logs/endpoint-hybrid-synthesis.log').read_text();assert text.count('Found and reported 0 problems.')>=2
# Make any LOC omission fail unless it is the vendor's no-location default.
pre=(r/'artifacts/endpoint-hybrid-before-map.il').read_text();locs=re.findall(r'^    parameter \\LOC (.*)$',pre,re.M);assert all(v=='"UNPLACED"' for v in locs)
driver={b for v in m['ports'].values() if v['direction']=='input' for b in v['bits'] if isinstance(b,int)};read=set()
for cell in m['cells'].values():
 for port,bits in cell['connections'].items():
  if cell['port_directions'][port]=='output':driver.update(b for b in bits if isinstance(b,int))
  elif cell['port_directions'][port]=='input':read.update(b for b in bits if isinstance(b,int))
assert not read-driver;assert all(b in driver for v in m['ports'].values() if v['direction']=='output' for b in v['bits'] if isinstance(b,int))
removed=[]
for name,cell in list(m['cells'].items()):
 if cell['type'] in ['$print','$scopeinfo']:
  assert not any(v=='output' for v in cell['port_directions'].values());removed.append(dict(cell=name,type=cell['type'],parameters=cell['parameters']));del m['cells'][name]
out=r/'artifacts/endpoint-pack-input.json';out.write_text(json.dumps(j));record=dict(scope='Full endpoint mapped structure audit, not equivalence/timing/hardware acceptance',verified=True,counts=dict(c),config=want,physical_port_bits=20,no_undriven_consumed_bits=True,unset_loc_values=locs,diagnostic_metadata_cells_removed=removed,input_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),pack_input_sha256=hashlib.sha256(out.read_bytes()).hexdigest());(r/'artifacts/ENDPOINT-MAPPED-STRUCTURE-AUDIT.json').write_text(json.dumps(record,indent=2));print('FULL_ENDPOINT_MAPPED_STRUCTURE_AUDIT_PASS',flush=True)
cmd=['~/.apio/packages/openxc7/bin/nextpnr-xilinx','--chipdb','/opt/mcpu-build/xc7k325tffg676.bin','--json',str(out),'--no-place','--no-route','--freq','50','--write',str(r/'artifacts/endpoint-packed.json')];start=time.monotonic()
with (r/'logs/endpoint-pack-only.log').open('w') as f:proc=subprocess.run(cmd,cwd=r,stdout=f,stderr=subprocess.STDOUT,timeout=600)
(r/'artifacts/ENDPOINT-PACK-ONLY.json').write_text(json.dumps(dict(scope='Full endpoint pack-only capability probe; no verified board pins, placement, timing, bitstream or programming',returncode=proc.returncode,seconds=time.monotonic()-start,input_sha256=record['pack_input_sha256']),indent=2));print('FULL_ENDPOINT_PACK_ONLY_RETURN',proc.returncode,flush=True)