from pathlib import Path
import json,re,math,hashlib
r=Path('/opt/mcpu-pcie-frequency-pipe-v10');d=r/'routes/seed-2';db=Path('/opt/mcpu-toolchain-source/prjxray-db/kintex7');m=json.load(open(d/'routed.json'))['modules']['top'];gt=next(c for c in m['cells'].values()if c['type']=='GTXE2_CHANNEL');tile='GTX_CHANNEL_3_X219Y202';grid=json.load(open(db/'xc7k325t/tilegrid.json'))[tile];loc=grid['bits']['CLB_IO_CLK'];base=int(loc['baseaddr'],16);offset=loc['offset']
setbits=set()
for l in (d/'assembly/endpoint.bits').read_text().splitlines():
 _,a,w,b=l.split('_');setbits.add((int(a,16),int(w),int(b)))
features={}
for l in (db/'segbits_gtx_channel_3.db').read_text().splitlines():
 f,*bits=l.split();features[f]=bits
prefix='GTX_CHANNEL_3.GTXE2_CHANNEL.'
def enabled(feature,mutant=None):
 bits=features[prefix+feature]
 for token in bits:
  neg=token.startswith('!');token=token.lstrip('!');fr,bit=map(int,token.split('_'));physical=(base+fr,offset+bit//32,bit%32);v=physical in setbits
  if physical==mutant:v=not v
  if v==neg:return False
 return True
def field(name,width,mutant=None):
 return sum(int(enabled(name+f'[{i}]',mutant))<<i for i in range(width))
checks={}
fields={'PCS_RSVD_ATTR':48,'RXOOB_CFG':7,'RX_BIAS_CFG':12,'RX_CM_SEL':2,'RX_CM_TRIM':3,'RXCDR_CFG':72,'RX_CLK25_DIV':5,'TX_RXDETECT_CFG':14,'TX_RXDETECT_REF':3,'RXOUT_DIV':2}
for name,width in fields.items():
 expected=int(gt['parameters'][name],2)
 if name=='RXOUT_DIV':expected=int(math.log2(expected))
 if name=='RX_CLK25_DIV':expected-=1
 actual=field(name,width);assert actual==expected,(name,actual,expected)
 checks[name]={'expected_encoding':hex(expected),'decoded_encoding':hex(actual),'pass':True}
for name in ['PCS_PCIE_EN','RXBUF_EN','RXBUF_RESET_ON_EIDLE']:
 expected=gt['parameters'][name]=='TRUE';actual=enabled(name);assert actual==expected,(name,actual,expected);checks[name]={'expected':expected,'decoded':actual,'pass':True}
assert field('PCS_RSVD_ATTR',48)&(1<<8),'OOB detector power bit disabled'
# Negative test: flip the actual serialized OOB enable bit and confirm decoding changes.
token=features[prefix+'PCS_RSVD_ATTR[8]'][0];assert not token.startswith('!');fr,b=map(int,token.split('_'));mutant=(base+fr,offset+b//32,b%32);assert not(field('PCS_RSVD_ATTR',48,mutant)&(1<<8))
# Before packing, every serial pad must reach its native analog port through only its IO mapping buffer.
pre=json.load(open(r/'artifacts/endpoint-input.json'))['modules']['mcpu_pcie_endpoint'];pgt=next(c for c in pre['cells'].values()if c['type']=='GTXE2_CHANNEL');pads={}
for name,port,kind in [('pcie_rx_n','GTXRXN','IBUF'),('pcie_rx_p','GTXRXP','IBUF'),('pcie_tx_n','GTXTXN','OBUF'),('pcie_tx_p','GTXTXP','OBUF')]:
 pad=pre['ports'][name]['bits'];native=pgt['connections'][port];pin_in,pin_out=('I','O')if kind=='IBUF'else('O','I');matches=[(n,c)for n,c in pre['cells'].items()if c['type']==kind and c['connections'][pin_in]==pad and c['connections'][pin_out]==native];assert len(matches)==1
 packed=m['cells'][name];bel=packed['attributes']['NEXTPNR_BEL'].split('/')[0];func=grid['pin_functions'][bel];assert func.startswith('MGTX')and func.endswith('3_115')
 pads[name]={'package_pin':packed['attributes']['PACKAGE_PIN'],'site':bel,'native_pin_function':func,'prepack_only_iomap_buffer':matches[0][0]}
result={'pass':True,'scope':'Reverse decode serialized candidate bits using installed XRay database; not SRAM readback, independent vendor-bit-map validation or PCB continuity proof','checks':checks,'oob_power_enabled':True,'deliberate_serialized_oob_bit_flip_detected':True,'serial_pad_chain':pads,'gt_site':gt['attributes']['NEXTPNR_BEL'],'bit_sha256':hashlib.sha256((d/'assembly/mcpu-pcie-frequency-pipe-v10.bit').read_bytes()).hexdigest(),'db_segbits_sha256':hashlib.sha256((db/'segbits_gtx_channel_3.db').read_bytes()).hexdigest()}
(r/'artifacts/RECEIVER-SERIALIZED-AUDIT.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
