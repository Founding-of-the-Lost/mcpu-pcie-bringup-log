def constrain(name,mhz):
 for n,c in ctx.cells:
  if n==name:
   port='O' if c.type=='BUFG' else None
   if port:ctx.addClock(c.ports[port].net.name,mhz)
constrain('sys_buf',50)
constrain('user_buf',125)
constrain('jtag_buf',50)
