from pathlib import Path
import json,hashlib,subprocess,time
p=Path(__file__).resolve().parents[1];j=json.loads((p/'artifacts/input.json').read_text());m=j['modules']['selftest_top'];changes=[]
for name,c in m['cells'].items():
 attrs=c.get('attributes',{})
 if 'BEL' in attrs:attrs['LOC']=attrs.pop('BEL').split('/')[0];changes.append({'cell':name,'loc':attrs['LOC']})
 if c['type']=='GTXE2_COMMON':
  assert c['connections']['QPLLPD']==['1'] and c['connections']['QPLLREFCLKSEL']==['0','1','0']
  for key in ['GTNORTHREFCLK0','GTNORTHREFCLK1','GTSOUTHREFCLK0','GTSOUTHREFCLK1']:
   assert c['connections'][key]==['0'];del c['connections'][key];c['port_directions'].pop(key,None)
gt=next(c for c in m['cells'].values() if c['type']=='GTXE2_CHANNEL');assert gt['connections']['CPLLREFCLKSEL']==['0','1','0'] and gt['connections']['TXINHIBIT']==['1']
assert len([c for c in m['cells'].values() if c['type']=='GTXE2_COMMON'])==1
(p/'artifacts/input-himbaechel.json').write_text(json.dumps(j));(p/'artifacts/INPUT-TRANSLATION.json').write_text(json.dumps({'exact_physical_loc_translations':changes,'scope':'Remove only unused north/south constant-zero COMMON ports under fixed local selector010 and QPLLPD1'},indent=2))
tool=Path('/opt/mcpu-gtgref-tool-fix/build/nextpnr-himbaechel');cmd=[str(tool),'--device','xc7k325tffg676-1','--json',str(p/'artifacts/input-himbaechel.json'),'-o','xdc='+str(p/'tests/board.xdc'),'--seed','3','--freq','125','--threads','4','--write',str(p/'build/routed.json'),'--report',str(p/'build/timing.json'),'-o','fasm='+str(p/'build/candidate.fasm')];start=time.monotonic()
with (p/'logs/implementation.log').open('w') as f:rc=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT).returncode
r={'returncode':rc,'command':cmd,'seconds':time.monotonic()-start,'tool_sha256':hashlib.sha256(tool.read_bytes()).hexdigest(),'input_sha256':hashlib.sha256((p/'artifacts/input-himbaechel.json').read_bytes()).hexdigest(),'scope':'V25 original lane0 local host-reference PCS selftest; no hardware acceptance'}
if rc==0:r['fmax']=json.loads((p/'build/timing.json').read_text())['fmax']
(p/'build/RESULT.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
