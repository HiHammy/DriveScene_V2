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
protocol=js(C/'phase67_scaling_confirmation_selection.json');assert protocol['source_sha']['src/v2/phase67_scaling_geometry_test.py']==sha(Path(__file__));assert protocol['split_sha']==sha(C/'phase67_scaling_split.json')
co='test';split=js(C/'phase67_scaling_split.json');names=[s['name'] for s in split['test']];logs={s['name']:s['log_token'] for s in split['test']}
O=V/'phase67_scaling_geometry_test';O.mkdir(exist_ok=False)
root=V/'phase67_scaling_motion_test'
features=[];meta=[];sources=[];schema=None
measurements=collections.defaultdict(list)
for r in read(root/'measurement_rows.csv'):measurements[r['scene']].append(r)
motion=collections.defaultdict(dict)
for r in read(root/'motion_rows.csv'):motion[(r['scene'],r['frame'],r['id'])][r['method']]=r
timing={(r['scene'],r['frame']):r for r in read(root/'frame_timing.csv')}
for scene in names:
 cache=V/'phase67_scaling_test_cache'/scene
 actor=V/'phase67_scaling_actor_test'/scene/'actors_gap0.csv'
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
assert schema==js(C/'phase6_geometry_train_selection.json')['features']
np.savez_compressed(O/'features.npz',X=X,Y=Y)
write(O/'feature_index.csv',[{k:('' if isinstance(v,float) and not math.isfinite(v) else v) for k,v in r.items()} for r in meta])
write(O/'source_manifest.csv',sources);dump(O/'feature_schema.json',schema)
dump(O/'summary.json',dict(cohort=co,history_rows=len(X),common_labeled=int(valid.sum()),scope='Identical Phase6 causal feature extraction; no model fit, confirmation only.',sha256={p.name:sha(p) for p in O.iterdir()}))
print('SCALING VELOCITY FEATURES',len(X),int(valid.sum()),flush=True)
