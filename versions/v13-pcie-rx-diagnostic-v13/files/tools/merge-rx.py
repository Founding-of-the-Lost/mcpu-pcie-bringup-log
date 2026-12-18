from pathlib import Path
import json,copy,hashlib
r=Path('/opt/mcpu-pcie-rx-diagnostic-v13')
source=Path('/opt/mcpu-pcie-oob-free50-v12/artifacts/endpoint-input.json')
assert hashlib.sha256(source.read_bytes()).hexdigest()=='9cba91a8b047d2b531310e1bec8ba4153f75e782f10ad848d17bfffc2a101640', 'Base source differs from qualified v12'
base=json.load(source.open()); merged=copy.deepcopy(base)
m=merged['modules']['mcpu_pcie_endpoint']
probe=json.load((r/'artifacts/rx-probe-mapped.json').open())['modules']['mcpu_rx_diagnostic_probe']
used=[i for cell in m['cells'].values() for bits in cell['connections'].values() for i in bits if isinstance(i,int)]
used += [i for net in m['netnames'].values() for i in net['bits'] if isinstance(i,int)]
used += [i for port in m['ports'].values() for i in port['bits'] if isinstance(i,int)]
next_id=max(used)+1
original_ids=set(used);new_ids=[]
def allocate():
 global next_id
 x=next_id;next_id+=1;new_ids.append(x);assert x not in original_ids;return x
native_changes=[]
gtname,gt=next((n,c)for n,c in m['cells'].items()if c['type']=='GTXE2_CHANNEL')
ibname,ib=next((n,c)for n,c in m['cells'].items()if c['type']=='IBUFDS_GTE2')
def attach_output(name,cell,port):
 assert port not in cell['connections'],(name,port,'unexpected pre-existing output')
 bits=[allocate()]
 cell['connections'][port]=bits;cell['port_directions'][port]='output'
 native_changes.append({'cell':name,'port':port,'kind':'attach previously unused output','new':bits})
 return bits
ref=attach_output(ibname,ib,'ODIV2')
ref_lost=attach_output(gtname,gt,'CPLLREFCLKLOST')
fb_lost=attach_output(gtname,gt,'CPLLFBCLKLOST')
assert gt['connections']['CPLLLOCKDETCLK']==['0']
sys=m['netnames']['from179_clk']['bits']
gt['connections']['CPLLLOCKDETCLK']=sys.copy()
native_changes.append({'cell':gtname,'port':'CPLLLOCKDETCLK','kind':'independent diagnostic loss-detector clock','old':['0'],'new':sys})
pipe=m['netnames']['pclk_clk']['bits'];jtag=m['netnames']['history.tck_clk']['bits']
flags=[]
for port in ['TXDETECTRX','TXELECIDLE','PHYSTATUS','RXVALID','RXELECIDLE','RXSTATUS']:flags+=gt['connections'][port]
assert len(flags)==8
mapping={'sys_clk':sys,'pipe_clk':pipe,'ref_clk':ref,'jtag_clk':jtag,'pipe_flags':flags,'cpll_lost':ref_lost+fb_lost,'config_flags':['1']+['0']*7}
remap={}
for name,port in probe['ports'].items():
 assert name in mapping and port['direction']=='input',name
 assert len(port['bits'])==len(mapping[name]),name
 for old,new in zip(port['bits'],mapping[name]):
  if isinstance(old,int):
   assert old not in remap or remap[old]==new,(name,old)
   remap[old]=new
  else:assert old==new

def convert(bits):
 result=[]
 for bit in bits:
  if isinstance(bit,int):
   if bit not in remap:remap[bit]=allocate()
   result.append(remap[bit])
  else:result.append(bit)
 return result
added_cells=[];added_nets=[]
for name,cell in probe['cells'].items():
 name='rx_probe.'+name;assert name not in m['cells']
 c=copy.deepcopy(cell)
 c['connections']={p:convert(bits)for p,bits in c['connections'].items()}
 m['cells'][name]=c;added_cells.append(name)
for name,net in probe['netnames'].items():
 name='rx_probe.'+name;assert name not in m['netnames']
 c=copy.deepcopy(net);c['bits']=convert(c['bits']);m['netnames'][name]=c;added_nets.append(name)
assert len(new_ids)==len(set(new_ids))
# Every original functional cell is identical except explicitly documented diagnostic attachments/input clock.
inverse=copy.deepcopy(merged);im=inverse['modules']['mcpu_pcie_endpoint']
for name in added_cells:del im['cells'][name]
for name in added_nets:del im['netnames'][name]
for change in reversed(native_changes):
 cell=im['cells'][change['cell']];port=change['port']
 if 'old'in change:cell['connections'][port]=change['old']
 else:del cell['connections'][port];del cell['port_directions'][port]
assert inverse==base,'Complete inverse differs from qualified v12 input'
# All source attributes/parameter dictionaries and top-level pads/ports remain exact.
for name,c in base['modules']['mcpu_pcie_endpoint']['cells'].items():
 assert c['parameters']==m['cells'][name]['parameters'],name
assert m['ports']==base['modules']['mcpu_pcie_endpoint']['ports']
# Negative control: a changed native serial-clock selection must be rejected by original-cell comparison.
mutant=copy.deepcopy(inverse);mgt=mutant['modules']['mcpu_pcie_endpoint']['cells'][gtname]
mgt['connections']['CPLLREFCLKSEL'][0]='1'
assert mutant!=base
(r/'artifacts/endpoint-input.json').write_text(json.dumps(merged))
audit={'pass':True,'scope':'Exact inverse and original-parameter/pad preservation; not physical equivalence','source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'added_cells':len(added_cells),'added_net_aliases':len(added_nets),'native_changes':native_changes,'bindings':mapping,'all_native_parameters_unchanged':True,'negative_reference_mux_mutation_rejected':True,'inverse_restores_entire_v12_json':True,'new_bit_ids_unique_and_disjoint':True}
(r/'artifacts/MERGE-AUDIT.json').write_text(json.dumps(audit,indent=2));print(json.dumps(audit,indent=2))
