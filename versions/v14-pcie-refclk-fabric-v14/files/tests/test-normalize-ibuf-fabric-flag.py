#!/usr/bin/env python3
"""Guard failures and exact real-artifact replay for the clear-only normalizer."""
from pathlib import Path
import copy, hashlib, importlib.util, json, unittest
R=Path('/opt/mcpu-pcie-refclk-fabric-v14');B=Path('/opt/mcpu-pcie-rx-diagnostic-v13')
spec=importlib.util.spec_from_file_location('normalizer',R/'tools/normalize-ibuf-fabric-flag.py');tool=importlib.util.module_from_spec(spec);spec.loader.exec_module(tool)
PART='xc7k325tffg676-2';PREFIX='GTX_COMMON_X219Y179.IBUFDS_GTE2_Y1';FLAG=PREFIX+'.IN_USE'
def fixture(mixed=True):
 ib={'type':'IBUFDS_GTE2','parameters':{},'connections':{'CEB':['0'],'I':[2],'IB':[3],'O':[10]},'port_directions':{'CEB':'input','I':'input','IB':'input','O':'output'}}
 gt={'type':'GTXE2_CHANNEL','parameters':{},'connections':{'GTREFCLK1':[10]},'port_directions':{'GTREFCLK1':'input'}}
 cells={'ref':ib,'gt':gt}
 if mixed:
  ib['connections']['ODIV2']=[11];ib['port_directions']['ODIV2']='output';cells['fabric']={'type':'BUFG','parameters':{},'connections':{'I':[11],'O':[12]},'port_directions':{'I':'input','O':'output'}}
 pre={'modules':{'top':{'cells':cells,'ports':{}}}}
 routed={'modules':{'top':{'cells':{'ref':{'type':'IBUFDS_GTE2','attributes':{'NEXTPNR_BEL':'IBUFDS_GTE2_X0Y1/IBUFDS_GTE2'},'connections':{'O':[110],'ODIV2':[111]}},'gt':{'type':'GTXE2_CHANNEL','parameters':{'_GTREFCLK1_USED':'1'}}},'ports':{}}}}
 if mixed:routed['modules']['top']['cells']['fabric']={'type':'BUFGCTRL','connections':{'I0':[111],'O':[112]}}
 grid={'GTX_COMMON_X219Y179':{'type':'GTX_COMMON','sites':{'IBUFDS_GTE2_X0Y0':'IBUFDS_GTE2','IBUFDS_GTE2_X0Y1':'IBUFDS_GTE2'}}}
 text='# literal comment stays\n'+FLAG+'\n'+PREFIX+'.CLKCM_CFG\n'+PREFIX+'.CLKRCV_TRST\nUNRELATED.FEATURE\n'
 return pre,routed,text,grid
class GuardTests(unittest.TestCase):
 def run_case(self,case):return tool.normalize(*case,PART)
 def reject(self,case):
  with self.assertRaises(tool.GuardError):self.run_case(case)
 def test_gt_only_retains_flag(self):
  case=fixture(False);text,report=self.run_case(case);self.assertEqual(text,case[2]);self.assertEqual(report['features_removed'],[])
 def test_mixed_fabric_removes_only_flag(self):
  case=fixture();saved=copy.deepcopy(case);text,report=self.run_case(case);self.assertEqual(text,case[2].replace(FLAG+'\n',''));self.assertEqual(report['features_removed'],[FLAG]);self.assertEqual(case,saved)
 def test_already_correct_is_exact_noop(self):
  a,b,text,g=fixture();text=text.replace(FLAG+'\n','');out,report=self.run_case((a,b,text,g));self.assertEqual(out,text);self.assertEqual(report['features_removed'],[])
 def test_shared_O_fabric_clock_also_proven(self):
  a,b,text,g=fixture();a['modules']['top']['cells']['fabric']['connections']['I']=[10];b['modules']['top']['cells']['fabric']['connections']['I0']=[110];del a['modules']['top']['cells']['ref']['connections']['ODIV2'];del a['modules']['top']['cells']['ref']['port_directions']['ODIV2'];out,report=self.run_case((a,b,text,g));self.assertNotIn(FLAG,out);self.assertEqual(report['sources'][0]['fabric_clock_consumers'][0]['source_output'],'O')
 def test_multiple_clock_drivers_rejected(self):
  a,b,t,g=fixture();a['modules']['top']['cells']['extra']={'type':'BUFG','connections':{'O':[11]},'port_directions':{'O':'output'}};self.reject((a,b,t,g))
 def test_ambiguous_tile_mapping_rejected(self):
  a,b,t,g=fixture();g['SECOND']=copy.deepcopy(next(iter(g.values())));self.reject((a,b,t,g))
 def test_ambiguous_top_rejected(self):
  a,b,t,g=fixture();a['modules']['second']=copy.deepcopy(a['modules']['top']);self.reject((a,b,t,g))
 def test_blackbox_library_implementation_is_ignored(self):
  a,b,t,g=fixture();a['modules']['primitive']={'attributes':{'blackbox':'1'},'cells':{'body':{'type':'LUT1'}}};out,_=self.run_case((a,b,t,g));self.assertNotIn(FLAG,out)
 def test_duplicate_flag_rejected(self):
  a,b,t,g=fixture();self.reject((a,b,t+FLAG+'\n',g))
 def test_expression_assignment_rejected(self):
  a,b,t,g=fixture();self.reject((a,b,t.replace(FLAG,FLAG+' = expression()'),g))
 def test_unknown_gte_setting_rejected(self):
  a,b,t,g=fixture();a['modules']['top']['cells']['ref']['parameters']['NEW_UNKNOWN']='1';self.reject((a,b,t,g))
 def test_disabled_buffer_rejected(self):
  a,b,t,g=fixture();a['modules']['top']['cells']['ref']['connections']['CEB']=['1'];self.reject((a,b,t,g))
 def test_wrong_reference_use_flag_rejected(self):
  a,b,t,g=fixture();b['modules']['top']['cells']['gt']['parameters']['_GTREFCLK1_USED']='0';self.reject((a,b,t,g))
 def test_packed_fabric_clock_disconnected_rejected(self):
  a,b,t,g=fixture();b['modules']['top']['cells']['fabric']['connections']['I0']=[999];self.reject((a,b,t,g))
 def test_packed_fabric_consumer_removed_rejected(self):
  a,b,t,g=fixture();del b['modules']['top']['cells']['fabric'];self.reject((a,b,t,g))
 def test_unknown_fabric_consumer_rejected(self):
  a,b,t,g=fixture();a['modules']['top']['cells']['fabric']['type']='UNKNOWN';self.reject((a,b,t,g))
 def test_gt_only_missing_flag_rejected_without_insertion(self):
  a,b,t,g=fixture(False);self.reject((a,b,t.replace(FLAG+'\n',''),g))
 def test_unqualified_part_rejected(self):
  with self.assertRaises(tool.GuardError):tool.normalize(*fixture(),'xc7a100tcsg324-1')
 def test_real_v13_replays_exact_v14_without_candidate_mutation(self):
  pre=json.loads((B/'artifacts/endpoint-input.json').read_text());routed=json.loads((B/'routes/seed-3/routed.json').read_text());old=(B/'routes/seed-3/endpoint.fasm').read_text();grid=json.loads(Path('/opt/mcpu-toolchain-source/prjxray-db/kintex7/xc7k325t/tilegrid.json').read_text())
  candidate=R/'routes/seed-3/assembly/mcpu-pcie-refclk-fabric-v14.bit';before=hashlib.sha256(candidate.read_bytes()).hexdigest()
  output,report=tool.normalize(pre,routed,old,grid,PART)
  self.assertEqual(output.encode(),(R/'routes/seed-3/endpoint.fasm').read_bytes());self.assertEqual(report['features_removed'],[FLAG])
  self.assertEqual(hashlib.sha256(candidate.read_bytes()).hexdigest(),before);self.assertEqual(before,'071c1f56f98f5eac97bac8406d97e50f91bd2f4d4462893d491a0720a13fbf15')
  replay=R/'artifacts/NORMALIZER-REPLAY.json';report=json.loads(replay.read_text());report.update(exact_byte_replay_of_v14_fasm=True,qualified_candidate_sha256_unchanged=before,one_bit_proof_reference='artifacts/SINGLE-FEATURE-BIT-AUDIT.json');replay.write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':
 suite=unittest.defaultTestLoader.loadTestsFromTestCase(GuardTests)
 result=unittest.TextTestRunner(verbosity=2).run(suite)
 (R/'tests/NORMALIZER-TEST-RESULT.json').write_text(json.dumps({'pass':result.wasSuccessful(),'tests_run':result.testsRun,'failures':len(result.failures),'errors':len(result.errors),'scope':'Guard/unit tests plus exact v13-to-v14 built-artifact replay; no hardware.'},indent=2)+'\n')
 raise SystemExit(0 if result.wasSuccessful()else 1)
