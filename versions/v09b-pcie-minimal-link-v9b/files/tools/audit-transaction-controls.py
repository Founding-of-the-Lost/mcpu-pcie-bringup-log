from pathlib import Path
import json,sys,copy
r=Path(sys.argv[1])if len(sys.argv)>1 else Path('/opt/mcpu-pcie-minimal-link-v9b')
a=json.load(open('/opt/mcpu-pcie-history-v8/artifacts/endpoint-input.json'))['modules']['mcpu_pcie_endpoint'];b=json.load(open(r/'artifacts/input-before-prune.json'))['modules']['mcpu_pcie_endpoint'];name=next(n for n,c in a['cells'].items()if c['type']=='PCIE_2_1');ac=a['cells'][name];bc=b['cells'][name]
constants=[]
for p,bs in ac['connections'].items():
 if ac['port_directions'][p]=='input'and p.startswith('TRN')and all(x in ['0','1']for x in bs):
  assert bc['connections'][p]==bs,'Generated constant changed: '+p;constants.append(p)
for p in ['TRNRFCPRET','TRNRNPREQ','TRNRNPOK','TRNRDSTRDY','TRNTCFGGNT']:assert bc['connections'][p]==['1'],p
for p in ['TRNTSRCRDY','TRNTDLLPSRCRDY']:assert bc['connections'][p]==['0'],p
allowed={'TRNRDSTRDY','TRNTCFGGNT','TRNTD','TRNTECRCGEN','TRNTEOF','TRNTREM','TRNTSOF','TRNTSRCRDY'};changed={p for p in ac['connections']if ac['connections'][p]!=bc['connections'][p]};assert changed==allowed
restored=copy.deepcopy(b)
for p in allowed:restored['cells'][name]['connections'][p]=ac['connections'][p]
for p in ['BAR0','BAR1','BAR2','BAR3','BAR4','BAR5','EXPANSION_ROM']:
 if p in bc['parameters']:
  assert int(bc['parameters'][p],2)==0;restored['cells'][name]['parameters'][p]=ac['parameters'][p]
assert restored==a
out={'pass':True,'scope':'Source transaction/native-isolation contract against generated v8 input; no physical protocol proof','all_original_constant_TRN_inputs_preserved':constants,'changed_dynamic_ports':sorted(changed),'posted_credit_return_and_nonposted_request_enabled':True,'exact_inverse_restores_v8':True}
(r/'artifacts/TRANSACTION-CONTROL-AUDIT.json').write_text(json.dumps(out,indent=2));print(json.dumps(out))
