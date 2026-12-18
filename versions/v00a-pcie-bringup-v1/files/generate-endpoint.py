from pathlib import Path
import sys,json,hashlib
r=Path(__file__).resolve().parent
for name in ['migen','litex','litepcie']:sys.path.insert(0,str(r/'build-deps'/name))
from migen import *
from litex.gen import LiteXModule
from litex.build.xilinx import Xilinx7SeriesPlatform
from litex.soc.interconnect import axi
from litepcie.phy.s7pciephy import S7PCIEPHY
from litepcie.core.endpoint import LitePCIeEndpoint
from mcpu_wishbone_control import MCPUWishboneMaster

class EndpointTop(LiteXModule):
 def __init__(self,platform):
  self.cd_sys=ClockDomain('sys');self.clk50=Signal(name='clk50')
  self.pads=Record([('rst_n',1),('clk_p',1),('clk_n',1),('rx_p',4),('rx_n',4),('tx_p',4),('tx_n',4)],name='pcie')
  self.comb += self.cd_sys.clk.eq(self.clk50)
  self.phy=S7PCIEPHY(platform,self.pads,data_width=64,pcie_data_width=64,bar0_size=4096)
  self.specials += Instance("mcpu_reset_sync", i_clk=self.clk50, i_reset_n=self.pads.rst_n & ~ResetSignal("pcie"), o_reset=self.cd_sys.rst)
  self.endpoint=LitePCIeEndpoint(self.phy,endianness="little") # MCPU BAR registers use little-endian byte lanes.
  self.bridge=MCPUWishboneMaster(self.endpoint)
  self.axil=axi.AXILiteInterface(data_width=32,address_width=32)
  self.wb2axi=axi.Wishbone2AXILite(self.bridge.bus,self.axil)
  self.comb += [self.phy.msi.valid.eq(0),self.phy.msi.dat.eq(0)]
  valid=Signal();ready=Signal();op=Signal(8);flags=Signal(8);args=Signal(128);done=Signal();status=Signal(8);snapshot=Signal(1264);attention=Signal()
  a=self.axil
  self.specials += Instance('mcpu_axil_mailbox',i_clk=ClockSignal('sys'),i_reset=ResetSignal('sys'),
   i_s_awaddr=a.aw.addr[:12],i_s_awvalid=a.aw.valid,o_s_awready=a.aw.ready,
   i_s_wdata=a.w.data,i_s_wstrb=a.w.strb,i_s_wvalid=a.w.valid,o_s_wready=a.w.ready,
   o_s_bresp=a.b.resp,o_s_bvalid=a.b.valid,i_s_bready=a.b.ready,
   i_s_araddr=a.ar.addr[:12],i_s_arvalid=a.ar.valid,o_s_arready=a.ar.ready,
   o_s_rdata=a.r.data,o_s_rresp=a.r.resp,o_s_rvalid=a.r.valid,i_s_rready=a.r.ready,
   o_cmd_valid=valid,i_cmd_ready=ready,o_cmd_op=op,o_cmd_flags=flags,o_cmd_args=args,
   i_engine_done=done,i_engine_status=status,i_engine_snapshot=snapshot,o_attention=attention)
  self.specials += Instance('fabric_engine',i_clk=ClockSignal('sys'),i_valid=valid,o_ready=ready,i_op=op,i_flags=flags,i_args=args,o_done=done,o_status=status,o_snapshot=snapshot)

if __name__ == "__main__":
 platform=Xilinx7SeriesPlatform('xc7k325tffg676-2',[],toolchain='vivado')
 dut=EndpointTop(platform)
 ios={dut.clk50,*[getattr(dut.pads,name) for name in ['rst_n','clk_p','clk_n','rx_p','rx_n','tx_p','tx_n']]}
 import stable_comb_emitter;stable_comb_emitter.install()
 output=platform.get_verilog(dut,name='mcpu_pcie_endpoint',ios=ios)
 g=r/'endpoint-generated';g.mkdir(exist_ok=True);output.write(str(g/'mcpu_pcie_endpoint.v'))
 commands=platform.toolchain.pre_synthesis_commands
 assert any('create_ip' in x for x in commands)
 # Generate only; implementation uses the separate audited open-source flow.
 tcl='\n'.join(x.replace('synth_ip $obj','generate_target all $obj') for x in commands)
 (g/'pcie-s7-generate-only.tcl').write_text(tcl+'\n')
 (g/'GENERATOR-INPUTS.json').write_text(json.dumps(dict(scope='Board-independent physical endpoint wrapper, TLP/BAR/Wishbone/AXI control, existing MCPU; no verified pins, driver, DMA or physical acceptance',generator_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),dependencies=json.loads((r/'artifacts/BUILD-DEPENDENCY-REVISIONS.json').read_text()),verilog_sha256=hashlib.sha256((g/'mcpu_pcie_endpoint.v').read_bytes()).hexdigest()),indent=2))
 print('BOARD_INDEPENDENT_ENDPOINT_GENERATED',len((g/'mcpu_pcie_endpoint.v').read_bytes()),flush=True)
