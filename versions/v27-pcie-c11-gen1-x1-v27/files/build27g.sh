set -e
S=/mnt/c/Users/<user>/AppData/Local/Temp/claude/5015f5ce757517d5/6cad09e6-0344-4806-8fd9-80aaf3f7d691/scratchpad
O=/opt/mcpu-pcie-c11-v27; cd $O/asm
B=~/.apio/packages/openxc7/bin; DB=/opt/mcpu-toolchain-source/prjxray-db/kintex7; PART=$DB/xc7k325tffg676-1/part.yaml; W=/opt/mcpu-vivado-ref-diff
grep -v '^INT_L_X80Y163\.IMUX_L1\.FAN_BOUNCE6$' final.fasm > g.fasm
echo "removed lines: $(( $(wc -l < final.fasm) - $(wc -l < g.fasm) ))"
$B/fasm2frames --db-root $DB --part xc7k325tffg676-1 g.fasm g.frames
$B/xc7frames2bit --part_file $PART --part_name xc7k325tffg676-2 --frm_file g.frames --output_file c11-v27g.bit
$B/bitread --part_file $PART -o g.bits -z -y c11-v27g.bit >/dev/null
$B/tabbypy3 $W/b2f.py $DB xc7k325tffg676-1 g.bits | sort > g.dec.fasm
echo "== decoded diff vs v27 (expect only the IMUX_L1 line)"; diff final.dec.fasm g.dec.fasm || true
echo "== TRNTCFGGNT now:"; python3 -I $S/findpin.py g.dec.fasm TRNTCFGGNT
echo "== IDs"; python3 -I $S/pcieids.py ../routes/routed.json g.dec.fasm | tail -5
python3 -I $S/fastboot.py c11-v27g.bit c11-v27g-fast.bit
cp c11-v27g-fast.bit $S/vendor_flash/; sha256sum c11-v27g-fast.bit
