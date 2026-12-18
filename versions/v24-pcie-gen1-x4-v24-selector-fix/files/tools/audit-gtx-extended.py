from pathlib import Path
import json,re,hashlib
p=Path(__file__).resolve().parents[1];db=Path('/opt/mcpu-toolchain-source/prjxray-db/kintex7');m=json.loads((p/'build/routed.json').read_text())['modules']['top'];cs=m['cells'];grid=json.loads((db/'xc7k325t/tilegrid.json').read_text());bits=set()
for line in (p/'build/assembly/endpoint.bits').read_text().splitlines():
 _,a,w,b=line.split('_');bits.add((int(a,16),int(w),int(b)))
encoded={'CPLL_FBDIV','CPLL_FBDIV_45','CPLL_REFCLK_DIV','RXOUT_DIV','TXOUT_DIV','RX_CLK25_DIV','TX_CLK25_DIV','RX_DATA_WIDTH','TX_DATA_WIDTH','RX_SIG_VALID_DLY','SATA_MAX_BURST','SATA_MAX_INIT','SATA_MAX_WAKE','SATA_MIN_BURST','SATA_MIN_INIT','SATA_MIN_WAKE'}
lanes=[]
for name,c in sorted(cs.items()):
 if c['type']!='GTXE2_CHANNEL':continue
 site=c['attributes']['NEXTPNR_BEL'].split('/')[0];tile,g=next((n,v) for n,v in grid.items() if site in v.get('sites',{}));loc=g['bits']['CLB_IO_CLK'];base=int(loc['baseaddr'],16);off=loc['offset'];defs={};prefix=g['type']+'.GTXE2_CHANNEL.'
 for line in (db/('segbits_'+g['type'].lower()+'.db')).read_text().splitlines():
  k,*v=line.split()
  if k.startswith(prefix):defs[k[len(prefix):]]=v
 def enabled(k,flip=None):
  for token in defs[k]:
   neg=token.startswith('!');fr,bn=map(int,token.lstrip('!').split('_'));physical=(base+fr,off+bn//32,bn%32);present=physical in bits
   if physical==flip:present=not present
   if present==neg:return False
  return True
 checks=[];excluded=[]
 for key,value in sorted(c['parameters'].items()):
  if value in ['TRUE','FALSE'] and key in defs:expected=value=='TRUE';actual=enabled(key);checks.append({'parameter':key,'expected':expected,'actual':actual})
  elif re.fullmatch('[01]+',value) and key not in encoded:
   widths=[int(k[len(key)+1:-1]) for k in defs if re.fullmatch(re.escape(key)+r'\[\d+\]',k)]
   if not widths:excluded.append(key);continue
   width=max(widths)+1;assert set(widths)==set(range(width));expected=int(value,2)
   if key in ['CLK_COR_SEQ_LEN','CHAN_BOND_SEQ_LEN']:expected-=1
   assert 0<=expected<(1<<width),(key,expected,width)
   actual=sum(int(enabled(key+f'[{i}]'))<<i for i in range(width));checks.append({'parameter':key,'expected':expected,'actual':actual})
  else:excluded.append(key)
 assert all(x['expected']==x['actual'] for x in checks),(site,[x for x in checks if x['expected']!=x['actual']])
 def const(port):
  bs=c['connections'][port];assert len(bs)==1;bit=bs[0]
  if bit in ['0','1']:return int(bit)
  drivers=[v for v in cs.values() if any(v['port_directions'].get(k)=='output' and bit in values for k,values in v['connections'].items())];assert len(drivers)==1 and drivers[0]['type'] in ['PSEUDO_GND','PSEUDO_VCC'];return int(drivers[0]['type']=='PSEUDO_VCC')
 controls={key:const(key) for key in ['TXINHIBIT','TXDIFFPD','TXSWING','TXPOLARITY','LOOPBACK0','LOOPBACK1','LOOPBACK2']};assert not any(controls.values())
 assert sum(const('TXDIFFCTRL'+str(i))<<i for i in range(4))==12
 assert enabled('TX_DRIVE_MODE.PIPE') and enabled('TX_XCLK_SEL.TXUSR') and not enabled('TXBUF_EN')
 # Mutation control: flip one serialized drive-mode bit and require failure.
 token=defs['TX_DRIVE_MODE.PIPE'][0];fr,bn=map(int,token.lstrip('!').split('_'));assert not enabled('TX_DRIVE_MODE.PIPE',(base+fr,off+bn//32,bn%32))
 lanes.append({'site':site,'checks':checks,'explicitly_outside_direct_field_scope':excluded,'constant_controls':controls,'txdiffctrl':12,'pipe_drive_mode':True,'txusr_selected':True,'tx_buffer_bypass':True,'negative_drive_bit_flip_rejected':True})
assert len(lanes)==4
r={'pass':True,'scope':'Extended exact-name boolean/direct-value GTX field audit, two length-minus-one encodings, selected drive-mode and constant controls; excludes listed attributes and full analog/CDC/PCIe acceptance','routed_sha256':hashlib.sha256((p/'build/routed.json').read_bytes()).hexdigest(),'lanes':lanes,'total_value_checks':sum(len(l['checks']) for l in lanes)}
(p/'artifacts/EXTENDED-GTX-AUDIT.json').write_text(json.dumps(r,indent=2));print(json.dumps({'pass':True,'lanes':len(lanes),'total_value_checks':r['total_value_checks'],'negative_mutations_rejected':4}))
