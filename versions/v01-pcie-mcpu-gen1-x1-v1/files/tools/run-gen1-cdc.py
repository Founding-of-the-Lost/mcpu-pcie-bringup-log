from pathlib import Path
import subprocess,json,time,hashlib
r=Path('/opt/mcpu-pcie-mcpu-gen1-x1-v1');b=Path('~/.apio/packages/oss-cad-suite/bin');vendor=Path('/mnt/c/AMDDesignTools/2025.2/Vivado/data/verilog/src');files=[r/'tests/tb_cdc_control.sv',r/'tests/mcpu_cdc_boundary.v',r/'rtl/mcpu_axil_mailbox.v',r/'rtl/fabric_engine.v',r/'rtl/mcpu_reset_sync.v',vendor/'unisims/FDPE.v',vendor/'glbl.v'];exe=r/'artifacts/gen1-cdc.vvp'
args=[str(b/'iverilog'),'-g2012','-s','tb_cdc_control','-s','glbl','-Ptb_cdc_control.PCIE_HALF=4','-Ptb_cdc_control.SYS_HALF=10','-o',str(exe),*map(str,files)]
with (r/'logs/gen1-cdc-compile.log').open('w') as f:code=subprocess.run(args,stdout=f,stderr=subprocess.STDOUT,timeout=120).returncode
assert code==0,'Compile failed'
for name,fixture in [('primary','fixtures.txt'),('context','context-safety.mcpu.txt')]:
 p=r/'tests'/fixture;bindings={str(x):hashlib.sha256(x.read_bytes()).hexdigest() for x in files+[p]};start=time.monotonic();log=r/'logs'/('gen1-cdc-'+name+'.log')
 with log.open('w') as f:
  try:code=subprocess.run([str(b/'vvp'),str(exe),'+fixture='+str(p)],cwd=r,stdout=f,stderr=subprocess.STDOUT,timeout=500).returncode
  except subprocess.TimeoutExpired:code=None
 text=log.read_text();passed=code==0 and 'ALL_CDC_CONTROL_PASS' in text
 assert all(hashlib.sha256(Path(n).read_bytes()).hexdigest()==h for n,h in bindings.items())
 receipt={'scope':'Generated Gen1-profile digital boundary at125/50MHz, physical PCIe hard block and clock buffers excluded; not physical CDC proof','returncode':code,'passed':passed,'seconds':time.monotonic()-start,'files':bindings,'summary':text[-1500:]};(r/'artifacts'/('GEN1-CDC-'+name.upper()+'.json')).write_text(json.dumps(receipt,indent=2));print(name,passed,text[-400:],flush=True);assert passed
