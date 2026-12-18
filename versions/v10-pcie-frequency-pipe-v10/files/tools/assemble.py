from pathlib import Path
import json,hashlib,subprocess,time,collections,re
r=Path('/opt/mcpu-pcie-frequency-pipe-v10');d=r/'routes/seed-2';a=d/'assembly';a.mkdir(exist_ok=True);m=json.loads((d/'routed.json').read_text())['modules']['top'];cs=m['cells'];ns=m['netnames']
record=json.load(open(d/'RESULT.json'));assert all(record['stages'].get(n,{}).get('returncode')==0 for n in ['place','route'])
assert record.get('all_reported_clocks_pass')is True
fmax=record['fmax'];assert json.load(open(d/'REQUIRED-CLOCK-GATE.json'))['pass'] is True, 'Missing required clock gate'
assert all(v['achieved']>=v['constraint'] for v in fmax.values())
paths={}
for net,number,buf in [('s7pciephy_clkout0',0,18),('s7pciephy_clkout2',2,19),('s7pciephy_clkout3',3,20)]:
 route=ns[net]['attributes']['ROUTING'];parts=route.split(';');assert len(parts)%3==0
 edges=collections.defaultdict(list)
 for i in range(0,len(parts),3):
  pip=parts[i+1]
  if '->' in pip:
   src,dst=pip.split('->');edges[src].append(dst)
 start='SITEWIRE/MMCME2_ADV_X0Y4/CLKOUT'+str(number);end='SITEWIRE/BUFGCTRL_X0Y'+str(buf)+'/I0';q=collections.deque([(start,[start])]);seen={start};found=None
 while q:
  n,path=q.popleft()
  if n==end:found=path;break
  for nxt in edges[n]:
   if nxt not in seen:seen.add(nxt);q.append((nxt,path+[nxt]))
 assert found, 'Disconnected dedicated MMCM clock: '+net
 assert not any('IMUX' in n or '/FAN' in n for n in found), 'General fabric on MMCM clock'
 paths[net]=found
pcie=next(c for c in cs.values() if c['type'].startswith('PCIE_2_1'));p=pcie['parameters'];assert int(p['LINK_CAP_MAX_LINK_SPEED'],2)==1;assert int(p['LINK_CAP_MAX_LINK_WIDTH'],2)==1;assert int(p['BAR0'],2)==0;assert int(p['CLASS_CODE'],2)==0x058000
expected={'clk50':('G22','IN'),'pcie_rst_n':('A12','IN'),'pcie_clk_p':('K6','IN'),'pcie_clk_n':('K5','IN'),'pcie_rx_p':('J4','IN'),'pcie_rx_n':('J3','IN'),'pcie_tx_p':('H2','OUT'),'pcie_tx_n':('H1','OUT')};pads={}
for n,c in cs.items():
 if c['type']=='PAD':
  at=c['attributes'];assert n in expected and (at['PACKAGE_PIN'],at['X_IO_DIR'])==expected[n];pads[n]={k:at.get(k) for k in ['PACKAGE_PIN','X_IO_DIR','IOSTANDARD','NEXTPNR_BEL']}
assert set(pads)==set(expected)
mm=next(c for c in cs.values() if c['type'].startswith('MMCME2_ADV'));mp=mm['parameters'];mult=float(mp['CLKFBOUT_MULT_F']);div=int(mp['DIVCLK_DIVIDE'],2);freqs=[100*mult/div/int(mp[k],2) for k in ['CLKOUT0_DIVIDE_F','CLKOUT2_DIVIDE','CLKOUT3_DIVIDE']];assert freqs==[125,125,125]
audit={'scope':'Routed native/pad and dedicated MMCM-route audit; not complete timing/CDC or PCB proof','gen':1,'lanes':1,'bar0_bytes':0,'class_code':'058000','pads':pads,'active_mmcm_output_mhz':freqs,'dedicated_clock_paths':paths,'routed_json_sha256':hashlib.sha256((d/'routed.json').read_bytes()).hexdigest()};(a/'NATIVE-CLOCK-AUDIT.json').write_text(json.dumps(audit,indent=2))
b=Path('~/.apio/packages/openxc7/bin');db=Path('/opt/mcpu-toolchain-source/prjxray-db/kintex7');part=db/'xc7k325tffg676-1/part.yaml';bit=a/'mcpu-pcie-frequency-pipe-v10.bit';commands=[('fasm2frames',[str(b/'fasm2frames'),'--db-root',str(db),'--part','xc7k325tffg676-1',str(d/'endpoint.fasm'),str(a/'endpoint.frames')]),('frames2bit',[str(b/'xc7frames2bit'),'--part_file',str(part),'--part_name','xc7k325tffg676-2','--frm_file',str(a/'endpoint.frames'),'--output_file',str(bit)]),('bitread',[str(b/'bitread'),'-part_file',str(part),'-o',str(a/'endpoint.bits'),'-z','-y',str(bit)])];result={'scope':'Offline assembly only, not hardware approval','stages':{}}
for name,args in commands:
 start=time.monotonic()
 with (a/(name+'.log')).open('w') as f:code=subprocess.run(args,stdout=f,stderr=subprocess.STDOUT,timeout=300).returncode
 result['stages'][name]={'returncode':code,'seconds':time.monotonic()-start};(a/'ASSEMBLY.json').write_text(json.dumps(result,indent=2));assert code==0,name+' failed'
frames={}
for line in (a/'endpoint.frames').read_text().splitlines():
 addr,words=line.split();frames[int(addr,16)]=[int(x,16) for x in words.split(',') if x]
decoded={addr:[0]*101 for addr in frames}
for line in (a/'endpoint.bits').read_text().splitlines():
 _,addr,word,bitno=line.split('_');addr=int(addr,16);word=int(word);bitno=int(bitno);assert addr in decoded;decoded[addr][word]|=1<<bitno
compared=0
for addr,words in frames.items():
 assert len(words)==101
 for index,value in enumerate(words):
  mask=0xffffe000 if index==50 else 0xffffffff
  assert (value&mask)==(decoded[addr][index]&mask),(hex(addr),index)
  compared+=1
# Negative serialization control on an ordinary configuration bit.
addr=next(iter(frames));mutant=decoded[addr][0]^1;assert (frames[addr][0]&0xffffffff)!=(mutant&0xffffffff)
receipt={'scope':'Frame word roundtrip, excluding ECC word50 low13 bits; not RTL/silicon equivalence','verified':True,'frames':len(frames),'words_compared':compared,'deliberate_bit_change_detected':True,'files':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [bit,a/'endpoint.frames',a/'endpoint.bits']}};(a/'FRAME-ROUNDTRIP.json').write_text(json.dumps(receipt,indent=2));print(json.dumps(receipt),flush=True)
