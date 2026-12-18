from pathlib import Path
import importlib.util
r=Path(__file__).resolve().parent/'tools'
for name in ['decode-x4.py','decode-rx-diagnostic.py','decode-oob.py','decode-frequency.py','decode-history.py']:
 spec=importlib.util.spec_from_file_location('_preflight_'+name.replace('-','_').replace('.','_'),r/name)
 module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
print('ALL_DECODER_DEPENDENCIES_IMPORT_PASS')
