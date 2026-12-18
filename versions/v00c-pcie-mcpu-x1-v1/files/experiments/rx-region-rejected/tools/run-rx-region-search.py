from pathlib import Path
import subprocess,json,time,concurrent.futures,hashlib
r=Path('/opt/mcpu-pcie-mcpu-x1-v1');binary='~/.apio/packages/openxc7/bin/nextpnr-xilinx';fix='/opt/mcpu-pcie-bringup-v1/tools/fix-clock-buffer-half.py'
def run(seed):
 d=r/'routes'/('rx-region-seed-'+str(seed));d.mkdir(parents=True,exist_ok=True);start=time.monotonic();record={'seed':seed,'scope':'Placement/routing timing search, not silicon acceptance','stages':{}}
 common=[binary,'--chipdb','/opt/mcpu-build/xc7k325tffg676.bin','--seed',str(seed)]
 stages=[('place',common+['--json',str(r/'artifacts/endpoint-pack-input.json'),'--xdc',str(r/'tests/board-family-lane0-reference.xdc'),'--pre-place',str(r/'tools/rx-filter-region.py'),'--freq','250','--no-route','--write',str(d/'placed.json')]),('clock_half',['python3',fix,str(d/'placed.json'),str(d/'fixed.json')]),('route',common+['--json',str(d/'fixed.json'),'--no-pack','--no-place','--pre-route',str(r/'tools/clock-constraints.py'),'--write',str(d/'routed.json'),'--report',str(d/'timing.json'),'--fasm',str(d/'endpoint.fasm')])]
 for name,args in stages:
  t=time.monotonic()
  with (d/(name+'.log')).open('w') as f:
   try:code=subprocess.run(args,stdout=f,stderr=subprocess.STDOUT,timeout=1800).returncode
   except subprocess.TimeoutExpired:code=None
  record['stages'][name]={'returncode':code,'seconds':time.monotonic()-t}
  if code!=0:break
 if (d/'timing.json').exists():
  record['fmax']=json.loads((d/'timing.json').read_text())['fmax'];record['all_reported_clocks_pass']=bool(record['fmax']) and all(x['achieved']>=x['constraint'] for x in record['fmax'].values())
 record['seconds']=time.monotonic()-start;record['input_sha256']=hashlib.sha256((r/'artifacts/endpoint-pack-input.json').read_bytes()).hexdigest();(d/'RESULT.json').write_text(json.dumps(record,indent=2));print(json.dumps(record),flush=True);return record
results=[]
for seed in [1]:
 result=run(seed);results.append(result)
 if result.get('all_reported_clocks_pass'):break
(r/'artifacts/RX-REGION-SEARCH.json').write_text(json.dumps(results,indent=2))
