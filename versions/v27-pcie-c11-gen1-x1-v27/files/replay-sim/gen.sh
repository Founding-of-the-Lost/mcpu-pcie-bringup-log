cd /mnt/c/Users/<user>/AppData/Local/Temp/claude/5015f5ce757517d5/6cad09e6-0344-4806-8fd9-80aaf3f7d691/scratchpad
for c in counter primary context; do python3 mbsim/genvec.py campaigns/restored-c11-$c-raw.jsonl mbsim/vec-$c.hex; done
