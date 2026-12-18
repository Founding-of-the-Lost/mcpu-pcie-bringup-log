s=open('prepare_mcpu30.py').read()
anchor="(out / 'input.json').write_text(json.dumps(j))\n"
assert s.count(anchor)==1
new='''# V32: MCPU-side clock (everything on sys_clk: C11 engine, mailbox, CDC read side, start-up logic, probes)
# moves from the raw 50 MHz pin to 40 MHz from a dedicated MMCM (VCO 1000 MHz = 50 x 20, /25), released by a
# BUFGCTRL only after LOCKED.  C11 behaviour is clock-for-clock identical; wall time per clock is 25 ns.
ib = next(c for c in cs.values() if c['type'] == 'IBUF' and c['connections']['I'] == m['ports']['clk50']['bits'])
bg = [c for c in cs.values() if c['type'] == 'BUFG' and c['connections']['I'] == ib['connections']['O']]
assert len(bg) == 1, len(bg)
bg = bg[0]; sysclk = bg['connections']['O']
raw, fb, c40, lk = alloc(), alloc(), alloc(), alloc()
bg['connections']['O'] = [raw]
cs['v32.mmcm'] = cell('MMCME2_ADV',
    {'CLKIN1': [raw], 'CLKFBIN': [fb], 'CLKFBOUT': [fb], 'CLKOUT1': [c40], 'LOCKED': [lk], 'RST': ['0'], 'PWRDWN': ['0']},
    {'CLKIN1': 'input', 'CLKFBIN': 'input', 'CLKFBOUT': 'output', 'CLKOUT1': 'output', 'LOCKED': 'output', 'RST': 'input', 'PWRDWN': 'input'},
    {'BANDWIDTH': 'OPTIMIZED', 'CLKIN1_PERIOD': '20.000000', 'CLKFBOUT_MULT_F': '20.000000', 'DIVCLK_DIVIDE': '1',
     'CLKOUT1_DIVIDE': '11001', 'CLKOUT1_PHASE': '0', 'REF_JITTER1': '0.010000'})
cs['v32.clkbuf'] = cell('BUFGCTRL',
    {'I0': [c40], 'I1': ['0'], 'S0': ['1'], 'S1': ['0'], 'CE0': [lk], 'CE1': ['0'], 'IGNORE0': ['0'], 'IGNORE1': ['1'], 'O': sysclk},
    {'I0': 'input', 'I1': 'input', 'S0': 'input', 'S1': 'input', 'CE0': 'input', 'CE1': 'input', 'IGNORE0': 'input', 'IGNORE1': 'input', 'O': 'output'},
    {'INIT_OUT': '0', 'PRESELECT_I0': 'TRUE', 'PRESELECT_I1': 'FALSE'})
for n, b in [('v32.clk50_global', raw), ('v32.mmcm_fb', fb), ('v32.clk40_raw', c40), ('v32.mmcm_locked', lk)]:
    nn[n] = {'hide_name': 0, 'bits': [b], 'attributes': {}}
'''
s=s.replace(anchor,new+anchor)
s=s.replace("'scope': 'V30 = V29 + PCIe buffer RAM REGCLKB source correction","'mcpu_clock_mhz': 40, 'scope': 'V32 = V30 + MCPU-side clock 40 MHz from dedicated MMCM (V30 = V29 + PCIe buffer RAM REGCLKB source correction)")
open('prepare_mcpu32.py','w').write(s); print('ok')
