import json
from pathlib import Path
p=Path.home()/'DriveScene-phase7/configs/v2/phase4p_frozen_split.json'
x=json.loads(p.read_text())
for k,v in x.items():
 print(k,type(v).__name__,len(v) if isinstance(v,(dict,list)) else str(v)[:100], str(v[:1])[:200] if isinstance(v,list) else '')
