from pathlib import Path
import subprocess,json,hashlib,time
r=Path('/opt/mcpu-pcie-bringup-v1');g=r/'endpoint-generated';s=Path('/mnt/c/Users/<user>/AppData/Local/Temp/mcpu-pcie-bringup-v1/endpoint-ipgen/mcpu_endpoint_ip.gen/sources_1/ip/pcie_s7');assert (s/'synth/pcie_s7.v').exists()
interfaces=sorted(p for p in (r/'private-vendor-interfaces').glob('*.v') if p.name!='BRAM_TDP_MACRO_synthesis.v');native=[p.stem for p in interfaces];files=[*interfaces,r/'private-vendor-interfaces/BRAM_TDP_MACRO_synthesis.v',Path('/mnt/c/AMDDesignTools/2025.2/Vivado/data/ip/xpm/xpm_cdc/hdl/xpm_cdc.sv'),*sorted((s/'source').rglob('*.v')),s/'synth/pcie_s7.v',g/'mcpu_pcie_endpoint.v',r/'rtl/mcpu_axil_mailbox.v',r/'rtl/fabric_engine.v'];base=Path('~/.apio/packages/oss-cad-suite');lib=base/'share/yosys/xilinx';out=r/'artifacts/endpoint-mapped.json'
script='read_verilog -lib '+str(lib/'cells_sim.v')+' '+str(lib/'cells_xtra.v')+'; delete '+' '.join('='+x for x in native)+'; read_slang --empty-blackboxes --top mcpu_pcie_endpoint --ignore-timing -I'+str(s/'source')+' '+' '.join(map(str,files))+'; write_rtlil '+str(r/'artifacts/endpoint-before-map.il')+'; setparam -unset LOC '+' '.join('t:'+x for x in native)+'; synth_xilinx -family xc7 -top mcpu_pcie_endpoint -flatten; check; write_json '+str(out)
# Source-parameter LOC values will be independently checked against this pre-map snapshot before pack/program acceptance.
(r/'build-endpoint.ys').write_text(script+'\n');start=time.monotonic()
with (r/'logs/endpoint-synthesis.log').open('w') as log:p=subprocess.run([str(base/'bin/yosys'),'-m','slang','-s',str(r/'build-endpoint.ys')],stdout=log,stderr=subprocess.STDOUT,timeout=1200)
result=dict(scope='Full endpoint synthesis experiment, no board pin constraints or hardware acceptance',returncode=p.returncode,seconds=time.monotonic()-start,files={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
if p.returncode==0:
 m=json.loads(out.read_text())['modules']['mcpu_pcie_endpoint'];counts={}
 for c in m['cells'].values():counts[c['type']]=counts.get(c['type'],0)+1
 result['counts']=counts
(r/'artifacts/ENDPOINT-SYNTHESIS.json').write_text(json.dumps(result,indent=2));print('FULL_ENDPOINT_SYNTHESIS_RETURN',p.returncode,flush=True)