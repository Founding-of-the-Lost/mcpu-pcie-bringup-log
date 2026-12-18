ctx.addClock("sys_clk",50.0)
ctx.addClock("logic_core.tck_clk",50.0)
for i in range(4):ctx.addClock("ref_clk["+str(i)+"]",200.0)
