import unittest,importlib.util
from pathlib import Path
s=importlib.util.spec_from_file_location('d',Path(__file__).parents[1]/'tools/decode-oob.py');d=importlib.util.module_from_spec(s);s.loader.exec_module(d)
class Tests(unittest.TestCase):
 def test_boundaries(self):
  for name,bit,width in [('system_ms',48,32),('oob_max_count_per_ms',80,24),('oob_last_nonzero_count_per_ms',104,24),('oob_62mhz_windows',128,16),('oob_31mhz_windows',144,16),('oob_nonzero_windows',160,16),('oob_nonzero_reset_low_windows',176,16)]:
   value=(1<<width)-1;self.assertEqual(d.decode(d.MAGIC|11<<32|value<<bit)[name],value)
 def test_flags(self):
  j=d.decode(d.MAGIC|11<<32|63<<36);self.assertTrue(all(j[k]for k in ['oob_divider_reset','oob_divider_gen2_select','reset_ever_high','reset_ever_low','gen2_select_ever_high','gen2_select_ever_low']))
 def test_reject(self):
  for v in [True,0,1<<192,-(1<<191)-1,d.MAGIC|10<<32,d.MAGIC|11<<32|1<<42]:
   with self.assertRaises(ValueError):d.decode(v)
 def test_parse(self):
  v=d.MAGIC|11<<32;s='STATUS_LAYOUT=USER3_OOB192_V11\nSTATUS_JTAG_HZ=3000000\nSTATUS_WORD=0\n'+''.join(f'STATUS_WORD={v|n<<48}\n'for n in [1,2,3]);j=d.parse(s);self.assertTrue(j['system_progress_observed']);self.assertEqual(len(j['invalid_frames']),1)
  with self.assertRaises(ValueError):d.parse(s.replace('USER3_OOB192_V11','FREQUENCY512_V10'))
if __name__=='__main__':unittest.main()
