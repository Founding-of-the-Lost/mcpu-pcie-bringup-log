from pathlib import Path
import json,subprocess,hashlib,re
p=Path(__file__).resolve().parents[1];d=p/'build';db=Path('/opt/mcpu-toolchain-source/prjxray-db/kintex7');b=Path('~/.apio/packages/openxc7/bin');r=json.loads((d/'RESULT.json').read_text());assert r['returncode']==0
assert r['input_sha256']==hashlib.sha256((p/'artifacts/input-himbaechel.json').read_bytes()).hexdigest()
pack=json.loads(Path('/opt/mcpu-gtgref-tool-fix/PACK-TESTS.json').read_text());assert pack['pass'] and r['tool_sha256']==pack['patched_binary_sha256']
assert json.loads(Path('/opt/mcpu-gtgref-tool-fix/SELECTOR-TESTS.json').read_text())['pass']
assert set(r['fmax'])=={'sys','tck','user_clk'}
for key,target in {'sys':50,'tck':50,'user_clk':125}.items():
 assert r['fmax'][key]['constraint']>=target and r['fmax'][key]['achieved']>=r['fmax'][key]['constraint']
m=json.loads((d/'routed.json').read_text())['modules']['top'];cells=m['cells'];gt=next(c for c in cells.values() if c['type']=='GTXE2_CHANNEL');common=cells['pcie_quad_common'];ib=next(c for c in cells.values() if c['type']=='IBUFDS_GTE2');assert gt['attributes']['NEXTPNR_BEL']=='GTXE2_CHANNEL_X0Y3/GTXE2_CHANNEL';assert common['attributes']['NEXTPNR_BEL']=='GTXE2_COMMON_X0Y0/GTXE2_COMMON';assert ib['attributes']['NEXTPNR_BEL']=='IBUFDS_GTE2_X0Y1/IBUFDS_GTE2'
selector_bits=gt['connections'].get('CPLLREFCLKSEL')
if selector_bits is None:selector_bits=[gt['connections']['CPLLREFCLKSEL'+str(i)][0] for i in range(3)]
assert len(selector_bits)==3
selector_value=0
for index,bit in enumerate(selector_bits):
 if bit in ['0','1']:value=int(bit)
 else:
  drivers=[c for c in cells.values() if any(c['port_directions'].get(port)=='output' and bit in values for port,values in c['connections'].items())]
  assert len(drivers)==1,'Undriven/ambiguous native reference selector'
  assert drivers[0]['type'] in ['PSEUDO_VCC','PSEUDO_GND'],'Expected a preserved constant selector driver'
  value=int(drivers[0]['type']=='PSEUDO_VCC')
 selector_value|=value<<index
assert selector_value==2,'Local host reference was not actually selected'

assert cells['user_buf']['connections']['I0']==gt['connections']['TXOUTCLK']
inhibit=gt['connections']['TXINHIBIT'];assert any(c['type']=='PSEUDO_VCC' and c['connections'].get('Y')==inhibit for c in cells.values())
assert int(gt['parameters']['_GTREFCLK1_USED'],2)==1
assert len([c for c in cells.values() if c['type']=='GTXE2_COMMON'])==1
pads={c['attributes']['PACKAGE_PIN'] for c in cells.values() if c['type']=='PAD'};assert pads=={'G22','K6','K5'}
fasm=(d/'candidate.fasm').read_text();assert 'IBUFDS_GTE2_Y1.IN_USE' in fasm;assert 'GTREFCLK1_USED' in fasm
# Guarded correction: the legacy emitter omitted a requested high-impedance feature.
feature='GTX_CHANNEL_3_X219Y202.GTXE2_CHANNEL.TX_LOOPBACK_DRIVE_HIZ'
assert gt['parameters']['TX_LOOPBACK_DRIVE_HIZ']=='TRUE'
assert feature not in fasm.splitlines()
normalized=fasm+('' if fasm.endswith('\n') else '\n')+feature+'\n'
(d/'normalized.fasm').write_text(normalized)
(p/'artifacts/HIZ-SERIALIZATION-CORRECTION.json').write_text(json.dumps({'requested_source_value':True,'emitted_by_legacy_router':False,'feature_added':feature,'scope':'Restore one explicitly requested boolean; no other FASM changes','source_sha256':hashlib.sha256(fasm.encode()).hexdigest(),'normalized_sha256':hashlib.sha256(normalized.encode()).hexdigest()},indent=2)+'\n')
commands=[('frames',[str(b/'fasm2frames'),'--db-root',str(db),'--part','xc7k325tffg676-1',str(d/'normalized.fasm'),str(d/'candidate.frames')]),('bit',[str(b/'xc7frames2bit'),'--part_file',str(db/'xc7k325tffg676-1/part.yaml'),'--part_name','xc7k325tffg676-2','--frm_file',str(d/'candidate.frames'),'--output_file',str(d/'candidate.bit')]),('readback',[str(b/'bitread'),'-part_file',str(db/'xc7k325tffg676-1/part.yaml'),'-o',str(d/'candidate.bits'),'-z','-y',str(d/'candidate.bit')])]
for label,cmd in commands:
 with(p/'logs'/(label+'.log')).open('w') as f:code=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,timeout=300).returncode
 assert code==0,label
bits=set()
for l in (d/'candidate.bits').read_text().splitlines():
 _,a,w,i=l.split('_');bits.add((int(a,16),int(w),int(i)))
wordcount=0
for l in (d/'candidate.frames').read_text().splitlines():
 a,ws=l.split();a=int(a,16);ws=[int(w,16) for w in ws.split(',') if w];assert len(ws)==101
 for wi,w in enumerate(ws):
  actual=sum(1<<i for i in range(32) if (a,wi,i) in bits);mask=0xffffe000 if wi==50 else 0xffffffff;assert (actual&mask)==(w&mask);wordcount+=1
# Independently decode the serialized GT attributes through the site database.
grid=json.loads((db/'xc7k325t/tilegrid.json').read_text());tile,g=next((n,v) for n,v in grid.items() if 'GTXE2_CHANNEL_X0Y3' in v.get('sites',{}));loc=g['bits']['CLB_IO_CLK'];addr=int(loc['baseaddr'],16);offset=loc['offset'];defs={}
for l in (db/('segbits_'+g['type'].lower()+'.db')).read_text().splitlines():
 k,*v=l.split();defs[k]=v
prefix=g['type']+'.GTXE2_CHANNEL.'
def enabled(key):
 for t in defs[prefix+key]:
  neg=t.startswith('!');fr,bn=map(int,t.lstrip('!').split('_'));found=(addr+fr,offset+bn//32,bn%32) in bits
  if found==neg:return False
 return True
def field(k,n):return sum(int(enabled(k+f'[{i}]'))<<i for i in range(n))
for key,width,expected in [('CPLL_FBDIV',5,3),('CPLL_FBDIV_45',1,1),('CPLL_REFCLK_DIV',5,16),('RX_CLK25_DIV',5,3),('TX_CLK25_DIV',5,3),('RXOUT_DIV',2,1),('TXOUT_DIV',2,1)]:assert field(key,width)==expected,(key,field(key,width),expected)
assert not enabled('TX_XCLK_SEL.TXUSR')
assert enabled('TXBUF_EN') and enabled('RXBUF_EN') and enabled('TX_LOOPBACK_DRIVE_HIZ') and not enabled('PCS_PCIE_EN')
result={'pass':True,'scope':'Offline setup/routing/frame/selected serialization checks, not physical PRBS proof, full hold/CDC or PCIe link','candidate_sha256':hashlib.sha256((d/'candidate.bit').read_bytes()).hexdigest(),'frame_words_checked':wordcount,'ecc_low13bits_excluded':True,'gt_site':'GTXE2_CHANNEL_X0Y3','reference_site':'IBUFDS_GTE2_X0Y1','input_only_pads':sorted(pads),'external_tx_inhibit_source':True,'fmax':r['fmax'],'reference_assumption':'Host-provided local100MHz PCIe reference on K6/K5; available during startup only in previous tests, not new analog verification','line_rate_nominal_bps':2500000000,'loopback':'Near-end PCS001','positive_control':'Deliberately forced PRBS errors must be observed between clean windows','hardware_tested':False,'native_selector_value':selector_value,'native_selector_controls_driven':True,'router_binary_sha256':r['tool_sha256']}
(p/'QUALIFICATION.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
