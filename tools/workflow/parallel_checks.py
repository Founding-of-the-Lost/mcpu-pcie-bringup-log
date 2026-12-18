"""Parallel, isolated Icarus regression runner. Cached results are NOT fresh acceptance."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import argparse,hashlib,json,os,re,shutil,subprocess,time

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def passed(code,text):
 return code==0 and bool(re.search(r'^ALL_[A-Z0-9_]*PASS\b',text,re.M)) and not re.search(r'^\s*(?:FATAL|Fatal|ERROR|Error):',text,re.M)
def inputs(root,name):
 paths=[p for p in (root/'rtl').iterdir() if p.is_file()]+[p for p in (root/'tests').iterdir() if p.is_file() and not p.name.startswith('tb_')]+[root/'tests'/('tb_'+name+'.sv')]
 return {str(p.relative_to(root)):digest(p) for p in sorted(paths)}
def tool_identity(tools):
 package=tools.parent
 paths=[tools/x for x in ["iverilog","vvp"]]
 paths += [package/"libexec"/x for x in ["iverilog","ivl","vvp"]]
 paths += list((package/"lib/ivl").rglob("*"))
 paths += list((package/"lib").glob("*.so*"))
 return {str(p.relative_to(package)):digest(p) for p in sorted(set(paths)) if p.is_file()}
def run_one(root,cache,tools,name,timeout,fresh,identity=None):
 started=time.monotonic();manifest=inputs(root,name)
 spec=dict(files=manifest,tools=identity if identity is not None else tool_identity(tools),runner=digest(Path(__file__)),top='tb_'+name,flags=['-g2012'])
 key=hashlib.sha256(json.dumps(spec,sort_keys=True).encode()).hexdigest();d=cache/key;receipt=d/'result.json'
 if receipt.exists() and not fresh:
  data=json.loads(receipt.read_text());log=d/'run.log'
  if data.get('key')==key and log.exists() and digest(log)==data.get('log_sha256') and passed(data.get('returncode'),log.read_text()):
   return dict(name=name,key=key,status='REUSED_NOT_FRESH',seconds=time.monotonic()-started)
 d.mkdir(parents=True,exist_ok=True)
 lock=d/'RUNNING.lock'
 fd=os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY);os.close(fd)
 try:
  receipt.unlink(missing_ok=True)
  for rel in manifest:
   target=d/rel;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(root/rel,target)
  assert inputs(d,name)==manifest,'Snapshot mismatch'
  rtl=sorted(str(p) for p in (d/'rtl').glob('*.v'))
  cmd=[str(tools/'iverilog'),'-g2012','-s','tb_'+name,'-o',str(d/'sim'),*rtl,str(d/'tests'/('tb_'+name+'.sv'))]
  p=subprocess.run(cmd,capture_output=True,text=True,timeout=timeout)
  (d/'compile.log').write_text(p.stdout+p.stderr)
  assert p.returncode==0,'compile failed: '+str(d/'compile.log')
  p=subprocess.run([str(tools/'vvp'),str(d/'sim')],cwd=d/'tests',capture_output=True,text=True,timeout=timeout)
  text=p.stdout+p.stderr;(d/'run.log').write_text(text)
  assert passed(p.returncode,text),'simulation did not pass: '+str(d/'run.log')
  assert inputs(root,name)==manifest,'Source changed during run; no receipt accepted'
  data=dict(key=key,name=name,spec=spec,returncode=p.returncode,log_sha256=digest(d/'run.log'),seconds=time.monotonic()-started,scope='Fresh Icarus simulation only; not physical or full build acceptance')
  receipt.write_text(json.dumps(data,indent=2)+'\n')
  return dict(name=name,key=key,status='FRESH_PASS',seconds=data['seconds'])
 finally:lock.unlink(missing_ok=True)
def main():
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('--root',type=Path,required=True);a.add_argument('--cache',type=Path,required=True);a.add_argument('--tools',type=Path,default=Path('~/.apio/packages/oss-cad-suite/bin'));a.add_argument('--jobs',type=int,default=4);a.add_argument('--timeout',type=int,default=1800);a.add_argument('--fresh',action='store_true');a.add_argument('names',nargs='+');o=a.parse_args()
 assert 1<=o.jobs<=8 and o.timeout>0
 assert len(set(o.names))==len(o.names) and all(re.fullmatch('[a-z][a-z0-9_]*',n) for n in o.names)
 root=o.root.resolve();cache=o.cache.resolve();cache.mkdir(parents=True,exist_ok=True)
 start=time.monotonic();identity=tool_identity(o.tools)
 with ThreadPoolExecutor(max_workers=o.jobs) as pool:
  results=list(pool.map(lambda n:run_one(root,cache,o.tools,n,o.timeout,o.fresh,identity),o.names))
 summary=dict(scope='Workflow acceleration only; reused checks are not fresh acceptance',wall_seconds=time.monotonic()-start,jobs=o.jobs,results=results)
 (cache/'LATEST.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
