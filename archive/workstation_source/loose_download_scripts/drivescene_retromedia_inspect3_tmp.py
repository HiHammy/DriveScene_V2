from pathlib import Path
import numpy as np,csv,json
h=Path('/home/michael');r=h/'DriveScene-phase3';v=r/'results/v2/phase3_independent_validation';p=next((v/'frames').glob('*.npz'));z=np.load(p);print(p.name,[(k,z[k].shape,str(z[k].dtype)) for k in z.files])
p=v/'scenes/scene-0107.csv';print(p.open().readline());print(p.open().readlines()[1][:1000])
for p in [r/'src/v2/evaluate_phase3_independent_validation.py',r/'src/v2/evaluate_phase3_expanded_mini.py',r/'src/v2/evaluate_segformer_b2.py',h/'DriveScene/src/v2/evaluate_metric_depth_final_holdout.py']:
 print('\n',p.name)
 lines=p.read_text().splitlines()
 for i,l in enumerate(lines):
  if any(x in l for x in ['infer_image','predict_seg','load_state_dict','from_pretrained','np.savez','semantic','depth_model','seg_model','def load','def predict','def infer','image_path','image_size']) and not l.strip().startswith('#'):
   print(i+1,l[:180])
print('meta',list((h/'datasets/nuscenes_trainval').glob('v1.0*')))
