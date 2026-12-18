# Offline reference-board timing constraints. Not hardware qualification.
clocks = {"from179_clk":50.0,"from558_clk":125.0,"s7pciephy_clkout_buf2":125.0,"clk125_clk":125.0,"pclk_clk":125.0,"s7pciephy_clkin_signal":100.0,"s7pciephy_pcie_refclk":100.0,"jtag_status.ref_clk":100.0}
for name, mhz in clocks.items():
    if name not in ctx.nets:
        raise RuntimeError("Missing required clock net: " + name)
    ctx.addClock(name, mhz)
print("MCPU explicit clock constraints applied: %d" % len(clocks))

ctx.addClock("jtag_status.tck_clk",50.0)

# Probe ref_clk aliases the existing buffered PCIe reference net (bound in merge audit).
# TCK50MHz budget conservatively covers normal debug clock rates.
