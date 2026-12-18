#!/bin/bash
# v36 = v34 + multi-DWORD MMIO read completions (MCPUWishboneMaster) + SCN1 capability bit (0x404 bit1).
set -e
S=/mnt/c/Users/<user>/AppData/Local/Temp/claude/5015f5ce757517d5/6cad09e6-0344-4806-8fd9-80aaf3f7d691/scratchpad
GEN=/opt/mcpu-pcie-c11-v36-gen; R=/opt/mcpu-scan-v36-src; R4=/opt/mcpu-scan-v34-src; M=/opt/mcpu-pcie-c11-v36

grep -q "\"cell_count\": 101888" $M/PREPARATION.json && echo "prepared netlist present"
cd $M && head -40 $S/impl36.sh | tr -d '\r' | bash
ls -la $M/input.json $M/board.xdc $M/clocks.py

echo "== 5 place/route seeds"
B=~/.apio/packages/openxc7/bin/nextpnr-xilinx
run() {
  s=$1; O=$M-seed$s; rm -rf $O; mkdir -p $O/routes $O/logs; cd $O
  ln -sf $M/input.json input.json; cp $M/board.xdc $M/clocks.py .
  C="--chipdb /opt/mcpu-build/xc7k325tffg676.bin --seed $s"
  $B $C --json input.json --xdc board.xdc --pre-place clocks.py --freq 125 --no-route --write routes/placed.json > logs/place.log 2>&1 || { echo "seed $s place FAIL" | tee $O/RESULT; return; }
  $B $C --json routes/placed.json --no-pack --no-place --pre-route clocks.py --write routes/routed.json --report routes/timing.json --fasm routes/endpoint.fasm > logs/route.log 2>&1 || { echo "seed $s route FAIL" | tee $O/RESULT; return; }
  python3 -c "
import json
need={'clk125_clk':125,'from179_clk':40,'from558_clk':125,'pclk_clk':125,'v32.clk50_global':50,'s7pciephy_clkin_signal':100,'history.tck_clk':50,'oob_probe.source_global':100,'rx_probe.ref_global':50}
f=json.load(open('routes/timing.json'))['fmax']
miss=[k for k in need if k not in f]
bad=[k for k,v in need.items() if k in f and f[k]['achieved']<v]
print('seed $s', 'PASS' if not bad and not miss else 'FAIL '+str(bad)+(' missing '+str(miss) if miss else ''), {k:round(f[k]['achieved'],1) for k in need if k in f})" | tee $O/RESULT
}
set +e
for s in 8 2 5 9; do run $s & done; wait
P=""
for s in 8 2 5 9; do grep -q " PASS " $M-seed$s/RESULT 2>/dev/null && { P=$s; break; }; done
if [ -z "$P" ]; then echo "NO_SEED_PASSED"; exit 2; fi
echo "using seed $P"
set -e

echo "== 6 assemble + audit"
mkdir -p $M/routes $M/logs
cp -f $M-seed$P/routes/placed.json $M-seed$P/routes/routed.json $M-seed$P/routes/timing.json $M-seed$P/routes/endpoint.fasm $M/routes/
cp -f $M-seed$P/logs/place.log $M-seed$P/logs/route.log $M/logs/
echo $P > $M/SEED
cd $S && tr -d '\r' < assemble36.sh | bash 2>&1 | tail -22
cd $S && tr -d '\r' < audit36.sh | bash 2>&1 | tail -12
ls -la $M/asm/*.bit
echo BUILD36_DONE
