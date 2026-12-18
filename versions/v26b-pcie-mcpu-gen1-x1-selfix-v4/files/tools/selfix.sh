#!/bin/bash
set -e
R=/opt/mcpu-pcie-mcpu-gen1-refclk1-v2/routes/seed-1
O=/opt/mcpu-pcie-mcpu-gen1-x1-selfix-v4; mkdir -p $O; cd $O
B=~/.apio/packages/openxc7/bin; DB=/opt/mcpu-toolchain-source/prjxray-db/kintex7; PART=$DB/xc7k325tffg676-1/part.yaml
S=/mnt/c/Users/<user>/AppData/Local/Temp/claude/5015f5ce757517d5/6cad09e6-0344-4806-8fd9-80aaf3f7d691/scratchpad
cat > selector-fix.fasm <<'EOF'
INT_R_X89Y191.IMUX15.GFAN1
GTX_INT_INTERFACE_X89Y191.GTXE2_INT_INTERFACE_IMUX_OUT15.GTXE2_INT_INTERFACE_IMUX15
GTX_CHANNEL_3_X219Y202.GTXE2_CHANNEL_CPLLREFCLKSEL0.GTXE2_IMUX15_2
INT_R_X89Y191.IMUX14.VCC_WIRE
GTX_INT_INTERFACE_X89Y191.GTXE2_INT_INTERFACE_IMUX_OUT14.GTXE2_INT_INTERFACE_IMUX14
GTX_CHANNEL_3_X219Y202.GTXE2_CHANNEL_CPLLREFCLKSEL1.GTXE2_IMUX14_2
INT_R_X89Y191.IMUX11.GFAN0
GTX_INT_INTERFACE_X89Y191.GTXE2_INT_INTERFACE_IMUX_OUT11.GTXE2_INT_INTERFACE_IMUX11
GTX_CHANNEL_3_X219Y202.GTXE2_CHANNEL_CPLLREFCLKSEL2.GTXE2_IMUX11_2
EOF
# refuse if any target mux already has a source in the original
for w in IMUX15 IMUX14 IMUX11; do ! grep -qE "^INT_R_X89Y191\.$w\." $R/endpoint.fasm || { echo "CONFLICT $w"; exit 1; }; done
for w in OUT15 OUT14 OUT11; do ! grep -qE "^GTX_INT_INTERFACE_X89Y191\.GTXE2_INT_INTERFACE_IMUX_$w\." $R/endpoint.fasm || { echo "CONFLICT $w"; exit 1; }; done
cat $R/endpoint.fasm selector-fix.fasm > endpoint-fixed.fasm
$B/fasm2frames --db-root $DB --part xc7k325tffg676-1 endpoint-fixed.fasm endpoint.frames
$B/xc7frames2bit --part_file $PART --part_name xc7k325tffg676-2 --frm_file endpoint.frames --output_file mcpu-selfix.bit
# decode both and diff: only the 9 fix features may differ
for f in orig fixed; do :; done
cp $R/assembly/mcpu-gen1-refclk1-v2.bit orig.bit
for f in orig mcpu-selfix; do $B/bitread --part_file $PART -o $f.bits -z -y $f.bit >/dev/null; $B/tabbypy3 /opt/mcpu-vivado-ref-diff/b2f.py $DB xc7k325tffg676-1 $f.bits | sort > $f.dec.fasm; done
echo "== decoded diff (< original, > fixed)"; diff orig.dec.fasm mcpu-selfix.dec.fasm || true
python3 -I $S/fastboot.py mcpu-selfix.bit mcpu-selfix-fast.bit
sha256sum orig.bit mcpu-selfix.bit mcpu-selfix-fast.bit