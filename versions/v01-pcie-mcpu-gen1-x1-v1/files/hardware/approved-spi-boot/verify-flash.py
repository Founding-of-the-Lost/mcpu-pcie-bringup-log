from pathlib import Path
import sys,json,hashlib
r=Path(__file__).resolve().parent;m=json.loads((r/'APPROVAL-AND-INPUTS.json').read_text());phase=sys.argv[1]
for name,h in m['expected_sha256'].items():assert hashlib.sha256((r/name).read_bytes()).hexdigest()==h,'Input hash mismatch: '+name
image=(r/'approved-image.bin').read_bytes();assert len(image)==m['payload_bytes'];before=(r/'pre-write-flash.bin').read_bytes();assert len(before)==m['flash_bytes'];assert hashlib.sha256(before).hexdigest()==m['expected_sha256']['flash-full32m-a.bin'],'Flash changed since original backup; stop without writing'
assert all(b==255 for b in before[len(image):]),'Unexpected original data outside proposed image range'
result={'phase':phase,'pre_write_flash_matches_original_backup':True,'image_payload_bytes':len(image)}
if phase=='after':
 actual=(r/'post-write-flash.bin').read_bytes();expected=image+before[len(image):];assert actual==expected,'Full flash readback mismatch';result.update(full_flash_matches_expected=True,post_write_sha256=hashlib.sha256(actual).hexdigest())
elif phase!='before':raise AssertionError('Unknown phase')
(r/('VERIFY-'+phase.upper()+'.json')).write_text(json.dumps(result,indent=2));print(json.dumps(result))
