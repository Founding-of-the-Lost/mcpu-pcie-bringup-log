from pathlib import Path
import subprocess,json,time
r=Path('/opt/mcpu-pcie-jtag-status-v3');d=r/'routes/seed-1-clock-alias';fix=r/'tools/fix-gen1-clock-half.py';record={'scope':'Additive read-only JTAG status probe; conservative clock budgets; no hardware load','stages':{}}
with (d/'clock_half-corrected.log').open('w') as f:code=subprocess.run(['python3',str(fix),str(d/'placed.json'),str(d/'fixed.json')],stdout=f,stderr=subprocess.STDOUT,timeout=120).returncode
assert code==0,'Clock placement audit failed'
args=['~/.apio/packages/openxc7/bin/nextpnr-xilinx','--chipdb','/opt/mcpu-build/xc7k325tffg676.bin','--seed','1','--json',str(d/'fixed.json'),'--no-pack','--no-place','--pre-route',str(r/'tools/clock-constraints.py'),'--write',str(d/'routed.json'),'--report',str(d/'timing.json'),'--fasm',str(d/'endpoint.fasm')];start=time.monotonic()
with (d/'route.log').open('w') as f:
 try:code=subprocess.run(args,stdout=f,stderr=subprocess.STDOUT,timeout=1800).returncode
 except subprocess.TimeoutExpired:code=None
record['stages']['route']={'returncode':code,'seconds':time.monotonic()-start}
if (d/'timing.json').exists():
 record['fmax']=json.loads((d/'timing.json').read_text()).get('fmax',{});record['all_reported_clocks_pass']=bool(record['fmax']) and all(v['achieved']>=v['constraint'] for v in record['fmax'].values())
(d/'ROUTE-RESULT.json').write_text(json.dumps(record,indent=2));print(json.dumps(record),flush=True)
