#!/usr/bin/env python3
"""Independent source and routed-path checks for the direct-known-50 MHz control.
Writes only this control build's audit reports. No hardware access.
"""
from pathlib import Path
import argparse, copy, datetime, hashlib, json
R=Path('/opt/mcpu-pcie-rx-control-v13');A=Path('/opt/mcpu-pcie-rx-diagnostic-v13')
parser=argparse.ArgumentParser();parser.add_argument('route',nargs='?',default=str(R/'routes/seed-3-direct'));parser.add_argument('--source-only',action='store_true');args=parser.parse_args();d=Path(args.route)
if not d.is_absolute():d=R/d
base=json.loads((A/'artifacts/endpoint-input.json').read_text());control=json.loads((R/'artifacts/endpoint-input.json').read_text())
b=base['modules']['mcpu_pcie_endpoint'];c=control['modules']['mcpu_pcie_endpoint']
assert set(b['cells'])-set(c['cells'])=={'rx_probe.ref_buf'}
assert set(c['cells'])-set(b['cells'])==set()
sys=b['netnames']['from179_clk']['bits'];ref=b['cells']['rx_probe.ref_buf']['connections']['O']
assert b['cells']['rx_probe.ref_buf']['type']=='BUFG'
changed=[];inverse=copy.deepcopy(control);im=inverse['modules']['mcpu_pcie_endpoint']
im['cells']['rx_probe.ref_buf']=copy.deepcopy(b['cells']['rx_probe.ref_buf'])
for name,cell in c['cells'].items():
 old=b['cells'][name]
 assert cell['parameters']==old['parameters'],('Changed parameter',name)
 if cell!=old:
  assert name.startswith('rx_probe.')and cell['type'] in {'FDRE','FDSE','FDCE','FDPE'},(name,cell['type'])
  assert old['connections']['C']==ref and cell['connections']['C']==sys,(name,'unexpected clock change')
  candidate=copy.deepcopy(cell);candidate['connections']['C']=old['connections']['C']
  assert candidate==old,('Additional cell mutation',name)
  im['cells'][name]['connections']['C']=old['connections']['C'];changed.append(name)
assert len(changed)==47,len(changed)
aliases=[]
for name,net in c['netnames'].items():
 old=b['netnames'][name]
 if net!=old:
  assert name in {'rx_probe.core.ref_clk','rx_probe.ref_clk','rx_probe.ref_global'}
  assert net['bits']==sys
  candidate=copy.deepcopy(net);candidate['bits']=old['bits'];assert candidate==old
  im['netnames'][name]['bits']=old['bits'];aliases.append(name)
assert len(aliases)==3 and inverse==base,'Exact inverse not equal to entire actual-v13 JSON'
assert c['ports']==b['ports']
source=dict(pass_=True,scope='Source-only control equivalence check; no routed timing or physical success implied.',changed_clock_cells=changed,changed_clock_aliases=aliases,removed_cell='rx_probe.ref_buf',all_other_cell_contents_parameters_and_metadata_preserved=True,all_top_ports_preserved=True,inverse_restores_entire_actual_v13_json=True,input_sha256={str(p):hashlib.sha256(p.read_bytes()).hexdigest()for p in [A/'artifacts/endpoint-input.json',R/'artifacts/endpoint-input.json']})
source['pass']=source.pop('pass_');(R/'artifacts/INDEPENDENT-CONTROL-SOURCE-AUDIT.json').write_text(json.dumps(source,indent=2)+'\n')
if args.source_only:
 print(json.dumps(dict(source_pass=True,changed_clock_cells=47,changed_aliases=3,route_audit='not attempted'),indent=2));raise SystemExit(0)
m=json.loads((d/'routed.json').read_text())['modules']['top'];actual=json.loads((A/'routes/seed-3/routed.json').read_text())['modules']['top']
def site(cell):return cell['attributes']['NEXTPNR_BEL'].split('/')[0]
def driver(bits):
 a=[(n,x,p)for n,x in m['cells'].items()for p,bs in x['connections'].items()if bs==bits and x['port_directions'].get(p)=='output'];assert len(a)==1;return a[0]
sysbits=m['netnames']['from179_clk']['bits'];dn,dc,dp=driver(sysbits)
assert dc['type']=='BUFGCTRL'and dp=='O'
assert 'rx_probe.ref_buf'not in m['cells']
elided_aliases=[]
for name in aliases:
 if name in m['netnames']:assert m['netnames'][name]['bits']==sysbits,name
 else:elided_aliases.append(name) # Redundant public aliases may disappear when packed; all47 real sink clocks are checked below.
v=next(v for n,v in m['netnames'].items()if v['bits']==sysbits and v.get('attributes',{}).get('ROUTING'))
route=v['attributes']['ROUTING'].split(';');parents={}
for i in range(0,len(route)-2,3):
 dest,pip=route[i:i+2]
 if not pip:continue
 if '->'in pip:src=pip.split('->',1)[0]
 elif pip.startswith('SITEPIP/'):
  f=pip.split('/');assert len(f)==4;src='SITEWIRE/'+f[1]+'/'+f[3]
 else:raise AssertionError(('Unknown route edge',pip))
 assert dest not in parents or parents[dest][0]==src
 parents[dest]=(src,pip)
def trace(source,sink,graph=parents):
 cur=sink;seen=set();path=[]
 while cur!=source:
  assert cur not in seen;seen.add(cur);assert cur in graph,('Disconnected',cur)
  cur,pip=graph[cur];path.append(pip)
 return list(reversed(path))
paths=[]
for name in changed:
 cell=m['cells'][name];assert cell['type']=='SLICE_FFX'and cell['connections']['CK']==sysbits,name
 start='SITEWIRE/'+site(dc)+'/O';sink='SITEWIRE/'+site(cell)+'/CLKINV_OUT';path=trace(start,sink);assert path
 paths.append(dict(cell=name,bel=cell['attributes']['NEXTPNR_BEL'],source=start,sink=sink,pips=path))
assert len(paths)==47
# Packed native parameters, including the already-real loss-detector clock, must
# exactly equal the qualified actual-v13 implementation.
native=[]
for name,cell in actual['cells'].items():
 if cell['type']in {'GTXE2_CHANNEL','GTXE2_COMMON','IBUFDS_GTE2','PCIE_2_1_PCIE_2_1'}:
  assert m['cells'][name]['parameters']==cell['parameters'],name;native.append(name)
fasm=set((d/'endpoint.fasm').read_text().splitlines());afasm=set((A/'routes/seed-3/endpoint.fasm').read_text().splitlines())
for category in ['.IBUFDS_GTE2_Y','.GTXE2_CHANNEL.','.GTXE2_COMMON.','.PCIE_2_1.']:
 assert {l for l in fasm if category in l}=={l for l in afasm if category in l},category
# Reject an intentionally severed final clock path without modifying evidence.
mutant=parents.copy();del mutant[paths[0]['sink']]
try:trace(paths[0]['source'],paths[0]['sink'],mutant)
except AssertionError:negative=True
else:raise AssertionError('Severed-clock negative control accepted')
result=dict(pass_=True,scope='Known50 control routed clock-source/native-preservation check; independent of timing and hardware qualification.',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),source_audit=source,route_directory=str(d),clock_driver=dict(cell=dn,bel=dc['attributes']['NEXTPNR_BEL']),changed_clock_cell_count=len(paths),elided_redundant_packed_aliases=elided_aliases,clock_paths=paths,packed_native_parameter_cells_checked=native,native_fasm_features_preserved=True,negative_disconnected_clock_path_rejected=negative,timing_gate=json.loads((d/'REQUIRED-CLOCK-GATE.json').read_text())if(d/'REQUIRED-CLOCK-GATE.json').exists()else None,limitations=['Known-clock packet calibration still requires physical measurement.','Routing/FASM representations are not independent physical bit-map proof.','No timing pass inferred from this structural pass.'])
result['pass']=result.pop('pass_');output=d/'INDEPENDENT-CONTROL-ROUTE-AUDIT.json';output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(dict(source_pass=True,routed_pass=True,clock_cells=len(paths),output=str(output)),indent=2))
