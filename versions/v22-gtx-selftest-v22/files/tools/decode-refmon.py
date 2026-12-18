from pathlib import Path
import json,re,sys
def decode(v):
 if not isinstance(v,int) or isinstance(v,bool) or not -(1<<255)<=v<(1<<256):raise ValueError('Invalid256bit word')
 v&=(1<<256)-1
 def f(o,n=1):return (v>>o)&((1<<n)-1)
 if f(0,32)!=0x4d435043 or f(32,8)!=20 or f(40,8)!=100 or f(242,14):raise ValueError('Wrong reference-monitor identity/reserved fields')
 return {'raw_hex':format(v,'064x'),'system_ms':f(48,32),'ref_last_count_per_nominal_ms':f(80,32),'ref_max_count_per_nominal_ms':f(112,32),'ref_near_100mhz_windows':f(144,32),'usr_last_count_per_nominal_ms':f(176,32),'usr_max_count_per_nominal_ms':f(208,32),'reference_progress_ever':bool(f(240)),'user_progress_ever':bool(f(241)),'last_reference_mhz_nominal':f(80,32)/1000.0,'last_user_mhz_nominal':f(176,32)/1000.0}
def parse(s):
 if not re.search(r'^STATUS_LAYOUT=USER2_REFMON_256_V20\s*$',s,re.M):raise ValueError('Wrong layout')
 hz=re.search(r'^STATUS_JTAG_HZ=(\d+)\s*$',s,re.M)
 if not hz or not 0<int(hz[1])<=5000000:raise ValueError('Invalid JTAG frequency')
 frames=[];bad=[]
 for i,v in enumerate(re.findall(r'^STATUS_WORD=(-?\d+)\s*$',s,re.M)):
  try:frames.append(decode(int(v)))
  except ValueError as e:bad.append({'index':i,'error':str(e)})
 if len(frames)<3:raise ValueError('Insufficient valid records')
 return {'scope':'On-chip frequency ratios relative to nominal50MHz system clock; Gray CDC with partial-window uncertainty, not calibrated frequency, clock jitter, external signaling or PCIe proof','frames':frames,'invalid_frames':bad,'system_progress_observed':len({f['system_ms'] for f in frames})>1,'reference_near_100mhz_in_all_frames':all(95000<=f['ref_last_count_per_nominal_ms']<=105000 for f in frames)}
if __name__=='__main__':
 b=Path(sys.argv[1]).read_bytes();s=b.decode('utf-16') if b[:2] in [b'\xff\xfe',b'\xfe\xff'] else b.decode('utf-8',errors='replace');r=parse(s);Path(sys.argv[2]).write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='frames'}))
