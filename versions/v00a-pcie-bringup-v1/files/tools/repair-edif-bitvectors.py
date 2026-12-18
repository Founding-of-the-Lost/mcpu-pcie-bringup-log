"""Repair small bit-vector EDIF properties using local AMD primitive declarations.
Does not redistribute vendor files. No parameter numeric value may change.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re

ap = argparse.ArgumentParser()
ap.add_argument('input')
ap.add_argument('output')
ap.add_argument('unisims')
a = ap.parse_args()
source, dest, libs = Path(a.input), Path(a.output), Path(a.unisims)
cache, changes = {}, []
parts = re.split(r'(?=          \(instance )', source.read_text())
for i, block in enumerate(parts):
    match = re.search(r'\(viewRef VIEW_NETLIST \(cellRef (\w+) \(libraryRef LIB\)\)\)', block)
    if not match:
        continue
    typ = match.group(1)
    if typ not in cache:
        declaration = libs / (typ + '.v')
        text = declaration.read_text() if declaration.exists() else ''
        cache[typ] = {name: int(hi)-int(lo)+1 for hi, lo, name in re.findall(
            r'parameter\s+\[(\d+):(\d+)\]\s+(\w+)\s*=', text)}
    def repair(m):
        name, value = m.groups()
        width = cache[typ].get(name)
        if width is None:
            return m.group(0)
        number = int(value)
        assert 0 <= number < 2**width, (typ, name, number, width)
        bits = format(number, '0%db' % width)
        assert int(bits, 2) == number
        changes.append(dict(primitive=typ, parameter=name, width=width, value=number))
        return '(property ' + name + ' (string "' + str(width) + "'b" + bits + '"))'
    parts[i] = re.sub(r'\(property (\w+) \(integer (\d+)\)\)', repair, block)
dest.parent.mkdir(parents=True, exist_ok=True)
dest.write_text(''.join(parts))
print(json.dumps(dict(repaired=len(changes), input_sha256=hashlib.sha256(source.read_bytes()).hexdigest(), output_sha256=hashlib.sha256(dest.read_bytes()).hexdigest())))
