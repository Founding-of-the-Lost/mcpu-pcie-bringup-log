from pathlib import Path
import json,re,sys
MAGIC=0x4d435048
FLAG_NAMES=['perst_n','mmcm_locked','cpll_locked','link_up','mmcm_reset','gt_tx_reset','txpd0','txpd1','tx_user_ready','tx_reset_done','rx_idle','cpll_power_down','cpll_reset','user_reset','reserved_zero','rx_reset_done']
def gray_decode(g):
 n=0
 while g:n^=g;g>>=1
 return n
def decode(value):
 if not isinstance(value,int) or isinstance(value,bool) or not -(1<<255)<=value<(1<<256):raise ValueError('Not a 256-bit value')
 value&=(1<<256)-1
 def field(start,width):return value>>start&((1<<width)-1)
 if field(0,32)!=MAGIC:raise ValueError('Wrong history magic')
 if field(32,8)!=8:raise ValueError('Unsupported history version')
 if field(255,1) or field(54,1) or field(70,1):raise ValueError('Nonzero reserved field')
 flags=field(40,16);hi=field(56,16);lo=field(72,16);ms=field(88,32);gray=field(120,24)
 progress=bool(field(252,1));mmcm=bool(field(253,1));cpll=bool(field(254,1))
 return {'raw_hex':f'{value:064x}','flags':{n:bool(flags>>i&1)for i,n in enumerate(FLAG_NAMES)},'ever_high':{n:bool(hi>>i&1)for i,n in enumerate(FLAG_NAMES)},'ever_low':{n:bool(lo>>i&1)for i,n in enumerate(FLAG_NAMES)},'system_ms':ms,'txout_gray':gray,'txout_count_mod_24':gray_decode(gray),'progress_seen':progress,'last_progress_ms':field(144,32)if progress else None,'time_since_observed_progress_ms_mod32':((ms-field(144,32))&0xffffffff)if progress else None,'mmcm_ever_locked':mmcm,'first_mmcm_lock_ms':field(176,32)if mmcm else None,'cpll_ever_locked':cpll,'first_cpll_lock_ms':field(208,32)if cpll else None,'ltssm_raw':field(240,6),'previous_sampled_ltssm_raw':field(246,6)}
def parse(text):
 if not re.search(r'^STATUS_LAYOUT=HISTORY256_V8\s*$',text,re.M):raise ValueError('Wrong history layout marker')
 hz=re.search(r'^STATUS_JTAG_HZ=(\d+)\s*$',text,re.M)
 if not hz or not 0<int(hz.group(1))<=5000000:raise ValueError('Missing or excessive JTAG frequency')
 frames=[];invalid=[]
 for i,word in enumerate(re.findall(r'^STATUS_WORD=(-?\d+)\s*$',text,re.M)):
  try:frames.append(decode(int(word)))
  except ValueError as e:invalid.append({'index':i,'reason':str(e)})
 if len(frames)<3:raise ValueError('Fewer than 3 valid history frames')
 return {'scope':'Read-only startup history; timestamp resolution 1ms at nominal 50MHz, wraps after 2^32ms. Sampled flags/LTSSM can miss short pulses or mix transitions; not cycle-accurate or analog/PCIe/performance proof. Full Gray counter is synchronized, but physical CDC/skew signoff is not supplied by simulation.','jtag_hz':int(hz.group(1)),'frames':frames,'invalid_frames':invalid,'system_progress_observed':len({f['system_ms']for f in frames})>1,'txout_progress_observed':len({f['txout_gray']for f in frames})>1}
if __name__=='__main__':
 b=Path(sys.argv[1]).read_bytes();text=b.decode('utf-16')if b[:2]in[b'\xff\xfe',b'\xfe\xff']else b.decode('utf-8',errors='replace');result=parse(text);Path(sys.argv[2]).write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
