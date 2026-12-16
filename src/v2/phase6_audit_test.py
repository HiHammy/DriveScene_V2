"""Phase6F independent saved-output audit, no parameter changes.
Recalculate scores from raw saved predictions/targets, verify provenance and log bootstrap.
"""
from pathlib import Path
import csv,json,hashlib,collections,math
import numpy as np
import joblib
R=Path(__file__).resolve().parents[2];V=R/'results/v2';C=R/'configs/v2';O=V/'phase6_final_audit';O.mkdir(exist_ok=False)
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def js(p):return json.loads(p.read_text())
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def write(p,rows):
 if not rows:return
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def dump(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
f=js(C/'phase6_frozen_test_selection.json');split=js(C/'phase6_frozen_split.json');assert sha(C/'phase6_frozen_split.json')==f['split_sha']
assert sha(C/'phase6_geometry_protocol.json')==f['protocol_sha']
assert sha(C/'phase6_geometry_train_selection.json')==f['train_selection_sha']
assert sha(V/'phase6_geometry_development/summary.json')==f['development_summary_sha']
for p,h in f['source_sha'].items():assert sha(R/p)==h,p
model=V/'phase6_geometry_train'/(f['candidate']+'.joblib');assert sha(model)==f['model_sha']
nshard=0
for scene in f['test_scenes']:
 for root in [V/'phase6_test_cache'/scene,V/'phase6_actor_test'/scene]:
  q=js(root/'summary.json')
  for p,h in q['sha256'].items():assert sha(root/p)==h,(root,p);nshard+=1
  if root.parent.name=='phase6_actor_test':
   for gap in [0,1,2,4,6]:
    rr=read(root/f'actors_gap{gap}.csv')
    assert len(rr)==len({(r['frame'],r['id']) for r in rr})
for root in [V/'phase6_motion_test',V/'phase6_geometry_test',V/'phase6_gap_test']:
 for p,h in js(root/'summary.json')['sha256'].items():assert sha(root/p)==h
G=V/'phase6_geometry_test';meta=read(G/'feature_index.csv');data=np.load(G/'features.npz')
X=data['X'];Y=data['Y'];assert len(X)==len(meta)
assert js(G/'feature_schema.json')==js(C/'phase6_geometry_train_selection.json')['features']
target=np.array([[float(r['target_x']) if r['target_x'] else np.nan,float(r['target_y']) if r['target_y'] else np.nan] for r in meta]);assert np.allclose(target,Y,equal_nan=True)
Q=np.array([[[float(r['q00']),float(r['q01'])],[float(r['q10']),float(r['q11'])]] for r in meta])
assert np.allclose(np.einsum('nji,njk->nik',Q,Q),np.eye(2),atol=1e-12)
vel=np.einsum('nij,nj->ni',Q,Y)
pred=np.einsum('nij,nj->ni',Q,joblib.load(model).predict(X))
lookup={(r['scene'],r['frame'],r['id']):i for i,r in enumerate(meta)}
raw={(r['scene'],r['frame'],r['id']):r for r in read(V/'phase6_motion_test/measurement_rows.csv')}
rows=[];errors=collections.defaultdict(list);seen=set();maxdiff=0.;count=collections.Counter()
for r in read(G/'predictions.csv'):
 k=r['scene'],r['frame'],r['id'];i=lookup[k];m=meta[i];method=r['method'];p=np.array([float(r['vx']),float(r['vy'])])
 assert (method,*k) not in seen;seen.add((method,*k))
 if method==f['candidate']:maxdiff=max(maxdiff,float(np.max(np.abs(p-pred[i]))))
 if method=='zero':assert np.array_equal(p,np.zeros(2))
 if method=='cv_kf':assert np.allclose(p,[float(m['kf_x']),float(m['kf_y'])])
 count[method]+=1
 if r['reference_valid']!='1':assert not np.isfinite(vel[i]).all();continue
 assert np.allclose(vel[i],[float(raw[k]['ref_vx']),float(raw[k]['ref_vy'])])
 e=float(np.linalg.norm(p-vel[i]));assert abs(e-float(r['vector_error_mps']))<1e-9
 s=float(np.linalg.norm(vel[i]));assert abs(s-float(r['reference_speed_mps']))<1e-9
 ev=np.array([float(m['ego_vx']),float(m['ego_vy'])]);los=np.array([float(m['los_x']),float(m['los_y'])]);los/=max(np.linalg.norm(los),1e-9)
 closing=float(-np.dot(p-ev,los));ce=abs(closing-float(m['ref_closing'])) if m['ref_closing'] else None
 if ce is not None:assert abs(ce-float(r['closing_error_mps']))<1e-9
 longitudinal=float((Q[i].T@(p-ev))[0]);longref=float((Q[i].T@(vel[i]-ev))[0])
 rows.append(dict(method=method,scene=k[0],frame=k[1],id=k[2],log=r['log'],cls=raw[k]['cls'],range_m=float(raw[k]['ego_range_m']),prev_reference_same=int(raw[k]['prev_reference_same']),ref_speed_mps=s,vector_error_mps=e,closing_error_mps=ce,speed_error_mps=abs(np.linalg.norm(p)-s),yaw_longitudinal_error_mps=abs(longitudinal-longref)))
assert maxdiff<1e-9 and len(set(count.values()))==1 and next(iter(count.values()))==len(meta)
write(O/'verified_rows.csv',rows)
agg=[]
for method in sorted(count):
 for name,fil in [('all',lambda r:True),('stationary',lambda r:r['ref_speed_mps']<.5),('slow',lambda r:.5<=r['ref_speed_mps']<2),('moving',lambda r:r['ref_speed_mps']>=2),('near',lambda r:r['range_m']<10),('mid',lambda r:10<=r['range_m']<30),('far',lambda r:r['range_m']>=30),('same_prior_ref',lambda r:r['prev_reference_same']==1),('other_prior_ref',lambda r:r['prev_reference_same']==0)]+[(f'class_{cl}',lambda r,cl=cl:r['cls']==cl) for cl in sorted({r['cls'] for r in rows})]:
  a=[r for r in rows if r['method']==method and fil(r)]
  if not a:continue
  e=np.array([r['vector_error_mps'] for r in a]);ce=[r['closing_error_mps'] for r in a if r['closing_error_mps'] is not None]
  agg.append(dict(method=method,group=name,n=len(a),vector_mae_mps=float(e.mean()),vector_rmse_mps=float(np.sqrt((e**2).mean())),closing_mae_mps=float(np.mean(ce)) if ce else None,speed_mae_mps=float(np.mean([r['speed_error_mps'] for r in a])),yaw_longitudinal_mae_mps=float(np.mean([r['yaw_longitudinal_error_mps'] for r in a]))))
write(O/'verified_comparison.csv',agg)
for r in read(G/'metrics.csv'):
 a=next(x for x in agg if x['method']==r['method'] and x['group']==r['group'])
 for k in ['vector_mae_mps','vector_rmse_mps','closing_mae_mps']:assert abs(a[k]-float(r[k]))<1e-9
 assert a['n']==int(r['n'])
cand=f['candidate'];get=lambda m,g:next(r for r in agg if r['method']==m and r['group']==g)
z=get('zero','all');a=get(cand,'all');kf=get('cv_kf','moving');zm=get('zero','moving');cm=get(cand,'moving');cs=get(cand,'stationary')
gates=dict(vector=a['vector_mae_mps']<=.95*z['vector_mae_mps'],closing=a['closing_mae_mps']<=.95*z['closing_mae_mps'],moving=cm['vector_mae_mps']<=zm['vector_mae_mps']-.5*(zm['vector_mae_mps']-kf['vector_mae_mps']),stationary=cs['vector_mae_mps']<=1.25)
# paired cluster bootstrap for both primary improvements
logs=sorted({r['log'] for r in rows});pairs=[]
for l in logs:
 d={}
 for m in ['zero',cand]:
  rr=[r for r in rows if r['method']==m and r['log']==l]
  d[m]=[sum(r['vector_error_mps'] for r in rr),sum(r['closing_error_mps'] for r in rr if r['closing_error_mps'] is not None),len(rr)]
 pairs.append([d['zero'][0],d[cand][0],d['zero'][1],d[cand][1],d['zero'][2]])
write(O/'log_paired_counts.csv',[dict(log=l,zero_error_sum=p[0],candidate_error_sum=p[1],zero_closing_sum=p[2],candidate_closing_sum=p[3],n=p[4]) for l,p in zip(logs,pairs)])
pairs=np.array(pairs);rng=np.random.default_rng(42);boot=pairs[rng.integers(0,len(pairs),(10000,len(pairs)))].sum(1)
iv=1-boot[:,1]/boot[:,0];ic=1-boot[:,3]/boot[:,2]
# Recompute gap position errors from raw point and reference, and verify formulas/no measurement update on hypotheses.
gap=read(V/'phase6_gap_test/predictions.csv');ge=[]
for r in gap:
 xy=np.array([float(r['x']),float(r['y'])]);last=np.array([float(r['last_x']),float(r['last_y'])]);v=np.array([float(r['vx']),float(r['vy'])]);fac={'hold':0,'cv_raw_anchor':1,'cv_scaled_025':.25}[r['method']]
 assert np.allclose(xy,last+fac*v*float(r['age_s']),atol=1e-9,rtol=0)
 if r['supported']=='1':
  err=float(np.linalg.norm(xy-[float(r['reference_x']),float(r['reference_y'])]));assert abs(err-float(r['surface_to_centroid_error_m']))<1e-9
  ge.append((r,err))
gm=[]
for m in ['hold','cv_raw_anchor','cv_scaled_025']:
 for scenario in ['all','natural','masked']:
  aa=[e for r,e in ge if r['method']==m and (scenario=='all' or (r['gap_frames']=='0')==(scenario=='natural'))]
  gm.append(dict(method=m,scenario=scenario,n=len(aa),mean_error_m=float(np.mean(aa)),rmse_m=float(np.sqrt(np.mean(np.square(aa))))))
  orig=next(r for r in read(V/'phase6_gap_test/comparison.csv') if r['method']==m and r['scenario']==scenario and r['age_bin']=='all')
  assert int(orig['n'])==len(aa) and abs(float(orig['mean_error_m'])-np.mean(aa))<1e-9
write(O/'verified_gap_comparison.csv',gm)
summary=dict(candidate=cand,scenes=len(f['test_scenes']),frames=sum(s['nbr_samples'] for s in split['test']),log_count=len(logs),verified_shard_files=nshard,verified_prediction_rows=len(seen),model_replay_max_abs_difference=maxdiff,common_labeled=a['n'],all_history_rows=len(meta),metric_observed_rows=len(raw),gates=gates,all_gates_pass=all(gates.values()),vector_improvement=1-a['vector_mae_mps']/z['vector_mae_mps'],closing_improvement=1-a['closing_mae_mps']/z['closing_mae_mps'],vector_improvement_ci95=np.percentile(iv,[2.5,97.5]).tolist(),closing_improvement_ci95=np.percentile(ic,[2.5,97.5]).tolist(),moving_required_max_mps=zm['vector_mae_mps']-.5*(zm['vector_mae_mps']-kf['vector_mae_mps']),gap=gm,comparison=[r for r in agg if r['group'] in ['all','stationary','moving','slow']],scope='Recomputed errors from saved feature targets/outputs and verified frozen model inference from saved features. Not independent upstream detector, tracker, reference or feature extraction. Five-log bootstrap limited; historical recording-log exposure. Gap diagnostic uses TTL2 pool, not Phase5 learned-selected emissions. No tuning.')
dump(O/'summary.json',summary)
print('FINAL AUDIT',json.dumps(summary),flush=True)
