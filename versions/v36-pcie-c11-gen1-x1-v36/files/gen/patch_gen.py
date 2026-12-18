import sys
p=sys.argv[1]; s=open(p).read()
def rep(a,b):
    global s
    assert s.count(a)==1, a[:70]; s=s.replace(a,b)
rep("""  valid=Signal();ready=Signal();op=Signal(8)""",
"""  # v36: write-only LitePCIe master port for the SCN1 DMA engine (fenced in mcpu_scan; same sys domain).
  dport=self.endpoint.crossbar.get_master_port(write_only=True)
  ds=dport.source
  self.comb += [ds.we.eq(1),ds.req_id.eq(self.phy.id),ds.tag.eq(0),ds.channel.eq(dport.channel),ds.user_id.eq(0),dport.sink.ready.eq(1)]
  valid=Signal();ready=Signal();op=Signal(8)""")
rep("""   i_engine_done=done,i_engine_status=status,i_engine_snapshot=snapshot,o_attention=attention)""",
"""   i_engine_done=done,i_engine_status=status,i_engine_snapshot=snapshot,o_attention=attention,
   o_dma_valid=ds.valid,i_dma_ready=ds.ready,o_dma_first=ds.first,o_dma_last=ds.last,o_dma_adr=ds.adr,o_dma_len=ds.len,o_dma_dat=ds.dat,
   i_dma_bme=self.phy._bus_master_enable.status)""")
rep("""scope='Board-independent physical endpoint wrapper, TLP/BAR/Wishbone/AXI control, existing MCPU; no verified pins, driver, DMA or physical acceptance'""",
"""scope='v36: board-independent endpoint wrapper, TLP/BAR/Wishbone/AXI control, multi-DWORD read completions, SCN1 fenced DMA write port; no verified pins or physical acceptance'""")
open(p,'w',newline='\n').write(s); print("patched")
