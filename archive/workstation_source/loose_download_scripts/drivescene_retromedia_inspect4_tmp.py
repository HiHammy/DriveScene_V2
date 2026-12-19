from pathlib import Path
import json
h=Path('/home/michael');r=h/'DriveScene-phase7';p=h/'DriveScene-phase3'
for n in [1,2]:
 lines=(r/f'docs/V2/phase{n}_project_log.md').read_text().splitlines()
 print('PHASE',n)
 for l in [l for l in lines if any(x in l.lower() for x in ['best_lane','recovered_20261214_best','frozen','0.3524'])][-12:]:print(l[:650])
for n,lo,hi in [('evaluate_phase3_depth_only_free_space.py',1,160),('evaluate_phase3_semantic_gated_free_space.py',90,158),('train_segformer_b2.py',100,180)]:
 s=(p/'src/v2'/n).read_text().splitlines();print(n,'\n'.join(s[lo-1:hi]))
z=json.loads((p/'results/v2/phase3_independent_validation/summary.json').read_text())['scene_metadata']
for k,v in z.items():
 if 'rain' in v['description'].lower() or 'night' in v['description'].lower():print(k,v)
