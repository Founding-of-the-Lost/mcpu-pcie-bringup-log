from pathlib import Path
import json,re,sys
MAGIC=0x4d435053
def decode(value):
 if not isinstance(value,int) or isinstance(value,bool) or not -(1<<63)<=value<(1<<64):raise ValueError('Not a64bit value')
 value&=(1<<64)-1
 if value&0xffffffff!=MAGIC:raise ValueError('Wrong magic')
 if (value>>44)&15!=1:raise ValueError('Unsupported packet version')
 return {'raw_hex':f'{value:016x}','perst_n':bool(value>>32&1),'mmcm_locked':bool(value>>33&1),'cpll_locked':bool(value>>34&1),'user_link_up':bool(value>>35&1),'mmcm_reset':bool(value>>36&1),'gt_tx_reset':bool(value>>37&1),'ltssm_raw':value>>38&63,'system_progress_byte':value>>48&255,'txout_gray_progress_byte':value>>56&255}
def parse(text):
 if not re.search(r"^STATUS_LAYOUT=TXOUT_MMCM_RST_V1\s*$",text,re.M):raise ValueError("Wrong or missing diagnostic layout marker")
 words=[int(x,10) for x in re.findall(r'^STATUS_WORD=(-?\d+)\s*$',text,re.M)]
 frames=[];invalid=[]
 for i,value in enumerate(words):
  try:frames.append(decode(value))
  except ValueError as e:invalid.append({'index':i,'value':value,'reason':str(e)})
 if len(frames)<3:raise ValueError('Fewer than3 valid diagnostic frames; cannot interpret hardware')
 hz=re.search(r'^STATUS_JTAG_HZ=(\d+)',text,re.M)
 if not hz or int(hz.group(1))>5000000:raise ValueError('Missing or excessive diagnostic JTAG frequency')
 return {'scope':'Read-only alternate TXOUT/MMCM reset probe: counter monitors MMCM input, bits36/37 are MMCM_RST/GT_TX_RESET; asynchronous LTSSM can show mixed transitional values; no PCIe performance/energy proof','jtag_hz':int(hz.group(1)),'frames':frames,'invalid_frames':invalid,'system_progress_observed':len({f['system_progress_byte'] for f in frames})>1,'txout_progress_observed':len({f['txout_gray_progress_byte'] for f in frames})>1,'ltssm_raw_observed':sorted({f['ltssm_raw'] for f in frames})}
if __name__=='__main__':
 p=Path(sys.argv[1]);b=p.read_bytes();text=b.decode('utf-16') if b[:2] in [b'\xff\xfe',b'\xfe\xff'] else b.decode('utf-8',errors='replace');result=parse(text);target=Path(sys.argv[2]);target.write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
