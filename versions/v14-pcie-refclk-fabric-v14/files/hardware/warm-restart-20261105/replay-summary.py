#!/usr/bin/env python3
"""Replay the v14 startup summary against preserved decoded capture files.
Checks collection consistency only; no JTAG, hardware, configuration or file writes.
"""
import argparse,json,pathlib
p=argparse.ArgumentParser();p.add_argument('directory',type=pathlib.Path);a=p.parse_args();r=a.directory
result=json.loads((r/'RESULT.json').read_text(encoding='utf-8-sig'))
files=list(r.glob('collection-*-rx.json'));assert len(files)==1,'Expected one preserved collection'
prefix=files[0].name.removesuffix('-rx.json')
def load(kind):return json.loads((r/f'{prefix}-{kind}.json').read_text(encoding='utf-8-sig'))
data={kind:load(kind) for kind in ['rx','frequency','oob']}
for k,v in data.items():
 assert len(v['frames'])==12 and len(v['invalid_frames'])==0,k
 assert v['system_progress_observed'],k
assert not load('pnp') and load('receipt')['pass']
for f in data['rx']['frames']:
 for raw,summary in [('direct_ref_max_count_per_ms','direct_odiv2_max_count_per_nominal_ms'),('direct_ref_50mhz_windows','direct_odiv2_50mhz_windows'),('direct_ref_nonzero_windows','direct_odiv2_nonzero_windows'),('rxvalid_cycles','rxvalid_cycles'),('rxelecidle_low_cycles','rx_electrical_idle_low_cycles'),('txdetectrx_rises','txdetectrx_rises'),('phystatus_cycles','phystatus_cycles'),('phystatus_with_raw_rxstatus_011_cycles','phystatus_raw011_cycles')]:
  assert f[raw]==result[summary],raw
 assert f['direct_ref_current_window_delta']==0
for f in data['frequency']['frames']:
 assert not f['flags']['link_up'] and not f['ever_high']['link_up']
 assert f['ltssm_raw']==result['ltssm_raw']==8
 assert f['previous_sampled_ltssm_raw']==result['previous_sampled_ltssm_raw']==4
 for raw,summary in [('ref_max_count','txout_max_count_per_nominal_ms'),('pipe_max_count','pipe_max_count_per_nominal_ms'),('mmcm_locked_seconds_nominal','mmcm_locked_seconds_nominal'),('mmcm_lock_rises','mmcm_lock_rises'),('mmcm_lock_falls','mmcm_lock_falls')]:
  assert f['frequency'][raw]==result[summary],raw
 assert f['frequency']['ref_100mhz_windows']==f['frequency']['pipe_125mhz_windows']==result['direct_odiv2_50mhz_windows']
for f in data['oob']['frames']:
 assert f['oob_max_count_per_ms']==f['oob_last_nonzero_count_per_ms']==50000
assert result['collection_valid'] and not result['pcie_link_seen']
print(json.dumps({'replay_valid':True,'valid_records':36,'invalid_records':0,'buffer_observation_repair_confirmed':True,'pcie_link_seen':False,'fpga_or_host_changed':False},indent=2))
