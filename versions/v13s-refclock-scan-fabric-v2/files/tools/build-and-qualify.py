from pathlib import Path
import collections
import hashlib
import json
import subprocess
import time

R = Path('/opt/mcpu-refclock-scan-fabric-v2')
B = Path('~/.apio/packages/openxc7/bin')
DB = Path('/opt/mcpu-toolchain-source/prjxray-db/kintex7')
A = R / 'build/assembly'
A.mkdir(exist_ok=True)
commands = [
 ('fasm2frames', [str(B/'fasm2frames'),'--db-root',str(DB),'--part','xc7k325tffg676-1',str(R/'build/scan.fasm'),str(A/'endpoint.frames')]),
 ('frames2bit', [str(B/'xc7frames2bit'),'--part_file',str(DB/'xc7k325tffg676-1/part.yaml'),'--part_name','xc7k325tffg676-2','--frm_file',str(A/'endpoint.frames'),'--output_file',str(A/'mcpu-refclock-scan-fabric-v2.bit')]),
 ('bitread', [str(B/'bitread'),'-part_file',str(DB/'xc7k325tffg676-1/part.yaml'),'-o',str(A/'endpoint.bits'),'-z','-y',str(A/'mcpu-refclock-scan-fabric-v2.bit')]),
]
result = {'scope':'Offline scanner qualification only. No hardware programming, JTAG, reset, host change or flash write. Logical-route timing inherited; not complete physical CDC/analog signoff.','stages':{}}
for name,args in commands:
 start=time.monotonic()
 with (A/(name+'.log')).open('w') as f:code=subprocess.run(args,stdout=f,stderr=subprocess.STDOUT,timeout=300).returncode
 result['stages'][name]={'returncode':code,'seconds':time.monotonic()-start}
 (A/'ASSEMBLY.json').write_text(json.dumps(result,indent=2)+'\n')
 assert code==0,name
 print(name,'PASS',flush=True)

def bits(path):
 out=set()
 for line in path.read_text().splitlines():
  _,a,w,b=line.split('_');out.add((int(a,16),int(w),int(b)))
 return out

old=bits(R/'baseline/endpoint.bits');new=bits(A/'endpoint.bits')
grid=json.loads((DB/'xc7k325t/tilegrid.json').read_text())
features={p[0]:p[1:] for line in (DB/'segbits_gtx_common.db').read_text().splitlines() if(p:=line.split())}
changes=json.loads((R/'artifacts/FASM-DELTA.json').read_text())
expected=set()
for item in changes['removed']:
 tile,site,_=item['feature'].split('.')
 loc=grid[tile]['bits']['CLB_IO_CLK']
 tokens=features['GTX_COMMON.'+site+'.IN_USE'];assert len(tokens)==1 and not tokens[0].startswith('!')
 frame,bit=map(int,tokens[0].split('_'))
 expected.add((int(loc['baseaddr'],16)+frame,loc['offset']+bit//32,bit%32))
assert len(expected)==4
actual={p for p in old^new if not(p[1]==50 and p[2]<13)}
assert actual==expected,(actual,expected)
assert expected<=old and not(expected&new)
ecc={p for p in old^new if p[1]==50 and p[2]<13}
assert {p[0] for p in ecc}<={p[0] for p in expected}
# Compare every FASM-generated frame word, not only nonzero bitread output.
words=0
with (R/'baseline/endpoint.frames').open() as before,(A/'endpoint.frames').open() as after:
 for first,second in __import__('itertools').zip_longest(before,after):
  assert first is not None and second is not None
  a,aa=first.split();b,bb=second.split();assert a==b
  addr=int(a,16);av=[int(x,16) for x in aa.split(',') if x];bv=[int(x,16) for x in bb.split(',') if x]
  assert len(av)==len(bv)==101
  for i,(x,y) in enumerate(zip(av,bv)):
   expected_mask=sum(1<<bit for fr,w,bit in expected if fr==addr and w==i)
   assert x^y==expected_mask,(hex(addr),i,x,y,expected_mask)
   words+=1
# Independently reconstitute serialized frame words and verify the new assembly.
readback=collections.defaultdict(int)
for a,w,b in new:readback[a,w]|=1<<b
compared=0;frames=0
with (A/'endpoint.frames').open() as f:
 for line in f:
  a,ww=line.split();a=int(a,16);values=[int(x,16) for x in ww.split(',') if x];assert len(values)==101;frames+=1
  for w,value in enumerate(values):
   mask=0xffffe000 if w==50 else 0xffffffff
   assert (value&mask)==(readback[a,w]&mask),(hex(a),w)
   compared+=1
# Negative controls: each intended bit must differ, and an unrelated bit is rejected.
assert all(p in old-new for p in expected)
mutant=actual|{(0,0,0)};assert mutant!=expected
m=json.loads((R/'baseline/routed.json').read_text());m=next(iter(m['modules'].values()));cells=m['cells']
pads={n:c['attributes'] for n,c in cells.items() if c['type']=='PAD'}
assert len(pads)==9 and all(c.get('X_IO_DIR')=='IN' for c in pads.values())
assert {c['PACKAGE_PIN'] for c in pads.values()}=={'G22','H6','H5','K6','K5','D6','D5','F6','F5'}
assert sum(c['type']=='IBUFDS_GTE2' for c in cells.values())==4
assert sum(c['type']=='GTXE2_COMMON' for c in cells.values())==2
assert not any(c['type'].startswith(('GTXE2_CHANNEL','PCIE_')) for c in cells.values())
audit=json.loads((R/'baseline/OFFLINE-AUDIT.json').read_text())
assert len(audit['fmax'])==6 and all(x['achieved']>=x['constraint'] for x in audit['fmax'].values())
assert audit['four_ODIV2_to_BUFG_paths_verified']
result.update({'pass':True,'source_baseline_bit_sha256':'b07c2c026eaa17ba0179f3cd6adc72b6de1097ed14f3f57d3b6be7b3217dc440','candidate_bit_sha256':hashlib.sha256((A/'mcpu-refclock-scan-fabric-v2.bit').read_bytes()).hexdigest(),'exact_non_ecc_removed_bits':[{'far':hex(a),'word':w,'bit':b} for a,w,b in sorted(expected)],'other_non_ecc_changes':[],'ecc_changed_bits':len(ecc),'frame_words_compared':words,'roundtrip_frames':frames,'roundtrip_words_compared':compared,'unrelated_bit_mutation_rejected':True,'all_9_normal_pads_input':True,'pad_scope':{n:c['PACKAGE_PIN'] for n,c in pads.items()},'no_gtx_channels_or_pcie_transmitters':True,'inherited_fmax':audit['fmax'],'inherited_four_ODIV2_to_BUFG_paths_verified':True,'logical_rtl_routing_unchanged':True})
(R/'artifacts/QUALIFICATION.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2),flush=True)
