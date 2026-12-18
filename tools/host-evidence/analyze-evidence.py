#!/usr/bin/env python3
"""Replay read-only PCIe host/FPGA evidence. No hardware or host writes."""
from pathlib import Path
import argparse,datetime as dt,json,re
p=argparse.ArgumentParser();p.add_argument('directory',type=Path);a=p.parse_args();r=a.directory
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def props(d):return {v['KeyName']:v['Data'] for v in d['Properties']}
devices=load(r/'present-pci-devices.json');roots=[]
for d in devices:
 q=props(d)
 # PCI-to-PCI bridges directly below the ACPI root bus, including CPU ports
 # whose friendly name does not contain the phrase 'Root Port'.
 if q.get('DEVPKEY_PciDevice_BaseClass')==6 and q.get('DEVPKEY_PciDevice_SubClass')==4 and str(q.get('DEVPKEY_Device_Parent','')).startswith('ACPI\\PNP0A08'):
  children=q.get('DEVPKEY_Device_Children') or []
  if isinstance(children,str):children=[children]
  roots.append({'name':d['FriendlyName'],'id':d['InstanceId'],'location':q.get('DEVPKEY_Device_LocationInfo'),'paths':q.get('DEVPKEY_Device_LocationPaths'),'children':children,'child_count':len(children),'link_properties_available':any(q.get('DEVPKEY_PciDevice_'+k) is not None for k in ['CurrentLinkSpeed','CurrentLinkWidth','MaxLinkSpeed','MaxLinkWidth'])})
assert len(devices)==26 and len(roots)==7,(len(devices),len(roots))
assert not any('VEN_10EE' in d['InstanceId'].upper() for d in devices)
empty=[d for d in roots if d['child_count']==0];assert len(empty)==1 and 'DEV_7A38' in empty[0]['id']
assert not any(d['link_properties_available'] for d in roots)
slots=load(r/'smbios-type9-decoded.json')
for slot in slots:
 b=bytes.fromhex(slot['FormattedBytesHex'].replace('-',' '));assert b[0]==9 and len(b)==b[1]
 assert slot['Bus']==b[15] and slot['Device']==b[16]>>3 and slot['Function']==b[16]&7
 assert slot['SegmentGroup']==int.from_bytes(b[13:15],'little')
receipt=load(r/'COLLECTION-RECEIPT.json');assert all(x['QuerySucceeded'] for x in receipt['EventLogs'])
assert receipt['EventLogs'][0]['Examined']==306 and receipt['EventLogs'][0]['Matched']==0
pnpevents=[]
for f in r.glob('Microsoft-Windows-Kernel-PnP_*.json'):
 j=load(f);pnpevents+=j if isinstance(j,list) else [j]
assert len(pnpevents)==17 and not any('VEN_10EE' in e['Xml'].upper() for e in pnpevents)
scopes={}
for label in ['startup','current-baseline']:
 d=r/'fpga'/label
 rxfiles=list(d.glob('collection-*-rx.json'));assert len(rxfiles)==1
 prefix=rxfiles[0].name.removesuffix('-rx.json')
 data={k:load(d/f'{prefix}-{k}.json') for k in ['rx','frequency','oob']}
 for k,j in data.items():assert len(j['frames'])==12 and not j['invalid_frames'] and j['system_progress_observed'],(label,k)
 assert load(d/f'{prefix}-receipt.json')['pass'] and not load(d/f'{prefix}-pnp.json')
 scopes[label]={'data':data,'boot':load(d/f'{prefix}-boot.json'),'prefix':prefix}
assert scopes['startup']['boot']==scopes['current-baseline']['boot']
ignore={'raw_hex','system_ms','time_since_observed_progress_ms_mod32'}
for kind in ['rx','frequency','oob']:
 old=scopes['startup']['data'][kind]['frames'][0]
 for f in scopes['current-baseline']['data'][kind]['frames']:
  assert {k:v for k,v in f.items() if k not in ignore}=={k:v for k,v in old.items() if k not in ignore},kind
rx=scopes['current-baseline']['data']['rx']['frames'][0];fq=scopes['current-baseline']['data']['frequency']['frames'][0]
assert rx['rxvalid_cycles']==rx['rxelecidle_low_cycles']==0 and fq['ltssm_raw']==8 and fq['previous_sampled_ltssm_raw']==4
out={'analysis_pass':True,'pass_scope':'Preserved data consistency and decoded state interpretation, not PCIe success','present_pci_devices':len(devices),'root_bus_pci_bridges':roots,'root_bridge_count':len(roots),'original_collector_name_matched_root_count':receipt['RootPortCount'],'original_name_filter_missed_cpu_bridges':2,'empty_bridge_is_fpga_slot_proven':False,'root_live_link_properties_available':False,'system_events_examined':306,'matching_system_pci_whea_events':0,'pnp_events_examined':len(pnpevents),'pnp_events_identifying_xilinx':0,'smbios_type9_records':len(slots),'smbios_physical_slot_mapping_trusted':False,'fresh_fpga_valid_records':36,'fresh_fpga_invalid_records':0,'same_windows_boot':True,'retained_event_history_unchanged':True,'current_rxvalid_cycles':0,'current_rx_electrical_idle_low_cycles':0,'ltssm_raw':8,'ltssm_amd_definition':'Polling Compliance, Send_Pattern','previous_sampled_ltssm_raw':4,'previous_amd_definition':'Polling Active','interpretation_scope':'Stable sampled states, not a complete or cycle-accurate transition trace','direct_odiv2_qualified_windows':rx['direct_ref_50mhz_windows'],'nominal_mmcm_locked_seconds':fq['frequency']['mmcm_locked_seconds_nominal'],'hardware_programmed':False,'host_restarted':False,'spi_written':False,'settings_changed':False}
print(json.dumps(out,indent=2))
