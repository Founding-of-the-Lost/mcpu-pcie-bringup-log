#!/bin/bash
set -e
S=/mnt/c/Users/<user>/AppData/Local/Temp/claude/5015f5ce757517d5/6cad09e6-0344-4806-8fd9-80aaf3f7d691/scratchpad
O=/opt/mcpu-pcie-v24-delay-v26; mkdir -p $O; cd $O
B=~/.apio/packages/openxc7/bin; DB=/opt/mcpu-toolchain-source/prjxray-db/kintex7; PART=$DB/xc7k325tffg676-1/part.yaml
W=/opt/mcpu-vivado-ref-diff
cp $W/ours/v24.bit v24.bit; cp $W/ours.fasm v24.dec.fasm; cp $W/ours.bits v24.bits
# 1) round-trip check: decoded FASM -> frames -> bit must reproduce V24 exactly
$B/fasm2frames --db-root $DB --part xc7k325tffg676-1 v24.dec.fasm rt.frames
$B/xc7frames2bit --part_file $PART --part_name xc7k325tffg676-2 --frm_file rt.frames --output_file rt.bit
$B/bitread --part_file $PART -o rt.bits -z -y rt.bit >/dev/null
if cmp -s <(sort v24.bits) <(sort rt.bits); then echo "ROUNDTRIP_IDENTICAL"; else echo "ROUNDTRIP_DIFF $(comm -3 <(sort v24.bits) <(sort rt.bits) | wc -l)"; fi
# 2) add delays
python3 -I $S/adddelays.py v24.dec.fasm delays.fasm $W/vend.fasm $W/ref.fasm
cat v24.dec.fasm delays.fasm > v26.fasm
$B/fasm2frames --db-root $DB --part xc7k325tffg676-1 v26.fasm v26.frames
$B/xc7frames2bit --part_file $PART --part_name xc7k325tffg676-2 --frm_file v26.frames --output_file v26.bit
$B/bitread --part_file $PART -o v26.bits -z -y v26.bit >/dev/null
$B/tabbypy3 $W/b2f.py $DB xc7k325tffg676-1 v26.bits | sort > v26.dec.fasm
echo "decoded diff vs V24: only-V24=$(comm -23 <(sort v24.dec.fasm) v26.dec.fasm | wc -l)  only-V26=$(comm -13 <(sort v24.dec.fasm) v26.dec.fasm | wc -l)  of which delay features=$(comm -13 <(sort v24.dec.fasm) v26.dec.fasm | grep -c '_DELAY')"
python3 -I $S/fastboot.py v26.bit v26-fast.bit
cp v26-fast.bit $S/vendor_flash/; sha256sum v26-fast.bit