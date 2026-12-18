#!/usr/bin/env python3
"""Read-only expanded native-configuration audit of the already built v12 image.

Writes RESULT.json beside this script only. No FPGA access, rebuild, or changes to
source evidence. The independent decoding still uses the installed XRay database.
"""
from pathlib import Path
import datetime
import hashlib
import json
import math
import re

HERE = Path(__file__).resolve().parent
V12 = Path('/opt/mcpu-pcie-oob-free50-v12')
ROUTE = V12 / 'routes/seed-2'
DB = Path('/opt/mcpu-toolchain-source/prjxray-db/kintex7')

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

inputs = json.loads((HERE / 'INPUTS.json').read_text())
for item in inputs['files']:
    assert sha(Path(item['path'])) == item['sha256'], item['path']
assert sha(ROUTE / 'assembly/mcpu-pcie-oob-free50-v12.bit') == 'b1699ac77ccb2aa3a4077ae21c15a8f2068f01b20f2093252d28bad5acb23059'
pre = json.loads((V12 / 'artifacts/endpoint-input.json').read_text())['modules']['mcpu_pcie_endpoint']
m = json.loads((ROUTE / 'routed.json').read_text())['modules']['top']
gt = next(c for c in m['cells'].values() if c['type'] == 'GTXE2_CHANNEL')
common = next(c for c in m['cells'].values() if c['type'] == 'GTXE2_COMMON')
fasm_lines = (ROUTE / 'endpoint.fasm').read_text().splitlines()
fasm_set = set(fasm_lines)
grid = json.loads((DB / 'xc7k325t/tilegrid.json').read_text())
setbits = set()
for line in (ROUTE / 'assembly/endpoint.bits').read_text().splitlines():
    _, frame, word, bit = line.split('_')
    setbits.add((int(frame, 16), int(word), int(bit)))
cache = {}

def database(tile):
    tile_type = grid[tile]['type']
    if tile_type not in cache:
        cache[tile_type] = {
            line.split()[0]: line.split()[1:]
            for line in (DB / ('segbits_' + tile_type.lower() + '.db')).read_text().splitlines()
        }
    return tile_type, cache[tile_type]

def enabled(tile, feature):
    tile_type, features = database(tile)
    tokens = features.get(tile_type + '.' + feature)
    if tokens is None:
        return None
    loc = grid[tile]['bits']['CLB_IO_CLK']
    base, offset = int(loc['baseaddr'], 16), loc['offset']
    for token in tokens:
        neg = token.startswith('!')
        frame, index = map(int, token.lstrip('!').split('_'))
        value = (base + frame, offset + index // 32, index % 32) in setbits
        if value == neg:
            return False
    return True

def decode_field(tile, name, width):
    actual, unmapped = 0, []
    for i in range(width):
        value = enabled(tile, name + f'[{i}]')
        if value is None:
            unmapped.append(i)
        elif value:
            actual |= 1 << i
    return actual, unmapped

fb_encode = {1:16, 2:0, 3:1, 4:2, 5:3, 6:5, 8:6, 10:7, 12:13, 16:14, 20:15}
data_width_encode = {16:2, 20:3, 32:4, 40:5, 64:6, 80:7}
transforms = {
    'CPLL_FBDIV': lambda n: fb_encode[n],
    'CPLL_FBDIV_45': lambda n: int(n == 5),
    'CPLL_REFCLK_DIV': lambda n: fb_encode[n],
    'RXOUT_DIV': lambda n: int(math.log2(n)),
    'TXOUT_DIV': lambda n: int(math.log2(n)),
    'RX_CLK25_DIV': lambda n: n - 1,
    'TX_CLK25_DIV': lambda n: n - 1,
    'RX_SIG_VALID_DLY': lambda n: n - 1,
    'CHAN_BOND_SEQ_LEN': lambda n: n - 1,
    'CLK_COR_SEQ_LEN': lambda n: n - 1,
    'RX_DATA_WIDTH': lambda n: data_width_encode[n],
    'TX_DATA_WIDTH': lambda n: data_width_encode[n],
}
tile = 'GTX_CHANNEL_3_X219Y202'
prefix = tile + '.GTXE2_CHANNEL.'
numeric = []
for line in fasm_lines:
    if not line.startswith(prefix) or '=' not in line:
        continue
    feature, literal = line[len(prefix):].split('=', 1)
    feature = feature.strip()
    match = re.fullmatch(r"(\d+)'b([01]+)", literal.strip())
    assert match, line
    width, emitted = int(match.group(1)), int(match.group(2), 2)
    name = feature.split('[')[0]
    requested = int(gt['parameters'][name], 2)
    expected = transforms.get(name, lambda n: n)(requested)
    assert expected >> width == 0, ('nonzero high bits lost', name)
    assert expected == emitted, (name, expected, emitted)
    actual, unmapped = decode_field(tile, 'GTXE2_CHANNEL.' + name, width)
    assert not any((expected >> i) & 1 for i in unmapped), (name, 'nonzero unmapped bit')
    assert actual == emitted, (name, actual, emitted)
    numeric.append({'name':name, 'requested':hex(requested), 'encoded':hex(expected),
                    'decoded':hex(actual), 'encoded_width':width, 'unmapped_zero_bits':unmapped, 'pass':True})
assert len(numeric) == 142

common_fields = []
for name, width in [('BIAS_CFG',64), ('COMMON_CFG',32)]:
    expected = int(common['parameters'][name], 2)
    actual, unmapped = decode_field('GTX_COMMON_X219Y179', 'GTXE2_COMMON.'+name, width)
    assert not unmapped and actual == expected
    common_fields.append({'name':name, 'requested':hex(expected), 'decoded':hex(actual), 'width':width, 'pass':True})

# Trace each constant from the native site wire to its routed constant root.
constant_cases = [
    ('GTXE2_CHANNEL_X0Y3','RXELECIDLEMODE0',0),
    ('GTXE2_CHANNEL_X0Y3','RXELECIDLEMODE1',0),
    ('GTXE2_CHANNEL_X0Y3','RXOOBRESET',0),
    ('GTXE2_CHANNEL_X0Y3','RXLPMEN',1),
    ('GTXE2_CHANNEL_X0Y3','TXINHIBIT',0),
] + [('GTXE2_COMMON_X0Y0', p, 1) for p in
     ['BGPDB','BGBYPASSB','BGMONITORENB','RCALENB'] + [f'BGRCALOVRD{i}' for i in range(5)]]
constant_paths = []
for site, port, value in constant_cases:
    route = m['netnames']['$PACKER_VCC_NET' if value else '$PACKER_GND_NET']['attributes']['ROUTING'].split(';')
    parent = {route[i]:route[i+1] for i in range(0,len(route)-2,3)}
    wire = 'SITEWIRE/'+site+'/'+port
    path = []
    assert wire in parent, port
    while wire in parent:
        pip = parent[wire]
        path.append(pip)
        assert len(path) <= 50
        if '->' not in pip:
            break
        wire = pip.split('->')[0]
    assert wire.endswith('/VCC_WIRE' if value else '/GND_WIRE'), (port,wire)
    constant_paths.append({'site':site,'port':port,'value':value,'root':wire,'path':path,'pass':True})

# Explicit nondefault GND selections are reverse-decoded, rather than inferred
# merely from the routed JSON. VCC is a default ppip, handled separately below.
explicit_mux = []
for feature in ['IMUX0.GFAN0','IMUX1.GFAN0','CTRL1.GFAN0','GFAN0.GND_WIRE']:
    t = 'INT_R_X89Y199'
    assert t+'.'+feature in fasm_set and enabled(t,feature)
    explicit_mux.append({'tile':t,'feature':feature,'pass':True})
ppips = {line.split()[0]:line.split()[1] for line in (DB/'ppips_int_r.db').read_text().splitlines()}
default_mux = []
for t, indices in [('INT_R_X89Y197',[34]),('INT_R_X89Y177',[26,27,30]),('INT_R_X89Y176',[26,27,28,29,30,31])]:
    _, features = database(t)
    for index in indices:
        mux = f'IMUX{index}'
        assert ppips['INT_R.'+mux+'.VCC_WIRE'] == 'default'
        assert t+'.'+mux+'.VCC_WIRE' in fasm_set
        active = [f for f in features if f.startswith('INT_R.'+mux+'.') and enabled(t,f[len('INT_R.'):])]
        assert not active, (t,mux,active)
        default_mux.append({'tile':t,'default_source':mux+'.VCC_WIRE','nondefault_sources_active':active,'pass':True})

# The programmable common-mode selection includes a fourth trim bit in PMA_RSV2.
p = gt['parameters']
assert int(p['RX_CM_SEL'],2) == 3
assert (int(p['PMA_RSV2'],2) >> 6) & 3 == 1
termination_trim = (((int(p['PMA_RSV2'],2) >> 4) & 1) << 3) | int(p['RX_CM_TRIM'],2)
assert termination_trim == 0b1010
assert gt['connections']['RXPD0'] == gt['connections']['TXPD0'] == m['netnames']['history.flags[6]']['bits']
assert gt['connections']['RXPD1'] == gt['connections']['TXPD1'] == m['netnames']['history.flags[7]']['bits']

covered = {item['name'] for item in numeric}
result = {
    'pass':True,
    'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'scope':'Source parameter and constant-route checks plus reverse decode of candidate serialized bits using the same installed XRay database; no hardware access.',
    'candidate_sha256':sha(ROUTE/'assembly/mcpu-pcie-oob-free50-v12.bit'),
    'input_manifest':inputs,
    'channel_numeric_fields':numeric,
    'channel_numeric_count':len(numeric),
    'channel_parameters_not_covered_by_numeric_audit':{k:v for k,v in p.items() if k not in covered},
    'common_fields':common_fields,
    'common_parameters_not_covered_by_this_audit':{k:v for k,v in common['parameters'].items() if k not in {'BIAS_CFG','COMMON_CFG'}},
    'constant_paths':constant_paths,
    'explicit_mux_decodes':explicit_mux,
    'default_vcc_mux_checks':default_mux,
    'rx_powerdown_binding':'RXPD0/1 exactly share monitored TXPD0/1 history flags[6]/[7]; their sampled startup result is external evidence, not inferred here.',
    'termination':{'rx_cm_sel':3,'pma_rsv2_bits_7_6':1,'composite_trim':termination_trim,'nominal_mv':800,'reference':'AMD UG476 pp173-174, PCIe use mode3','pass':True},
    'unrelated_encoder_shortcomings':[
        {'source':'xilinx/fasm.cc:4705','finding':'QPLL_LPF hardcoded to15 although source requests13','relevance':'Current serial TX/RX use CPLL (SYSCLKSEL00); no demonstrated effect on this failure.'},
        {'source':'xilinx/fasm.cc:5209','finding':'GTX writer looks up LOOPBACK_DRIVE_HIZ, omitting the TX_ prefix','relevance':'Current TX_LOOPBACK_DRIVE_HIZ requests FALSE, matching omitted feature; no demonstrated effect here.'},
    ],
    'encoder_revision':'0eae9fbb19dfb83cdd30d5048d8b0ba744180ad0',
    'encoder_source_url':'https://github.com/openXC7/nextpnr-xilinx/blob/0eae9fbb19dfb83cdd30d5048d8b0ba744180ad0/xilinx/fasm.cc',
    'limitations':[
        'Database-relative encoding checks are not independent validation of the vendor physical bit map.',
        'No FPGA SRAM readback, physical termination, MGTAVTT measurement, PCB continuity, analog signal-integrity, or PCIe interoperability proof.',
        'Named constant muxes and route trees are checked; this is not exhaustive reverse-routing equivalence for every GTX port.',
        'Boolean and enum parameters absent from the numeric vector list remain explicitly uncovered here, except the independently documented termination configuration.',
    ],
}
(HERE/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'pass':True,'numeric_fields':len(numeric),'common_fields':len(common_fields),'constant_paths':len(constant_paths),'explicit_mux_decodes':len(explicit_mux),'default_vcc_mux_checks':len(default_mux),'result':str(HERE/'RESULT.json')},indent=2))
