from pathlib import Path
import re,json,hashlib,subprocess,sys
r=Path('/opt/mcpu-pcie-bringup-v1');local=r/'private-vendor-interfaces';names=['PCIE_2_1','GTXE2_CHANNEL','GTXE2_COMMON','RAMB18E1','RAMB36E1','MMCME2_ADV','PLLE2_ADV','IBUFDS_GTE2','BUFGCTRL'];records=[]
for name in names:
 p=Path('/mnt/c/AMDDesignTools/2025.2/Vivado/data/verilog/src/unisims')/(name+'.v');original=p.read_text();text=re.sub(r'/\*.*?\*/|//[^\n]*','',original,flags=re.S);start=re.search(r'\bmodule\s+'+name+r'\b',text);assert start
 end=text.index(';',start.end())+1;head=text[start.start():end];body=text[end:text.index('endmodule',end)];body=re.sub(r'\b(function|task)\b.*?\bend(?:function|task)\b','',body,flags=re.S);declarations=[]
 ansi=bool(re.match(r'\s*#',text[start.end():end]))
 if not ansi:
  m=re.search(r'\((.*?)\)',head,re.S);ports=set(re.findall(r'\b[A-Za-z_][A-Za-z0-9_]*\b',m[1]));declared=set()
  for x in re.finditer(r'^\s*((?:parameter|input|output|inout)\b[^;]*;)',body,re.M):
   d=x[1]
   if d.startswith('parameter'):declarations.append(d);continue
   clean=re.sub(r'\[[^\]]*\]','',d);actual=set(re.findall(r'\b[A-Za-z_][A-Za-z0-9_]*\b',clean)[1:])-{'wire','reg','signed','unsigned','tri0','tri1','logic'}
   if actual&ports:assert actual<=ports,(name,'mixed',actual-ports);declared.update(actual);declarations.append(d)
  assert ports==declared,(name,'missing',ports-declared)
 else:
  assert re.search(r'\b(input|output|inout)\b',head),name
 out=local/(name+'.v');header=original.split('`timescale')[0] if '`timescale' in original else '// AMD/Xilinx local synthesis interface; original file unchanged.\n';out.write_text(header+'\n// LOCAL INTERFACE-ONLY DERIVATIVE for native FPGA hard primitive.\n'+head+'\n'+'\n'.join(declarations)+'\nendmodule\n');records.append(dict(primitive=name,ansi=ansi,ports=(None if ansi else len(ports)),original_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),interface_sha256=hashlib.sha256(out.read_bytes()).hexdigest()))
(r/'artifacts/ALL-NATIVE-INTERFACES.json').write_text(json.dumps(records,indent=2));t=(r/'pcie-local-interface-probe.py').read_text().replace('pcie-local-interface.log','pcie-all-native-interface.log').replace('pcie-core-local-interface.json','pcie-core-all-native-interface.json').replace('PCIE-LOCAL-INTERFACE-PROBE.json','PCIE-ALL-NATIVE-INTERFACE-PROBE.json');t=t.replace('delete PCIE_2_1 GTXE2_CHANNEL GTXE2_COMMON;','delete '+' '.join(names)+';');p=r/'pcie-all-native-interface-probe.py';p.write_text(t);print('NATIVE_ANSI_AND_NONANSI_INTERFACES_VERIFIED',len(records),flush=True);subprocess.run([sys.executable,str(p)],check=True)