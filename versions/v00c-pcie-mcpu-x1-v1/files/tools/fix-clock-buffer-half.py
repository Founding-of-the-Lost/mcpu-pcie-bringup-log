"""Reproduce the clock-buffer placement experiment; no logic or board-pin edits."""
from pathlib import Path
import argparse
import copy
import hashlib
import json

ap = argparse.ArgumentParser()
ap.add_argument('input')
ap.add_argument('output')
a = ap.parse_args()
source, dest = Path(a.input), Path(a.output)
design = json.loads(source.read_text())
original = copy.deepcopy(design)
module = design['modules']['top']
moves = {}
for name, old_y, new_y in [('BUFG_1', 2, 17), ('BUFG_2', 3, 18), ('BUFG_3', 4, 19), ('BUFG_4', 5, 20)]:
    cell = module['cells'][name]
    old = f'BUFGCTRL_X0Y{old_y}/BUFGCTRL'
    new = f'BUFGCTRL_X0Y{new_y}/BUFGCTRL'
    assert cell['type'] == 'BUFGCTRL'
    assert cell['attributes']['NEXTPNR_BEL'] == old
    assert not any(c['attributes'].get('NEXTPNR_BEL') == new for c in module['cells'].values())
    cell['attributes']['NEXTPNR_BEL'] = new
    moves[name] = dict(old=old, new=new)
# Undo exactly the four changes and require complete structural identity.
restored = copy.deepcopy(design)
for name, move in moves.items():
    restored['modules']['top']['cells'][name]['attributes']['NEXTPNR_BEL'] = move['old']
assert restored == original
bels = [c['attributes'].get('NEXTPNR_BEL') for c in module['cells'].values()]
assert None not in bels and len(bels) == len(set(bels))
dest.parent.mkdir(parents=True, exist_ok=True)
dest.write_text(json.dumps(design))
print(json.dumps(dict(scope='Reference-board physical placement experiment only', source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(), output_sha256=hashlib.sha256(dest.read_bytes()).hexdigest(), moves=moves, logic_unchanged=True, unique_bels=len(bels))))
