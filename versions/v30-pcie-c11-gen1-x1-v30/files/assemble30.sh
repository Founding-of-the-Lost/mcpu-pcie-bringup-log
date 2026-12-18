#!/bin/bash
# Post-route: selector repair (if needed) -> IBUF flag normalize -> PCIe input delays -> assemble -> audits -> fastboot
set -e
S=/mnt/c/Users/<user>/AppData/Local/Temp/claude/5015f5ce757517d5/6cad09e6-0344-4806-8fd9-80aaf3f7d691/scratchpad
O=/opt/mcpu-pcie-c11-v30; cd $O; mkdir -p asm
B=~/.apio/packages/openxc7/bin; DB=/opt/mcpu-toolchain-source/prjxray-db/kintex7; PART=$DB/xc7k325tffg676-1/part.yaml
W=/opt/mcpu-vivado-ref-diff
F=routes/endpoint.fasm
# 1) selector: are lane0 CPLLREFCLKSEL pins routed in the legacy FASM?
if grep -q '^GTX_CHANNEL_3_X219Y202\.GTXE2_CHANNEL_CPLLREFCLKSEL0\.' $F; then echo "selector already routed"; cp $F asm/a.fasm
else
  for w in IMUX15 IMUX14 IMUX11; do ! grep -qE "^INT_R_X89Y191\.$w\." $F || { echo "SELECTOR MUX CONFLICT $w"; exit 1; }; done
  cat $F /opt/mcpu-pcie-mcpu-gen1-x1-selfix-v4/selector-fix.fasm > asm/a.fasm; echo "selector fix appended"
fi
# 2) IBUFDS_GTE2 IN_USE normalize (guarded tool from V24)
python3 -I /opt/mcpu-pcie-gen1-x4-v24-selector-fix/tools/normalize-ibuf-fabric-flag.py --prepack input.json --routed routes/routed.json \
  --legacy-fasm asm/a.fasm --output asm/b.fasm --report asm/IBUF-NORMALIZE.json --part xc7k325tffg676-1 || { echo "normalize refused (see message) - continuing without"; cp asm/a.fasm asm/b.fasm; }
# 3) decode a first assembly to find which PCIe inputs are driven, then add delays
$B/fasm2frames --db-root $DB --part xc7k325tffg676-1 asm/b.fasm asm/b.frames
$B/xc7frames2bit --part_file $PART --part_name xc7k325tffg676-2 --frm_file asm/b.frames --output_file asm/b.bit
$B/bitread --part_file $PART -o asm/b.bits -z -y asm/b.bit >/dev/null
$B/tabbypy3 $W/b2f.py $DB xc7k325tffg676-1 asm/b.bits | sort > asm/b.dec.fasm
python3 -I $S/adddelays.py asm/b.dec.fasm asm/delays.fasm $W/vend.fasm $W/ref.fasm
cat asm/b.fasm asm/delays.fasm > asm/final.fasm
$B/fasm2frames --db-root $DB --part xc7k325tffg676-1 asm/final.fasm asm/final.frames
$B/xc7frames2bit --part_file $PART --part_name xc7k325tffg676-2 --frm_file asm/final.frames --output_file asm/c11-v30.bit
$B/bitread --part_file $PART -o asm/final.bits -z -y asm/c11-v30.bit >/dev/null
$B/tabbypy3 $W/b2f.py $DB xc7k325tffg676-1 asm/final.bits | sort > asm/final.dec.fasm
echo "delay features in final: $(grep -c _DELAY asm/final.dec.fasm)"
# 4) audits
echo "== GTX pin intent"; python3 -I $S/intent.py routes/routed.json asm/final.dec.fasm
echo "== PCIe pin intent"; ALLPINS=1 python3 -I $S/pcieids.py routes/routed.json asm/final.dec.fasm | tail -n 25
echo "== IDs"; python3 -I $S/pcieids.py routes/routed.json asm/final.dec.fasm
echo "== IBUFDS IN_USE present?"; grep -c 'IBUFDS_GTE2_Y1.IN_USE' asm/final.dec.fasm || true
# 5) fast boot
python3 -I $S/fastboot.py asm/c11-v30.bit asm/c11-v30-fast.bit
cp asm/c11-v30-fast.bit $S/vendor_flash/; sha256sum asm/c11-v30-fast.bit
