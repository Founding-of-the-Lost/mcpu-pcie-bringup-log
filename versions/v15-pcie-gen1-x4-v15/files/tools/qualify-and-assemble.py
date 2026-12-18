from pathlib import Path
import json,hashlib,subprocess,sys,collections,math,re
r=Path(__file__).resolve().parents[1];seed=int(sys.argv[1])if len(sys.argv)>1 else 3;d=r/'routes'/('seed-'+str(seed));a=d/'assembly';a.mkdir(exist_ok=True)
result=json.loads((d/'RESULT.json').read_text());assert result.get('input_sha256')==hashlib.sha256((r/'artifacts/endpoint-input.json').read_bytes()).hexdigest(),'Input changed after route';assert all(result['stages'][s]['returncode']==0 for s in ['place','route'])
fmax=result['fmax'];assert result['all_reported_clocks_pass'] and all(v['achieved']>=v['constraint']for v in fmax.values()),'Timing failed'
required={'pcie_clk':125.0,'history.sys_clk':50.0,'pclk_clk':125.0,'clk125_clk':125.0,'s7pciephy_clkin_signal':100.0,'history.tck_clk':50.0,'oob_probe.source_global':100.0,'rx_probe.ref_global':50.0}
for n,f in required.items():assert n in fmax and fmax[n]['constraint']>=f,(n,f,fmax.get(n))
(r/'artifacts/REQUIRED-CLOCK-GATE.json').write_text(json.dumps({'pass':True,'required':required,'all_reported':fmax,'scope':'Reported setup targets only, not full hold/CDC/analog signoff'},indent=2)+'\n')
m=json.loads((d/'routed.json').read_text())['modules']['top'];cs=m['cells'];ns=m['netnames'];gt=sorted([(int(re.search(r'pipe_lane\[(\d+)\]',n).group(1)),n,c)for n,c in cs.items()if c['type']=='GTXE2_CHANNEL']);assert [i for i,n,c in gt]==list(range(4))
for i,n,c in gt:assert c['attributes']['NEXTPNR_BEL']==f'GTXE2_CHANNEL_X0Y{3-i}/GTXE2_CHANNEL'
pc=next(c for c in cs.values()if c['type'].startswith('PCIE_2_1'));assert pc['attributes']['NEXTPNR_BEL']=='PCIE_X0Y0/PCIE_2_1'
for key,v in [('LINK_CAP_MAX_LINK_WIDTH',4),('LINK_CAP_MAX_LINK_SPEED',1),('BAR0',0)]:assert int(pc['parameters'][key],2)==v,(key,pc['parameters'][key])
expected=json.loads((r/'artifacts/EXPECTED-PADS.json').read_text());pads={n:c['attributes']['PACKAGE_PIN']for n,c in cs.items()if c['type']=='PAD'};assert pads==expected,(pads,expected)
assert next(c for c in cs.values()if c['type']=='GTXE2_COMMON')['attributes']['NEXTPNR_BEL']=='GTXE2_COMMON_X0Y0/GTXE2_COMMON'
assert next(c for c in cs.values()if c['type']=='IBUFDS_GTE2')['attributes']['NEXTPNR_BEL']=='IBUFDS_GTE2_X0Y1/IBUFDS_GTE2'
mm=next(c for c in cs.values()if c['type'].startswith('MMCME2_ADV'));assert mm['attributes']['NEXTPNR_BEL']=='MMCME2_ADV_X0Y4/MMCME2_ADV'
assert float(mm['parameters']['CLKFBOUT_MULT_F'])==10 and int(mm['parameters']['DIVCLK_DIVIDE'],2)==1
paths={}
for port,buffers in [('CLKOUT0',[16,18]),('CLKOUT2',[19]),('CLKOUT3',[20])]:
 divider='CLKOUT0_DIVIDE_F'if port=='CLKOUT0'else port+'_DIVIDE';assert int(mm['parameters'][divider],2)==8
 bit=mm['connections'][port];routes=[v['attributes']['ROUTING']for v in ns.values()if v['bits']==bit and v['attributes'].get('ROUTING')];assert routes
 parts=routes[0].split(';');assert len(parts)%3==0;edges=collections.defaultdict(list)
 for idx in range(0,len(parts),3):
  pip=parts[idx+1]
  if '->'in pip:u,v=pip.split('->');edges[u].append(v)
 for buf in buffers:
  start='SITEWIRE/MMCME2_ADV_X0Y4/'+port;end=f'SITEWIRE/BUFGCTRL_X0Y{buf}/I0';q=collections.deque([(start,[start])]);seen={start};found=None
  while q:
   n,path=q.popleft()
   if n==end:found=path;break
   for nxt in edges[n]:
    if nxt not in seen:seen.add(nxt);q.append((nxt,path+[nxt]))
  assert found and not any('IMUX'in n or '/FAN'in n for n in found),(port,buf,found)
  paths[port+'->BUFG'+str(buf)]=found
(r/'artifacts/ROUTED-NATIVE-AUDIT.json').write_text(json.dumps({'pass':True,'pads':pads,'dedicated_mmcm_routes':paths,'gtx_sites':[c['attributes']['NEXTPNR_BEL']for i,n,c in gt],'scope':'Routed logical/source and pad checks, not exact PCB or analog proof'},indent=2)+'\n')
b=Path('~/.apio/packages/openxc7/bin');db=Path('/opt/mcpu-toolchain-source/prjxray-db/kintex7');part=db/'xc7k325tffg676-1/part.yaml';bit=a/'mcpu-pcie-gen1-x4-v15.bit'
commands=[('normalize',[sys.executable,str(r/'tools/normalize-ibuf-fabric-flag.py'),'--prepack',str(r/'artifacts/endpoint-input.json'),'--routed',str(d/'routed.json'),'--legacy-fasm',str(d/'endpoint.fasm'),'--output',str(a/'normalized.fasm'),'--report',str(a/'NORMALIZATION.json'),'--part','xc7k325tffg676-2']),('frames',[str(b/'fasm2frames'),'--db-root',str(db),'--part','xc7k325tffg676-1',str(a/'normalized.fasm'),str(a/'endpoint.frames')]),('bit',[str(b/'xc7frames2bit'),'--part_file',str(part),'--part_name','xc7k325tffg676-2','--frm_file',str(a/'endpoint.frames'),'--output_file',str(bit)]),('readback-offline',[str(b/'bitread'),'-part_file',str(part),'-o',str(a/'endpoint.bits'),'-z','-y',str(bit)])]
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
receipt={'pass':True,'scope':'Source/routed/setup/frame/database-relative serialization qualification only; not full hold/CDC or physical PCIe success','seed':seed,'candidate_sha256':hashlib.sha256(bit.read_bytes()).hexdigest(),'frame_words_checked':len(frames)*101,'ecc_low13bits_excluded_from_roundtrip':True,'all_four_gtx_receiver_fields':audits,'serialized_pcie_fields':pcie_fields,'all_required_setup_targets_pass':True}
(r/'QUALIFICATION.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
