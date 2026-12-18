#!/bin/bash
S=/mnt/c/Users/<user>/AppData/Local/Temp/claude/5015f5ce757517d5/6cad09e6-0344-4806-8fd9-80aaf3f7d691/scratchpad
cd $S
echo "== prepare"; tr -d '\r' < prep34.sh | bash || { echo PREP_FAIL; exit 1; }
echo "== impl";    tr -d '\r' < impl34.sh | bash || { echo IMPL_FAIL; exit 1; }
[ -f /opt/mcpu-pcie-c11-v34/routes/endpoint.fasm ] || { echo IMPL_FAIL no fasm; exit 1; }
echo "== assemble"; tr -d '\r' < assemble34.sh | bash || { echo ASM_FAIL; exit 1; }
echo "== audit";   tr -d '\r' < audit34.sh | bash
echo BUILD34_DONE
