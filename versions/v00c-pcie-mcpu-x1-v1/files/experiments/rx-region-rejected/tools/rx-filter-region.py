# Offline reference-board timing constraints. Not hardware qualification.
clocks = {"from179_clk":50.0,"from558_clk":125.0,"s7pciephy_clkout_buf2":125.0,"clk125_clk":125.0,"clk250_clk":250.0,"pclk_clk":250.0,"s7pciephy_clkin_signal":100.0,"s7pciephy_pcie_refclk":100.0,"pcie_s7.inst.inst.gt_top_i.pipe_wrapper_i.gt_cpllpdrefclk":100.0}
for name, mhz in clocks.items():
    if name not in ctx.nets:
        raise RuntimeError("Missing required clock net: " + name)
    ctx.addClock(name, mhz)
print("MCPU explicit clock constraints applied: %d" % len(clocks))

import json
from pathlib import Path
record=json.loads(Path('/opt/mcpu-pcie-mcpu-x1-v1/artifacts/RX-FILTER-REGION.json').read_text())
ctx.createRectangularRegion('rx_filter',*record['rectangle'])
for name in record['cells']:
    ctx.constrainCellToRegion(name,'rx_filter')
print('RX filter region cells:',len(record['cells']))
