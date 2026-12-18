from pathlib import Path
import sys,json,hashlib
r=Path(__file__).resolve().parent
for name in ['migen','litex','litepcie']:sys.path.insert(0,str(r/'build-deps'/name))
from migen import *
from litex.gen import LiteXModule
from litex.soc.interconnect import stream
from litepcie.common import phy_layout,msi_layout,get_bar_mask
from litepcie.phy.common import PHYTXDatapath,PHYRXDatapath
import importlib.util
spec=importlib.util.spec_from_file_location('endpoint_generator',r/'generate-endpoint.py');gen=importlib.util.module_from_spec(spec);spec.loader.exec_module(gen)
class BoundaryPHY(LiteXModule):
 endianness='big'
 def update_config(self,config):
  assert config=={'Link_Speed':'2.5_GT/s','Trgt_Link_Speed':"4'h1"}

 def __init__(self,platform,pads,data_width=64,pcie_data_width=64,bar0_size=4096):
  self.user_reset=Signal(name="phy_reset");self.pcie_clk=Signal(name="pcie_clk");self.cd_pcie=ClockDomain("pcie");self.comb += [self.cd_pcie.clk.eq(self.pcie_clk),self.cd_pcie.rst.eq(~pads.rst_n | self.user_reset)]
  self.data_width=data_width;self.bar0_size=bar0_size;self.bar0_mask=get_bar_mask(bar0_size)
  self.id=Signal(16,reset=0x400);self.max_request_size=Signal(16,reset=512);self.max_payload_size=Signal(16,reset=128)
  self.tx_datapath=PHYTXDatapath(data_width,pcie_data_width,"sys");self.rx_datapath=PHYRXDatapath(data_width,pcie_data_width,"sys",with_aligner=True)
  self.source=self.rx_datapath.source;self.sink=self.tx_datapath.sink;self.msi=stream.Endpoint(msi_layout())
gen.S7PCIEPHY=BoundaryPHY
platform=gen.Xilinx7SeriesPlatform('xc7k325tffg676-2',[],toolchain='vivado');dut=gen.EndpointTop(platform);dut.pads.rst_n.name_override='reset_n';ios={dut.clk50,dut.pads.rst_n,dut.phy.user_reset,dut.phy.pcie_clk}
for prefix,endpoint in [('rx',dut.phy.rx_datapath.sink),('tx',dut.phy.tx_datapath.source)]:
 for field in ['valid','ready','first','last','dat','be']:
  s=getattr(endpoint,field);s.name_override=prefix+'_'+field;ios.add(s)
import stable_comb_emitter;stable_comb_emitter.install()
out=platform.get_verilog(dut,name='mcpu_cdc_boundary',ios=ios);p=r/'tests/mcpu_cdc_boundary.v';out.write(str(p));print('TLP_BOUNDARY_GENERATED',len(p.read_bytes()),flush=True)
