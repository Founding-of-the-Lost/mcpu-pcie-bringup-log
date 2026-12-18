#!/usr/bin/env python3
"""Exercise the exact normalizer command used by the real assembly pipeline.
Never runs frame generation or overwrites the qualified candidate bitstream.
"""
from pathlib import Path
import hashlib,json,subprocess,sys
R=Path('/opt/mcpu-pcie-refclk-fabric-v14');B=Path('/opt/mcpu-pcie-rx-diagnostic-v13');A=R/'routes/seed-3/assembly';OUT=R/'tests/normalizer-integration'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
bit=A/'mcpu-pcie-refclk-fabric-v14.bit';expected='071c1f56f98f5eac97bac8406d97e50f91bd2f4d4462893d491a0720a13fbf15';before=sha(bit);assert before==expected
candidate_fasm=R/'routes/seed-3/endpoint.fasm';fasm_sha=sha(candidate_fasm)
cases=[]
for label,extra,removed_count in [('legacy-v13',['--legacy-fasm',str(B/'routes/seed-3/endpoint.fasm')],1),('already-correct-v14',[],0)]:
 command=[sys.executable,str(R/'tools/assemble.py'),'--normalize-only']+extra
 run=subprocess.run(command,capture_output=True,text=True)
 assert run.returncode==0,(label,run.stdout,run.stderr)
 receipt=json.loads((A/'NORMALIZATION-ONLY-RECEIPT.json').read_text())
 assert receipt['pass']and receipt['candidate_unchanged']and receipt['candidate_sha256_after']==expected
 assert len(receipt['normalization']['features_removed'])==removed_count
 assert (A/'endpoint.normalized.fasm').read_bytes()==candidate_fasm.read_bytes()
 assert sha(bit)==expected and sha(candidate_fasm)==fasm_sha
 (OUT/(label+'-receipt.json')).write_text(json.dumps(receipt,indent=2)+'\n')
 cases.append({'case':label,'pass':True,'features_removed':removed_count,'exact_current_fasm_bytes':True,'candidate_unchanged':True})
# A replay override must never enter an ordinary full build.
invalid=subprocess.run([sys.executable,str(R/'tools/assemble.py'),'--legacy-fasm',str(B/'routes/seed-3/endpoint.fasm')],capture_output=True,text=True)
assert invalid.returncode!=0 and 'restricted to --normalize-only'in invalid.stderr
assert sha(bit)==expected and sha(candidate_fasm)==fasm_sha
receipt={'pass':True,'scope':'Real assembly normalization-stage replay; no frame/bit generation or hardware access','cases':cases,'full_build_replay_override_rejected':True,'qualified_candidate_sha256_before':before,'qualified_candidate_sha256_after':sha(bit),'qualified_candidate_fasm_sha256_unchanged':fasm_sha,'assembly_script_sha256':sha(R/'tools/assemble.py'),'normalizer_script_sha256':sha(R/'tools/normalize-ibuf-fabric-flag.py'),'qualified_bit_backup_verified':sha(OUT/'qualified-v14-before-integration.bit')==expected}
(OUT/'INTEGRATION-RESULT.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
