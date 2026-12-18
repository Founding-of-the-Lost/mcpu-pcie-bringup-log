#!/usr/bin/env python3
"""Structural v13 diagnostic route audit. Separate from timing acceptance; no hardware."""
from pathlib import Path
import datetime, hashlib, json, sys
R=Path('/opt/mcpu-pcie-rx-diagnostic-v13');B=Path('/opt/mcpu-pcie-oob-free50-v12')
d=Path(sys.argv[1])if len(sys.argv)>1 else R/'routes/seed-3'
if not d.is_absolute():d=R/d
m=json.loads((d/'routed.json').read_text())['modules']['top']
bm=json.loads((B/'routes/seed-2/routed.json').read_text())['modules']['top']
pre=json.loads((R/'artifacts/endpoint-input.json').read_text())['modules']['mcpu_pcie_endpoint']
bpre=json.loads((B/'artifacts/endpoint-input.json').read_text())['modules']['mcpu_pcie_endpoint']
fasm=set((d/'endpoint.fasm').read_text().splitlines());bfasm=set((B/'routes/seed-2/endpoint.fasm').read_text().splitlines())
def site(c):return c['attributes']['NEXTPNR_BEL'].split('/')[0]
def one(kind):
 a=[(n,c)for n,c in m['cells'].items()if c['type']==kind];assert len(a)==1,(kind,len(a));return a[0]
def net(bits):
 a=[(n,v)for n,v in m['netnames'].items()if v['bits']==bits and v.get('attributes',{}).get('ROUTING')];assert a,('No routed net',bits);return a[0]
def parents(v):
 a=v['attributes']['ROUTING'].split(';');out={}
 for i in range(0,len(a)-2,3):
  dest,pip=a[i:i+2]
  if not pip:continue
  if '->'in pip:src=pip.split('->',1)[0]
  elif pip.startswith('SITEPIP/'):
   fields=pip.split('/');assert len(fields)==4,pip;src='SITEWIRE/'+fields[1]+'/'+fields[3]
  else:raise AssertionError(('Unknown edge',dest,pip))
  assert dest not in out or out[dest][0]==src,('Conflicting parents',dest)
  out[dest]=(src,pip)
 return out
def trace(a,src,sink):
 cur=sink;seen=set();path=[]
 while cur!=src:
  assert cur not in seen,('Route cycle',cur);seen.add(cur)
  assert cur in a,('Disconnected route',src,sink,cur)
  cur,pip=a[cur];path.append(pip)
 return list(reversed(path))
def path(bits,src,sink):
 n,v=net(bits);pips=trace(parents(v),src,sink);assert pips
 return dict(net=n,source=src,sink=sink,pips=pips,**{'pass':True})
def driver(bits):
 a=[(n,c,p)for n,c in m['cells'].items()for p,b in c['connections'].items()if b==bits and c['port_directions'].get(p)=='output'];assert len(a)==1,('Driver count',bits,len(a));return a[0]
gtn,gt=one('GTXE2_CHANNEL');ibn,ib=one('IBUFDS_GTE2')
assert site(ib)=='IBUFDS_GTE2_X0Y1'and site(gt)=='GTXE2_CHANNEL_X0Y3'
buf=m['cells']['rx_probe.ref_buf'];assert buf['type']=='BUFGCTRL'
assert ib['connections']['ODIV2']==buf['connections']['I0']
ref=m['netnames']['rx_probe.ref_global']['bits'];assert buf['connections']['O']==ref
raw=path(ib['connections']['ODIV2'],'SITEWIRE/'+site(ib)+'/ODIV2','SITEWIRE/'+site(buf)+'/I0')
ref_paths=[]
for n,c in m['cells'].items():
 if n.startswith('rx_probe.')and c['type']=='SLICE_FFX'and c['connections'].get('CK')==ref:
  ref_paths.append(dict(cell=n,bel=c['attributes']['NEXTPNR_BEL'],route=path(ref,'SITEWIRE/'+site(buf)+'/O','SITEWIRE/'+site(c)+'/CLKINV_OUT')))
assert len(ref_paths)>=47,('Reference clock sink count',len(ref_paths)) # Gray MSB can share the binary MSB flop.
for stem in ['rx_probe.core.ref_count','rx_probe.core.ref_gray']:
 for i in range(24):
  alias=stem+f'[{i}]'
  if alias not in m['netnames']:
   assert stem=='rx_probe.core.ref_gray'and i==23
   assert pre['netnames'][stem]['bits'][23]==pre['netnames']['rx_probe.core.ref_count']['bits'][23]
   alias='rx_probe.core.ref_count[23]'
  n,c,p=driver(m['netnames'][alias]['bits']);assert c['type']=='SLICE_FFX'and p=='Q'and c['connections']['CK']==ref,(stem,i,n)
sysbits=m['netnames']['from179_clk']['bits'];assert gt['connections']['CPLLLOCKDETCLK']==sysbits
assert int(gt['parameters'].get('IS_CPLLLOCKDETCLK_INVERTED','0'),2)==0
sysn,sysbuf,sysp=driver(sysbits);assert sysbuf['type']=='BUFGCTRL'and sysp=='O'
lockpath=path(sysbits,'SITEWIRE/'+site(sysbuf)+'/O','SITEWIRE/'+site(gt)+'/CPLLLOCKDETCLKINV_OUT')
lost=[]
for p in ['CPLLREFCLKLOST','CPLLFBCLKLOST']:
 bits=gt['connections'][p];sinks=[(n,c,q)for n,c in m['cells'].items()for q,b in c['connections'].items()if n.startswith('rx_probe.')and b==bits and c['port_directions'].get(q)=='input']
 assert len(sinks)==1,(p,len(sinks));n,c,q=sinks[0];assert c['type']=='SLICE_FFX'and q=='D'
 ff=c['attributes']['NEXTPNR_BEL'].split('/')[1]
 lost.append(dict(native_port=p,cell=n,bel=c['attributes']['NEXTPNR_BEL'],route=path(bits,'SITEWIRE/'+site(gt)+'/'+p,'SITEWIRE/'+site(c)+'/'+ff+'MUX_OUT')))
tap=m['cells']['rx_probe.tap'];assert tap['type']=='BSCAN'and int(tap['parameters']['JTAG_CHAIN'],2)==4 and site(tap)=='BSCAN_X0Y3'
assert any(l.endswith('.BSCAN.JTAG_CHAIN_4')for l in fasm)
jbits=m['netnames']['history.tck_clk']['bits'];jn,jbuf,jp=driver(jbits)
assert jn=='history.tck_buf'and jbuf['type']=='BUFGCTRL'and jp=='O'
ht=m['cells']['history.tap'];assert jbuf['connections']['I0']==ht['connections']['TCK']
jraw=path(ht['connections']['TCK'],'SITEWIRE/'+site(ht)+'/TCK','SITEWIRE/'+site(jbuf)+'/I0')
jsinks=[(n,c)for n,c in m['cells'].items()if n.startswith('rx_probe.')and c['type']=='SLICE_FFX'and c['connections'].get('CK')==jbits]
assert len(jsinks)>=512,('Reader clock sink count',len(jsinks));jn1,jc1=jsinks[0]
jpath=path(jbits,'SITEWIRE/'+site(jbuf)+'/O','SITEWIRE/'+site(jc1)+'/CLKINV_OUT')
checked=[]
for n,c in bpre['cells'].items():
 if c['type']in {'GTXE2_CHANNEL','GTXE2_COMMON','IBUFDS_GTE2','PCIE_2_1'}:
  assert pre['cells'][n]['parameters']==c['parameters'],n;checked.append(n)
diffs=[]
for n,c in bm['cells'].items():
 if c['type']not in {'GTXE2_CHANNEL','GTXE2_COMMON','IBUFDS_GTE2','PCIE_2_1_PCIE_2_1'}:continue
 now=m['cells'][n]
 for k in set(c['parameters'])|set(now['parameters']):
  old,new=c['parameters'].get(k),now['parameters'].get(k)
  if old!=new:
   assert n==gtn and k=='IS_CPLLLOCKDETCLK_INVERTED'and int(old,2)==1 and int(new,2)==0,(n,k,old,new)
   diffs.append(dict(cell=n,parameter=k,old=old,new=new,reason='Real detector clock replaces constant zero, removing packer constant-input inversion.'))
oldib={l for l in bfasm if '.IBUFDS_GTE2_Y'in l};newib={l for l in fasm if '.IBUFDS_GTE2_Y'in l};assert oldib==newib and len(newib)==3
oldgt={l for l in bfasm if '.GTXE2_CHANNEL.'in l};newgt={l for l in fasm if '.GTXE2_CHANNEL.'in l}
removed,added=oldgt-newgt,newgt-oldgt
assert removed=={'GTX_CHANNEL_3_X219Y202.GTXE2_CHANNEL.INV_CPLLLOCKDETCLK'}and not added,(removed,added)
assert {l for l in bfasm if '.GTXE2_COMMON.'in l}=={l for l in fasm if '.GTXE2_COMMON.'in l}
assert pre['netnames']['rx_probe.config_flags']['bits']==['1']+['0']*7
assert pre['netnames']['rx_probe.core.config_flags']['bits']==['1']+['0']*7
n,v=net(ib['connections']['ODIV2']);mutant=parents(v);del mutant[raw['sink']]
try:trace(mutant,raw['source'],raw['sink'])
except AssertionError:negative=True
else:raise AssertionError('Disconnected clock negative control not rejected')
result=dict(pass_=True,scope='Structural routed diagnostic clock/output and selected FASM preservation; separate from timing, CDC, analog, and protocol qualification.',route_directory=str(d),created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),input_sha256={str(p):hashlib.sha256(p.read_bytes()).hexdigest()for p in [d/'routed.json',d/'endpoint.fasm',R/'artifacts/endpoint-input.json',B/'artifacts/endpoint-input.json']},odiv2_to_bufg=raw,ref_global_driver=dict(cell='rx_probe.ref_buf',bel=buf['attributes']['NEXTPNR_BEL']),reference_clock_sink_count=len(ref_paths),reference_clock_paths=ref_paths,cpll_lockdet_clock=dict(driver=sysn,bel=sysbuf['attributes']['NEXTPNR_BEL'],route=lockpath),cpll_loss_output_paths=lost,user4=dict(chain=4,bel=tap['attributes']['NEXTPNR_BEL'],shared_driver='history.tck_buf',reader_clock_sinks=len(jsinks),raw_tck_route=jraw,sample_reader_clock_route=jpath),source_native_parameter_cells_checked=checked,packed_native_parameter_changes=diffs,ibufds_fasm_features_unchanged=sorted(newib),channel_fasm_removed=sorted(removed),channel_fasm_added=sorted(added),common_fasm_unchanged=True,config_flag_0_is_one_and_actual_detector_clock_route_verified=True,negative_disconnected_odiv2_route_rejected=negative,detector_clock_documentation='AMD UG476 p49: CPLLLOCKDETCLK is required only for CPLLFBCLKLOST/CPLLREFCLKLOST; does not affect CPLL lock detection, reset, or power-down functions.',timing_gate=json.loads((d/'REQUIRED-CLOCK-GATE.json').read_text())if(d/'REQUIRED-CLOCK-GATE.json').exists()else None,limitations=['Uses installed routing/FASM representations; no independent physical mapping validation.','Structural pass is not timing acceptance.','ODIV2 nominal frequency still requires hardware measurement.'])
result['pass']=result.pop('pass_')
out=d/'DIAGNOSTIC-NATIVE-ROUTE-AUDIT.json';out.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'pass':True,'reference_clock_sink_count':len(ref_paths),'reader_clock_sinks':len(jsinks),'output':str(out)},indent=2))
