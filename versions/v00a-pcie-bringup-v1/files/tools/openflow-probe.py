from pathlib import Path
import subprocess,json,hashlib
r=Path('/opt/mcpu-pcie-bringup-v1');yosys='~/.apio/packages/oss-cad-suite/bin/yosys'
# The board-independent adapter can be synthesized without any PCIe IP or pins.
script='read_verilog '+str(r/'rtl/mcpu_axil_mailbox.v')+'; synth_xilinx -family xc7 -top mcpu_axil_mailbox -noiopad; check; write_json '+str(r/'artifacts/mailbox-mapped.json')
with (r/'logs/mailbox-synthesis.log').open('w') as f:subprocess.run([yosys,'-p',script],stdout=f,stderr=subprocess.STDOUT,check=True,timeout=300)
m=json.loads((r/'artifacts/mailbox-mapped.json').read_text())['modules']['mcpu_axil_mailbox'];counts={}
for c in m['cells'].values():counts[c['type']]=counts.get(c['type'],0)+1
assert not any('LATCH' in x.upper() for x in counts)
(r/'artifacts/MAILBOX-SYNTHESIS.json').write_text(json.dumps(dict(scope='Adapter-only mapped resources; no routing or PCIe link',primitives=counts,rtl_sha256=hashlib.sha256((r/'rtl/mcpu_axil_mailbox.v').read_bytes()).hexdigest()),indent=2));print('MAILBOX_SYNTHESIS_PASS',counts,flush=True)
# The generated AMD core stays local/proprietary. Never remove licensing attributes or edit its sources.
s=Path('/mnt/c/Users/<user>/AppData/Local/Temp/mcpu-pcie-bringup-v1/ipbuild/mcpu_pcie.gen/sources_1/ip/mcpu_pcie_gen2x4');files=sorted((s/'source').rglob('*.v'))+[s/'synth/mcpu_pcie_gen2x4.v'];assert len(files)>10
script='read_verilog -sv /mnt/c/AMDDesignTools/2025.2/Vivado/data/ip/xpm/xpm_cdc/hdl/xpm_cdc.sv; read_verilog -sv -I'+str(s/'source')+' '+' '.join(map(str,files))+'; synth_xilinx -family xc7 -top mcpu_pcie_gen2x4 -flatten -noiopad; check; write_json '+str(r/'artifacts/pcie-core-mapped.json')
with (r/'logs/pcie-openflow-synthesis.log').open('w') as f:
 p=subprocess.run([yosys,'-p',script],stdout=f,stderr=subprocess.STDOUT,timeout=600)
result=dict(scope='Unmodified, locally generated included PCIe IP portability probe only; no board constraints/link/redistribution',returncode=p.returncode,files={str(p.relative_to(s)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
(r/'artifacts/PCIE-OPENFLOW-PROBE.json').write_text(json.dumps(result,indent=2));print('PCIE_OPENFLOW_PROBE_RETURN',p.returncode,flush=True)
