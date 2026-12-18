from pathlib import Path
import json,re,subprocess,hashlib,datetime
p=Path(__file__).resolve().parent;base=Path('/opt/mcpu-pcie-gen1-x4-v15/routes/seed-8/assembly');db=Path('/opt/mcpu-toolchain-source/prjxray-db/kintex7');tools=Path('~/.apio/packages/openxc7/bin');part=db/'xc7k325tffg676-1/part.yaml'
src=base/'normalized.fasm';s=src.read_text();pattern=r'(GTX_CHANNEL_[0-3]_X219Y[0-9]+\.GTXE2_CHANNEL\.RXOOB_CFG\[6:0\] = 7\x27b)0000110';s,n=re.subn(pattern,lambda m:m[1]+'0000010',s);assert n==4,n
out=p/'candidate.fasm';out.write_text(s)
a=src.read_text().splitlines();b=s.splitlines();changes=[{'before':x,'after':y} for x,y in zip(a,b) if x!=y];assert len(a)==len(b) and len(changes)==4
bit=p/'candidate.bit';frames=p/'candidate.frames';bits=p/'candidate.bits'
commands=[('frames',[str(tools/'fasm2frames'),'--db-root',str(db),'--part','xc7k325tffg676-1',str(out),str(frames)]),('bit',[str(tools/'xc7frames2bit'),'--part_file',str(part),'--part_name','xc7k325tffg676-2','--frm_file',str(frames),'--output_file',str(bit)]),('readback',[str(tools/'bitread'),'-part_file',str(part),'-o',str(bits),'-z','-y',str(bit)])]
for name,cmd in commands:
 with(p/(name+'.log')).open('w') as f:r=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,timeout=300)
 assert r.returncode==0,name

def readframes(path):
 result={}
 for l in path.read_text().splitlines():
  addr,words=l.split();result[int(addr,16)]=[int(w,16) for w in words.split(',') if w]
 return result
old=readframes(base/'endpoint.frames');new=readframes(frames);assert old.keys()==new.keys();delta=[];ecc=[]
for addr,words in old.items():
 assert len(words)==len(new[addr])==101
 for wi,(a,b) in enumerate(zip(words,new[addr])):
  for bi in range(32):
   if ((a^b)>>bi)&1:(ecc if wi==50 and bi<13 else delta).append([addr,wi,bi])
assert len(delta)==4,delta
raw=set()
for line in bits.read_text().splitlines():
 _,addr,word,bi=line.split('_');raw.add((int(addr,16),int(word),int(bi)))
grid=json.loads((db/'xc7k325t/tilegrid.json').read_text());expected=[]
for site in ['GTXE2_CHANNEL_X0Y'+str(i) for i in range(4)]:
 tile,g=next((n,v) for n,v in grid.items() if site in v.get('sites',{}));loc=g['bits']['CLB_IO_CLK'];addr=int(loc['baseaddr'],16);offset=loc['offset'];defs={}
 for line in (db/('segbits_'+g['type'].lower()+'.db')).read_text().splitlines():
  k,*v=line.split();defs[k]=v
 prefix=g['type']+'.GTXE2_CHANNEL.RXOOB_CFG';value=0
 for i in range(7):
  tokens=defs[prefix+f'[{i}]'];enabled=True
  for token in tokens:
   neg=token.startswith('!');fr,bn=map(int,token.lstrip('!').split('_'));physical=(addr+fr,offset+bn//32,bn%32);enabled &= ((physical in raw)!=neg)
  value |= int(enabled)<<i
 assert value==2,(site,value)
 token=defs[prefix+'[2]'];assert len(token)==1 and not token[0].startswith('!');fr,bn=map(int,token[0].split('_'));expected.append([addr+fr,offset+bn//32,bn%32])
assert sorted(delta)==sorted(expected),(delta,expected)
# Check all non-ECC frame words against bitread output.
for addr,words in new.items():
 for wi,w in enumerate(words):
  reconstructed=sum(1<<bi for bi in range(32) if (addr,wi,bi) in raw);mask=0xffffe000 if wi==50 else 0xffffffff
  assert (w&mask)==(reconstructed&mask)
r={'pass':True,'recorded_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'candidate_sha256':hashlib.sha256(bit.read_bytes()).hexdigest(),'parent_sha256':hashlib.sha256((base/'mcpu-pcie-gen1-x4-v15.bit').read_bytes()).hexdigest(),'only_functional_change':'RXOOB_CFG 6 to 2 on all four GTX lanes','fasm_changes':changes,'non_ecc_bit_changes':delta,'ecc_bit_changes':len(ecc),'all_four_serialized_rxoob_cfg':2,'frame_roundtrip_pass':True,'diagnostic_packet_version_retained':15,'timing':'Original v15 placement/routing unchanged; no new timing closure claim','reference':'Xilinx AR56616 pages39-40 and57; old documented threshold experiment, not a confirmed fix for this board','hardware_tested':False,'flash_written':False}
(p/'QUALIFICATION.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
