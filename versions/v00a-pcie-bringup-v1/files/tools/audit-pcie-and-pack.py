from pathlib import Path
import json,re,hashlib,collections,subprocess,time
r=Path('/opt/mcpu-pcie-bringup-v1');p=r/'artifacts/pcie-core-unplaced-normalized.json';j=json.loads(p.read_text());m=j['modules']['mcpu_pcie_gen2x4'];counts=collections.Counter(c['type'] for c in m['cells'].values());assert counts['PCIE_2_1']==1 and counts['GTXE2_CHANNEL']==4 and counts['GTXE2_COMMON']==1 and counts['RAMB36E1']==8
pcie=next(c for c in m['cells'].values() if c['type']=='PCIE_2_1');expected={'BAR0':0xfffff000,'LINK_CAP_MAX_LINK_SPEED':2,'LINK_CAP_MAX_LINK_WIDTH':4,'LINK_CTRL2_TARGET_LINK_SPEED':2}
for k,value in expected.items():assert int(pcie['parameters'][k],2)==value,k
drivers={b for p in m['ports'].values() if p['direction']=='input' for b in p['bits'] if isinstance(b,int)};consumers=set()
for name,c in m['cells'].items():
 for port,bits in c['connections'].items():
  if c['port_directions'].get(port)=='output':drivers.update(b for b in bits if isinstance(b,int))
  elif c['port_directions'].get(port)=='input':consumers.update(b for b in bits if isinstance(b,int))
assert not consumers-drivers
assert all(b in drivers for p in m['ports'].values() if p['direction']=='output' for b in p['bits'] if isinstance(b,int))
text=(r/'logs/pcie-unplaced-normalized.log').read_text();warnings=[x for x in text.splitlines() if x.startswith('Warning:')];assert len(warnings)==256
assert all(re.fullmatch(r'Warning: Wire .*\.DI[AB]_PATTERN \[\d+\] is used but has no driver\.',w) for w in warnings)
assert text.count('Found and reported 0 problems.')>=2
removed=[]
for name,c in list(m['cells'].items()):
 if c['type']=='$print':
  assert not any(x=='output' for x in c['port_directions'].values());removed.append(dict(cell=name,parameters=c['parameters'],reason='Diagnostic-only cell with no hardware outputs'));del m['cells'][name]
assert len(removed)==2
out=r/'artifacts/pcie-core-pack-input.json';out.write_text(json.dumps(j))
record=dict(scope='Synthesis structure/configuration/driver audit only; not equivalence, routing or hardware acceptance',verified=True,counts=dict(counts),config=expected,undriven_consumed_bits=0,undriven_top_output_bits=0,preoptimization_warning_scope='256 DIA/DIB_PATTERN warnings, final two checks clean and mapped consumers/output drivers independently verified',diagnostic_cells_removed=removed,input_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),pack_input_sha256=hashlib.sha256(out.read_bytes()).hexdigest())
(r/'artifacts/PCIE-MAPPED-STRUCTURE-AUDIT.json').write_text(json.dumps(record,indent=2));print('PCIE_MAPPED_STRUCTURE_AND_CONFIG_AUDIT_PASS',dict(counts),flush=True)
cmd=['~/.apio/packages/openxc7/bin/nextpnr-xilinx','--chipdb','/opt/mcpu-build/xc7k325tffg676.bin','--json',str(out),'--no-place','--no-route','--freq','125','--write',str(r/'artifacts/pcie-packed.json')];start=time.monotonic()
with (r/'logs/pcie-pack-only.log').open('w') as f:proc=subprocess.run(cmd,cwd=r,stdout=f,stderr=subprocess.STDOUT,timeout=300)
(r/'artifacts/PCIE-PACK-ONLY.json').write_text(json.dumps(dict(scope='Board-independent pack-only capability probe; no pins/placement/routing/bitstream/programming',returncode=proc.returncode,seconds=time.monotonic()-start,input_sha256=record['pack_input_sha256']),indent=2));print('PCIE_PACK_ONLY_RETURN',proc.returncode,flush=True)