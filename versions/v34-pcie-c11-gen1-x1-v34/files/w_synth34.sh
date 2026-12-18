#!/bin/bash
set -e
cd /opt/mcpu-scan-v34-src
sed -i "s#/mnt/c/Users/<user>/AppData/Local/Temp/mcpu-pcie-gen1-x1-v1/endpoint-ipgen#/mnt/c/Users/<user>/MCPU-build/endpoint-ipgen#" build.py
grep -c MCPU-build/endpoint-ipgen build.py
time python3 build.py
python3 - <<'EOF'
import json
d=json.load(open('/opt/mcpu-scan-v34-src/artifacts/ENDPOINT-HYBRID-SYNTHESIS.json'))
o=json.load(open('/opt/mcpu-pcie-mcpu-gen1-x1-v1/artifacts/ENDPOINT-HYBRID-SYNTHESIS.json'))
print('rc',d['returncode'],'s',round(d['seconds']))
for t in sorted(set(d.get('counts',{}))|set(o['counts'])):
    a,b=o['counts'].get(t,0),d.get('counts',{}).get(t,0)
    if a!=b: print(f'{t:14} {a:>7} -> {b:>7}')
EOF
grep -i "warning.*scan\|error" logs/endpoint-hybrid-synthesis.log | head -20
