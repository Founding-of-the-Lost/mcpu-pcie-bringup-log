S=/mnt/c/Users/<user>/AppData/Local/Temp/claude/5015f5ce757517d5/6cad09e6-0344-4806-8fd9-80aaf3f7d691/scratchpad
cd /opt/mcpu-pcie-c11-v36
echo "== constcheck"; python3 -I $S/constcheck2.py routes/routed.json asm/final.dec.fasm
echo "== delay gap"; python3 -I $S/delaygap.py asm/final.dec.fasm routes/routed.json /opt/mcpu-vivado-ref-diff/vend.fasm /opt/mcpu-vivado-ref-diff/ref.fasm
echo "== selector"; grep -E '^INT_R_X89Y191\.IMUX(11|15)\.' asm/final.dec.fasm
echo "== delays total: $(grep -c _DELAY asm/final.dec.fasm)"
