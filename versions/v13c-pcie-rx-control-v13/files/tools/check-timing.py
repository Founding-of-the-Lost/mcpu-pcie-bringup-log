from pathlib import Path
import json
r=Path('/opt/mcpu-pcie-rx-control-v13');d=r/'routes/seed-3-direct';m=json.load(open(d/'routed.json'))['modules']['top'];f=json.load(open(d/'timing.json'))['fmax'];required={'from179_clk':50,'from558_clk':125,'clk125_clk':125,'pclk_clk':125,'s7pciephy_clkin_signal':100,'history.tck_clk':50,'oob_probe.source_global':100};coverage={}
# Positive-control counter uses existing sys50; duplicate alias may be removed by packing.
pre=json.load(open(r/'artifacts/endpoint-input.json'))['modules']['mcpu_pcie_endpoint']
assert pre['netnames']['rx_probe.ref_global']['bits']==pre['netnames']['from179_clk']['bits']
sysbits=m['netnames']['from179_clk']['bits']
ref_ff=[c for n,c in m['cells'].items() if n.startswith('rx_probe.') and c['type']=='SLICE_FFX' and any(net.startswith('rx_probe.core.ref_count[') or net.startswith('rx_probe.core.ref_gray[') for net,v in m['netnames'].items() if v['bits']==c['connections'].get('Q'))]
assert len(ref_ff)==47, len(ref_ff)
assert all(c['connections']['CK']==sysbits for c in ref_ff)

for name,mhz in required.items():
 bits=m['netnames'][name]['bits'];matches=[(n,v)for n,v in f.items()if n in m['netnames']and m['netnames'][n]['bits']==bits];assert matches,'Unreported required clock '+name
 for n,v in matches:assert v['constraint']>=mhz and v['achieved']>=v['constraint'],(name,n,v)
 coverage[name]={'required_mhz':mhz,'reported':dict(matches)}
assert all(v['achieved']>=v['constraint']for v in f.values())
res={'pass':True,'scope':'Required routed setup Fmax domains; not complete hold/CDC/physical signoff','domains':coverage};(d/'REQUIRED-CLOCK-GATE.json').write_text(json.dumps(res,indent=2));print(json.dumps(res,indent=2))
