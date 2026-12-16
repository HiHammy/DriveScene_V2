"""Phase 6E: causal camera-geometry velocity regression; no final test during fit.
All references are scoring/training targets only. Fit across recording logs.
"""
from pathlib import Path
import csv,json,hashlib,collections,argparse,math,warnings
import numpy as np
from pyquaternion import Quaternion
from sklearn.linear_model import Ridge
from sklearn.ensemble import ExtraTreesRegressor, HistGradientBoostingRegressor
from sklearn.multioutput import MultiOutputRegressor
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import LeaveOneGroupOut
import joblib
R=Path(__file__).resolve().parents[2];V=R/'results/v2';C=R/'configs/v2'
P=Path('/home/michael/DriveScene-phase5/results/v2');K=Path('/home/michael/DriveScene-phase4/results/v2/phase4p_compact_cache')
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def js(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def write(p,rows):
 if not rows:return
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
ap=argparse.ArgumentParser();ap.add_argument('--cohort',choices=['test'],required=True);args=ap.parse_args()
co=args.cohort
if co=='test':
 frozen=js(C/'phase7_frozen_test_selection.json')
 assert frozen['source_sha']['src/v2/phase7_geometry_test.py']==sha(Path(__file__))
 assert frozen['split_sha']==sha(C/'phase7_frozen_split.json')
split=js(C/'phase7_frozen_split.json');names=[s['name'] for s in split[co]];logs={s['name']:s['log_token'] for s in split[co]}
O=V/('phase7_geometry_'+co);O.mkdir(exist_ok=False)
root=V/('phase7_motion_'+co)
features=[];meta=[];sources=[];schema=None
measurements=collections.defaultdict(list)
for r in read(root/'measurement_rows.csv'):measurements[r['scene']].append(r)
motion=collections.defaultdict(dict)
for r in read(root/'motion_rows.csv'):motion[(r['scene'],r['frame'],r['id'])][r['method']]=r
timing={(r['scene'],r['frame']):r for r in read(root/'frame_timing.csv')}
for scene in names:
 cache=(V/'phase7_test_cache' if co=='test' else K)/scene
 actor=(V/'phase7_actor_test' if co=='test' else P/('phase5_learned_train' if co=='train' else 'phase5_actor_development'))/scene/'actors_gap0.csv'
 for p in [cache/'frame_geometry.json',actor]:sources.append(dict(path=str(p),sha256=sha(p)))
 geom={str(x['frame']):x for x in js(cache/'frame_geometry.json') if x['camera']=='CAM_FRONT'}
 actors={(r['frame'],r['id']):r for r in read(actor) if r['variant']=='ttl_20' and r['status']=='observed' and r['raw_surface_x'] and r['raw_surface_y']}
 assert len(actors)==len(measurements[scene])
 hists=collections.defaultdict(list)
 for r in measurements[scene]:
  f=r['frame'];tid=r['id'];a=actors[f,tid];g=geom[f];t=float(r['ts'])
  pos=np.array([float(a[k]) for k in ['raw_surface_x','raw_surface_y','raw_surface_z']])
  ego=np.array(g['ego_pose']['translation']);rot=Quaternion(g['ego_pose']['rotation']).rotation_matrix
  yaw=math.atan2(rot[1,0],rot[0,0]);Q=np.array([[math.cos(yaw),-math.sin(yaw)],[math.sin(yaw),math.cos(yaw)]])
  cal=g['calibration'];camrot=rot@Quaternion(cal['rotation']).rotation_matrix;campos=ego+rot@np.array(cal['translation']);intr=np.array(cal['camera_intrinsic'])
  box=np.array(json.loads(a['last_box']));sz=np.maximum(box[2:]-box[:2],1)
  cam=camrot.T@(pos-campos);uv=(box[:2]+box[2:])/2
  bearing=np.array([(uv[0]-intr[0,2])/intr[0,0],(uv[1]-intr[1,2])/intr[1,1]])
  h=hists[tid]
  if h and t-h[-1]['t']>2.05:h.clear()
  h.append(dict(t=t,pos=pos,sz=sz,bearing=bearing,z=cam[2],campos=campos))
  h[:]=[x for x in h if t-x['t']<=2.05]
  assert len(h)==int(r['history_count'])
  mm=motion[scene,f,tid];kf=mm['cv_kf']
  if kf['valid']!='1':continue
  # Causal geometry features: prior metric position projected into current camera.
  d={};ev=timing[scene,f];ego_v=np.array([float(ev['ego_vx']),float(ev['ego_vy'])]) if ev['ego_vx'] else np.zeros(2)
  for k,v in zip(['ego_vx','ego_vy'],Q.T@ego_v):d[k]=v
  for k,v in zip(['local_x','local_y'],Q.T@(pos-ego)[:2]):d[k]=v
  d.update(sigma=float(r['sigma_proxy']),range=float(r['ego_range_m']),history_count=len(h),span=t-h[0]['t'],depth=cam[2],log_w=math.log(sz[0]),log_h=math.log(sz[1]),bearing_u=bearing[0],bearing_v=bearing[1],hits=float(a['hits']),confidence_proxy=float(a['score']))
  for method in ['fd','ema','wls','cv_kf']:
   v=Q.T@np.array([float(mm[method]['vx']),float(mm[method]['vy'])])
   d[method+'_x'],d[method+'_y']=v
  for nm,prev in [('last',h[-2]),('first',h[0])]:
   dt=t-prev['t'];assert dt>0
   static=camrot.T@(prev['pos']-campos);delta=Q.T@(pos-prev['pos'])[:2]/dt
   bstatic=static[:2]/max(static[2],.5)
   d.update({nm+'_dx':delta[0],nm+'_dy':delta[1],nm+'_bearing_resid_u':(bearing[0]-bstatic[0])/dt,nm+'_bearing_resid_v':(bearing[1]-bstatic[1])/dt,nm+'_log_w_rate':math.log(sz[0]/prev['sz'][0])/dt,nm+'_log_h_rate':math.log(sz[1]/prev['sz'][1])/dt,nm+'_depth_rate':(cam[2]-static[2])/dt,nm+'_scale_resid_h':(math.log(sz[1]/prev['sz'][1])-math.log(max(prev['z'],.5)/max(static[2],.5)))/dt})
  path=sum(np.linalg.norm(y['pos'][:2]-x['pos'][:2]) for x,y in zip(h,h[1:]));net=np.linalg.norm(pos[:2]-h[0]['pos'][:2]);d['net_over_path']=net/max(path,1e-9)
  for i in [2,7,5,0,1,3]:d['class_'+str(i)]=float(int(r['cls'])==i)
  if schema is None:schema=list(d)
  assert list(d)==schema
  x=np.clip(np.array(list(d.values())), -1000,1000);assert np.isfinite(x).all()
  # Reference target joined only after extracting all model inputs.
  ref=np.array([float(r['ref_vx']),float(r['ref_vy'])]) if r['ref_vx'] else None
  target=Q.T@ref if ref is not None else [np.nan,np.nan]
  features.append(x);meta.append(dict(scene=scene,frame=f,id=tid,log=logs[scene],q00=Q[0,0],q01=Q[0,1],q10=Q[1,0],q11=Q[1,1],target_x=target[0],target_y=target[1],ego_vx=ego_v[0],ego_vy=ego_v[1],los_x=pos[0]-ego[0],los_y=pos[1]-ego[1],ref_closing=float(kf['reference_radial_closing_mps']) if kf['reference_radial_closing_mps'] else None,kf_x=float(kf['vx']),kf_y=float(kf['vy']),ref_valid=int(ref is not None)))
 print('FEATURES',co,scene,len(features),flush=True)
X=np.array(features);Y=np.array([[r['target_x'],r['target_y']] for r in meta]);valid=np.isfinite(Y).all(1);group=np.array([r['log'] for r in meta]);Q=np.array([[[r['q00'],r['q01']],[r['q10'],r['q11']]] for r in meta])
world=lambda x:np.einsum('nij,nj->ni',Q,x)
target=world(Y);refspeed=np.linalg.norm(target,axis=1);ego=np.array([[r['ego_vx'],r['ego_vy']] for r in meta]);los=np.array([[r['los_x'],r['los_y']] for r in meta]);los/=np.maximum(np.linalg.norm(los,axis=1)[:,None],1e-9)
clref=np.array([np.nan if r['ref_closing'] is None else r['ref_closing'] for r in meta])
def evaluate(name,pred):
 e=np.linalg.norm(pred-target,axis=1);cl=-np.sum((pred-ego)*los,axis=1);ce=np.abs(cl-clref);res=[]
 for g,mask in [('all',valid),('stationary',valid&(refspeed<.5)),('slow',valid&(refspeed>=.5)&(refspeed<2)),('moving',valid&(refspeed>=2))]:
  res.append(dict(method=name,group=g,n=int(mask.sum()),vector_mae_mps=float(e[mask].mean()),vector_rmse_mps=float(np.sqrt(np.mean(e[mask]**2))),closing_mae_mps=float(np.nanmean(ce[mask]))))
 rows=[dict(method=name,scene=r['scene'],frame=r['frame'],id=r['id'],log=r['log'],vx=pred[i,0],vy=pred[i,1],reference_valid=int(valid[i]),reference_speed_mps=refspeed[i] if valid[i] else '',vector_error_mps=e[i] if valid[i] else '',closing_error_mps=ce[i] if valid[i] and np.isfinite(ce[i]) else '') for i,r in enumerate(meta)]
 return res,rows
def model(name):
 if name=='ridge':return make_pipeline(StandardScaler(),Ridge(alpha=30))
 if name=='extra_trees':return ExtraTreesRegressor(n_estimators=80,min_samples_leaf=12,max_features=.8,random_state=42,n_jobs=1)
 if name=='hgb_l1':return MultiOutputRegressor(HistGradientBoostingRegressor(loss='absolute_error',max_iter=100,max_leaf_nodes=15,min_samples_leaf=30,l2_regularization=3,random_state=42))
 if name=='mlp':return make_pipeline(StandardScaler(),MLPRegressor(hidden_layer_sizes=(32,16),alpha=.1,max_iter=100,batch_size=128,random_state=42,learning_rate_init=.002))
 raise ValueError(name)
methods=['ridge','extra_trees','hgb_l1','mlp']
preds={'zero':np.zeros((len(X),2)),'cv_kf':np.array([[r['kf_x'],r['kf_y']] for r in meta])}
if co=='train':
 for m in methods:
  pr=np.zeros((len(X),2))
  for fit,hold in LeaveOneGroupOut().split(X,Y,group):
   fit=fit[valid[fit]];est=model(m);est.fit(X[fit],Y[fit]);pr[hold]=est.predict(X[hold])
  preds[m]=world(pr);est=model(m);est.fit(X[valid],Y[valid]);joblib.dump(est,O/(m+'.joblib'))
  print('OOF',m,flush=True)
else:
 freeze=js(C/'phase6_geometry_train_selection.json');m=freeze['candidate'];p=Path('/home/michael/DriveScene-phase6/results/v2/phase6_geometry_train')/(m+'.joblib');assert sha(p)==freeze['model_sha'];assert schema==freeze['features'];preds[m]=world(joblib.load(p).predict(X))
# Add previously frozen learned gate diagnostic to common comparison, if available.
if co!='test':
 adaptive={(r['scene'],r['frame'],r['id']):r for r in read(V/('phase6_adaptive_'+co)/'predictions.csv') if r['method']=='learned_gate_0.7'}
 assert len(adaptive)==len(meta)
 preds['previous_gate']=np.array([[float(adaptive[r['scene'],r['frame'],r['id']]['vx']),float(adaptive[r['scene'],r['frame'],r['id']]['vy'])] for r in meta])
allmetrics=[];allrows=[]
for m,p in preds.items():
 a,b=evaluate(m,p);allmetrics+=a;allrows+=b
def get(m,g):return next(r for r in allmetrics if r['method']==m and r['group']==g)
z=get('zero','all');zm=get('zero','moving');kf=get('cv_kf','moving')
def gate(m):
 a=get(m,'all');b=get(m,'moving');s=get(m,'stationary')
 return bool(a['vector_mae_mps']<=.95*z['vector_mae_mps'] and a['closing_mae_mps']<=.95*z['closing_mae_mps'] and b['vector_mae_mps']<=zm['vector_mae_mps']-.5*(zm['vector_mae_mps']-kf['vector_mae_mps']) and s['vector_mae_mps']<=1.25)
qualified=[m for m in preds if m not in ['zero','cv_kf','previous_gate'] and gate(m)]
if co=='train':
 best=min(qualified or methods,key=lambda m:get(m,'all')['vector_mae_mps'])
 dump(O/'proposed_selection.json',dict(candidate=best,model_sha=sha(O/(best+'.joblib')),features=schema,train_qualified=qualified))
write(O/'metrics.csv',allmetrics);write(O/'predictions.csv',allrows);write(O/'source_manifest.csv',sources)
np.savez_compressed(O/'features.npz',X=X,Y=Y)
write(O/'feature_index.csv',[{k:('' if isinstance(v,float) and not math.isfinite(v) else v) for k,v in r.items()} for r in meta])
dump(O/'feature_schema.json',schema)
dump(O/'summary.json',dict(cohort=co,common_labeled=int(valid.sum()),history_rows=len(X),features=len(schema),qualified=qualified,metrics=allmetrics,scope='Causal box scale/bearing, static-projection residual and metric history; local XY regression transformed to global. Train OOF by log, dev/test frozen model. Reference center finite-difference proxy. No calibrated uncertainty.',sha256={p.name:sha(p) for p in O.iterdir()}))
print('GEOMETRY',co,'qualified',qualified,flush=True)
for r in allmetrics:
 if r['group'] in ['all','moving','stationary']:print(r,flush=True)
