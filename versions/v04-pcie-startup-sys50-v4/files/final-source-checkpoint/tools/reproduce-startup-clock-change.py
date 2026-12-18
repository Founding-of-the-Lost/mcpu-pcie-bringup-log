from pathlib import Path
import json,copy
r=Path('/opt/mcpu-pcie-startup-sys50-v4');source=r/'artifacts/before-original-fixed.json';j=json.loads(source.read_text());before=copy.deepcopy(j);m=j['modules']['top'];old=m['netnames']['jtag_status.ref_clk']['bits'];new=m['netnames']['from179_clk']['bits'];edits=[]
for n,c in m['cells'].items():
 if n.startswith('jtag_status.'):continue
 for port,b in c['connections'].items():
  if b==old and port in ['CK','CLK']:
   assert c['type'] in ['SLICE_FFX','SLICE_LUTX'];edits.append((n,port));c['connections'][port]=new
assert len(edits)==9
restored=copy.deepcopy(j)
for n,port in edits:restored['modules']['top']['cells'][n]['connections'][port]=old
assert restored==before
expected=json.loads((r/'artifacts/startup-sys50-fixed.json').read_text());assert expected==j
print('STARTUP_CLOCK_VARIANT_REPRODUCES_EXACTLY',len(edits))
