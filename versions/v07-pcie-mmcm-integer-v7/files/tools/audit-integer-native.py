from pathlib import Path
import json,copy,re
r=Path('/opt/mcpu-pcie-mmcm-integer-v7');base=Path('/opt/mcpu-pcie-txout-probe-v6/routes/seed-1')
old=json.loads((base/'routed.json').read_text());new=json.loads((r/'routes/unchanged-routing/routed.json').read_text());m=new['modules']['top'];name,cell=next((n,c)for n,c in m['cells'].items()if c['type'].startswith('MMCME2_ADV'));keys=['CLKFBOUT_MULT_F','CLKOUT0_DIVIDE_F','CLKOUT1_DIVIDE','CLKOUT2_DIVIDE','CLKOUT3_DIVIDE'];restored=copy.deepcopy(new)
for k in keys:restored['modules']['top']['cells'][name]['parameters'][k]=old['modules']['top']['cells'][name]['parameters'][k]
assert restored==old
before=(base/'endpoint.fasm').read_text().splitlines();after=(r/'routes/unchanged-routing/endpoint.fasm').read_text().splitlines();prefix='CMT_TOP_R_LOWER_B_X8Y217.MMCME2_ADV.'
assert [x for x in before if not x.startswith(prefix)]==[x for x in after if not x.startswith(prefix)]
features=[x for x in after if x.startswith(prefix)];assert not any('_FRAC_EN' in x or '_FRAC_WF_'in x or '_FRACTIONAL_FRAC_WF' in x or '_FRAC['in x for x in features)
def field(key):
 line=next(x for x in features if x.startswith(prefix+key+'['));return int(line.split("'b")[1],2)
fb=field('CLKFBOUT_CLKOUT1_HIGH_TIME')+field('CLKFBOUT_CLKOUT1_LOW_TIME');assert fb==10
for n in ['CLKOUT0','CLKOUT2','CLKOUT3']:
 divide=field(n+'_CLKOUT1_HIGH_TIME')+field(n+'_CLKOUT1_LOW_TIME');assert divide==8 and 100*fb/divide==125
assert field('POWER_REG_POWER_REG_POWER_REG')==0x100 and field('FILTREG1_RESERVED')==8
report={'pass':True,'scope':'Native integer divider and feature-locality check; no new routing/timing signoff or measured clock frequency','native_parameter_edits_only':keys,'all_non_MMCM_features_preserved_in_order':True,'fractional_counter_enables_absent':True,'assumed_input_mhz':100,'encoded_vco_mhz':1000,'encoded_used_output_mhz':125}
(r/'artifacts/INTEGER-NATIVE-AUDIT.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
