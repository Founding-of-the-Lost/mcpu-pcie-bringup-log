set -e
G=/mnt/c/Users/<user>/AppData/Local/Temp/claude/5015f5ce757517d5/6cad09e6-0344-4806-8fd9-80aaf3f7d691/scratchpad/gatesim
base=~/.apio/packages/oss-cad-suite; lib=$base/share/yosys/xilinx
W=/opt/mcpu-gatesim; mkdir -p $W; cp /opt/mcpu-pcie-mcpu-gen1-x1-v1/rtl/fabric_engine.v $W/
sha256sum $W/fabric_engine.v
$base/bin/yosys -V
cd $W
$base/bin/yosys -q -p "read_verilog -lib $lib/cells_sim.v $lib/cells_xtra.v; read_verilog -sv fabric_engine.v; synth_xilinx -family xc7 -top fabric_engine -flatten; check; stat -width; write_verilog -noattr fe_gate.v" > synth.log 2>&1 || { tail -20 synth.log; exit 1; }
grep -E "Number of cells|LUT6|FDRE|RAMB36E1|CARRY4" synth.log | head -12
cp fe_gate.v $G/
ls -la $G/fe_gate.v
