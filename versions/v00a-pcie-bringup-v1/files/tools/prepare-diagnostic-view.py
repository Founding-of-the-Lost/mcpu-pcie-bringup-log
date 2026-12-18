from pathlib import Path
import re,json,hashlib,subprocess,sys
r=Path('/opt/mcpu-pcie-bringup-v1');p=Path('/mnt/c/AMDDesignTools/2025.2/Vivado/data/verilog/src/unimacro/BRAM_TDP_MACRO.v');original=p.read_text()
# Keep exact character positions while excluding comments and strings from lexical checks.
mask=re.sub(r'"(?:\\.|[^"\\])*"|/\*.*?\*/|//[^\n]*',lambda m:' '*len(m[0]),original,flags=re.S)
starts=list(re.finditer(r'\binitial\b',mask));assert len(starts)==1
start=starts[0].start();after=starts[0].end();tokens=list(re.finditer(r'\b(begin|end)\b',mask[after:]));assert tokens and not mask[after:after+tokens[0].start()].strip() and tokens[0][1]=='begin';depth=0;end=None
for t in tokens:
 depth+=1 if t[1]=='begin' else -1
 if depth==0:end=after+t.end();break
assert end is not None
block=mask[start:end];assert not re.search(r'(?<![=!<>])=(?!=)',block),'checker assigns state';calls=set(re.findall(r'\$[A-Za-z_][A-Za-z0-9_]*',block));assert calls<={'$display','$finish'} and '$finish' in calls
view=original[:start]+'// synthesis translate_off\n'+original[start:end]+'\n// synthesis translate_on\n'+original[end:]
out=r/'private-vendor-interfaces/BRAM_TDP_MACRO_synthesis.v';out.write_text(view)
(r/'artifacts/BRAM-CHECKER-SYNTHESIS-VIEW.json').write_text(json.dumps(dict(scope='Local synthesis view excludes exactly one diagnostic initial block, verified to contain no state assignment and only display/finish system calls. All other source bytes and INIT parameters unchanged. Original vendor file unmodified; no physical acceptance.',original_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),view_sha256=hashlib.sha256(out.read_bytes()).hexdigest(),source_span=[start,end],checker_system_calls=sorted(calls)),indent=2))
t=(r/'pcie-all-native-interface-probe.py').read_text().replace("macro=Path('/mnt/c/AMDDesignTools/2025.2/Vivado/data/verilog/src/unimacro/BRAM_TDP_MACRO.v')","macro=Path('/opt/mcpu-pcie-bringup-v1/private-vendor-interfaces/BRAM_TDP_MACRO_synthesis.v')")
# The macro is behavioral RTL, not a native blackbox; include it exactly once.
t=t.replace("glob('*.v'))","glob('*.v'))");t=t.replace("files=[*interfaces,macro,vendor,","interfaces=[x for x in interfaces if x.name!='BRAM_TDP_MACRO_synthesis.v'];files=[*interfaces,macro,vendor,")
t=t.replace('pcie-all-native-interface.log','pcie-diagnostic-view.log').replace('pcie-core-all-native-interface.json','pcie-core-diagnostic-view.json').replace('PCIE-ALL-NATIVE-INTERFACE-PROBE.json','PCIE-DIAGNOSTIC-VIEW-PROBE.json')
p=r/'pcie-diagnostic-view-probe.py';p.write_text(t);print('DIAGNOSTIC_ONLY_INITIAL_VIEW_VERIFIED',flush=True);subprocess.run([sys.executable,str(p)],check=True)