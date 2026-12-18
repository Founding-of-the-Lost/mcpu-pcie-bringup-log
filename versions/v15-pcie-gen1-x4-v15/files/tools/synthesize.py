from pathlib import Path
import json,subprocess,time,hashlib
r=Path(__file__).resolve().parents[1];base=Path('/opt/mcpu-pcie-mcpu-gen1-x1-v1')
s=Path('/mnt/c/Users/<user>/AppData/Local/Temp/mcpu-pcie-gen1-x4-v15/endpoint-ipgen-v2/mcpu_x4.gen/sources_1/ip/pcie_s7')
assert (s/'synth/pcie_s7.v').exists(),'Generate effective Gen1x4 IP first'
base_tools=Path('~/.apio/packages/oss-cad-suite');lib=base_tools/'share/yosys/xilinx';native=['PCIE_2_1','GTXE2_CHANNEL','GTXE2_COMMON','RAMB18E1','RAMB36E1','IBUFDS_GTE2','BUFGCTRL','BUFG']
vendor=[*[base/'private-vendor-interfaces'/(n+'.v')for n in native],base/'private-vendor-interfaces/BRAM_TDP_MACRO_synthesis.v',Path('/mnt/c/AMDDesignTools/2025.2/Vivado/data/ip/xpm/xpm_cdc/hdl/xpm_cdc.sv'),*sorted((s/'source').rglob('*.v')),s/'synth/pcie_s7.v']
own=[r/'endpoint-generated/mcpu_pcie_endpoint.v'];out=r/'artifacts/endpoint-hybrid-mapped.json'
cmd='read_verilog -lib '+str(lib/'cells_sim.v')+' '+str(lib/'cells_xtra.v')+'; delete '+' '.join('='+n for n in native)+'; read_slang --empty-blackboxes --top pcie_s7 --ignore-timing -I'+str(s/'source')+' '+' '.join(map(str,vendor))+'; read_verilog -sv '+' '.join(map(str,own))+'; select -assert-count 4 pcie_s7/w:*pipe_rate_i.fsm; setattr -set fsm_encoding "one-hot" pcie_s7/w:*pipe_rate_i.fsm; setparam -unset LOC '+' '.join('t:'+n for n in native)+'; synth_xilinx -family xc7 -top mcpu_pcie_endpoint -flatten; check; write_json '+str(out)
(r/'build-endpoint-hybrid.ys').write_text(cmd+'\n');start=time.monotonic()
with(r/'logs/synthesis.log').open('w')as f:result=subprocess.run([str(base_tools/'bin/yosys'),'-m','slang','-s',str(r/'build-endpoint-hybrid.ys')],stdout=f,stderr=subprocess.STDOUT,timeout=1200)
receipt={'returncode':result.returncode,'seconds':time.monotonic()-start,'scope':'Minimal Gen1x4 source synthesis; no timing/hardware qualification','source_hashes':{str(p):hashlib.sha256(p.read_bytes()).hexdigest()for p in vendor+own}}
if result.returncode==0:
 m=json.loads(out.read_text())['modules']['mcpu_pcie_endpoint'];counts={}
 for c in m['cells'].values():counts[c['type']]=counts.get(c['type'],0)+1
 receipt['cells']=counts;assert counts.get('GTXE2_CHANNEL')==4 and counts.get('PCIE_2_1')==1
(r/'artifacts/SYNTHESIS.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt.get('cells',receipt),indent=2));assert result.returncode==0,'Inspect synthesis.log'
