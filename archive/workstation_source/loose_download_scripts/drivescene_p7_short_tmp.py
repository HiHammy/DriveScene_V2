from pathlib import Path
import json,csv
R=Path('/home/michael/DriveScene-phase7');V=R/'results/v2';A=R/'docs/V2/artifacts/phase7'
for p in [V/'phase67_scaling_models/train_selection.json',V/'phase67_scaling_confirmation/summary.json',A/'train_summary.json',A/'temporal_train_summary.json',A/'refinement_train_proposed_selection.json']:
 x=json.loads(p.read_text());print(p.name,[(k,str(v)[:1800]) for k,v in x.items() if k not in ('sha256','metrics','bootstrap','source_hashes')][:20])
print('split',list(json.loads((R/'configs/v2/phase7_frozen_split.json').read_text()).keys()))
