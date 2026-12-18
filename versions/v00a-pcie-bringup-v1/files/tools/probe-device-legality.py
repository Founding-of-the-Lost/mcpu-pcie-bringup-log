from pathlib import Path
import subprocess,json,time,hashlib,csv
r=Path('/opt/mcpu-pcie-bringup-v1');p=r/'tests/device-legality-probe.xdc';pins={'clk50':'G22','pcie_clk_p':'K6','pcie_clk_n':'K5'}
for base,values in [('pcie_rx_p','J4 L4 N4 R4'),('pcie_rx_n','J3 L3 N3 R3'),('pcie_tx_p','H2 K2 M2 P2'),('pcie_tx_n','H1 K1 M1 P1')]:
 for i,v in enumerate(values.split()):pins[f'{base}[{i}]']=v
package=list(csv.DictReader(open('/opt/mcpu-toolchain-source/prjxray-db/kintex7/xc7k325tffg676-1/package_pins.csv')));indexed={v['pin']:v for v in package}
for port,pin in pins.items():
 if port!='clk50':assert indexed[pin]['bank']=='115' and indexed[pin]['pin_function'].startswith('MGT'),(port,pin)
p.write_text('# DEVICE LEGALITY PROBE ONLY. Pins are NOT verified against the user PCB.\n# No placement, routing, bitstream generation or hardware programming is authorized by this file.\n'+''.join('set_property PACKAGE_PIN '+pin+' [get_ports {'+port+'}]\n' for port,pin in pins.items())+'set_property IOSTANDARD LVCMOS33 [get_ports clk50]\nset_property IOSTANDARD LVCMOS33 [get_ports pcie_rst_n]\ncreate_clock -period 20.0 [get_ports clk50]\ncreate_clock -period 10.0 [get_ports pcie_clk_p]\n')
cmd=['~/.apio/packages/openxc7/bin/nextpnr-xilinx','--chipdb','/opt/mcpu-build/xc7k325tffg676.bin','--xdc',str(p),'--json',str(r/'artifacts/endpoint-pack-input.json'),'--no-place','--no-route','--freq','50','--write',str(r/'artifacts/endpoint-device-probe-packed.json')];start=time.monotonic()
with (r/'logs/endpoint-device-legality-pack.log').open('w') as f:out=subprocess.run(cmd,cwd=r,stdout=f,stderr=subprocess.STDOUT,timeout=600)
(r/'artifacts/ENDPOINT-DEVICE-LEGALITY-PACK.json').write_text(json.dumps(dict(scope='Hypothetical device-pin capability probe ONLY; not validated PCB pins, no timing/bitstream/programming',returncode=out.returncode,seconds=time.monotonic()-start,pin_constraint_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),package_pin_records={port:indexed[pin] for port,pin in pins.items()},ready_for_slot=False),indent=2));print('DEVICE_LEGALITY_PACK_RETURN',out.returncode,flush=True)