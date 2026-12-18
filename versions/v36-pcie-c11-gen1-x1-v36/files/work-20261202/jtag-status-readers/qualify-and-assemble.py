from pathlib import Path
import json,hashlib,subprocess,sys,collections,math,re
r=Path(__file__).resolve().parents[1];seed=3;d=r/'build';a=d/'assembly';a.mkdir(exist_ok=True)
result=json.loads((d/'RESULT.json').read_text());assert result.get('input_sha256')==hashlib.sha256((r/'artifacts/input.json').read_bytes()).hexdigest(),'Input changed after route';assert result['returncode']==0
assert result['tool_sha256']==hashlib.sha256(Path('/opt/mcpu-gtgref-tool-fix/build/nextpnr-himbaechel').read_bytes()).hexdigest()
fmax=json.loads((d/'timing.json').read_text())['fmax'];assert fmax and all(v['achieved']>=v['constraint']for v in fmax.values()),'Timing failed'
required={'pcie_clk':125.0,'history.sys_clk':50.0,'pclk_clk':125.0,'clk125_clk':125.0,'s7pciephy_clkin_signal':100.0,'history.tck_clk':50.0,'oob_probe.source_global':100.0,'rx_probe.ref_global':50.0}
for n,f in required.items():assert n in fmax and fmax[n]['constraint']>=f,(n,f,fmax.get(n))
(r/'artifacts/REQUIRED-CLOCK-GATE.json').write_text(json.dumps({'pass':True,'required':required,'all_reported':fmax,'scope':'Reported setup targets only, not full hold/CDC/analog signoff'},indent=2)+'\n')
m=json.loads((d/'routed.json').read_text())['modules']['top'];cs=m['cells'];ns=m['netnames'];gt=sorted([(int(re.search(r'pipe_lane\[(\d+)\]',n).group(1)),n,c)for n,c in cs.items()if c['type']=='GTXE2_CHANNEL']);assert [i for i,n,c in gt]==list(range(4))
for i,n,c in gt:assert c['attributes']['NEXTPNR_BEL']==f'GTXE2_CHANNEL_X0Y{3-i}/GTXE2_CHANNEL'
# Check actual constant drivers after routing, including controls previously dropped by pack_io.
selector_audits=[]
for cell in cs.values():
 if cell['type'] not in ['GTXE2_CHANNEL','GTXE2_COMMON']:continue
 key='CPLLREFCLKSEL' if cell['type']=='GTXE2_CHANNEL' else 'QPLLREFCLKSEL'
 values=cell['connections'].get(key)
 if values is None:values=[cell['connections'][key+str(i)][0] for i in range(3)]
 assert len(values)==3
 actual=0
 for i,bit in enumerate(values):
  if bit in ['0','1']:v=int(bit)
  else:
   drivers=[c for c in cs.values() if any(c['port_directions'].get(port)=='output' and bit in bits for port,bits in c['connections'].items())]
   assert len(drivers)==1 and drivers[0]['type'] in ['PSEUDO_VCC','PSEUDO_GND'],(key,bit)
   v=int(drivers[0]['type']=='PSEUDO_VCC')
  actual|=v<<i
 assert actual==2,(key,actual)
 selector_audits.append({'site':cell['attributes']['NEXTPNR_BEL'],'selector':key,'value':actual,'all_bits_driven':True})
assert len(selector_audits)==5
(r/'artifacts/ROUTED-SELECTOR-AUDIT.json').write_text(json.dumps({'pass':True,'checks':selector_audits},indent=2))
pc=next(c for c in cs.values()if c['type'].startswith('PCIE_2_1'));assert pc['attributes']['NEXTPNR_BEL']=='PCIE_X0Y0/PCIE_2_1'
for key,v in [('LINK_CAP_MAX_LINK_WIDTH',4),('LINK_CAP_MAX_LINK_SPEED',1),('BAR0',0)]:assert int(pc['parameters'][key],2)==v,(key,pc['parameters'][key])
expected=json.loads((r/'artifacts/EXPECTED-PADS.json').read_text());pads={n:c['attributes']['PACKAGE_PIN']for n,c in cs.items()if c['type']=='PAD'};assert pads==expected,(pads,expected)
assert next(c for c in cs.values()if c['type']=='GTXE2_COMMON')['attributes']['NEXTPNR_BEL']=='GTXE2_COMMON_X0Y0/GTXE2_COMMON'
assert next(c for c in cs.values()if c['type']=='IBUFDS_GTE2')['attributes']['NEXTPNR_BEL']=='IBUFDS_GTE2_X0Y1/IBUFDS_GTE2'
mm=next(c for c in cs.values()if c['type'].startswith('MMCME2_ADV'));assert mm['attributes']['NEXTPNR_BEL']=='MMCME2_ADV_X0Y4/MMCME2_ADV'
assert float(mm['parameters']['CLKFBOUT_MULT_F'])==10 and int(mm['parameters']['DIVCLK_DIVIDE'],2)==1
canonical=json.loads((r/'artifacts/CANONICAL-CLOCK-ROUTES.json').read_text());assert canonical['pass'] and canonical['routed_sha256']==hashlib.sha256((d/'routed.json').read_bytes()).hexdigest()
paths=canonical['paths'];assert set(paths)=={'CLKOUT0->BUFG16','CLKOUT0->BUFG18','CLKOUT2->BUFG19','CLKOUT3->BUFG20'}
for port in ['CLKOUT0','CLKOUT2','CLKOUT3']:
 divider='CLKOUT0_DIVIDE_F' if port=='CLKOUT0' else port+'_DIVIDE';assert int(mm['parameters'][divider],2)==8
for path in paths.values():assert path and not any('IMUX' in n or '/FAN' in n for n in path)
(r/'artifacts/ROUTED-NATIVE-AUDIT.json').write_text(json.dumps({'pass':True,'pads':pads,'dedicated_mmcm_routes':paths,'gtx_sites':[c['attributes']['NEXTPNR_BEL']for i,n,c in gt],'scope':'Routed logical/source and pad checks, not exact PCB or analog proof'},indent=2)+'\n')
b=Path('~/.apio/packages/openxc7/bin');db=Path('/opt/mcpu-toolchain-source/prjxray-db/kintex7');part=db/'xc7k325tffg676-1/part.yaml';bit=a/'mcpu-pcie-gen1-x4-v24.bit'
commands=[('normalize',[sys.executable,str(r/'tools/normalize-ibuf-fabric-flag.py'),'--prepack',str(r/'artifacts/input.json'),'--routed',str(d/'routed.json'),'--legacy-fasm',str(d/'candidate.fasm'),'--output',str(a/'normalized.fasm'),'--report',str(a/'NORMALIZATION.json'),'--part','xc7k325tffg676-2']),('frames',[str(b/'fasm2frames'),'--db-root',str(db),'--part','xc7k325tffg676-1',str(a/'normalized.fasm'),str(a/'endpoint.frames')]),('bit',[str(b/'xc7frames2bit'),'--part_file',str(part),'--part_name','xc7k325tffg676-2','--frm_file',str(a/'endpoint.frames'),'--output_file',str(bit)]),('readback-offline',[str(b/'bitread'),'-part_file',str(part),'-o',str(a/'endpoint.bits'),'-z','-y',str(bit)])]
for name,cmd in commands:
 with(a/(name+'.log')).open('w')as f:code=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,timeout=300).returncode
 assert code==0,(name,'failed')
frames={}
for line in(a/'endpoint.frames').read_text().splitlines():
 address,words=line.split();frames[int(address,16)]=[int(x,16)for x in words.split(',')if x]
read={k:[0]*101 for k in frames};setbits=set()
for line in(a/'endpoint.bits').read_text().splitlines():
 _,address,word,bn=line.split('_');address=int(address,16);word=int(word);bn=int(bn);assert address in read;read[address][word]|=1<<bn;setbits.add((address,word,bn))
for address,words in frames.items():
 assert len(words)==101
 for index,value in enumerate(words):
  mask=0xffffe000 if index==50 else 0xffffffff;assert(value&mask)==(read[address][index]&mask),(address,index)
# Reverse decode configuration through per-site databases, checking all four channels.
grid=json.loads((db/'xc7k325t/tilegrid.json').read_text());audits=[]
def feature_reader(site,kind):
 tile,g=next((n,v)for n,v in grid.items()if site in v.get('sites',{}));loc=g['bits']['CLB_IO_CLK'];addr=int(loc['baseaddr'],16);offset=loc['offset'];features={}
 for line in(db/('segbits_'+g['type'].lower()+'.db')).read_text().splitlines():
  feature,*tokens=line.split();features[feature]=tokens
 prefix=g['type']+'.'+kind+'.'
 def enabled(feature,mutant=None):
  for token in features[prefix+feature]:
   neg=token.startswith('!');fr,bn=map(int,token.lstrip('!').split('_'));physical=(addr+fr,offset+bn//32,bn%32);v=physical in setbits
   if physical==mutant:v=not v
   if v==neg:return False
  return True
 def field(name,width,mutant=None):return sum(int(enabled(name+f'[{i}]',mutant))<<i for i in range(width))
 return tile,features,prefix,enabled,field,addr,offset
for lane,n,c in gt:
 site=c['attributes']['NEXTPNR_BEL'].split('/')[0];tile,features,prefix,enabled,field,addr,offset=feature_reader(site,'GTXE2_CHANNEL');checks={}
 for key,width in {'PCS_RSVD_ATTR':48,'RXOOB_CFG':7,'RX_BIAS_CFG':12,'RX_CM_SEL':2,'RX_CM_TRIM':3,'RXCDR_CFG':72,'RX_CLK25_DIV':5,'TX_RXDETECT_CFG':14,'TX_RXDETECT_REF':3,'RXOUT_DIV':2}.items():
  expected_value=int(c['parameters'][key],2)
  if key=='RXOUT_DIV':expected_value=int(math.log2(expected_value))
  if key=='RX_CLK25_DIV':expected_value-=1
  actual=field(key,width);assert actual==expected_value,(lane,key,actual,expected_value);checks[key]=hex(actual)
 for key in ['PCS_PCIE_EN','RXBUF_EN','RXBUF_RESET_ON_EIDLE']:assert enabled(key)==(c['parameters'][key]=='TRUE')
 assert field('PCS_RSVD_ATTR',48)&256
 token=features[prefix+'PCS_RSVD_ATTR[8]'][0];assert not token.startswith('!');fr,bn=map(int,token.split('_'));mutant=(addr+fr,offset+bn//32,bn%32);assert not(field('PCS_RSVD_ATTR',48,mutant)&256)
 audits.append({'logical_lane':lane,'site':site,'tile':tile,'serialized_fields':checks,'oob_power_enabled':True,'negative_oob_bit_flip_rejected':True})
site=pc['attributes']['NEXTPNR_BEL'].split('/')[0];tile,features,prefix,enabled,field,addr,offset=feature_reader(site,'PCIE')
pcie_fields={}
for key,width,expected_value in [('LINK_CAP_MAX_LINK_WIDTH',6,4),('LINK_CAP_MAX_LINK_SPEED',4,1),('BAR0',32,0)]:
 actual=field(key,width);assert actual==expected_value,(key,actual,expected_value);pcie_fields[key]=actual
receipt={'pass':True,'scope':'Source/routed/setup/frame/database-relative serialization qualification only; not full hold/CDC or physical PCIe success','seed':seed,'reference_selector_controls_driven':True,'candidate_sha256':hashlib.sha256(bit.read_bytes()).hexdigest(),'frame_words_checked':len(frames)*101,'ecc_low13bits_excluded_from_roundtrip':True,'all_four_gtx_receiver_fields':audits,'serialized_pcie_fields':pcie_fields,'all_required_setup_targets_pass':True}
(r/'QUALIFICATION.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
