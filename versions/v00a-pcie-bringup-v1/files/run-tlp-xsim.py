from pathlib import Path
import subprocess,re,json,hashlib
s=Path(__file__).resolve().parent;b=Path(r'C:\AMDDesignTools\2025.2\Vivado\bin');results=[]
inputs={str(p.relative_to(s)):hashlib.sha256(p.read_bytes()).hexdigest() for sub in ['rtl','tests'] for p in (s/sub).iterdir() if p.is_file()}
import os
fixture=os.environ.get('MCPU_TLP_FIXTURE','fixtures.txt');name='tlp-'+('primary' if fixture=='fixtures.txt' else 'context-safety');w=s/'xsim'/name;w.mkdir(parents=True,exist_ok=True)
(w/'fixture-name.txt').write_text(fixture);(w/fixture).write_bytes((s/'tests'/fixture).read_bytes())
commands=[('xvlog',['--sv',str(s/'tests/mcpu_tlp_boundary.v'),str(s/'tests/tb_tlp_control.sv'),str(s/'rtl/mcpu_axil_mailbox.v'),str(s/'rtl/fabric_engine.v'),str(s/'rtl/mcpu_reset_sync.v')]),('xelab',['--timescale','1ns/1ps','tb_tlp_control','-s','snapshot']),('xsim',['snapshot','-runall'])]
for tool,args in commands:
 p=subprocess.Popen([str(b/(tool+'.bat')),*args],cwd=w,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
 try:t,_=p.communicate(timeout=300)
 except subprocess.TimeoutExpired:
  subprocess.run(['taskkill.exe','/PID',str(p.pid),'/T','/F'],capture_output=True);t,_=p.communicate();(s/'logs'/f'xsim-{name}-{tool}.log').write_text(t);raise RuntimeError(name+' owned-process timeout')
 (s/'logs'/f'xsim-{name}-{tool}.log').write_text(t);print(tool,p.returncode,t[-2000:],flush=True)
 assert p.returncode==0 and not re.search(r'^\s*(Fatal|FATAL|ERROR|Error):',t,re.M)
 if tool=='xsim':assert 'ALL_TLP_CONTROL_SMOKE_PASS' in t

files={str(x.relative_to(s)):hashlib.sha256(x.read_bytes()).hexdigest() for x in [s/'tests/mcpu_tlp_boundary.v',s/'tests/tb_tlp_control.sv',s/'tests'/fixture,s/'rtl/mcpu_axil_mailbox.v',s/'rtl/fabric_engine.v',s/'rtl/mcpu_reset_sync.v']}
(s/'artifacts'/('XSIM-'+name.upper()+'.json')).write_text(json.dumps(dict(scope='RTL TLP boundary, no PHY/link/CDC or physical validation',pass_marker=re.search(r'ALL_TLP_CONTROL_SMOKE_PASS[^\r\n]*',t).group(0),files=files),indent=2))
