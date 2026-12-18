from pathlib import Path
import json,hashlib,copy,sys
root=Path(__file__).resolve().parent.parent
record=json.loads((root/'artifacts/REFCLK-REMAP-AUDIT.json').read_text())
source,target=map(Path,sys.argv[1:]);assert hashlib.sha256(source.read_bytes()).hexdigest()==record['source_sha256']
j=json.loads(source.read_text());before=copy.deepcopy(j);assert len(record['changes'])==8
for change in record['changes']:
 c=j['modules']['mcpu_pcie_endpoint']['cells'][change['cell']];assert c['type'] in ('GTXE2_CHANNEL','GTXE2_COMMON');assert c[change['category']][change['key']]==change['before'];c[change['category']][change['key']]=change['after']
restored=copy.deepcopy(j)
for change in record['changes']:restored['modules']['mcpu_pcie_endpoint']['cells'][change['cell']][change['category']][change['key']]=change['before']
assert restored==before
text=json.dumps(j);assert hashlib.sha256(text.encode()).hexdigest()==record['output_sha256'];target.write_text(text)
print('Exact audited reference input remap reproduced')
