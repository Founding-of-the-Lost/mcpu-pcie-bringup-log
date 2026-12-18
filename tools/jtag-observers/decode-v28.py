"""Decode the V28 USER1 observer: lane0 = real PIPE lane; spare lanes 1-3 = PCIe user/config interface.
Sticky ever-high / ever-low flags are since FPGA configuration.  usage: decode-v28.py xsdb.log out.json"""
from pathlib import Path
import sys, json, re

SIG = ['TRNRDSTRDY(in)', 'TRNRSRCRDY', 'TRNRSOF', 'TRNTCFGREQ', 'TRNTCFGGNT(in)', 'TRNTSRCRDY(in)', 'TRNTDSTRDY[0]', 'TRNLNKUP',
       'CFGCOMMAND_IO_EN', 'CFGCOMMAND_MEM_EN', 'CFGCOMMAND_BUS_MASTER', 'CFGMSGRECEIVED', 'PLRECEIVEDHOTRST', 'TRNTERRDROP',
       'CFGDEVSTATUS_CORR_ERR', 'CFGDEVSTATUS_UR_DETECTED',
       'CFGDEVSTATUS_NONFATAL', 'CFGDEVSTATUS_FATAL', 'CFGMSG_SET_SLOT_POWER', 'CFGCOMMAND_INTX_DISABLE', 'CFGCOMMAND_SERR_EN',
       'CFGPCIELINKSTATE[0]', 'CFGPCIELINKSTATE[1]', 'CFGPCIELINKSTATE[2]']
# current-only (common_status slots of lanes 1-3: cpll 90-92, txresetdone 94-96, rxresetdone 98-100)
CUR = ['TRNTBUFAV[0]', 'TRNTBUFAV[1]', 'TRNTBUFAV[2]', 'TRNTBUFAV[3]', 'TRNTBUFAV[4]', 'TRNTBUFAV[5]',
       'TRNTDSTRDY[1]', 'PLTRANSMITHOTRST', 'CFGMGMTRDWRDONEN']
CUR_BITS = [90, 91, 92, 94, 95, 96, 98, 99, 100]


def decode(value):
    value &= (1 << 256) - 1
    f = lambda s, w=1: (value >> s) & ((1 << w) - 1)
    if f(0, 32) != 0x4d435034 or f(32, 8) != 15:
        raise ValueError('wrong identity')
    sig = {}
    for k, name in enumerate(SIG):
        lane, bit = 1 + k // 8, k % 8
        sig[name] = {'now': f(104 + 8 * lane + bit), 'ever_high': f(136 + 8 * lane + bit), 'ever_low': f(168 + 8 * lane + bit)}
    cur = {name: f(b) for name, b in zip(CUR, CUR_BITS)}
    bufav = sum(cur['TRNTBUFAV[%d]' % i] << i for i in range(6))
    return {'system_ms': f(48, 32), 'phy_link_up': not f(80), 'perst_n': bool(f(101)), 'signals': sig, 'current_only': cur,
            'tx_buffers_available_now': bufav}


def parse(text):
    frames = [decode(int(v)) for v in re.findall(r'^STATUS_WORD=(-?\d+)\s*$', text, re.M)]
    if len(frames) < 3:
        raise ValueError('fewer than 3 frames')
    return frames


if __name__ == '__main__':
    b = Path(sys.argv[1]).read_bytes()
    t = b.decode('utf-16') if b[:2] in [b'\xff\xfe', b'\xfe\xff'] else b.decode('utf-8', errors='replace')
    fr = parse(t)
    Path(sys.argv[2]).write_text(json.dumps(fr, indent=2))
    last = fr[-1]
    print('system_ms', last['system_ms'], 'phy_link_up', last['phy_link_up'], 'perst_n', last['perst_n'],
          'tx_buffers_available', last['tx_buffers_available_now'])
    print('%-30s now ever_high ever_low' % 'signal')
    for n, v in last['signals'].items():
        print('%-30s %d   %d         %d' % (n, v['now'], v['ever_high'], v['ever_low']))
    print('current-only:', last['current_only'])
