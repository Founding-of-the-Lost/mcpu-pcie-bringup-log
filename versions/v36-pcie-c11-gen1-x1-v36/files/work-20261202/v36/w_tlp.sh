cd /mnt/c/Users/<user>/AppData/Local/Temp/claude/5015f5ce757517d5/6cad09e6-0344-4806-8fd9-80aaf3f7d691/scratchpad/v36
for s in 1 2; do timeout 600 python3 test_dma_tlp.py /opt/mcpu-pcie-c11-v36-gen $s 0.3 2>&1 | tail -12; done
