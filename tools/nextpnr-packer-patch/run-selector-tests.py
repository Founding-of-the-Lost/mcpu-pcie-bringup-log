from pathlib import Path
import subprocess,json,copy
p=Path(__file__).resolve().parent;source=Path('/opt/mcpu-gtx-selftest-v21/artifacts/input-himbaechel.json');base=json.loads(source.read_text());tool=p/'build/nextpnr-himbaechel';xdc=Path('/opt/mcpu-gtx-selftest-v21/tests/board.xdc');results=[]
for value in [1,2,5,7]:
 j=copy.deepcopy(base);gt=j['modules']['selftest_top']['cells']['gt'];gt['connections']['CPLLREFCLKSEL']=[str((value>>i)&1) for i in range(3)];net=p/'tests'/('selector-'+str(value)+'-input.json');out=p/'tests'/('selector-'+str(value)+'-packed.json');net.write_text(json.dumps(j))
 with(p/'tests'/('selector-'+str(value)+'.log')).open('w') as f:r=subprocess.run([str(tool),'--device','xc7k325tffg676-1','--json',str(net),'-o','xdc='+str(xdc),'--pack-only','--write',str(out)],stdout=f,stderr=subprocess.STDOUT,timeout=120)
 assert r.returncode==0,value;m=next(v for v in json.loads(out.read_text())['modules'].values() if v.get('cells'));gt=m['cells']['gt'];bits=gt['connections'].get('CPLLREFCLKSEL')
 if bits is None:bits=[gt['connections']['CPLLREFCLKSEL'+str(i)][0] for i in range(3)]
 actual=0
 for i,b in enumerate(bits):
  if b in ['0','1']:v=int(b)
  else:
   drivers=[c for c in m['cells'].values() if any(c['port_directions'].get(k)=='output' and b in arr for k,arr in c['connections'].items())];assert len(drivers)==1,(value,i,drivers);typ=drivers[0]['type'];assert typ in ['PSEUDO_VCC','PSEUDO_GND'],typ;v=int(typ=='PSEUDO_VCC')
  actual|=v<<i
 assert actual==value,(value,actual);results.append({'requested':value,'packed':actual,'all_three_controls_driven':True})
result={'pass':True,'scope':'Packing integration: preserve selector constants, not physical clock selection proof','patterns':results};(p/'SELECTOR-TESTS.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
