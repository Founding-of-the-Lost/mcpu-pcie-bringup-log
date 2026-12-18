from pathlib import Path
import time,json,subprocess
r=Path('/opt/mcpu-pcie-startup-sys50-v4');d=r/'routes/pd-reset-probe-fresh';p=d/'RESULT.json'
while not p.exists():time.sleep(10)
j=json.loads(p.read_text());assert j['returncode']==0
required={'from179_clk':50,'from558_clk':125,'clk125_clk':125,'pclk_clk':125,'s7pciephy_clkin_signal':100,'jtag_status.ref_clk':100,'jtag_status.tck_clk':50}
for name,hz in required.items():
 v=j['fmax'][name];assert v['constraint']>=hz and v['achieved']>=v['constraint'],name
m=json.loads((d/'routed.json').read_text())['modules']['top'];b=m['cells']['jtag_status.tap'];assert b['attributes']['NEXTPNR_BEL']=='BSCAN_X0Y1/BSCAN' and int(b['parameters']['JTAG_CHAIN'],2)==2
assert json.loads((r/'artifacts/STARTUP-CLOCK-SIMULATION.json').read_text())['pass']
assert json.loads((r/'artifacts/SLICE-CLOCK-COMPATIBILITY.json').read_text())['pass']
subprocess.run(['python3',str(r/'tools/assemble-pd-probe.py')],check=True,timeout=600)
print('STARTUP_PD_PROBE_OFFLINE_CHECKS_PASS_NO_HARDWARE_PROGRAMMED',flush=True)
