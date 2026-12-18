s=open('prepare_mcpu28.py').read()
a=s.index("OBS = ["); b=s.index("OBS = [b for x in OBS")
new='''# V29: K-symbol detectors on the PIPE lane-0 interface as seen by the PCIE_2_1 block (PIPECLK domain).
def lutinit(width, ones):
    return ''.join('1' if i in ones else '0' for i in reversed(range(1 << width)))
def kdet(data, k, value, tag):
    """1 when data byte == value and its CHARISK bit is set: LUT6 on bits 0-5, LUT4 on bits 6,7,k,lut6."""
    a_out, o = alloc(), alloc()
    cs['v29det.%s.a' % tag] = cell('LUT6', {'I%d' % i: [data[i]] for i in range(6)} | {'O': [a_out]},
        {'I%d' % i: 'input' for i in range(6)} | {'O': 'output'}, {'INIT': lutinit(6, {value & 63})})
    cs['v29det.%s.b' % tag] = cell('LUT4', {'I0': [data[6]], 'I1': [data[7]], 'I2': [k], 'I3': [a_out], 'O': [o]},
        {'I0': 'input', 'I1': 'input', 'I2': 'input', 'I3': 'input', 'O': 'output'},
        {'INIT': lutinit(4, {((value >> 6) & 1) | ((value >> 7) & 1) << 1 | 4 | 8})})
    nn['v29det.' + tag] = {'hide_name': 0, 'bits': [o], 'attributes': {}}
    return [o]
RXD = pc['connections']['PIPERX0DATA']; RXK = pc['connections']['PIPERX0CHARISK']
TXD = output(pc, 'PIPETX0DATA', 16); TXK = output(pc, 'PIPETX0CHARISK', 2)
DET = []
for side, D, K in [('rx', RXD, RXK), ('tx', TXD, TXK)]:
    for sym, v in [('stp', 0xFB), ('sdp', 0x5C), ('end', 0xFD)]:
        for half in (0, 1):
            DET.append(kdet(D[8 * half:8 * half + 8], K[half], v, '%s_%s_%s' % (side, sym, 'lo' if half == 0 else 'hi')))
OBS = [
  # lane1: received symbols + core RX/config activity
  DET[0], DET[1], DET[2], DET[3], DET[4], DET[5], po('TRNTCFGREQ'), po('TRNRSRCRDY'),
  # lane2: transmitted symbols + user TX / link
  DET[6], DET[7], DET[8], DET[9], DET[10], DET[11], pin_('TRNTSRCRDY'), po('TRNLNKUP'),
  # lane3: errors and enumeration evidence
  po('CFGDEVSTATUSCORRERRDETECTED'), po('CFGDEVSTATUSURDETECTED'), po('CFGDEVSTATUSNONFATALERRDETECTED'), po('CFGDEVSTATUSFATALERRDETECTED'),
  po('CFGCOMMANDMEMENABLE'), po('CFGMSGRECEIVED'), pin_('TRNRDSTRDY'), po('TRNTERRDROP')]
'''
s=s[:a]+new+s[b:]
s=s.replace("'scope': 'V28 observer variant","'scope': 'V29 PIPE-symbol observer variant")
open('prepare_mcpu29.py','w').write(s); print('ok')
