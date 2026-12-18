from pathlib import Path
import json
r=Path('/opt/mcpu-pcie-refclk-fabric-v14');d=r/'routes/seed-3';m=json.load(open(d/'routed.json'))['modules']['top'];f=json.load(open(d/'timing.json'))['fmax'];required={'from179_clk':50,'from558_clk':125,'clk125_clk':125,'pclk_clk':125,'s7pciephy_clkin_signal':100,'history.tck_clk':50,'oob_probe.source_global':100,'rx_probe.ref_global':50};coverage={}
for name,mhz in required.items():
 bits=m['netnames'][name]['bits'];matches=[(n,v)for n,v in f.items()if n in m['netnames']and m['netnames'][n]['bits']==bits];assert matches,'Unreported required clock '+name
 for n,v in matches:assert v['constraint']>=mhz and v['achieved']>=v['constraint'],(name,n,v)
 coverage[name]={'required_mhz':mhz,'reported':dict(matches)}
assert all(v['achieved']>=v['constraint']for v in f.values())
res={'pass':True,'scope':'Required routed setup Fmax domains; not complete hold/CDC/physical signoff','domains':coverage};(d/'REQUIRED-CLOCK-GATE.json').write_text(json.dumps(res,indent=2));print(json.dumps(res,indent=2))
