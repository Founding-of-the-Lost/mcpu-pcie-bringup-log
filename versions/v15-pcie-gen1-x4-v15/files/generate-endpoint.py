from pathlib import Path
import sys,re,json,hashlib
r=Path(__file__).resolve().parent
base=Path('/opt/mcpu-pcie-mcpu-gen1-x1-v1')
for name in ['migen','litex','litepcie']:sys.path.insert(0,str(base/'build-deps'/name))
from migen import *
from litex.gen import LiteXModule
from litex.build.xilinx import Xilinx7SeriesPlatform
from gen1_phy import S7PCIEPHY
class Top(LiteXModule):
 def __init__(self,platform):
  self.cd_sys=ClockDomain('sys');self.clk50=Signal(name='clk50');self.comb+=self.cd_sys.clk.eq(self.clk50)
  self.pads=Record([('rst_n',1),('clk_p',1),('clk_n',1),('rx_p',4),('rx_n',4),('tx_p',4),('tx_n',4)],name='pcie')
  self.phy=S7PCIEPHY(platform,self.pads,data_width=64,pcie_data_width=64,cd='pcie',bar0_size=4096)
  self.phy.update_config({'Link_Speed':'2.5_GT/s','Trgt_Link_Speed':"4'h1",'Enable_Lane_Reversal':True,'Bar0_Enabled':True})
  sink=self.phy.sink
  self.comb += [sink.valid.eq(0),sink.first.eq(0),sink.last.eq(0),sink.dat.eq(0),sink.be.eq(0),self.phy.source.ready.eq(1),self.phy.msi.valid.eq(0),self.phy.msi.dat.eq(0)]
platform=Xilinx7SeriesPlatform('xc7k325tffg676-2',[],toolchain='vivado');dut=Top(platform)
ios={dut.clk50,*[getattr(dut.pads,n)for n in ['rst_n','clk_p','clk_n','rx_p','rx_n','tx_p','tx_n']]}
import stable_comb_emitter;stable_comb_emitter.install()
out=platform.get_verilog(dut,name='mcpu_pcie_endpoint',ios=ios)
g=r/'endpoint-generated';out.write(str(g/'mcpu_pcie_endpoint.v'))
p=g/'mcpu_pcie_endpoint.v';text=p.read_text();text=re.sub(r'(?m)^// Date\s+:.*$','// Date: omitted for reproducibility',text);p.write_text(text)
print('MINIMAL_X4_WRAPPER',p.stat().st_size)
