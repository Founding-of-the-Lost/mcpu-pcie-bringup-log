from pathlib import Path
import subprocess,json,shutil,hashlib
r=Path('/opt/mcpu-pcie-rx-diagnostic-v13');receipt={'scope':'Offline receive diagnostic qualification only; no hardware load'}
try:
 for script in ['run-implementation.py','check-timing.py','assemble.py','audit-receiver-serialized.py']:
  with(r/'routes'/(script+'.log')).open('w')as f:code=subprocess.run(['/usr/bin/python3',str(r/'tools'/script)],stdout=f,stderr=subprocess.STDOUT,timeout=3600).returncode
  receipt[script]=code
  if code:raise RuntimeError(script+' failed')
 receipt['pass']=True;bit=r/'routes/seed-3/assembly/mcpu-pcie-rx-diagnostic-v13.bit';receipt['candidate_sha256']=hashlib.sha256(bit.read_bytes()).hexdigest()
except Exception as e:receipt['pass']=False;receipt['error']=repr(e)
(r/'QUALIFICATION.json').write_text(json.dumps(receipt,indent=2))
stage=Path('/mnt/c/Users/<user>/AppData/Local/Temp/mcpu-pcie-rx-diagnostic-v13');stage.mkdir(exist_ok=True)
for name in ['rtl','tools','artifacts','tests','routes']:shutil.copytree(r/name,stage/name,dirs_exist_ok=True)
shutil.copy2(r/'QUALIFICATION.json',stage/'QUALIFICATION.json')
if receipt['pass']:shutil.copy2(bit,stage/'candidate.bit')
print(json.dumps(receipt),flush=True)
