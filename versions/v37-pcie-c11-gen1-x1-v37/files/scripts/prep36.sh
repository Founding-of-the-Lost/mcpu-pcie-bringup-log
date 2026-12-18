set -e
cd /mnt/c/Users/<user>/AppData/Local/Temp/claude/5015f5ce757517d5/6cad09e6-0344-4806-8fd9-80aaf3f7d691/scratchpad
python3 -I prepare_mcpu36.py /opt/mcpu-pcie-c11-v36 | grep -E '"pass"|kept_on|mcpu_clock|cell_count' | head
