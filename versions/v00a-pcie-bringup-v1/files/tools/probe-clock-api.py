import json
from pathlib import Path
names=[n for n in dir(ctx) if any(s in n.lower() for s in ['pip','wire','bel'])]
Path('/opt/mcpu-pcie-bringup-v1/artifacts/CLOCK-API.json').write_text(json.dumps(names))
print(names)
raise SystemExit(0)
