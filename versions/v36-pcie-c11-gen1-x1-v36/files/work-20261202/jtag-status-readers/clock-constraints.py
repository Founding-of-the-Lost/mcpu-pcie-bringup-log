import json
clocks={}
def add(net,mhz,why):
 if net is None:return
 name=str(net.name)
 if name in clocks:
  if clocks[name]['mhz']!=mhz:raise RuntimeError('Conflicting clock '+name)
 else:clocks[name]={'mhz':mhz,'reason':why};ctx.addClock(name,mhz)
for item in ctx.cells:
 name=str(item.first);c=item.second
 if str(c.type)=='GTXE2_CHANNEL':
  for p,f in [('CPLLLOCKDETCLK',50.0),('DRPCLK',125.0),('TXUSRCLK',125.0),('RXUSRCLK',125.0),('TXOUTCLK',100.0)]:add(c.ports[p].net,f,str(name)+'.'+p)
 if str(c.type).startswith('PCIE_2_1'):
  for p in ['USERCLK','USERCLK2','PIPECLK']:add(c.ports[p].net,125.0,str(name)+'.'+p)
 if str(c.type).startswith('MMCME2_ADV'):add(c.ports['CLKIN1'].net,100.0,'MMCM input')
for n,f in [('history.tck_buf',50.0),('oob_probe.source_buf',100.0),('rx_probe.ref_buf',50.0)]:add(ctx.cells[n].ports['O'].net,f,n)
if len(clocks)<8:raise RuntimeError('Missing required clocks')
with open('/opt/mcpu-pcie-gen1-x4-v24-selector-fix/artifacts/CLOCK-DOMAINS.json','w')as out:json.dump(clocks,out,indent=2)
print('X4 explicit required clocks',clocks)
