from pathlib import Path
import numpy as np, csv, cv2, matplotlib, PIL
r=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase10_Footage')
e=r/'Phase10_Expanded_Evidence'
for p in [e/'10K_causal_forecast_v1/P10_015/forecast_paths.npz',e/'10H_relative_depth_cache/P10_015/depth.npz',e/'10J_tracking_v1/P10_015/states.npz']:
 z=np.load(p,allow_pickle=False)
 print(p.name, [(k,z[k].shape,str(z[k].dtype)) for k in z.files])
 if 'forecast' in p.name: print([(k,str(z[k][100])[:400]) for k in z.files if z[k].ndim and len(z[k])>100][:15])
print('versions',matplotlib.__version__,cv2.__version__)
with open(e/'10L_aligned_downstream_v1/J_summary/cohort_variant_summary.csv') as f:
 rows=list(csv.DictReader(f)); print('variants', sorted({x['variant'] for x in rows}));print('scopes', sorted({x['scope'] for x in rows}))
for name in ['H_summary/cohort_equal_clip_summary.csv','I_summary/cohort_motion_summary.csv']:
 with open(e/'10L_aligned_downstream_v1'/name) as f: print(name, next(csv.reader(f)))
for name in ['cohort_tracking_propagation.csv','cohort_motion_chain.csv','cohort_depth_alignment.csv','cross_domain_gate_only.csv']:
 with open(e/'10N_aligned_synthesis_v1_iofix'/name) as f: print(name,next(csv.reader(f)))
