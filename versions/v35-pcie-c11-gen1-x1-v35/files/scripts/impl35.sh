#!/bin/bash
O=/opt/mcpu-pcie-c11-v35; cd $O; mkdir -p routes logs
cat > board.xdc <<'EOF'
set_property PACKAGE_PIN G22 [get_ports {clk50}]
set_property PACKAGE_PIN A12 [get_ports {pcie_rst_n}]
set_property PACKAGE_PIN K6 [get_ports {pcie_clk_p}]
set_property PACKAGE_PIN K5 [get_ports {pcie_clk_n}]
set_property PACKAGE_PIN J4 [get_ports {pcie_rx_p}]
set_property PACKAGE_PIN J3 [get_ports {pcie_rx_n}]
set_property PACKAGE_PIN H2 [get_ports {pcie_tx_p}]
set_property PACKAGE_PIN H1 [get_ports {pcie_tx_n}]
set_property IOSTANDARD LVCMOS33 [get_ports {clk50}]
set_property IOSTANDARD LVCMOS33 [get_ports {pcie_rst_n}]
create_clock -period 20 [get_ports {clk50}]
create_clock -period 10 [get_ports {pcie_clk_p}]
EOF
cat > clocks.py <<'EOF'
import json
clocks={}
def add(net,mhz,why):
 if net is None:return
 name=str(net.name)
 if name in clocks:
  if clocks[name]['mhz']!=mhz:raise RuntimeError('Conflicting clock '+name+' '+why)
 else:clocks[name]={'mhz':mhz,'reason':why};ctx.addClock(name,mhz)
for item in ctx.cells:
 name=str(item.first);c=item.second
 if str(c.type)=='GTXE2_CHANNEL':
  for p,f in [('CPLLLOCKDETCLK',50.0),('DRPCLK',125.0),('TXUSRCLK',125.0),('RXUSRCLK',125.0),('TXOUTCLK',100.0)]:add(c.ports[p].net,f,name+'.'+p)
 if str(c.type).startswith('PCIE_2_1'):
  for p in ['USERCLK','USERCLK2','PIPECLK']:add(c.ports[p].net,125.0,name+'.'+p)
 if str(c.type).startswith('MMCME2_ADV') and name=='MMCME2_ADV':add(c.ports['CLKIN1'].net,100.0,'PCIe MMCM input')
 if name=='v32.mmcm':add(c.ports['CLKIN1'].net,50.0,'MCPU MMCM input (raw 50 MHz)')
for n,f in [('history.tck_buf',50.0),('oob_probe.source_buf',100.0),('rx_probe.ref_buf',50.0)]:add(ctx.cells[n].ports['O'].net,f,n)
for n in ['from558_clk','clk125_clk']:
 if n in ctx.nets:add(ctx.nets[n],125.0,n)
add(ctx.cells['v32.clkbuf'].ports['O'].net,40.0,'MCPU sys_clk 40 MHz (v32 MMCM)')
with open('/opt/mcpu-pcie-c11-v35/CLOCK-DOMAINS.json','w')as out:json.dump(clocks,out,indent=2)
print('C11 PCIe clocks',len(clocks))
EOF
B=~/.apio/packages/openxc7/bin/nextpnr-xilinx; C="--chipdb /opt/mcpu-build/xc7k325tffg676.bin --seed 3"
t=$(date +%s)
$B $C --json input.json --xdc board.xdc --pre-place clocks.py --freq 125 --no-route --write routes/placed.json > logs/place.log 2>&1; echo "place rc=$? s=$(( $(date +%s)-t ))"
t=$(date +%s)
$B $C --json routes/placed.json --no-pack --no-place --pre-route clocks.py --write routes/routed.json --report routes/timing.json --fasm routes/endpoint.fasm > logs/route.log 2>&1; echo "route rc=$? s=$(( $(date +%s)-t ))"
tail -n 8 logs/route.log
python3 -c "import json;f=json.load(open('routes/timing.json')).get('fmax',{});[print(k,v) for k,v in f.items()]" 2>/dev/null