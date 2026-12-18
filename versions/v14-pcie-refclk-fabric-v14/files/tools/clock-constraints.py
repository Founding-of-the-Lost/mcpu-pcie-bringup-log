clocks={"from179_clk":50.0,"from558_clk":125.0,"clk125_clk":125.0,"pclk_clk":125.0,"s7pciephy_clkin_signal":100.0,"history.tck_clk":50.0}
for name,mhz in clocks.items():
 if name not in ctx.nets:raise RuntimeError("Missing clock "+name)
 ctx.addClock(name,mhz)
print("History six-clock constraints applied")

ctx.addClock("oob_probe.source_global",100.0)

ctx.addClock("rx_probe.ref_global",50.0)
