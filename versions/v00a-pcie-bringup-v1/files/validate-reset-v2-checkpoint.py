from pathlib import Path
import json,hashlib,datetime
c=Path(__file__).resolve().parent
stage='C:/Users/<user>/AppData/Local/Temp/mcpu-pcie-bringup-v1/'
def resolve_binding(name):
 n=name.replace(chr(92),'/')
 if n.startswith('/opt/mcpu-pcie-bringup-v1/'):return c/n[len('/opt/mcpu-pcie-bringup-v1/'):],True
 if n.lower().startswith(stage.lower()):return c/n[len(stage):],True
 if n.startswith('/mnt/c/'):return Path('C:/'+n[len('/mnt/c/'):]),False
 if len(n)>2 and n[1]==':':return Path(n),False
 return c/n,True
names=['SOURCE-BINDINGS.json','ICARUS-TLP-PRIMARY.json','ICARUS-TLP-CONTEXT-SAFETY.json','XSIM-TLP-PRIMARY.json','XSIM-TLP-CONTEXT-SAFETY.json','RESET-V2-ICARUS-CDC-PRIMARY.json','RESET-V2-ICARUS-CDC-CONTEXT-SAFETY.json','XSIM-CDC-PRIMARY.json','XSIM-CDC-CONTEXT-SAFETY.json','XSIM-CDC-NONHARMONIC-PRIMARY.json','XSIM-CDC-NONHARMONIC-CONTEXT-SAFETY.json','XSIM-RESET-SYNC.json','RESET-SYNC-CHECKS.json','TLP-EMITTER-EQUIVALENCE.json']
verified=[]
for name in names:
 a=json.loads((c/'artifacts'/name).read_text());public=private=0
 if 'returncode' in a:assert a['returncode']==0,(name,'nonzero return')
 if 'passed' in a:assert a['passed'],name
 for rel,h in a['files'].items():
  p,local=resolve_binding(rel);assert p.is_file(),(name,'missing',str(p));assert hashlib.sha256(p.read_bytes()).hexdigest()==h,(name,'hash mismatch',str(p))
  if local:public+=1
  else:private+=1
 verified.append(dict(receipt=name,canonical_files=public,local_vendor_files=private))
g=json.loads((c/'endpoint-generated/GENERATOR-INPUTS.json').read_text());assert hashlib.sha256((c/'generate-endpoint.py').read_bytes()).hexdigest()==g['generator_sha256'];assert hashlib.sha256((c/'endpoint-generated/mcpu_pcie_endpoint.v').read_bytes()).hexdigest()==g['verilog_sha256']
a=json.loads((c/'artifacts/ENDPOINT-HYBRID-SYNTHESIS.json').read_text());assert a['returncode']==0
for original,h in a['files'].items():
 for rel in ['endpoint-generated/mcpu_pcie_endpoint.v','rtl/mcpu_axil_mailbox.v','rtl/fabric_engine.v','rtl/mcpu_reset_sync.v']:
  if original.endswith('/'+rel):assert hashlib.sha256((c/rel).read_bytes()).hexdigest()==h
mapped=json.loads((c/'artifacts/RESET-MAPPED-STRUCTURE.json').read_text());struct=json.loads((c/'artifacts/ENDPOINT-MAPPED-STRUCTURE-AUDIT.json').read_text());assert mapped['passed'] and struct['verified'];assert mapped['mapped_sha256']==struct['input_sha256']
neg=json.loads((c/'artifacts/TLP-NEGATIVE-CHECKS.json').read_text());assert all(x['detected'] for x in neg['results']);assert neg['source_sha256']==hashlib.sha256((c/'tests/mcpu_tlp_boundary.v').read_bytes()).hexdigest();assert neg['test_sha256']==hashlib.sha256((c/'tests/tb_tlp_control.sv').read_bytes()).hexdigest()
ready=json.loads((c/'artifacts/READINESS.json').read_text());assert ready['ready_for_slot'] is False
files={str(p.relative_to(c)):hashlib.sha256(p.read_bytes()).hexdigest() for sub in ['rtl','tests','endpoint-generated'] for p in (c/sub).rglob('*') if p.is_file()}
for p in c.glob('*.py'):compile(p.read_text(),str(p),'exec');files[p.name]=hashlib.sha256(p.read_bytes()).hexdigest()
(c/'artifacts/RESET-V2-SOURCE-BINDINGS.json').write_text(json.dumps(dict(scope='Current public source manifest; tool caches/vendor models excluded',files=files),indent=2))
result=dict(scope='Canonical source/receipt consistency only; not physical hardware acceptance',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),verified=verified,generator_and_synthesis_bindings_pass=True,mapped_reset_structure_bound=True,bridge_negative_sources_bound=True,source_files=len(files),ready_for_slot=False)
(c/'artifacts/FINAL-ENDPOINT-CONSISTENCY.json').write_text(json.dumps(result,indent=2));print('RESET_V2_FINAL_CONSISTENCY_PASS',len(verified),'receipts',len(files),'source files')
