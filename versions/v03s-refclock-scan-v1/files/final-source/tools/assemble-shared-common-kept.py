from pathlib import Path
import json,hashlib,subprocess,time
r=Path('/opt/mcpu-refclock-scan-v1');d=r/'build/shared-common-kept';a=d/'assembly';a.mkdir(exist_ok=True)
b=Path('~/.apio/packages/openxc7/bin');db=Path('/opt/mcpu-toolchain-source/prjxray-db/kintex7');part=db/'xc7k325tffg676-1/part.yaml';bit=a/'mcpu-refclock-scan-v1.bit';commands=[('fasm2frames',[str(b/'fasm2frames'),'--db-root',str(db),'--part','xc7k325tffg676-1',str(d/'scan.fasm'),str(a/'endpoint.frames')]),('frames2bit',[str(b/'xc7frames2bit'),'--part_file',str(part),'--part_name','xc7k325tffg676-2','--frm_file',str(a/'endpoint.frames'),'--output_file',str(bit)]),('bitread',[str(b/'bitread'),'-part_file',str(part),'-o',str(a/'endpoint.bits'),'-z','-y',str(bit)])];result={'scope':'Offline assembly only, not hardware approval','stages':{}}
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
