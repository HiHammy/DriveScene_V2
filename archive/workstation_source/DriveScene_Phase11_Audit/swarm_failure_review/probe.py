from pathlib import Path
import csv,json,numpy as np
H=Path('/home/michael'); A=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase11_Audit/11A')
for name in ['failure_visual_review/visual_provenance.csv','failure_review_shortlist.csv']:
 p=A/name
 with p.open() as f:
  r=csv.DictReader(f);print(name,r.fieldnames,next(r))
for k,patterns in {3:['phase3_independent_validation/scenes/scene-0630.csv','phase3_independent_validation/*','phase3_integrated_evidence_v2/*'],4:['phase4p_audit/*','phase4p_online_test/*','phase4p_test_cache/*'],5:['phase5_final_audit/*','phase5_actor_test/*'],6:['phase6_geometry_test/*','phase6_motion_test/*','phase6_final_audit/*'],7:['phase67_scaling_data_test/*','phase67_scaling_confirmation/*'],8:['phase8_G/*']}.items():
 r=H/f'DriveScene-phase{k}/results/v2'
 for pattern in patterns:
  for f in sorted(r.glob(pattern))[:25]:
   if f.is_dir():
    print(k,f.relative_to(r), 'DIR', len(list(f.iterdir())))
   elif f.suffix=='.csv':
    with f.open() as fp:
     rr=csv.DictReader(fp); row=next(rr,None);print(k,f.name, f.stat().st_size,'HEADERS',rr.fieldnames, 'sample',str(row)[:300])
   elif f.suffix=='.npz':
    with np.load(f) as z:print(k,f.name,[(n,z[n].shape) for n in z.files])
   else: print(k,f.relative_to(r), f.stat().st_size)
