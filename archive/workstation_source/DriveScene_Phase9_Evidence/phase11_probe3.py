from pathlib import Path
import csv,json
home=Path('/home/michael')
files=[(4,'phase4p_audit/scene_metrics.csv'),(4,'phase4p_audit/duplicate_events.csv'),(5,'phase5_final_audit/verified_actor_scene_metrics.csv'),(6,'phase6_geometry_test/predictions.csv'),(6,'phase6_gap_test/predictions.csv'),(8,'phase8_G/conditioned_propagated_ellipse_rows.csv'),(8,'phase8_G/8G_current_TTC_rows.csv')]
for phase,f in files:
 p=home/f'DriveScene-phase{phase}/results/v2'/f
 with p.open() as h:
  r=csv.DictReader(h);print(f, list(r.fieldnames));a=next(r);print(str(a)[:1500])
p=home/'DriveScene-phase3/results/v2/phase3_independent_validation/summary.json'
x=json.loads(p.read_text());print('phase3 keys',x.keys());print('subkeys',[(k,list(v.keys())[:12] if isinstance(v,dict) else type(v).__name__) for k,v in x.items()])
