import unittest
from parallel_checks import passed
class AcceptanceTests(unittest.TestCase):
 def test_valid(self):self.assertTrue(passed(0,'ALL_CONTEXT_PASS commands=3\n'))
 def test_zero_exit_fatal(self):self.assertFalse(passed(0,'Fatal: bad\nALL_CONTEXT_PASS\n'))
 def test_upper_fatal(self):self.assertFalse(passed(0,'FATAL: bad\nALL_CONTEXT_PASS\n'))
 def test_error(self):self.assertFalse(passed(0,' ERROR: bad\nALL_CONTEXT_PASS\n'))
 def test_missing(self):self.assertFalse(passed(0,'done\n'))
 def test_failed_exit(self):self.assertFalse(passed(1,'ALL_CONTEXT_PASS\n'))
 def test_partial_marker(self):self.assertFalse(passed(0,'ALL_CONTEXT_PASSING\n'))
 def test_embedded_marker(self):self.assertFalse(passed(0,'echo ALL_CONTEXT_PASS\n'))
if __name__=='__main__':unittest.main()
