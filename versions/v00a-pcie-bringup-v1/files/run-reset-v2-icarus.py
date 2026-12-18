from pathlib import Path
import subprocess,json,hashlib,time,concurrent.futures
r=Path(__file__).resolve().parent;bin=Path('~/.apio/packages/oss-cad-suite/bin');vendor=Path('/mnt/c/AMDDesignTools/2025.2/Vivado/data/verilog/src')
def campaign(kind):
 top='tb_cdc_control' if kind=='cdc' else 'tb_tlp_control';files=[r/'tests'/(top+'.sv'),r/'tests'/('mcpu_cdc_boundary.v' if kind=='cdc' else 'mcpu_tlp_boundary.v'),r/'rtl/mcpu_axil_mailbox.v',r/'rtl/fabric_engine.v',r/'rtl/mcpu_reset_sync.v'];cmd=[str(bin/'iverilog'),'-g2012','-s',top]
 if kind=='cdc':files += [vendor/'unisims/FDPE.v',vendor/'glbl.v'];cmd += ['-s','glbl']
 exe=r/'artifacts'/('reset-v2-'+kind+'.vvp');cmd += ['-o',str(exe),*map(str,files)]
 with (r/'logs'/('reset-v2-'+kind+'-compile.log')).open('w') as f:subprocess.run(cmd,cwd=r,stdout=f,stderr=subprocess.STDOUT,check=True,timeout=60)
 bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
 for name,fixture in [('primary','fixtures.txt'),('context-safety','context-safety.mcpu.txt')]:
  start=time.monotonic();log=r/'logs'/('reset-v2-'+kind+'-'+name+'.log')
  with log.open('w') as f:
   try:z=subprocess.run([str(bin/'vvp'),str(exe),'+fixture=tests/'+fixture],cwd=r,stdout=f,stderr=subprocess.STDOUT,timeout=500);code=z.returncode
   except subprocess.TimeoutExpired:code='timeout'
  text=log.read_text();marker='ALL_CDC_CONTROL_PASS' if kind=='cdc' else 'ALL_TLP_CONTROL_SMOKE_PASS';passed=code==0 and marker in text
  assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in bindings.items())
  result=dict(scope='Reset-v2 digital RTL test; physical hard block excluded; no metastability/timing proof',kind=kind,returncode=code,passed=passed,seconds=time.monotonic()-start,files=bindings,fixture_sha256=hashlib.sha256((r/'tests'/fixture).read_bytes()).hexdigest(),summary=text[-1500:]);(r/'artifacts'/('RESET-V2-ICARUS-'+kind.upper()+'-'+name.upper()+'.json')).write_text(json.dumps(result,indent=2));print(kind,name,passed,text[-400:],flush=True)
  if not passed:raise RuntimeError(kind+' '+name+' failed')
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
 futures=[pool.submit(campaign,k) for k in ['tlp','cdc']]
 for f in futures:f.result()
