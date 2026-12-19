import csv,json,numpy as np
from pathlib import Path
H=Path('/home/michael'); A=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase11_Audit/11A')
s=list(csv.DictReader((A/'failure_review_shortlist.csv').open()))
p=H/'DriveScene-phase3/results/v2/phase3_independent_validation'
z=np.load(next((p/'frames').glob('scene-0630*'+s[0]['frame']+'*.npz')))
print('P3',[(k,z[k].shape,str(z[k].dtype),np.unique(z[k]).tolist()[:15]) for k in z.files])
r=list(csv.DictReader((p/'scenes/scene-0630.csv').open()))
print('P3 VARIANTS',[(x['variant'],x['range'],x['false_free_cells'],x['occupied_tp'],x['reference_occupied']) for x in r if x['token']==s[0]['frame']])
for k,dirs in {4:['phase4p_online_test/scene-0064','phase4p_test_cache/scene-0064'],5:['phase5_actor_test/scene-0191','phase5_actor_test/scene-1048']}.items():
 p=H/f'DriveScene-phase{k}/results/v2'
 for x in dirs:
  print(x)
  for f in sorted((p/x).iterdir()):
   if f.suffix=='.csv':
    rr=csv.DictReader(f.open());print(f.name,rr.fieldnames,str(next(rr,None))[:600])
   elif f.suffix=='.json':print(f.name, f.read_text()[:500])
   else: print(f.name,f.stat().st_size)
p=H/'DriveScene-phase6/results/v2/phase6_geometry_test'
print('P6 features', (p/'feature_schema.json').read_text())
print('P6 methods', set(r['method'] for r in csv.DictReader((p/'predictions.csv').open())))
p=H/'DriveScene-phase8/results/v2/phase8_G'
a=list(csv.DictReader((p/'conditioned_propagated_ellipse_rows.csv').open()))
z=np.load(p/'conditioned_propagated_ellipse_geometry.npz')
v=next((i,r) for i,r in enumerate(a) if r['scene']=='scene-0332' and r['frame']=='1' and r['id']=='15')
i,r=v
print('P8 miss',i,r,'pred',z['prediction'][i], 'ref',z['reference'][i], 'Q',z['ellipse_shape'][i])
