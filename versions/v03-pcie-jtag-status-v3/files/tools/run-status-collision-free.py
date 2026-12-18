from pathlib import Path
import json,time,subprocess
r=Path('/opt/mcpu-pcie-jtag-status-v3');out=r/'artifacts/endpoint-collision-free.json'
binary='~/.apio/packages/openxc7/bin/nextpnr-xilinx';d=r/'routes/seed-1-collision-free';d.mkdir(parents=True,exist_ok=True);common=[binary,'--chipdb','/opt/mcpu-build/xc7k325tffg676.bin','--seed','1'];record={'scope':'Gen1 x1 fixed PIPE125 implementation experiment; MCPU50 retained','stages':{}}
stages=[('place',common+['--json',str(out),'--xdc',str(r/'tests/board-family-lane0-reference.xdc'),'--pre-place',str(r/'tools/clock-constraints.py'),'--freq','125','--no-route','--write',str(d/'placed.json')]),('clock_half',['python3',str(r/'tools/fix-gen1-clock-half.py'),str(d/'placed.json'),str(d/'fixed.json')]),('route',common+['--json',str(d/'fixed.json'),'--no-pack','--no-place','--pre-route',str(r/'tools/clock-constraints.py'),'--write',str(d/'routed.json'),'--report',str(d/'timing.json'),'--fasm',str(d/'endpoint.fasm')])]
for name,args in stages:
 t=time.monotonic()
 with (d/(name+'.log')).open('w') as f:
  try:code=subprocess.run(args,stdout=f,stderr=subprocess.STDOUT,timeout=1800).returncode
  except subprocess.TimeoutExpired:code=None
 record['stages'][name]={'returncode':code,'seconds':time.monotonic()-t};(d/'RESULT.json').write_text(json.dumps(record,indent=2))
 if code!=0:break
if (d/'timing.json').exists():
 checker=Path('/opt/mcpu-pcie-mcpu-x1-v1/tools/check-routed-timing.py').read_text().replace('"pclk_clk":250.0','"pclk_clk":125.0');(r/'tools/check-routed-timing.py').write_text(checker)
 p=subprocess.run(['python3',str(r/'tools/check-routed-timing.py'),str(d/'timing.json')],capture_output=True,text=True);record['minimum_timing_gate']={'returncode':p.returncode,'output':p.stdout};record['fmax']=json.loads((d/'timing.json').read_text()).get('fmax',{})
(d/'RESULT.json').write_text(json.dumps(record,indent=2));print(json.dumps(record),flush=True)
