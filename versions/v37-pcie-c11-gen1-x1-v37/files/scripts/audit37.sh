S=/mnt/c/Users/<user>/MCPU-work/v37
cd /opt/mcpu-pcie-c11-v37
echo "== constcheck"; python3 -I $S/tools/constcheck2.py routes/routed.json asm/final.dec.fasm
echo "== delay gap"; python3 -I $S/tools/delaygap.py asm/final.dec.fasm routes/routed.json /opt/mcpu-vivado-ref-diff/vend.fasm /opt/mcpu-vivado-ref-diff/ref.fasm
echo "== selector"; grep -E '^INT_R_X89Y191\.IMUX(11|15)\.' asm/final.dec.fasm
echo "== delays total: $(grep -c _DELAY asm/final.dec.fasm)"
