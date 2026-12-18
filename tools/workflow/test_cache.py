"""Exercise cache invalidation and failure handling using tiny fake tools."""
from pathlib import Path
import tempfile,unittest
from parallel_checks import run_one
class CacheTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.d=Path(self.tmp.name);self.root=self.d/'root';self.cache=self.d/'cache';self.tools=self.d/'bin'
  for p in [self.root/'rtl',self.root/'tests',self.tools]:p.mkdir(parents=True)
  (self.root/'rtl/a.v').write_text('initial source');(self.root/'tests/tb_small.sv').write_text('test');(self.root/'tests/data.txt').write_text('fixture')
  self.tool('iverilog','pass');self.tool('vvp',"print('ALL_SMALL_PASS')")
 def tool(self,name,code):
  p=self.tools/name;p.write_text('#!/usr/bin/env python3\n'+code+'\n');p.chmod(0o755)
 def run_case(self,identity=None):return run_one(self.root,self.cache,self.tools,'small',10,False,identity or {'version':'one'})
 def tearDown(self):self.tmp.cleanup()
 def test_reuse(self):
  self.assertEqual(self.run_case()['status'],'FRESH_PASS');self.assertEqual(self.run_case()['status'],'REUSED_NOT_FRESH')
 def test_source_change(self):
  a=self.run_case();(self.root/'rtl/a.v').write_text('changed');b=self.run_case();self.assertNotEqual(a['key'],b['key']);self.assertEqual(b['status'],'FRESH_PASS')
 def test_fixture_change(self):
  a=self.run_case();(self.root/'tests/data.txt').write_text('changed');self.assertNotEqual(a['key'],self.run_case()['key'])
 def test_tool_change(self):self.assertNotEqual(self.run_case()['key'],self.run_case({'version':'two'})['key'])
 def test_corrupt_log(self):
  a=self.run_case();(self.cache/a['key']/'run.log').write_text('ALL_SMALL_PASS\ntampered');self.assertEqual(self.run_case()['status'],'FRESH_PASS')
 def test_zero_exit_fatal_no_receipt(self):
  self.tool('vvp',"print('Fatal: unsafe');print('ALL_SMALL_PASS')")
  with self.assertRaises(AssertionError):self.run_case()
  self.assertFalse(list(self.cache.rglob('result.json')))
 def test_compile_failure(self):
  self.tool('iverilog','raise SystemExit(2)')
  with self.assertRaises(AssertionError):self.run_case()
 def test_lock(self):
  a=self.run_case();(self.cache/a['key']/'run.log').unlink();(self.cache/a['key']/'RUNNING.lock').touch()
  with self.assertRaises(FileExistsError):self.run_case()
if __name__=='__main__':unittest.main()
