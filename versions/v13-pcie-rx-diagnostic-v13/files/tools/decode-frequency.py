from pathlib import Path
import importlib.util,json,re,sys
spec=importlib.util.spec_from_file_location('base_history',Path(__file__).with_name('decode-history.py'));base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
MAGIC=0x4d435046
FIELDS={'ref_max_count':(256,24),'ref_last_nonzero_count':(280,24),'ref_100mhz_windows':(304,16),'ref_125mhz_windows':(320,16),'pipe_max_count':(336,24),'pipe_last_nonzero_count':(360,24),'pipe_125mhz_windows':(384,16),'mmcm_locked_sys_cycles':(400,32),'mmcm_lock_rises':(432,16),'mmcm_lock_falls':(448,16),'first_mmcm_loss_ms':(464,32),'ref_nonzero_windows':(496,16)}
def decode(v):
 if not isinstance(v,int)or isinstance(v,bool)or not -(1<<511)<=v<(1<<512):raise ValueError('Not a512-bit value')
 v&=(1<<512)-1
 if v&0xffffffff!=MAGIC or(v>>32)&255!=10:raise ValueError('Wrong frequency identity/version')
 lower=(v&((1<<256)-1)&~((1<<40)-1))|(8<<32)|0x4d435048
 f=base.decode(lower);f['raw_hex']=f'{v:0128x}';f['frequency']={n:(v>>s)&((1<<w)-1)for n,(s,w)in FIELDS.items()};x=f['frequency'];x['mmcm_locked_seconds_nominal']=x['mmcm_locked_sys_cycles']/50000000;x['first_mmcm_loss_ms']=x['first_mmcm_loss_ms']if x['mmcm_lock_falls']else None;return f
def parse(s):
 if not re.search(r'^STATUS_LAYOUT=FREQUENCY512_V10\s*$',s,re.M):raise ValueError('Wrong or missing frequency layout')
 hz=re.search(r'^STATUS_JTAG_HZ=(\d+)\s*$',s,re.M)
 if not hz or not 0<int(hz.group(1))<=5000000:raise ValueError('Missing or excessive JTAG frequency')
 frames=[];invalid=[]
 for i,w in enumerate(re.findall(r'^STATUS_WORD=(-?\d+)\s*$',s,re.M)):
  try:frames.append(decode(int(w)))
  except ValueError as e:invalid.append({'index':i,'reason':str(e)})
 if len(frames)<3:raise ValueError('Fewer than3 valid frequency frames')
 return {'scope':'Observer only. Full counter deltas per nominal1ms; partial windows/outliers affect peaks. PIPE clock is TX/RXUSRCLK branch, not every MMCM output. Bin counts are independent aggregates.16-bit counts saturate; locked32bit cycles saturate~85.9s. No full CDC/skew/analog signoff or performance proof.','jtag_hz':int(hz.group(1)),'frames':frames,'invalid_frames':invalid,'system_progress_observed':len({f['system_ms']for f in frames})>1,'txout_progress_observed':len({f['txout_gray']for f in frames})>1}
if __name__=='__main__':
 b=Path(sys.argv[1]).read_bytes();s=b.decode('utf-16')if b[:2]in[b'\xff\xfe',b'\xfe\xff']else b.decode('utf-8',errors='replace');j=parse(s);Path(sys.argv[2]).write_text(json.dumps(j,indent=2));print(json.dumps(j,indent=2))
