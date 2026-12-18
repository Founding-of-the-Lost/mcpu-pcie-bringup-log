from pathlib import Path
import subprocess,re,json,hashlib
s=Path(__file__).resolve().parent;b=Path('C:/AMDDesignTools/2025.2/Vivado/bin');vendor=Path('C:/AMDDesignTools/2025.2/Vivado/data/verilog/src')
cases=[('reset-sync','tb_reset_sync',[s/'tests/tb_reset_sync.sv',s/'rtl/mcpu_reset_sync.v'],None,'ALL_RESET_SYNC_PASS')]
base=[s/'tests/tb_cdc_nonharmonic.sv',s/'tests/mcpu_cdc_boundary.v',s/'rtl/mcpu_axil_mailbox.v',s/'rtl/fabric_engine.v',s/'rtl/mcpu_reset_sync.v',vendor/'unisims/FDPE.v',vendor/'glbl.v']
for name,fixture in [('primary','fixtures.txt'),('context-safety','context-safety.mcpu.txt')]:cases.append(('cdc-nonharmonic-'+name,'tb_cdc_control',base,fixture,'ALL_CDC_CONTROL_PASS'))
for name,top,files,fixture,marker in cases:
 w=s/'xsim'/name;w.mkdir(parents=True,exist_ok=True);bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
 if fixture:(w/'fixture-name.txt').write_text(fixture);(w/fixture).write_bytes((s/'tests'/fixture).read_bytes());bindings[str(s/'tests'/fixture)]=hashlib.sha256((s/'tests'/fixture).read_bytes()).hexdigest()
 tops=[top,'glbl'] if fixture else [top]
 for tool,args in [('xvlog',['--sv',*map(str,files)]),('xelab',['--timescale','1ns/1ps',*tops,'-s','snapshot']),('xsim',['snapshot','-runall'])]:
  p=subprocess.Popen([str(b/(tool+'.bat')),*args],cwd=w,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
  try:text,_=p.communicate(timeout=300)
  except subprocess.TimeoutExpired:
   subprocess.run(['taskkill.exe','/PID',str(p.pid),'/T','/F'],capture_output=True);text,_=p.communicate();(s/'logs'/(name+'-'+tool+'.log')).write_text(text);raise RuntimeError(name+' timeout')
  (s/'logs'/(name+'-'+tool+'.log')).write_text(text);assert p.returncode==0 and not re.search(r'^\s*(Fatal|FATAL|ERROR|Error):',text,re.M),(name,tool,text[-1500:])
  if tool=='xsim':assert marker in text,(name,text[-2000:])
 assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in bindings.items())
 (s/'artifacts'/('XSIM-'+name.upper()+'.json')).write_text(json.dumps(dict(scope='Digital reset/CDC simulation; no metastability or physical link/timing proof',files=bindings,passed=True,summary=re.search(marker+r'[^\r\n]*',text).group(0)),indent=2));print('NATIVE_PASS',name,flush=True)
