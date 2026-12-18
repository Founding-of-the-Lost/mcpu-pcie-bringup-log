from pathlib import Path
import json,subprocess,time
r=Path('/opt/mcpu-pcie-rx-control-v13');d=r/'routes/seed-3-direct';d.mkdir(parents=True,exist_ok=True)
common=['~/.apio/packages/openxc7/bin/nextpnr-xilinx','--chipdb','/opt/mcpu-build/xc7k325tffg676.bin','--seed','3']
stages=[('place',common+['--json',str(r/'artifacts/endpoint-input.json'),'--xdc',str(r/'tests/board-family-lane0-reference.xdc'),'--pre-place',str(r/'tools/clock-constraints.py'),'--freq','125','--no-route','--write',str(d/'placed.json')]),('route',common+['--json',str(d/'placed.json'),'--no-pack','--no-place','--pre-route',str(r/'tools/clock-constraints.py'),'--write',str(d/'routed.json'),'--report',str(d/'timing.json'),'--fasm',str(d/'endpoint.fasm')])]
record={'scope':'Offline minimal link endpoint with receive-path observer. No automatic hardware load.','stages':{}}
for n,args in stages:
 (d/(n+'-command.json')).write_text(json.dumps(args));start=time.monotonic()
 with(d/(n+'.log')).open('w')as f:
  try:code=subprocess.run(args,stdout=f,stderr=subprocess.STDOUT,timeout=2400).returncode
  except subprocess.TimeoutExpired:code=None
 record['stages'][n]={'returncode':code,'seconds':time.monotonic()-start};(d/'RESULT.json').write_text(json.dumps(record,indent=2))
 if code!=0:raise SystemExit('Failed '+n)
 if n=='place':
  m=json.load(open(d/'placed.json'))['modules']['top'];expected={'MMCME2_ADV':'MMCME2_ADV_X0Y4/MMCME2_ADV','BUFG_1':'BUFGCTRL_X0Y18/BUFGCTRL','BUFG_3':'BUFGCTRL_X0Y19/BUFGCTRL','BUFG_4':'BUFGCTRL_X0Y20/BUFGCTRL','BUFG_5':'BUFGCTRL_X0Y16/BUFGCTRL'}
  for name,bel in expected.items():assert m['cells'][name]['attributes']['NEXTPNR_BEL']==bel
  bels=[c.get('attributes',{}).get('NEXTPNR_BEL')for c in m['cells'].values()];bels=[b for b in bels if b];assert len(bels)==len(set(bels))
if (d/'timing.json').exists():
 fmax=json.load(open(d/'timing.json')).get('fmax',{});record['fmax']=fmax;record['all_reported_clocks_pass']=bool(fmax)and all(v['achieved']>=v['constraint']for v in fmax.values());(d/'RESULT.json').write_text(json.dumps(record,indent=2));print(json.dumps(record,indent=2))
