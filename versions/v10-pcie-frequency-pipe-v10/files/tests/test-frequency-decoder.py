import unittest,importlib.util
from pathlib import Path
s=importlib.util.spec_from_file_location('d',Path(__file__).parents[1]/'tools/decode-frequency.py');d=importlib.util.module_from_spec(s);s.loader.exec_module(d)
class Tests(unittest.TestCase):
 def test_every_field_and_neighbors(self):
  for n,(offset,width)in d.FIELDS.items():
   value=(1<<width)-1;v=d.MAGIC|10<<32|value<<offset
   if n=='first_mmcm_loss_ms':v|=1<<448
   f=d.decode(v)['frequency'];self.assertEqual(f[n],value)
   for other in d.FIELDS:
    if other not in[n,'first_mmcm_loss_ms','mmcm_lock_falls']:self.assertEqual(f[other],0)
 def test_loss_zero_valid_when_seen(self):
  f=d.decode(d.MAGIC|10<<32)['frequency'];self.assertIsNone(f['first_mmcm_loss_ms'])
  f=d.decode(d.MAGIC|10<<32|1<<448)['frequency'];self.assertEqual(f['first_mmcm_loss_ms'],0)
 def test_reject(self):
  for v in [0,0x4d435048|8<<32,True,1<<512,-(1<<511)-1,d.MAGIC|9<<32,d.MAGIC|10<<32|1<<255]:
   with self.assertRaises(ValueError):d.decode(v)
 def test_packet(self):
  v=d.MAGIC|10<<32;log='STATUS_LAYOUT=FREQUENCY512_V10\nSTATUS_JTAG_HZ=3000000\nSTATUS_WORD=0\n'+''.join(f'STATUS_WORD={v|n<<88}\n'for n in [1,2,3]);j=d.parse(log);self.assertEqual(len(j['invalid_frames']),1);self.assertTrue(j['system_progress_observed'])
  for bad in [log.replace('FREQUENCY512_V10','HISTORY256_V8'),log.replace('3000000','6000000')]:
   with self.assertRaises(ValueError):d.parse(bad)
if __name__=='__main__':unittest.main()
