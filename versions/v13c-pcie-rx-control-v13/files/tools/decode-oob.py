from pathlib import Path
import re,json,sys
MAGIC=0x4d43504f
def decode(v):
 if not isinstance(v,int)or isinstance(v,bool)or not -(1<<191)<=v<(1<<192):raise ValueError('Not192-bit value')
 v&=(1<<192)-1
 def f(start,width):return(v>>start)&((1<<width)-1)
 if f(0,32)!=MAGIC or f(32,4)!=11:raise ValueError('Wrong USER3 OOB identity')
 if f(42,6):raise ValueError('Reserved field nonzero')
 return {'raw_hex':f'{v:048x}','oob_divider_reset':bool(f(36,1)),'oob_divider_gen2_select':bool(f(37,1)),'reset_ever_high':bool(f(38,1)),'gen2_select_ever_high':bool(f(39,1)),'reset_ever_low':bool(f(40,1)),'gen2_select_ever_low':bool(f(41,1)),'system_ms':f(48,32),'oob_max_count_per_ms':f(80,24),'oob_last_nonzero_count_per_ms':f(104,24),'oob_62mhz_windows':f(128,16),'oob_31mhz_windows':f(144,16),'oob_nonzero_windows':f(160,16),'oob_nonzero_reset_low_windows':f(176,16)}
def parse(s):
 if not re.search(r'^STATUS_LAYOUT=USER3_OOB192_V11\s*$',s,re.M):raise ValueError('Wrong layout')
 hz=re.search(r'^STATUS_JTAG_HZ=(\d+)\s*$',s,re.M)
 if not hz or not 0<int(hz.group(1))<=5000000:raise ValueError('JTAG rate missing/excessive')
 frames=[];invalid=[]
 for i,w in enumerate(re.findall(r'^STATUS_WORD=(-?\d+)\s*$',s,re.M)):
  try:frames.append(decode(int(w)))
  except ValueError as e:invalid.append({'index':i,'reason':str(e)})
 if len(frames)<3:raise ValueError('Fewer than3 valid OOB frames')
 return {'scope':'USER3 observer, source selected by hash-identified image (actual native OOB or known50MHz control). Nominal1ms windows; partial windows/outliers affect peaks;16bit counters saturate. First reset-low window has synchronizer startup qualification exception. No analog/PHY/completeCDC proof. USER2 frequency512 record remains separate.','jtag_hz':int(hz.group(1)),'frames':frames,'invalid_frames':invalid,'system_progress_observed':len({x['system_ms']for x in frames})>1}
if __name__=='__main__':
 b=Path(sys.argv[1]).read_bytes();s=b.decode('utf-16')if b[:2]in[b'\xff\xfe',b'\xfe\xff']else b.decode('utf-8',errors='replace');j=parse(s);Path(sys.argv[2]).write_text(json.dumps(j,indent=2));print(json.dumps(j,indent=2))
