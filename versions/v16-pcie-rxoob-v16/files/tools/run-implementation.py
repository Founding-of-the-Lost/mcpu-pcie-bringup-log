from pathlib import Path
import subprocess,json,time,sys,hashlib
r=Path(__file__).resolve().parents[1];seed=int(sys.argv[1])if len(sys.argv)>1 else 3;d=r/'routes'/('seed-'+str(seed));d.mkdir(exist_ok=True)
common=['~/.apio/packages/openxc7/bin/nextpnr-xilinx','--chipdb','/opt/mcpu-build/xc7k325tffg676.bin','--seed',str(seed)]
stages=[('place',common+['--json',str(r/'artifacts/endpoint-input.json'),'--xdc',str(r/'tests/board-x4.xdc'),'--pre-place',str(r/'tools/clock-constraints.py'),'--freq','125','--no-route','--write',str(d/'placed.json')]),('route',common+['--json',str(d/'placed.json'),'--no-pack','--no-place','--pre-route',str(r/'tools/clock-constraints.py'),'--write',str(d/'routed.json'),'--report',str(d/'timing.json'),'--fasm',str(d/'endpoint.fasm')])]
result={'seed':seed,'scope':'Offline x4 place/route; no automatic hardware access','input_sha256':hashlib.sha256((r/'artifacts/endpoint-input.json').read_bytes()).hexdigest(),'stages':{}}
for name,cmd in stages:
 (d/(name+'-command.json')).write_text(json.dumps(cmd,indent=2));start=time.monotonic()
 with(d/(name+'.log')).open('w')as f:
  try:code=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,timeout=2400).returncode
  except subprocess.TimeoutExpired:code=None
 result['stages'][name]={'returncode':code,'seconds':time.monotonic()-start};(d/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n')
 if code!=0:raise SystemExit(name+' failed; inspect log')
fmax=json.loads((d/'timing.json').read_text()).get('fmax',{});result.update(fmax=fmax,all_reported_clocks_pass=bool(fmax)and all(v['achieved']>=v['constraint']for v in fmax.values()));(d/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
