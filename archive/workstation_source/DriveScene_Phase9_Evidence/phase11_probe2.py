from pathlib import Path
dirs=[(3,'phase3_independent_validation'),(4,'phase4p_audit'),(4,'phase4p_online_test'),(5,'phase5_final_audit'),(5,'phase5_actor_test'),(6,'phase6_geometry_test'),(6,'phase6_gap_test'),(7,'phase67_scaling_confirmation'),(8,'phase8_G')]
for i,n in dirs:
 p=Path(f'/home/michael/DriveScene-phase{i}/results/v2')/n
 print(f'{i}/{n}:')
 for q in sorted(p.iterdir()):
  if q.is_file():
   print(' ',q.name,round(q.stat().st_size/1e6,2),'MB')
