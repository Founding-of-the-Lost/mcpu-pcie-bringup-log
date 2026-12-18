from pathlib import Path
import subprocess,json,time,hashlib
p=Path(__file__).resolve().parents[1];d=p/'build';common=['~/.apio/packages/openxc7/bin/nextpnr-xilinx','--chipdb','/opt/mcpu-build/xc7k325tffg676.bin','--seed','3'];r={'input_sha256':hashlib.sha256((p/'artifacts/input.json').read_bytes()).hexdigest(),'stages':{}}
commands=[('place',common+['--json',str(p/'artifacts/input.json'),'--xdc',str(p/'tests/board.xdc'),'--pre-place',str(p/'tools/clocks.py'),'--freq','125','--no-route','--write',str(d/'placed.json')]),('route',common+['--json',str(d/'placed.json'),'--no-pack','--no-place','--pre-route',str(p/'tools/clocks.py'),'--write',str(d/'routed.json'),'--report',str(d/'timing.json'),'--fasm',str(d/'candidate.fasm')])]
for name,cmd in commands:
 start=time.monotonic()
 with(p/'logs'/(name+'.log')).open('w') as f:code=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,timeout=1800).returncode
 r['stages'][name]={'returncode':code,'seconds':time.monotonic()-start};(p/'artifacts/IMPLEMENTATION.json').write_text(json.dumps(r,indent=2)+'\n');assert code==0,name+' failed'
r['fmax']=json.loads((d/'timing.json').read_text()).get('fmax',{});(p/'artifacts/IMPLEMENTATION.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
