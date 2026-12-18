from pathlib import Path
import subprocess,json,hashlib
r=Path(__file__).resolve().parent;binary='~/.apio/packages/oss-cad-suite/bin/';source=(r/'rtl/mcpu_axil_mailbox.v').read_text();d=r/'tests/mutants';d.mkdir(exist_ok=True)
cases=[('wrong-ack',"&&wd==seq",''),('live-result',"result[(s_araddr-12'h100)*8+:32]","({16'd0,engine_snapshot}>>((s_araddr-12'h100)*8))"),('ignored-strobes','if(strobe[k])',"if(1'b1)"),('live-write-data','wd<=s_wdata;',"wd<=32'hbad00000;"),('drop-quarantine','busy<=busy&&!engine_done;discard<=busy&&!engine_done;','busy<=0;discard<=0;')]
results=[]
for name,old,new in cases:
 assert source.count(old)==1,(name,source.count(old));p=d/(name+'.v');p.write_text(source.replace(old,new));exe=d/name
 subprocess.run([binary+'iverilog','-g2012','-I',str(r/'tests'),'-s','tb_mailbox_protocol','-o',str(exe),str(p),str(r/'tests/tb_mailbox_protocol.sv')],check=True,capture_output=True,timeout=60)
 out=subprocess.run([binary+'vvp',str(exe)],capture_output=True,text=True,timeout=30);assert out.returncode!=0 and 'FATAL' in out.stdout and 'watchdog' not in out.stdout,(name,out.stdout)
 (r/'logs'/('mutant-'+name+'.log')).write_text(out.stdout+out.stderr);results.append(dict(name=name,detected=True,returncode=out.returncode,source_sha256=hashlib.sha256(p.read_bytes()).hexdigest()));print(name,'DETECTED',flush=True)
(r/'artifacts/NEGATIVE-CHECKS.json').write_text(json.dumps(results,indent=2))
