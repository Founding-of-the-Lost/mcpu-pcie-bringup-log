from pathlib import Path
import json,subprocess,hashlib,datetime
p=Path(__file__).resolve().parent;base=Path('/opt/mcpu-gtx-selftest-v20/build');db=Path('/opt/mcpu-toolchain-source/prjxray-db/kintex7');tools=Path('~/.apio/packages/openxc7/bin');part=db/'xc7k325tffg676-1/part.yaml';src=base/'normalized.fasm';text=src.read_text();features=['GTX_CHANNEL_3_X219Y202.GTXE2_CHANNEL.GTREFCLK0_USED','GTX_CHANNEL_3_X219Y202.GTXE2_CHANNEL.GTREFCLK1_USED'];assert all(f not in text.splitlines() for f in features);(p/'candidate.fasm').write_text(text+''.join(f+'\n' for f in features));assert hashlib.sha256((base/'candidate.bit').read_bytes()).hexdigest()=='c01bdf8c193a07df945d5950fbd7bb18a62cd5a1aabdf131ae70ff57e305425d'
for name,cmd in [('frames',[str(tools/'fasm2frames'),'--db-root',str(db),'--part','xc7k325tffg676-1',str(p/'candidate.fasm'),str(p/'candidate.frames')]),('bit',[str(tools/'xc7frames2bit'),'--part_file',str(part),'--part_name','xc7k325tffg676-2','--frm_file',str(p/'candidate.frames'),'--output_file',str(p/'candidate.bit')]),('readback',[str(tools/'bitread'),'-part_file',str(part),'-o',str(p/'candidate.bits'),'-z','-y',str(p/'candidate.bit')])]:
 with(p/(name+'.log')).open('w') as f:r=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,timeout=300)
 assert r.returncode==0,name

def frames(path):
 r={}
 for l in path.read_text().splitlines():
  a,w=l.split();r[int(a,16)]=[int(x,16) for x in w.split(',') if x]
 return r
old=frames(base/'candidate.frames');new=frames(p/'candidate.frames');assert old.keys()==new.keys();delta=[];ecc=0
for a,ws in old.items():
 assert len(ws)==len(new[a])==101
 for wi,(x,y) in enumerate(zip(ws,new[a])):
  for bi in range(32):
   if ((x^y)>>bi)&1:
    if wi==50 and bi<13:ecc+=1
    else:delta.append([a,wi,bi])
grid=json.loads((db/'xc7k325t/tilegrid.json').read_text());g=grid['GTX_CHANNEL_3_X219Y202'];loc=g['bits']['CLB_IO_CLK'];addr=int(loc['baseaddr'],16);offset=loc['offset'];defs={}
for l in (db/'segbits_gtx_channel_3.db').read_text().splitlines():
 k,*v=l.split();defs[k]=v
expected=[]
for f in ['GTREFCLK0_USED','GTREFCLK1_USED']:
 tokens=defs['GTX_CHANNEL_3.GTXE2_CHANNEL.'+f];assert len(tokens)==1 and not tokens[0].startswith('!');fr,bn=map(int,tokens[0].split('_'));expected.append([addr+fr,offset+bn//32,bn%32])
assert sorted(delta)==sorted(expected) and len(delta)==2,delta
bits=set()
for l in (p/'candidate.bits').read_text().splitlines():
 _,a,w,i=l.split('_');bits.add((int(a,16),int(w),int(i)))
for a,ws in new.items():
 for wi,w in enumerate(ws):
  actual=sum(1<<i for i in range(32) if (a,wi,i) in bits);mask=0xffffe000 if wi==50 else 0xffffffff;assert (w&mask)==(actual&mask)
assert all(tuple(b) in bits for b in expected)
r={'pass':True,'scope':'Controlled two-static-bit experiment; functional requirement/meaning is a hardware hypothesis, not a confirmed fix or production recommendation','candidate_sha256':hashlib.sha256((p/'candidate.bit').read_bytes()).hexdigest(),'parent_sha256':hashlib.sha256((base/'candidate.bit').read_bytes()).hexdigest(),'non_ecc_bit_changes':delta,'ecc_bit_changes':ecc,'features_added':features,'all_other_non_ecc_frame_bits_identical':True,'frame_roundtrip_pass':True,'external_tx_inhibition_unchanged':True,'packet_version_retained':20,'hardware_tested':False,'flash_written':False};(p/'QUALIFICATION.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
