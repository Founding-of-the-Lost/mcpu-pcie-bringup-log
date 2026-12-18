from pathlib import Path
import subprocess,json,hashlib,time
r=Path('/opt/mcpu-pcie-bringup-v1');s=Path('/mnt/c/Users/<user>/AppData/Local/Temp/mcpu-pcie-bringup-v1/ipbuild/mcpu_pcie.gen/sources_1/ip/mcpu_pcie_gen2x4');vendor=Path('/mnt/c/AMDDesignTools/2025.2/Vivado/data/ip/xpm/xpm_cdc/hdl/xpm_cdc.sv');macro=Path('/opt/mcpu-pcie-bringup-v1/private-vendor-interfaces/BRAM_TDP_MACRO_synthesis.v');interfaces=sorted(Path('/opt/mcpu-pcie-bringup-v1/private-vendor-interfaces').glob('*.v'));interfaces=[x for x in interfaces if x.name!='BRAM_TDP_MACRO_synthesis.v'];files=[*interfaces,macro,vendor,*sorted((s/'source').rglob('*.v')),s/'synth/mcpu_pcie_gen2x4.v'];root=Path('~/.apio/packages/oss-cad-suite');lib=root/'share/yosys/xilinx'
script='read_verilog -lib '+str(lib/'cells_sim.v')+' '+str(lib/'cells_xtra.v')+'; delete =PCIE_2_1 =GTXE2_CHANNEL =GTXE2_COMMON =RAMB18E1 =RAMB36E1 =MMCME2_ADV =PLLE2_ADV =IBUFDS_GTE2 =BUFGCTRL; read_slang --empty-blackboxes --top mcpu_pcie_gen2x4 --ignore-timing -I'+str(s/'source')+' '+' '.join(map(str,files))+'; write_rtlil /opt/mcpu-pcie-bringup-v1/artifacts/pcie-native-before-map.il; synth_xilinx -family xc7 -top mcpu_pcie_gen2x4 -flatten -noiopad; check; write_json '+str(r/'artifacts/pcie-core-native-attributes.json')
start=time.monotonic()
with (r/'logs/pcie-native-location-audit.log').open('w') as f:p=subprocess.run([str(root/'bin/yosys'),'-m','slang','-p',script],stdout=f,stderr=subprocess.STDOUT,timeout=600)
result=dict(scope='Unmodified locally generated Included PCIe IP and vendor CDC, alternate frontend portability only; no board/PHY/CDC physical validation or redistribution',returncode=p.returncode,seconds=time.monotonic()-start,files={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
if p.returncode==0:
 m=json.loads((r/'artifacts/pcie-core-native-attributes.json').read_text())['modules']['mcpu_pcie_gen2x4'];counts={}
 for c in m['cells'].values():counts[c['type']]=counts.get(c['type'],0)+1
 result['primitives']=counts
(r/'artifacts/PCIE-NATIVE-ATTRIBUTES-PROBE.json').write_text(json.dumps(result,indent=2));print('PCIE_SLANG_PROBE_RETURN',p.returncode,flush=True)
