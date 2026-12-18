from pathlib import Path
import json,time,hashlib,subprocess,copy
r=Path('/opt/mcpu-pcie-mcpu-gen1-x1-v1');receipt=r/'artifacts/ENDPOINT-HYBRID-SYNTHESIS.json';start=time.monotonic()
while not receipt.exists():
 if time.monotonic()-start>1300:raise SystemExit('Synthesis receipt timeout')
 time.sleep(5)
assert json.loads(receipt.read_text())['returncode']==0,'Synthesis failed'
p=r/'artifacts/endpoint-hybrid-mapped.json';j=json.loads(p.read_text());m=j['modules']['mcpu_pcie_endpoint']
removed=[]
for n in list(m['cells']):
 if m['cells'][n]['type'] in ('$scopeinfo','$print'):removed.append({'cell':n,'type':m['cells'][n]['type']});del m['cells'][n]
pcie=[c for c in m['cells'].values() if c['type']=='PCIE_2_1'];assert len(pcie)==1
params=pcie[0]['parameters'];assert int(params['LINK_CAP_MAX_LINK_SPEED'],2)==1,'Not genuine Gen1'
assert int(params['LINK_CAP_MAX_LINK_WIDTH'],2)==1,'Not x1'
# Fixed PIPE buffer must take clk125, with no dynamic mux remaining.
assert not any(c['type']=='BUFGCTRL' for c in m['cells'].values()),'Unexpected dynamic clock mux'
netbits=lambda n:tuple(m['netnames'][n]['bits'])
assert any(c['type']=='BUFG' and tuple(c['connections']['I'])==netbits('clk125_clk') and tuple(c['connections']['O'])==netbits('pclk_clk') for c in m['cells'].values()),'Fixed PIPE125 topology missing'
out=r/'artifacts/endpoint-pack-input.json';out.write_text(json.dumps(j))
(r/'artifacts/GEN1-SYNTHESIS-AUDIT.json').write_text(json.dumps({'native_max_speed':1,'native_width':1,'fixed_pipe_buffer_input':'clk125_clk','fixed_pipe_buffer_output':'pclk_clk','dynamic_bufgctrl_absent':True,'nonhardware_cells_removed':removed,'input_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'scope':'Structural audit, not physical or functional acceptance'},indent=2))
binary='~/.apio/packages/openxc7/bin/nextpnr-xilinx';d=r/'routes/seed-1';d.mkdir(parents=True,exist_ok=True);common=[binary,'--chipdb','/opt/mcpu-build/xc7k325tffg676.bin','--seed','1'];record={'scope':'Gen1 x1 fixed PIPE125 implementation experiment; MCPU50 retained','stages':{}}
stages=[('place',common+['--json',str(out),'--xdc',str(r/'tests/board-family-lane0-reference.xdc'),'--pre-place',str(r/'tools/clock-constraints.py'),'--freq','125','--no-route','--write',str(d/'placed.json')]),('clock_half',['python3','/opt/mcpu-pcie-bringup-v1/tools/fix-clock-buffer-half.py',str(d/'placed.json'),str(d/'fixed.json')]),('route',common+['--json',str(d/'fixed.json'),'--no-pack','--no-place','--pre-route',str(r/'tools/clock-constraints.py'),'--write',str(d/'routed.json'),'--report',str(d/'timing.json'),'--fasm',str(d/'endpoint.fasm')])]
for name,args in stages:
 t=time.monotonic()
 with (d/(name+'.log')).open('w') as f:
  try:code=subprocess.run(args,stdout=f,stderr=subprocess.STDOUT,timeout=1800).returncode
  except subprocess.TimeoutExpired:code=None
 record['stages'][name]={'returncode':code,'seconds':time.monotonic()-t};(d/'RESULT.json').write_text(json.dumps(record,indent=2))
 if code!=0:break
if (d/'timing.json').exists():
 checker=Path('/opt/mcpu-pcie-mcpu-x1-v1/tools/check-routed-timing.py').read_text().replace('"pclk_clk":250.0','"pclk_clk":125.0');(r/'tools/check-routed-timing.py').write_text(checker)
 p=subprocess.run(['python3',str(r/'tools/check-routed-timing.py'),str(d/'timing.json')],capture_output=True,text=True);record['minimum_timing_gate']={'returncode':p.returncode,'output':p.stdout};record['fmax']=json.loads((d/'timing.json').read_text()).get('fmax',{})
(d/'RESULT.json').write_text(json.dumps(record,indent=2));print(json.dumps(record),flush=True)
