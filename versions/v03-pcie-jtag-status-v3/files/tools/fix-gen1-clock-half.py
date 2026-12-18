from pathlib import Path
import json,sys,copy,hashlib
source,target=map(Path,sys.argv[1:]);j=json.loads(source.read_text());before=copy.deepcopy(j);m=next(v for v in j['modules'].values() if 'cells' in v);cells=m['cells']
# Actual MMCM-driven output buffers only; no synthesized user logic changes.
assert cells['MMCME2_ADV']['attributes']['NEXTPNR_BEL']=='MMCME2_ADV_X0Y4/MMCME2_ADV', 'Re-evaluate clock half for changed MMCM placement'
occupied={c.get('attributes',{}).get('NEXTPNR_BEL') for c in cells.values()}
moves={}
for name,dest in [('BUFG_1','BUFGCTRL_X0Y17/BUFGCTRL'),('BUFG_3','BUFGCTRL_X0Y18/BUFGCTRL'),('BUFG_4','BUFGCTRL_X0Y19/BUFGCTRL')]:
 c=cells[name];a=c['attributes'];key='NEXTPNR_BEL';old=a[key];assert old.startswith('BUFGCTRL_X0Y');assert dest not in occupied or dest==old
 moves[name]={'old':old,'new':dest};a[key]=dest;occupied.discard(old);occupied.add(dest)
restored=copy.deepcopy(j);rm=next(v for v in restored['modules'].values() if 'cells' in v)
for n,v in moves.items():rm['cells'][n]['attributes']['NEXTPNR_BEL']=v['old']
assert restored==before
bels=[c.get('attributes',{}).get('NEXTPNR_BEL') for c in cells.values()];bels=[x for x in bels if x];assert len(bels)==len(set(bels))
target.write_text(json.dumps(j));print(json.dumps({'scope':'Gen1 clock-half placement only, no logic changes','moves':moves,'inverse_restores_original':True,'unique_bels':len(bels)}))
