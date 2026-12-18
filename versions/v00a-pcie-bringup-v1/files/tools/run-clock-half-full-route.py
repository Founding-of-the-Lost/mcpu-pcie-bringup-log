from pathlib import Path
import subprocess,time,json
r=Path('/opt/mcpu-pcie-bringup-v1')
args=['~/.apio/packages/openxc7/bin/nextpnr-xilinx','--chipdb','/opt/mcpu-build/xc7k325tffg676.bin','--json',str(r/'artifacts/endpoint-clock-half-candidate-placed.json'),'--no-pack','--no-place','--pre-route',str(r/'tools/install-clock-constraints.py'),'--write',str(r/'artifacts/endpoint-clock-half-candidate-full-routed.json'),'--report',str(r/'artifacts/endpoint-clock-half-candidate-full-report.json')]
start=time.monotonic();timed_out=False
with (r/'logs/endpoint-clock-half-candidate-full-route.log').open('w') as f:
 try:result=subprocess.run(args,stdout=f,stderr=subprocess.STDOUT,timeout=1800);code=result.returncode
 except subprocess.TimeoutExpired:code=None;timed_out=True
receipt={'scope':'Full route of experimental reference-board placement; not board pin verification or bitstream acceptance','returncode':code,'timeout':timed_out,'seconds':time.monotonic()-start}
(r/'artifacts/CLOCK-HALF-FULL-ROUTE.json').write_text(json.dumps(receipt,indent=2));print(receipt);print((r/'logs/endpoint-clock-half-candidate-full-route.log').read_text()[-5000:])
