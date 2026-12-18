from pathlib import Path
import subprocess,json,time,hashlib
p=Path(__file__).resolve().parent;d=p/'tests';positive=Path('/opt/mcpu-gtx-selftest-v19/artifacts/input.json');xdc=Path('/opt/mcpu-gtx-selftest-v19/tests/board.xdc');old=Path('/opt/mcpu-toolchain-source/nextpnr-himbaechel-evaluation/build-evaluation/nextpnr-himbaechel');new=p/'build/nextpnr-himbaechel';results=[]
for name,binary,net,should_pass in [('baseline-rejects-internal',old,positive,False),('patched-internal',new,positive,True),('patched-rejects-dedicated',new,d/'invalid-fabric-to-dedicated-ref.json',False)]:
 cmd=[str(binary),'--device','xc7k325tffg676-1','--json',str(net),'-o','xdc='+str(xdc),'--pack-only','--write',str(d/(name+'-packed.json'))];start=time.monotonic()
 with(d/(name+'.log')).open('w') as f:r=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,timeout=180)
 log=(d/(name+'.log')).read_text();item={'name':name,'returncode':r.returncode,'seconds':time.monotonic()-start,'expected_pass':should_pass};results.append(item);(p/'PACK-TESTS.json').write_text(json.dumps({'pass':False,'tests':results},indent=2)+'\n');print(name,r.returncode,flush=True)
 if should_pass:assert r.returncode==0,log[-2500:]
 else:
  port='GTGREFCLK' if name.startswith('baseline') else 'GTREFCLK0'
  assert r.returncode!=0 and 'clock port '+chr(39)+port+chr(39) in log and 'but not BUFGCTRL' in log,log[-2500:]
j=json.loads((d/'patched-internal-packed.json').read_text());m=next(m for m in j['modules'].values() if m.get('cells'));gt=next(c for c in m['cells'].values() if c['type'].startswith('GTXE2_CHANNEL'))
assert int(gt['parameters']['_GTGREFCLK_USED'],2)==1 and gt['connections'].get('GTGREFCLK'),'Internal test clock disconnected'
net=gt['connections']['GTGREFCLK'];drivers=[(n,c) for n,c in m['cells'].items() if c['type']=='BUFGCTRL' and c['connections'].get('O')==net];assert len(drivers)==1,'Expected preserved global clock driver'
result={'pass':True,'scope':'Integration packing controls only; not routing, timing or hardware acceptance','tests':results,'internal_clock_retained':True,'dedicated_reference_restriction_retained':True,'patched_binary_sha256':hashlib.sha256(new.read_bytes()).hexdigest(),'positive_input_sha256':hashlib.sha256(positive.read_bytes()).hexdigest()};(p/'PACK-TESTS.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
