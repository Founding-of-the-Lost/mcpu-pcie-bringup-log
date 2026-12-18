from pathlib import Path
import time,json,subprocess
r=Path('/opt/mcpu-pcie-txout-probe-v6');d=r/'routes/seed-1';p=d/'RESULT.json'
while not p.exists():time.sleep(10)
j=json.loads(p.read_text());assert j['returncode']==0
required={'from179_clk':50,'from558_clk':125,'clk125_clk':125,'pclk_clk':125,'s7pciephy_clkin_signal':100,'jtag_status.tck_clk':50}
for n,hz in required.items():
 v=j['fmax'][n];assert v['constraint']>=hz and v['achieved']>=v['constraint'],n
assert all(v['achieved']>=v['constraint'] for v in j['fmax'].values())
m=json.loads((d/'routed.json').read_text())['modules']['top'];b=m['cells']['jtag_status.tap'];assert b['attributes']['NEXTPNR_BEL']=='BSCAN_X0Y1/BSCAN' and int(b['parameters']['JTAG_CHAIN'],2)==2
mm=next(c for c in m['cells'].values()if c['type'].startswith('MMCME2_ADV'));ck=mm['connections']['CLKIN1'];counter=[c for n,c in m['cells'].items()if n.startswith('jtag_status.') and c['connections'].get('CK')==ck];assert len(counter)==24
subprocess.run(['python3',str(r/'tools/assemble.py')],check=True,timeout=600)
print('TXOUT_PROBE_OFFLINE_CHECKS_PASS_NO_HARDWARE_PROGRAMMED',flush=True)
