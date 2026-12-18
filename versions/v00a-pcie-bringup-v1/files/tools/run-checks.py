from pathlib import Path
import subprocess,json,hashlib,time
r=Path(__file__).resolve().parent;bin='~/.apio/packages/oss-cad-suite/bin/'
results=[]
for name,fixture in [('protocol',None),('engine-primary','fixtures.txt'),('engine-context-safety','context-safety.mcpu.txt')]:
 top='tb_mailbox_protocol' if fixture is None else 'tb_mailbox_engine';out=r/'artifacts'/('sim-'+name)
 args=[bin+'iverilog','-g2012','-I',str(r/'tests'),'-s',top,'-o',str(out),str(r/'rtl/mcpu_axil_mailbox.v'),str(r/'tests'/f'{top}.sv')]
 if fixture:args.append(str(r/'rtl/fabric_engine.v'))
 start=time.monotonic()
 with (r/'logs'/f'{name}.log').open('w') as f:
  subprocess.run(args,stdout=f,stderr=subprocess.STDOUT,check=True,timeout=180)
  cmd=[bin+'vvp',str(out)]+(['+fixture='+str(r/'tests'/fixture)] if fixture else [])
  run=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,timeout=600)
 text=(r/'logs'/f'{name}.log').read_text();assert run.returncode==0 and 'ALL_MAILBOX_' in text and 'PASS' in text and 'FATAL' not in text,(name,text[-1000:])
 results.append(dict(name=name,seconds=time.monotonic()-start,log_sha256=hashlib.sha256((r/'logs'/f'{name}.log').read_bytes()).hexdigest()))
 print(name,'PASS',flush=True)
(r/'artifacts/ICARUS-CHECKS.json').write_text(json.dumps(dict(scope='AXI-Lite adapter and real MCPU RTL simulation; no PCIe PHY, CDC or physical acceptance',results=results,files={str(p.relative_to(r)):hashlib.sha256(p.read_bytes()).hexdigest() for sub in ['rtl','tests'] for p in (r/sub).iterdir() if p.is_file()}),indent=2))
