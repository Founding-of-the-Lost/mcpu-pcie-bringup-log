from pathlib import Path
import json,re,sys
PINS=[['H6','H5'],['K6','K5'],['D6','D5'],['F6','F5']]
def gray_to_bin(v):
 result=v
 while v:
  v>>=1;result^=v
 return result

def parse(text):
 hz=re.search(r'^STATUS_JTAG_HZ=(\d+)',text,re.M)
 if not hz or not 0<int(hz.group(1))<=5000000:raise ValueError('Missing or excessive JTAG frequency')
 frames=[];invalid=[]
 for value in re.findall(r'^STATUS_WORD=(-?\d+)\s*$',text,re.M):
  value=int(value)
  if not -(1<<95)<=value<(1<<96):raise ValueError('Value exceeds96bits')
  value&=(1<<96)-1
  if value&0xffffffff!=0x4d435243:invalid.append(hex(value));continue
  if value>>72&255!=1 or value>>80!=0:raise ValueError('Version or padding mismatch')
  grays=[value>>(32+8*i)&255 for i in range(4)]
  frames.append({'raw_hex':f'{value:024x}','reference_gray_bytes':grays,'reference_binary_bytes':[gray_to_bin(v) for v in grays],'system_byte':value>>64&255})
 if len(frames)<3:raise ValueError('Too few valid frames')
 syssteps=sum((b['system_byte']-a['system_byte'])%256 for a,b in zip(frames,frames[1:]))
 if syssteps==0:raise ValueError('No system heartbeat')
 channels=[]
 for i,pins in enumerate(PINS):
  vals=[f['reference_binary_bytes'][i] for f in frames];steps=sum((b-a)%256 for a,b in zip(vals,vals[1:]));channels.append({'index':i,'pins':pins,'progress_observed':len(set(vals))>1,'values':vals,'nominal_mhz_estimate_from_progress':50*steps/syssteps,'estimate_limit':'Coarse heartbeat ratio only; assumes no whole counter-byte wraps between samples and nominal50MHz system clock; not precision frequency measurement'})
 return {'scope':'Temporary input-only clock scan; does not prove board trace source or PCIe link','jtag_hz':int(hz.group(1)),'frames':frames,'invalid_frames':invalid,'system_progress_steps':syssteps,'channels':channels}
if __name__=='__main__':
 b=Path(sys.argv[1]).read_bytes();t=b.decode('utf-16') if b[:2] in [b'\xff\xfe',b'\xfe\xff'] else b.decode('utf-8');result=parse(t);Path(sys.argv[2]).write_text(json.dumps(result,indent=2));print(json.dumps({k:v for k,v in result.items() if k!='frames'},indent=2))
