import importlib.util,unittest
from pathlib import Path
s=importlib.util.spec_from_file_location('decoder',Path(__file__).parents[1]/'tools/decode-history.py');d=importlib.util.module_from_spec(s);s.loader.exec_module(d)
class Tests(unittest.TestCase):
 def test_gray(self):
  for n in list(range(65536))+[0x7fffff,0x800000,0xfffffe,0xffffff]:self.assertEqual(d.gray_decode(n^(n>>1)),n)
 def test_fields_wrap(self):
  word=d.MAGIC|8<<32|0x105<<40|0x107<<56|0x100<<72|5<<88|0xabcdef<<120|0xfffffffe<<144|3<<176|1<<208|8<<240|4<<246|7<<252
  f=d.decode(word);self.assertEqual(f['time_since_observed_progress_ms_mod32'],7);self.assertEqual(f['first_mmcm_lock_ms'],3);self.assertEqual(f['previous_sampled_ltssm_raw'],4);self.assertTrue(f['flags']['tx_user_ready'])
 def test_absent(self):
  f=d.decode(d.MAGIC|8<<32);self.assertIsNone(f['first_mmcm_lock_ms']);self.assertIsNone(f['last_progress_ms'])
 def test_rejections(self):
  for word in [True,1<<256,-(1<<255)-1,0x4d435053,d.MAGIC|7<<32,d.MAGIC|8<<32|1<<255,d.MAGIC|8<<32|1<<54]:
   with self.assertRaises(ValueError):d.decode(word)
 def test_parse(self):
  valid=d.MAGIC|8<<32;log='STATUS_LAYOUT=HISTORY256_V8\nSTATUS_JTAG_HZ=3000000\nSTATUS_WORD=0\n'+''.join(f'STATUS_WORD={valid|ms<<88}\n'for ms in [1,2,3]);r=d.parse(log);self.assertEqual(len(r['invalid_frames']),1);self.assertTrue(r['system_progress_observed'])
  for bad in [log.replace('HISTORY256_V8','TXOUT_MMCM_RST_V1'),log.replace('3000000','0'),log.replace('3000000','6000000'),log.split('STATUS_WORD=')[0]]:
   with self.assertRaises(ValueError):d.parse(bad)
if __name__=='__main__':unittest.main()
