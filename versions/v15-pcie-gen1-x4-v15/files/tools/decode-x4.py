from pathlib import Path
import sys,json,re
def decode(value):
 if not isinstance(value,int)or isinstance(value,bool)or not -(1<<255)<=value<(1<<256):raise ValueError('Not a256bit integer')
 value&=(1<<256)-1
 def f(start,width=1):return(value>>start)&((1<<width)-1)
 if f(0,32)!=0x4d435034 or f(32,8)!=15 or f(40,8)!=0x14:raise ValueError('Wrong USER1 Gen1x4v15 identity')
 if f(248,8)or f(103):raise ValueError('Reserved fields nonzero')
 lanes=[]
 for i in range(4):
  cur=f(104+8*i,8);hi=f(136+8*i,8);lo=f(168+8*i,8);context=f(216+8*i,8);valid=bool(context&128)
  lanes.append({'logical_lane':i,'gtx_site':'GTXE2_CHANNEL_X0Y'+str(3-i),'current_flags_raw':cur,'current_rxstatus_raw':cur>>5,'current_rx_electrical_idle':bool(cur&16),'rx_valid_ever':bool(hi&8),'rx_active_ever':bool(lo&16),'txdetectrx_ever':bool(hi&1),'phystatus_ever':bool(hi&4),'status_bitwise_ever_high':hi>>5,'status_bitwise_ever_low':lo>>5,'powerdown_current_raw':f(200+2*i,2),'qualified_detect_response_seen':bool(f(208+i)),'qualified_present_response_seen':bool(f(212+i)),'first_qualified_context_raw':context if valid else None,'first_qualified_rxstatus_raw':context&7 if valid else None,'first_qualified_powerdown_raw':(context>>5)&3 if valid else None,'first_qualified_phystatus':bool(context&8)if valid else None,'first_qualified_txdetectrx':bool(context&16)if valid else None,'cpll_lock':bool(f(89+i)),'tx_reset_done':bool(f(93+i)),'rx_reset_done':bool(f(97+i))})
 raw_width=f(82,2);phy_up=not bool(f(80))
 return {'raw_hex':format(value,'064x'),'version':15,'requested_generation':1,'requested_width':4,'system_ms':f(48,32),'physical_link_up_raw_observed':phy_up,'selected_link_rate_raw':f(81),'selected_link_width_raw':raw_width,'selected_link_width_when_phy_up':{0:1,1:2,2:4,3:8}[raw_width]if phy_up else None,'lane_reversal_mode_raw':f(84,2),'initial_link_width_raw':f(86,3),'perst_n':bool(f(101)),'mmcm_locked':bool(f(102)),'lanes':lanes}
def parse(text):
 if not re.search(r'^STATUS_LAYOUT=USER1_X4_256_V15\s*$',text,re.M):raise ValueError('Wrong layout marker')
 hz=re.search(r'^STATUS_JTAG_HZ=(\d+)\s*$',text,re.M)
 if not hz or not 0<int(hz.group(1))<=5000000:raise ValueError('Missing/excessive JTAG rate')
 frames=[];bad=[]
 for i,v in enumerate(re.findall(r'^STATUS_WORD=(-?\d+)\s*$',text,re.M)):
  try:frames.append(decode(int(v)))
  except ValueError as e:bad.append({'index':i,'error':str(e)})
 if len(frames)<3:raise ValueError('Fewer than3valid records')
 return {'scope':'Digital observation only. Per-lane sticky events at native PIPE speed; independent CDC fields not atomic. First qualified context coherent at source. Selected width only interpreted when raw PHY-up observed; use separate link/host evidence. No external analog, complete CDC or performance proof.','jtag_hz':int(hz.group(1)),'frames':frames,'invalid_frames':bad,'system_progress_observed':len({x['system_ms']for x in frames})>1}
if __name__=='__main__':
 b=Path(sys.argv[1]).read_bytes();text=b.decode('utf-16')if b[:2]in [b'\xff\xfe',b'\xfe\xff']else b.decode('utf-8',errors='replace');result=parse(text);Path(sys.argv[2]).write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'valid':len(result['frames']),'invalid':len(result['invalid_frames'])}))
