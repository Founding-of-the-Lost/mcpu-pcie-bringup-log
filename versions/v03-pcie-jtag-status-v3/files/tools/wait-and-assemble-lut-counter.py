from pathlib import Path
import json,time,subprocess,hashlib
r=Path('/opt/mcpu-pcie-jtag-status-v3');d=r/'routes/seed-1-lut-counter';p=d/'RESULT.json';start=time.monotonic()
while not p.exists() or 'route' not in json.loads(p.read_text()).get('stages',{}):
 if time.monotonic()-start>2000:raise SystemExit('Route receipt timeout; no assembly')
 time.sleep(10)
j=json.loads(p.read_text());assert j['stages']['route']['returncode']==0 and all(v['achieved']>=v['constraint'] for v in j.get('fmax',{}).values()),'Routing/timing failed; no assembly'
required={'from179_clk':50,'from558_clk':125,'clk125_clk':125,'pclk_clk':125,'s7pciephy_clkin_signal':100,'jtag_status.ref_clk':100,'jtag_status.tck_clk':50}
for name,hz in required.items():
 assert name in j['fmax'], 'Missing expected domain '+name
 v=j['fmax'][name];assert v['constraint']>=hz and v['achieved']>=v['constraint'], 'Clock failed '+name
m=json.loads((d/'routed.json').read_text())['modules']['top'];bscan=[c for c in m['cells'].values() if c['type']=='BSCAN'];assert len(bscan)==1
c=bscan[0];assert c['attributes']['NEXTPNR_BEL']=='BSCAN_X0Y1/BSCAN' and int(c['parameters']['JTAG_CHAIN'],2)==2
features=[l for l in (d/'endpoint.fasm').read_text().splitlines() if '.BSCAN.' in l];assert any(l.endswith('.BSCAN.JTAG_CHAIN_2') for l in features);assert not any(l.endswith('.BSCAN.JTAG_CHAIN_1') for l in features)
(r/'artifacts/ROUTED-STATUS-PROBE-AUDIT.json').write_text(json.dumps({'scope':'Native BSCAN site/chain and reported clock gate; not hardware protocol proof','bscan_bel':c['attributes']['NEXTPNR_BEL'],'jtag_chain':2,'features':features,'required_domains':required,'routed_json_sha256':hashlib.sha256((d/'routed.json').read_bytes()).hexdigest()},indent=2))
code=subprocess.run(['python3',str(r/'tools/assemble-status-lut-counter.py')],timeout=600).returncode;assert code==0,'Assembly/roundtrip failed';print('STATUS_IMAGE_OFFLINE_CHECKS_PASS_NO_HARDWARE_PROGRAMMED',flush=True)
