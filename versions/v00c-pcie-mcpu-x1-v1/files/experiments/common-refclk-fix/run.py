from pathlib import Path
import subprocess,time,json,hashlib
r=Path('/opt/mcpu-toolchain-source/nextpnr-himbaechel-evaluation');d=Path('/opt/mcpu-pcie-himbaechel-evaluation-v1/unused-common-refclk-fix');original=Path('/opt/mcpu-pcie-mcpu-x1-v1')
b=r/'build-evaluation/nextpnr-himbaechel';net=d/'endpoint-input.json'
args=[str(b),'--device','xc7k325tffg676-1','--json',str(net),'-o','xdc='+str(original/'tests/board-family-lane0-reference.xdc'),'--pre-place',str(original/'tools/clock-constraints.py'),'--seed','1','--freq','250','--threads','4','--write',str(d/'routed.json'),'--report',str(d/'timing.json'),'--detailed-timing-report','-o','fasm='+str(d/'endpoint.fasm')]
record={'scope':'New implementation tool comparison; guarded four unused COMMON tie omissions; same synthesized MCPU and reference pins and conservative -1 speed grade; no hardware acceptance','tool_revision':subprocess.check_output(['git','-C',str(r),'rev-parse','HEAD'],text=True).strip(),'input_sha256':hashlib.sha256(net.read_bytes()).hexdigest(),'command':args}
(d/'START.json').write_text(json.dumps(record,indent=2));start=time.monotonic()
with (d/'build.log').open('w') as f:
 try:code=subprocess.run(args,stdout=f,stderr=subprocess.STDOUT,timeout=7200).returncode
 except subprocess.TimeoutExpired:code=None
record.update(returncode=code,seconds=time.monotonic()-start)
if (d/'timing.json').exists():
 record['fmax']=json.loads((d/'timing.json').read_text()).get('fmax',{})
 p=subprocess.run(['python3',str(original/'tools/check-routed-timing.py'),str(d/'timing.json')],capture_output=True,text=True);record['minimum_timing_gate']={'returncode':p.returncode,'output':p.stdout,'stderr':p.stderr}
(d/'RESULT.json').write_text(json.dumps(record,indent=2));print(json.dumps(record),flush=True)
