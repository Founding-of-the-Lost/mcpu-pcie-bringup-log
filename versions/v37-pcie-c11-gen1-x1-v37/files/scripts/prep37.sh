set -e
cd /mnt/c/Users/<user>/MCPU-work/v37/tools
python3 -I prepare_mcpu37.py /opt/mcpu-pcie-c11-v37 | grep -E '"pass"|kept_on|mcpu_clock|cell_count' | head
