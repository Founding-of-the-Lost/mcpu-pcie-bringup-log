#!/usr/bin/env python3
"""Independent exact-change audit for the v14 IBUFDS fabric-clock correction.
Reads built files only; writes artifacts/SINGLE-FEATURE-BIT-AUDIT.json. No hardware.
"""
from pathlib import Path
import datetime, hashlib, json, subprocess
R=Path('/opt/mcpu-pcie-refclk-fabric-v14');B=Path('/opt/mcpu-pcie-rx-diagnostic-v13');D=R/'routes/seed-3';BD=B/'routes/seed-3'
DB=Path('/opt/mcpu-toolchain-source/prjxray-db/kintex7')
FEATURE='GTX_COMMON_X219Y179.IBUFDS_GTE2_Y1.IN_USE'
EXPECTED=(0x00002c9f,46,9)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def bits(p):
 out=set()
 for line in p.read_text().splitlines():
  marker,far,word,bit=line.split('_');assert marker=='bit'
  out.add((int(far,16),int(word),int(bit)))
 return out
def ecc(x):return x[1]==50 and x[2]<13
def prove(old,new):
 diff=old^new;normal={x for x in diff if not ecc(x)}
 assert normal=={EXPECTED},('Unexpected non-ECC configuration changes',sorted(normal))
 assert EXPECTED in old and EXPECTED not in new,'IN_USE bit was not cleared'
 return diff

equal_files=[]
for rel in ['artifacts/endpoint-input.json','routes/seed-3/routed.json']:
 old,new=B/rel,R/rel
 assert old.read_bytes()==new.read_bytes(),rel
 equal_files.append({'path':rel,'sha256':sha(new),'bytes':new.stat().st_size})
old_rtl={str(p.relative_to(B/'rtl')):sha(p)for p in(B/'rtl').rglob('*')if p.is_file()}
new_rtl={str(p.relative_to(R/'rtl')):sha(p)for p in(R/'rtl').rglob('*')if p.is_file()}
assert old_rtl==new_rtl,'RTL source differs'
# Feature lines only; comments and blank lines are not programmable features.
def features(p):return {l.strip()for l in p.read_text().splitlines()if l.strip()and not l.lstrip().startswith('#')}
old_fasm,new_fasm=features(BD/'endpoint.fasm'),features(D/'endpoint.fasm')
assert old_fasm-new_fasm=={FEATURE}
assert not(new_fasm-old_fasm)
# Independently derive the expected physical location from tilegrid + segbits.
grid=json.loads((DB/'xc7k325t/tilegrid.json').read_text())['GTX_COMMON_X219Y179']
loc=grid['bits']['CLB_IO_CLK']
db_feature='GTX_COMMON.IBUFDS_GTE2_Y1.IN_USE'
matching=[line.split()[1:]for line in(DB/'segbits_gtx_common.db').read_text().splitlines()if line.split()[0]==db_feature]
assert matching==[['31_1481']],matching
frame,position=map(int,matching[0][0].split('_'))
derived=(int(loc['baseaddr'],16)+frame,loc['offset']+position//32,position%32)
assert derived==EXPECTED,(derived,EXPECTED)
# The build's default bitread output omits checksum/ECC bits. Request -C for
# this audit so the complete serialized frame comparison includes them.
bitread=Path('~/.apio/packages/openxc7/bin/bitread')
part=DB/'xc7k325tffg676-1/part.yaml'
raw_files=[]
for label,bitfile in [('v13',BD/'assembly/mcpu-pcie-rx-diagnostic-v13.bit'),('v14',D/'assembly/mcpu-pcie-refclk-fabric-v14.bit')]:
 output=R/'artifacts'/(label+'-including-ecc.bits')
 command=[str(bitread),'-part_file',str(part),'-C','-o',str(output),'-z','-y',str(bitfile)]
 completed=subprocess.run(command,capture_output=True,text=True)
 assert completed.returncode==0,(command,completed.stdout,completed.stderr)
 raw_files.append(output)
old_bits,new_bits=map(bits,raw_files)
diff=prove(old_bits,new_bits)
# Independent text-frame comparison, before bitstream CRC/ECC generation.
def frames(p):
 with p.open()as f:
  for line in f:
   address,words=line.split()
   words=[int(w,16)for w in words.split(',')]
   assert len(words)==101
   yield int(address,16),words
frame_changes=[];count=0
for (a,old),(b,new) in zip(frames(BD/'assembly/endpoint.frames'),frames(D/'assembly/endpoint.frames'),strict=True):
 assert a==b
 count+=1
 for index,(x,y)in enumerate(zip(old,new,strict=True)):
  delta=x^y
  if delta:
   frame_changes.append({'far':f'0x{a:08x}','word':index,'xor':f'0x{delta:08x}'})
assert frame_changes==[{'far':'0x00002c9f','word':46,'xor':'0x00000200'}],frame_changes
# A second non-ECC mutation must be rejected, without modifying any evidence.
mutant=new_bits^{(EXPECTED[0],EXPECTED[1],EXPECTED[2]+1)}
try:prove(old_bits,mutant)
except AssertionError:negative=True
else:raise AssertionError('Extra-bit negative control incorrectly accepted')
candidate=D/'assembly/mcpu-pcie-refclk-fabric-v14.bit'
assert sha(candidate)=='071c1f56f98f5eac97bac8406d97e50f91bd2f4d4462893d491a0720a13fbf15'
result={
 'pass':True,
 'scope':'Exact one-feature/one-non-ECC-configuration-bit comparison of assembled artifacts; no FPGA SRAM readback or new place-and-route/timing claim.',
 'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'baseline_root':str(B),'candidate_root':str(R),
 'identical_files':equal_files,'identical_rtl_sha256':new_rtl,
 'fasm_removed':[FEATURE],'fasm_added':[],
 'feature_db_sha256':sha(DB/'segbits_gtx_common.db'),
 'db_feature':db_feature,'db_coordinate':'31_1481',
 'physical_non_ecc_difference':{'far':'0x00002c9f','word':46,'bit':9,'old':1,'new':0},
 'serialized_non_ecc_changed_bits':1,
 'serialized_ecc_changed_bits':[{'far':f'0x{x[0]:08x}','word':x[1],'bit':x[2]}for x in sorted(diff)if ecc(x)],
 'serialized_total_changed_bits':len(diff),'bitread_includes_checksum_ecc':True,'bitread_checksum_option':'-C','checksum_inclusive_dump_files':{str(p):sha(p)for p in raw_files},
 'input_frame_count':count,'input_frame_word_changes':frame_changes,
 'negative_extra_non_ecc_bit_rejected':negative,
 'hashes':{str(p):sha(p)for p in[candidate,BD/'assembly/mcpu-pcie-rx-diagnostic-v13.bit',D/'endpoint.fasm',BD/'endpoint.fasm',D/'assembly/endpoint.frames',BD/'assembly/endpoint.frames',D/'assembly/endpoint.bits',BD/'assembly/endpoint.bits']},
 'preservation':'Whole routed JSON and input netlist byte identity preserve dedicated GT reference connections, native PCIe parameters, placements and routes. The only programmable change is the named IBUFDS IN_USE feature, plus generated ECC.',
 'limitations':['Bitread files originate from built bitstreams, not running FPGA configuration readback.','The expected physical coordinate is derived from the installed XRay database; not an independent vendor bit-map validation.','Existing v13 timing applies to unchanged routes; no fresh implementation or timing analysis is claimed here.','Clearing this feature is an upstream-supported repair hypothesis until hardware measurements establish behavior.']
}
output=R/'artifacts/SINGLE-FEATURE-BIT-AUDIT.json';output.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'pass':True,'non_ecc_changed_bits':1,'ecc_changed_bits':len(result['serialized_ecc_changed_bits']),'frame_count':count,'candidate_sha256':sha(candidate),'output':str(output)},indent=2))
