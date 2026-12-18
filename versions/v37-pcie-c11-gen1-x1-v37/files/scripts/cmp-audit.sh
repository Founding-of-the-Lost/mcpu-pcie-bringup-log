T=/mnt/c/Users/<user>/MCPU-work/v37/tools
for v in v36 v37; do
 cd /opt/mcpu-pcie-c11-$v || continue
 echo "== $v"
 echo -n "old checker: "; ALLPINS=1 python3 -I $T/pcieids.py routes/routed.json asm/final.dec.fasm | tail -1
 echo -n "ids: "; python3 -I $T/pcieids.py routes/routed.json asm/final.dec.fasm | tail -1
 echo -n "constcheck2: "; python3 -I $T/constcheck2.py routes/routed.json asm/final.dec.fasm | tail -1
 echo "delays: $(grep -c _DELAY asm/final.dec.fasm)"
 echo "delay gap:"; python3 -I $T/delaygap.py asm/final.dec.fasm routes/routed.json /opt/mcpu-vivado-ref-diff/vend.fasm /opt/mcpu-vivado-ref-diff/ref.fasm | tail -4
done