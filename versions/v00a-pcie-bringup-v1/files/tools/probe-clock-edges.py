w=ctx.getBelPinWire('MMCME2_ADV_X0Y4/MMCME2_ADV','CLKOUT3')
print('WIRE',repr(w),type(w))
for p in ctx.getPipsDownhill(w):
 print('PIP',repr(p),str(p),type(p))
 print('DST',ctx.getPipDstWire(str(p)))
raise SystemExit(0)
