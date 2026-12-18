from pathlib import Path
import json,re,sys
def decode(v):
 if not isinstance(v,int) or isinstance(v,bool) or not -(1<<255)<=v<(1<<256):raise ValueError('Invalid256bit word')
 v&=(1<<256)-1
 def f(o,n=1):return (v>>o)&((1<<n)-1)
 if f(0,32)!=0x4d435042 or f(32,8)!=25 or f(40,8)!=1:raise ValueError('Wrong selftest identity')
 if f(89,7):raise ValueError('Reserved status bits')
 r={'raw_hex':format(v,'064x'),'system_ms':f(48,32),'mmcm_lock':bool(f(80)),'cpll_lock':bool(f(81)),'tx_reset_done':bool(f(82)),'rx_reset_done':bool(f(83)),'finished':bool(f(84)),'ready':bool(f(85)),'forcing_error':bool(f(86)),'prbs_error_current':bool(f(87)),'lock_lost_during_test':bool(f(88)),'clean_cycles':f(96,32),'clean_errors':f(128,32),'injected_errors':f(160,32),'final_clean_errors':f(192,32),'total_test_cycles':f(224,32)}
 r['completed_window_pass']=r['finished'] and not r['lock_lost_during_test'] and r['clean_cycles']==1<<23 and r['clean_errors']==0 and r['injected_errors']>0 and r['final_clean_errors']==0 and r['total_test_cycles']==5*(1<<23)+1
 r['internal_prbs_pass']=all(r[k] for k in ['finished','ready','mmcm_lock','cpll_lock','tx_reset_done','rx_reset_done']) and not r['lock_lost_during_test'] and r['clean_cycles']==1<<23 and r['clean_errors']==0 and r['injected_errors']>0 and r['final_clean_errors']==0 and r['total_test_cycles']==5*(1<<23)+1
 return r
def parse(s):
 if not re.search(r'^STATUS_LAYOUT=USER1_PRBS_256_V25\s*$',s,re.M):raise ValueError('Wrong layout')
 hz=re.search(r'^STATUS_JTAG_HZ=(\d+)\s*$',s,re.M)
 if not hz or not 0<int(hz[1])<=5000000:raise ValueError('Invalid JTAG frequency')
 frames=[];bad=[]
 for i,v in enumerate(re.findall(r'^STATUS_WORD=(-?\d+)\s*$',s,re.M)):
  try:frames.append(decode(int(v)))
  except ValueError as e:bad.append({'index':i,'error':str(e)})
 if len(frames)<3:raise ValueError('Insufficient valid records')
 return {'scope':'Isolated local host-reference GTX_X0Y3 internal PCS-loopback PRBS test; original PCIe lane0 PCS only; not external link, analog integrity or system performance proof','frames':frames,'invalid_frames':bad,'system_progress_observed':len({x['system_ms'] for x in frames})>1,'all_records_internal_prbs_pass':all(x['internal_prbs_pass'] for x in frames)}
if __name__=='__main__':
 b=Path(sys.argv[1]).read_bytes();s=b.decode('utf-16') if b[:2] in [b'\xff\xfe',b'\xfe\xff'] else b.decode('utf-8',errors='replace');r=parse(s);Path(sys.argv[2]).write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='frames'}))
