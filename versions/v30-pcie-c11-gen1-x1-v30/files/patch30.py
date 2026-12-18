s=open('prepare_mcpu29.py').read()
anchor="original = copy.deepcopy(j)\n"
assert s.count(anchor)==1
fix='''# V30 SOURCE CORRECTION: the synthesized PCIe buffer RAMB36E1s use the port-B output register (DOB_REG=1)
# but REGCLKB was left unconnected, so read data never leaves the register (received TLPs vanish).
# Xilinx pcie_bram_7x / V24 clock REGCLKB from the same user clock as CLKBWRCLK.
regclk_fixed = []
for _n, _c in cs.items():
    if _c['type'].startswith('RAMB') and 'pcie_s7' in _n and int(str(_c['parameters'].get('DOB_REG', '0')), 2) == 1 and 'REGCLKB' not in _c['connections']:
        _c['connections']['REGCLKB'] = list(_c['connections']['CLKBWRCLK']); _c['port_directions']['REGCLKB'] = 'input'; regclk_fixed.append(_n)
assert len(regclk_fixed) == 8, regclk_fixed
'''
s=s.replace(anchor, fix+anchor)
s=s.replace("'scope': 'V29 PIPE-symbol observer variant","'regclkb_fixed_brams': regclk_fixed, 'scope': 'V30 = V29 + PCIe buffer RAM REGCLKB source correction")
open('prepare_mcpu30.py','w').write(s); print('ok')
