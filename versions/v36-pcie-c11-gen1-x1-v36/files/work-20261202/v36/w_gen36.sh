#!/bin/bash
set -e
S=/mnt/c/Users/<user>/AppData/Local/Temp/claude/5015f5ce757517d5/6cad09e6-0344-4806-8fd9-80aaf3f7d691/scratchpad
G5=/opt/mcpu-pcie-c11-v35-gen; G=/opt/mcpu-pcie-c11-v36-gen
rm -rf $G; mkdir -p $G/artifacts
cp $G5/generate-endpoint.py $G5/gen1_phy.py $G5/stable_comb_emitter.py $G5/mcpu_wishbone_control.py $G/
cp $G5/artifacts/BUILD-DEPENDENCY-REVISIONS.json $G/artifacts/
ln -sfn /opt/mcpu-pcie-mcpu-gen1-x1-v1/build-deps $G/build-deps
cmp $G/mcpu_wishbone_control.py $S/v35/mcpu_wishbone_control.py && echo "bridge = v35"
python3 $S/v36/gen/patch_gen.py $G/generate-endpoint.py
cd $G && python3 generate-endpoint.py | tail -1
V=$G/endpoint-generated/mcpu_pcie_endpoint.v
grep -n "mcpu_axil_mailbox" -A 3 $V | head -5
grep -c "dma_" $V
grep -n "\.dma_bme\|\.dma_valid\|\.dma_dat" $V
