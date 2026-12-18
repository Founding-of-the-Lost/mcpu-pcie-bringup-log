from pathlib import Path
import importlib.util,json
p=Path(__file__).resolve().parents[1];spec=importlib.util.spec_from_file_location('decode',p/'tools/decode-prbs.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
v=0x4d435042|(25<<32)|(1<<40)|(123<<48)|((0x3f)<<80)|((1<<23)<<96)|(100<<160)|((5*(1<<23)+1)<<224)
assert mod.decode(v)['internal_prbs_pass'] and mod.decode(v)['completed_window_pass']
assert mod.decode(v&~(15<<80))['completed_window_pass'] and not mod.decode(v&~(15<<80))['internal_prbs_pass']
assert not mod.decode(v|(1<<128))['internal_prbs_pass']
try:mod.decode((v&~(255<<32))|(23<<32))
except ValueError:pass
else:raise AssertionError('Wrong artifact identity accepted')
try:mod.decode(v|(1<<89))
except ValueError:pass
else:raise AssertionError('Reserved bits accepted')
log='STATUS_LAYOUT=USER1_PRBS_256_V25\nSTATUS_JTAG_HZ=3000000\n'+''.join('STATUS_WORD='+str(v+(i<<48))+'\n' for i in range(12))
r=mod.parse(log);assert len(r['frames'])==12 and not r['invalid_frames'] and r['system_progress_observed'] and r['all_records_internal_prbs_pass']
(p/'tests/DECODER-TESTS.json').write_text(json.dumps({'pass':True,'synthetic_only':True,'checks':['validpass','cleanerrorreject','wrongversionreject','reservedreject','12frameparse']},indent=2));print('DECODER_TESTS_PASS')
