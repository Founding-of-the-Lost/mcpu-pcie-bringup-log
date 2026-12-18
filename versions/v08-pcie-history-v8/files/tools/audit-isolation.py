from pathlib import Path
import json,copy
r=Path('/opt/mcpu-pcie-history-v8');base=json.load(open('/opt/mcpu-pcie-mcpu-gen1-refclk1-v2/artifacts/endpoint-pack-input.json'))['modules']['mcpu_pcie_endpoint'];m=json.load(open(r/'artifacts/endpoint-input.json'))['modules']['mcpu_pcie_endpoint'];a=json.load(open(r/'artifacts/MERGE-AUDIT.json'))
original_bits=set()
for x in base['netnames'].values():original_bits.update(b for b in x['bits']if isinstance(b,int))
for c in base['cells'].values():
 for bs in c['connections'].values():original_bits.update(b for b in bs if isinstance(b,int))
probe_cells={n:c for n,c in m['cells'].items()if n.startswith('history.')}
assert len(probe_cells)==a['probe_only_added_cells']
for n,c in probe_cells.items():
 assert c['type']not in ['IBUF','OBUF','ICAPE2','STARTUPE2']
 for port,bits in c['connections'].items():
  direction=c['port_directions'][port]
  if direction in ['output','inout']:assert not(set(b for b in bits if isinstance(b,int))&original_bits),(n,port)
restored=copy.deepcopy(m)
for n in probe_cells:del restored['cells'][n]
for n in list(restored['netnames']):
 if n.startswith('history.'):del restored['netnames'][n]
for n,port in a['startup_clock_changes']:restored['cells'][n]['connections'][port]=base['cells'][n]['connections'][port]
for k in a['mmcm_parameter_changes']:restored['cells']['MMCME2_ADV']['parameters'][k]=base['cells']['MMCME2_ADV']['parameters'][k]
for n in ['BUFG_1','BUFG_3','BUFG_4','BUFG_5']:restored['cells'][n]['attributes']=base['cells'][n]['attributes']
assert restored==base
result={'pass':True,'probe_outputs_do_not_drive_original_bits':True,'exact_inverse_restores_original':True,'scope':'Digital netlist isolation and explicit change audit; added clock/net fanout and new placement/routing still require timing/physical checks'}
(r/'artifacts/ISOLATION-AUDIT.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))
