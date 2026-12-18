from pathlib import Path
import json,copy,re,hashlib,collections
r=Path(__file__).resolve().parents[1];j=json.loads((r/'artifacts/endpoint-hybrid-mapped.json').read_text());m=j['modules']['mcpu_pcie_endpoint'];cs=m['cells'];nn=m['netnames']
bj=json.loads(Path('/opt/mcpu-pcie-refclk-fabric-v14/artifacts/endpoint-input.json').read_text());bm=bj['modules']['mcpu_pcie_endpoint'];bc=bm['cells']
used={x for c in cs.values()for bits in c['connections'].values()for x in bits if isinstance(x,int)}|{x for n in nn.values()for x in n['bits']if isinstance(x,int)}|{x for n in m['ports'].values()for x in n['bits']if isinstance(x,int)};nextid=max(used)+1
simulation_prints=[]
for name,c in list(cs.items()):
 if c['type']=='$print':
  fmt=c['parameters'].get('FORMAT','')
  assert ('ROWS_TX' in fmt or 'ROWS_RX' in fmt) and c['connections'].get('TRG')==[] and c['connections'].get('EN')==['1']
  assert not any(d=='output' for d in c['port_directions'].values())
  simulation_prints.append({'cell':name,'format':fmt});del cs[name]
changes=[]
def alloc():
 global nextid
 x=nextid;nextid+=1;return x
def cell(t,conns,dirs,params=None,attrs=None):return {'hide_name':0,'type':t,'parameters':params or {},'attributes':attrs or {},'port_directions':dirs,'connections':conns}
def native(t,cells=cs):return next((n,c)for n,c in cells.items()if c['type']==t)
def output(c,p,width=1):
 if p not in c['connections']:
  c['connections'][p]=[alloc()for _ in range(width)];c['port_directions'][p]='output'
 assert len(c['connections'][p])==width
 return c['connections'][p]
_,ib=native('IBUFDS_GTE2');ref=ib['connections']['O'];assert len(ref)==1
# Add the independent board50MHz clock explicitly; it was unused in the minimal wrapper.
pad=m['ports']['clk50']['bits'];ibufs=[(n,c)for n,c in cs.items()if c['type']=='IBUF' and c['connections']['I']==pad]
if ibufs:sysin=ibufs[0][1]['connections']['O']
else:
 sysin=[alloc()];cs['diag_sys_ibuf']=cell('IBUF',{'I':pad,'O':sysin},{'I':'input','O':'output'})
sys=[alloc()];cs['diag_sys_buf']=cell('BUFG',{'I':sysin,'O':sys},{'I':'input','O':'output'})
# Preserve qualified independent startup control: no startup FF waits for fabric refclk.
startup_clocks={ref[0]};refbufs=[]
for n,c in list(cs.items()):
 if c['type']=='BUFG' and c['connections']['I']==ref:startup_clocks.update(c['connections']['O']);refbufs.append(n)
startup=[]
for n,c in cs.items():
 for p in ['C','CLK']:
  if p in c['connections'] and len(c['connections'][p])==1 and c['connections'][p][0]in startup_clocks and c['type'].startswith(('FD','SRL')):
   startup.append({'cell':n,'port':p,'old':c['connections'][p]});c['connections'][p]=sys.copy()
assert startup,'No raw-reference startup control found'
for n in refbufs:
 bits=cs[n]['connections']['O'];uses=[(cn,p)for cn,c in cs.items()if cn!=n for p,v in c['connections'].items()if c['port_directions'][p]=='input' and any(b in bits for b in v)]
 assert not uses,(n,uses);del cs[n]
# Gen1 integer clock manager and dedicated MMCM-to-BUFG paths.
mmname,mm=native('MMCME2_ADV');mm['parameters']['CLKFBOUT_MULT_F']='10.000000';mm['parameters']['DIVCLK_DIVIDE']=format(1,'b')
for p in ['CLKOUT0_DIVIDE_F','CLKOUT2_DIVIDE','CLKOUT3_DIVIDE']:mm['parameters'][p]=format(8,'b')
mm['parameters']['CLKOUT1_DIVIDE']=format(4,'b');mm['attributes']['BEL']='MMCME2_ADV_X0Y4/MMCME2_ADV'
for n,bel in [('BUFG_1',18),('BUFG_3',19),('BUFG_4',20),('BUFG_5',16)]:cs[n]['attributes']['BEL']=f'BUFGCTRL_X0Y{bel}/BUFGCTRL'
cs['BUFG_5']['connections']['I']=mm['connections']['CLKOUT0'].copy()
gts=sorted([(int(re.search(r'pipe_lane\[(\d+)\]',n).group(1)),n,c)for n,c in cs.items()if c['type']=='GTXE2_CHANNEL']);assert [i for i,n,c in gts]==list(range(4))
for i,n,c in gts:
 c['attributes']['BEL']=f'GTXE2_CHANNEL_X0Y{3-i}/GTXE2_CHANNEL'
 assert c['connections']['GTREFCLK0']==ref and c['connections']['GTREFCLK1']==['0']
 c['connections']['GTREFCLK0']=['0'];c['connections']['GTREFCLK1']=ref.copy();c['connections']['CPLLREFCLKSEL']=['0','1','0'];c['connections']['CPLLLOCKDETCLK']=sys.copy()
 assert int(c['parameters']['PCS_RSVD_ATTR'],2)==0x1cf
 c['connections']['CLKRSVD'][0]=sys[0]
 assert c['connections']['RXPD']==c['connections']['TXPD']
commons=[(n,c)for n,c in cs.items()if c['type']=='GTXE2_COMMON'];assert len(commons)==1
for n,c in commons:
 assert c['connections']['GTREFCLK0']==ref and c['connections']['GTREFCLK1']==['0']
 assert c['connections']['QPLLREFCLKSEL']==['1','0','0']
 c['connections']['QPLLREFCLKSEL']=['0','1','0']
 c['connections']['GTREFCLK0']=['0'];c['connections']['GTREFCLK1']=ref.copy()
pcname,pc=native('PCIE_2_1');pc['attributes']['BEL']='PCIE_X0Y0/PCIE_2_1'
assert int(pc['parameters']['LINK_CAP_MAX_LINK_WIDTH'],2)==4 and int(pc['parameters']['LINK_CAP_MAX_LINK_SPEED'],2)==1
for key in ['BAR0','BAR1','BAR2','BAR3','BAR4','BAR5']:pc['parameters'][key]='0'*len(pc['parameters'][key])
# COMMON/IBUF placement follows pad/quad connectivity, matching qualified v14 packing.
# Match the qualified minimal endpoint transaction controls exactly.
for port,value in [('TRNRDSTRDY','1'),('TRNTCFGGNT','1'),('TRNTECRCGEN','0')]:pc['connections'][port]=[value]
functional=copy.deepcopy(j)
# Reuse exactly qualified observer cells; identify each external signal from native ports/aliases.
probes={n:c for n,c in bc.items()if n.startswith(('history.','oob_probe.','rx_probe.'))}
outs={b for c in probes.values()for p,v in c['connections'].items()if c['port_directions'][p]=='output' for b in v if isinstance(b,int)}
ins={b for c in probes.values()for p,v in c['connections'].items()if c['port_directions'][p]=='input' for b in v if isinstance(b,int)};boundary=ins-outs;mapping={};bindings=[]
_,bgt=native('GTXE2_CHANNEL',bc);_,bpc=native('PCIE_2_1',bc);_,bmm=native('MMCME2_ADV',bc);_,bib=native('IBUFDS_GTE2',bc)
def bind(old,new,why):
 assert isinstance(new,int)or new in ['0','1'],(old,new,why)
 if old in mapping:assert mapping[old]==new,(old,mapping[old],new,why)
 else:mapping[old]=new;bindings.append({'old_bit':old,'new_bit':new,'binding':why})
for tag,old,new in [('lane0 GTX',bgt,gts[0][2]),('hard PCIe',bpc,pc),('MMCM',bmm,mm),('reference buffer',bib,ib)]:
 for p,v in old['connections'].items():
  if not any(isinstance(x,int)and x in boundary for x in v):continue
  if p not in new['connections']:
   assert old['port_directions'][p]=='output',(tag,p)
   output(new,p,len(v))
  nv=new['connections'][p];assert len(nv)==len(v),(tag,p)
  for a,b in zip(v,nv):
   if isinstance(a,int)and a in boundary:bind(a,b,tag+'.'+p)
# Map remaining pre-buffered reset/clock and soft-core outputs by exact semantic alias.
for old in sorted(boundary-mapping.keys()):
 candidates={}
 for name,v in bm['netnames'].items():
  if old not in v['bits'] or name not in nn or not(name.startswith('pcie_s7.')or name in ['s7pciephy_clkin_signal']):continue
  if len(v['bits'])!=len(nn[name]['bits']):continue
  val=nn[name]['bits'][v['bits'].index(old)];candidates.setdefault(str(val),[]).append((val,name))
 assert len(candidates)==1,('Ambiguous or missing observer signal',old,candidates)
 val,name=next(iter(candidates.values()))[0];bind(old,val,name)
assert boundary<=mapping.keys()
# Append copies while allocating unique internal IDs across all ports, cells and aliases.
added=[];addednets=[]
def remap(bits):
 out=[]
 for bit in bits:
  if isinstance(bit,int):
   if bit not in mapping:mapping[bit]=alloc()
   out.append(mapping[bit])
  else:out.append(bit)
 return out
for name,c in probes.items():
 assert name not in cs;c=copy.deepcopy(c);c['connections']={p:remap(v)for p,v in c['connections'].items()};cs[name]=c;added.append(name)
for name,n in bm['netnames'].items():
 if name.startswith(('history.','oob_probe.','rx_probe.')):
  assert name not in nn;n=copy.deepcopy(n);n['bits']=remap(n['bits']);nn[name]=n;addednets.append(name)
# Equivalent segmented PIPE counter; preserve LUT-only reference-counter timing coverage.
rxold={name:nn['rx_probe.'+name]['bits'].copy()for name in ['sys_clk','pipe_clk','ref_clk','jtag_clk','pipe_flags','cpll_lost','config_flags']}
for name in [n for n in cs if n.startswith('rx_probe.')]:del cs[name]
for name in [n for n in nn if n.startswith('rx_probe.')]:del nn[name]
rxnew=json.loads((r/'artifacts/rx-probe-segmented-mapped.json').read_text())['modules']['mcpu_rx_diagnostic_probe'];rxmap={}
for name,p in rxnew['ports'].items():
 assert len(p['bits'])==len(rxold[name]);rxmap.update(zip(p['bits'],rxold[name]))
def rxrem(bits):
 out=[]
 for b in bits:
  if isinstance(b,int):
   if b not in rxmap:rxmap[b]=alloc()
   out.append(rxmap[b])
  else:out.append(b)
 return out
for name,c in rxnew['cells'].items():
 c=copy.deepcopy(c);c['connections']={p:rxrem(v)for p,v in c['connections'].items()};cs['rx_probe.'+name]=c
for name,v in rxnew['netnames'].items():
 v=copy.deepcopy(v);v['bits']=rxrem(v['bits']);nn['rx_probe.'+name]=v
# New USER1 four-lane coherent detector contexts and sticky receive activity.
probe=json.loads((r/'artifacts/x4-probe-mapped.json').read_text())['modules']['mcpu_x4_probe'];gt0=gts[0][2]
lf=[];pd=[]
for i,n,c in gts:
 for port in ['TXDETECTRX','TXELECIDLE','PHYSTATUS','RXVALID','RXELECIDLE','RXSTATUS']:lf+=c['connections'][port]
 pd+=c['connections']['RXPD']
common=output(pc,'PLPHYLNKUPN')+output(pc,'PLSELLNKRATE')+output(pc,'PLSELLNKWIDTH',2)+output(pc,'PLLANEREVERSALMODE',2)+output(pc,'PLINITIALLINKWIDTH',3)
for port in ['CPLLLOCK','TXRESETDONE','RXRESETDONE']:
 for i,n,c in gts:common+=output(c,port)
resetbuf=next(c['connections']['O']for c in cs.values()if c['type']=='IBUF' and c['connections']['I']==m['ports']['pcie_rst_n']['bits'])
common+=resetbuf+mm['connections']['LOCKED']+['0'];assert len(common)==24 and len(lf)==32 and len(pd)==8
ports={'sys_clk':sys,'pipe_clk':gt0['connections']['TXUSRCLK'],'jtag_clk':nn['history.tck_clk']['bits'],'lane_flags':lf,'powerdown':pd,'common_status':common};pm={}
for name,p in probe['ports'].items():
 assert len(p['bits'])==len(ports[name]);pm.update(zip(p['bits'],ports[name]))
def prem(v):
 out=[]
 for b in v:
  if isinstance(b,int):
   if b not in pm:pm[b]=alloc()
   out.append(pm[b])
  else:out.append(b)
 return out
for n,c in probe['cells'].items():
 name='x4_probe.'+n;assert name not in cs;c=copy.deepcopy(c);c['connections']={p:prem(v)for p,v in c['connections'].items()};cs[name]=c
for n,c in probe['netnames'].items():
 name='x4_probe.'+n;assert name not in nn;c=copy.deepcopy(c);c['bits']=prem(c['bits']);nn[name]=c
# Observer additions cannot change an existing functional input, parameter or attribute.
for n,c in functional['modules']['mcpu_pcie_endpoint']['cells'].items():
 now=cs[n];assert c['parameters']==now['parameters']and c['attributes']==now['attributes']
 for p,v in c['connections'].items():assert now['connections'][p]==v,(n,p)
 for p,v in now['connections'].items():
  if p not in c['connections']:assert now['port_directions'][p]=='output',(n,p)
assert m['ports']==functional['modules']['mcpu_pcie_endpoint']['ports']
# Every diagnostic boundary bit has a source, and all four BSCAN chains are unique.
chains=[int(c['parameters']['JTAG_CHAIN'],2)for c in cs.values()if c['type']=='BSCANE2'];assert sorted(chains)==[1,2,3,4]
(r/'artifacts/endpoint-input.json').write_text(json.dumps(j))
(r/'artifacts/FUNCTIONAL-PRE-DIAGNOSTIC.json').write_text(json.dumps(functional))
receipt={'pass':True,'scope':'Gen1x4 source preparation/binding, not timing or physical qualification','startup_clock_rebindings':startup,'native_refclk1_and_oob50_lanes':4,'logical_lane_to_gtx_site':{str(i):f'GTXE2_CHANNEL_X0Y{3-i}'for i,n,c in gts},'clocking':'Integer10/8,125MHz active MMCM outputs; independent50MHz startup/OOB/loss detector','bar0_disabled_after_generation':True,'observer_native_input_preservation':True,'legacy_observer_boundary_bindings':bindings,'bscan_chains':chains,'simulation_only_bram_prints_removed':simulation_prints,'copied_observer_cells':len(probes),'cell_count':len(cs)}
(r/'artifacts/PREPARATION.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps({k:v for k,v in receipt.items()if k not in ['startup_clock_rebindings','legacy_observer_boundary_bindings']},indent=2))
