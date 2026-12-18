s=open('prepare_mcpu32.py').read()
anchor="for n, b in [('v32.clk50_global', raw), ('v32.mmcm_fb', fb), ('v32.clk40_raw', c40), ('v32.mmcm_locked', lk)]:\n    nn[n] = {'hide_name': 0, 'bits': [b], 'attributes': {}}\n"
assert s.count(anchor)==1
new=anchor+'''# V33: keep the PCIe side exactly as V30 on the raw 50 MHz global: GTX CLKRSVD[0] (OOB clock - its signal-detect
# filters are tuned for 50 MHz) and CPLLLOCKDETCLK, the V24 start-up flops, and all JTAG observers. Only the MCPU
# domain (C11 engine, mailbox, LitePCIe bridge/CDC read side) stays on the 40 MHz sys_clk.
keep50 = []
obs_prefix = ('history.', 'rx_probe.', 'x4_probe.', 'oob_probe.')
for _n, _c in cs.items():
    hard = _c['type'] == 'GTXE2_CHANNEL'
    if not (hard or _n.startswith(obs_prefix) or _n in moved):
        continue
    for _p, _bits in _c['connections'].items():
        if _c['port_directions'].get(_p) != 'input' or sysclk[0] not in _bits:
            continue
        if hard and _p not in ('CLKRSVD', 'CPLLLOCKDETCLK'):
            raise AssertionError(('unexpected GTX pin on sys_clk', _p))
        _c['connections'][_p] = [raw if b == sysclk[0] else b for b in _bits]; keep50.append((_n, _p))
gtx50 = sorted(p for n, p in keep50 if cs[n]['type'] == 'GTXE2_CHANNEL')
assert gtx50 == ['CLKRSVD', 'CPLLLOCKDETCLK'], gtx50
assert sum(1 for n, p in keep50 if n in moved) >= 9, [x for x in keep50 if x[0] in moved]
'''
s=s.replace(anchor,new)
s=s.replace("'mcpu_clock_mhz': 40, 'scope': 'V32 =","'kept_on_50mhz': len(keep50), 'mcpu_clock_mhz': 40, 'scope': 'V33 = V32 with PCIe-side clocks (GTX OOB/lock-detect, start-up, observers) back on raw 50 MHz; V32 =")
open('prepare_mcpu33.py','w').write(s); print('ok')
