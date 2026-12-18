from pathlib import Path
import subprocess,json,time
p=Path(__file__).resolve().parents[1];bin=Path('~/.apio/packages/oss-cad-suite/bin');start=time.monotonic()
commands=[('compile',[str(bin/'iverilog'),'-g2012','-s','tb','-o',str(p/'tests/test.vvp'),str(p/'tests/tb.v'),str(p/'rtl/selftest.v')]),('simulate',[str(bin/'vvp'),str(p/'tests/test.vvp')])]
for label,cmd in commands:
 r=subprocess.run(cmd,capture_output=True,text=True,timeout=90);(p/'logs'/(label+'.log')).write_text(r.stdout+r.stderr);print(label,r.returncode,r.stdout,r.stderr);assert r.returncode==0
base=Path('/opt/mcpu-pcie-mcpu-gen1-x1-v1/private-vendor-interfaces');lib=bin.parent/'share/yosys/xilinx'
ys='read_verilog -lib '+str(lib/'cells_sim.v')+' '+str(lib/'cells_xtra.v')+'; delete =GTXE2_CHANNEL =GTXE2_COMMON; read_verilog -lib '+str(base/'GTXE2_CHANNEL.v')+' '+str(base/'GTXE2_COMMON.v')+'; read_verilog -sv '+str(p/'rtl/selftest.v')+' '+str(p/'rtl/snapshot.v')+' '+str(p/'rtl/refmon.v')+'; synth_xilinx -family xc7 -top selftest_top -flatten; check -assert; write_json '+str(p/'artifacts/mapped.json')
(p/'build.ys').write_text(ys+'\n')
with(p/'logs/synthesis.log').open('w') as f:r=subprocess.run([str(bin/'yosys'),'-s',str(p/'build.ys')],stdout=f,stderr=subprocess.STDOUT,timeout=300)
assert r.returncode==0,'Inspect synthesis.log'
j=json.loads((p/'artifacts/mapped.json').read_text());m=j['modules']['selftest_top'];cells=m['cells'];sites={'GTXE2_CHANNEL':'GTXE2_CHANNEL_X0Y3/GTXE2_CHANNEL','GTXE2_COMMON':'GTXE2_COMMON_X0Y1/GTXE2_COMMON'}
for name,c in cells.items():
 if c['type'] in sites:c['attributes']['BEL']=('GTXE2_COMMON_X0Y0/GTXE2_COMMON' if name=='pcie_quad_common' else sites[c['type']])
# No external transmitter ports, no PCIe hard core, and TXINHIBIT permanently high.
assert set(m['ports'])=={'clk50','ref_p','ref_n'}
gt=next(c for c in cells.values() if c['type']=='GTXE2_CHANNEL');assert gt['connections']['TXINHIBIT']==['1'] and gt['connections']['LOOPBACK']==['1','0','0'];assert not any(c['type']=='PCIE_2_1' for c in cells.values())
(p/'artifacts/input.json').write_text(json.dumps(j));(p/'artifacts/SYNTHESIS.json').write_text(json.dumps({'pass':True,'scope':'Digital sequencer simulation and synthesis; no physical transceiver proof','seconds':time.monotonic()-start,'cell_count':len(cells),'ports':list(m['ports']),'external_tx_inhibited':True},indent=2)+'\n');print('SIMULATION_AND_SYNTHESIS_PASS',len(cells))
