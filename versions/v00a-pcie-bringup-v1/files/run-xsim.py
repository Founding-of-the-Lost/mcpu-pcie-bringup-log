from pathlib import Path
import subprocess,re,json,hashlib
s=Path(__file__).resolve().parent;b=Path(r'C:\AMDDesignTools\2025.2\Vivado\bin');results=[]
inputs={str(p.relative_to(s)):hashlib.sha256(p.read_bytes()).hexdigest() for sub in ['rtl','tests'] for p in (s/sub).iterdir() if p.is_file()}
for name,fixture in [('protocol',None),('engine-primary','fixtures.txt'),('engine-context-safety','context-safety.mcpu.txt')]:
 top='tb_mailbox_protocol' if fixture is None else 'tb_mailbox_engine';w=s/'xsim'/name;w.mkdir(parents=True,exist_ok=True)
 if fixture:
  (w/'fixture-name.txt').write_text(fixture);(w/fixture).write_bytes((s/'tests'/fixture).read_bytes())
 args=['--sv','-i',str(s/'tests'),str(s/'rtl/mcpu_axil_mailbox.v'),str(s/'tests'/f'{top}.sv')]
 if fixture:args.append(str(s/'rtl/fabric_engine.v'))
 commands=[('xvlog',args),('xelab',['--timescale','1ns/1ps',top,'-s','snapshot']),('xsim',['snapshot','-runall'])];codes={}
 for tool,args in commands:
  p=subprocess.Popen([str(b/(tool+'.bat')),*args],cwd=w,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
  try:t,_=p.communicate(timeout=1800 if tool=='xsim' else 300)
  except subprocess.TimeoutExpired:
   subprocess.run(['taskkill.exe','/PID',str(p.pid),'/T','/F'],capture_output=True);t,_=p.communicate();raise RuntimeError(name+' owned-process timeout')
  (s/'logs'/f'xsim-{name}-{tool}.log').write_text(t);codes[tool]=p.returncode
  assert p.returncode==0 and not re.search(r'^\s*(Fatal|FATAL|ERROR|Error):',t,re.M),(name,tool,t[-1800:])
  if tool=='xsim':assert re.search(r'^ALL_MAILBOX_.*PASS\b',t,re.M),(name,t[-1800:])
  assert all(hashlib.sha256((s/n).read_bytes()).hexdigest()==h for n,h in inputs.items())
 results.append(dict(name=name,native_returncodes=codes));print('XSIM_MAILBOX_PASS',name,flush=True)
(s/'artifacts/XSIM-CHECKS.json').write_text(json.dumps(dict(scope='Native RTL simulation only; no PCIe link/CDC/physical acceptance',files=inputs,results=results),indent=2))
