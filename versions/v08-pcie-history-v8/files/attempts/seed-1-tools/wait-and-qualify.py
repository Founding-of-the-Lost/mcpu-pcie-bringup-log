from pathlib import Path
import json,time,subprocess,shutil,hashlib
r=Path('/opt/mcpu-pcie-history-v8');d=r/'routes/seed-1';stage=Path('/mnt/c/Users/<user>/AppData/Local/Temp/mcpu-pcie-history-v8');deadline=time.monotonic()+3600
receipt={'scope':'Offline qualification only; never programs hardware'}
try:
 while True:
  p=d/'RESULT.json'
  if p.exists():
   try:a=json.loads(p.read_text())
   except json.JSONDecodeError:a={}
   stages=a.get('stages',{})
   if any(x.get('returncode')!=0 for x in stages.values()):raise RuntimeError('Implementation stage failed')
   if 'route'in stages:break
  if time.monotonic()>deadline:raise TimeoutError('Build wait timeout')
  time.sleep(10)
 # Driver may write final fmax receipt immediately after return-code receipt.
 for i in range(10):
  a=json.loads((d/'RESULT.json').read_text())
  if 'all_reported_clocks_pass'in a:break
  time.sleep(1)
 assert a.get('all_reported_clocks_pass')is True,'Reported setup clock failure'
 for script in ['audit-isolation.py','check-timing.py','assemble.py']:
  with (d/(script+'.log')).open('w')as f:code=subprocess.run(['/usr/bin/python3',str(r/'tools'/script)],stdout=f,stderr=subprocess.STDOUT,timeout=900).returncode
  receipt[script]=code
  if code:raise RuntimeError(script+' failed')
 receipt['pass']=True
except Exception as e:receipt['pass']=False;receipt['error']=repr(e)
(r/'QUALIFICATION.json').write_text(json.dumps(receipt,indent=2))
for name in ['rtl','tests','tools','artifacts','routes']:
 shutil.copytree(r/name,stage/name,dirs_exist_ok=True)
for name in ['REPORT.md','QUALIFICATION.json']:shutil.copy2(r/name,stage/name)
if receipt['pass']:
 bit=d/'assembly/mcpu-pcie-history-v8.bit';shutil.copy2(bit,stage/'candidate.bit');receipt['candidate_sha256']=hashlib.sha256(bit.read_bytes()).hexdigest();(stage/'QUALIFICATION.json').write_text(json.dumps(receipt,indent=2));(r/'QUALIFICATION.json').write_text(json.dumps(receipt,indent=2))
print(json.dumps(receipt),flush=True)
