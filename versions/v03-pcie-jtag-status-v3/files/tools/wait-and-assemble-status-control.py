from pathlib import Path
import json,time,subprocess
r=Path('/opt/mcpu-pcie-jtag-status-v3');d=r/'routes/control-probe-clock50';p=d/'RESULT.json'
while not p.exists():time.sleep(10)
j=json.loads(p.read_text());assert j['returncode']==0
required={'from179_clk':50,'from558_clk':125,'clk125_clk':125,'pclk_clk':125,'s7pciephy_clkin_signal':100,'jtag_status.tck_clk':50}
for name,hz in required.items():
 v=j['fmax'][name];assert v['constraint']>=hz and v['achieved']>=v['constraint']
assert all(v['achieved']>=v['constraint'] for v in j['fmax'].values())
# Ref counter deliberately clocked by sys50 in this positive control, exact 24-clock-connection audit saved separately.
subprocess.run(['python3',str(r/'tools/assemble-status-control.py')],check=True,timeout=600)
print('CONTROL_IMAGE_OFFLINE_CHECKS_PASS')
