"""Phase6 train-only pilot; causal motion estimates, evaluation labels kept separate."""
from pathlib import Path
import csv,json,math,hashlib,collections,time,argparse
import numpy as np
from pyquaternion import Quaternion
R=Path(__file__).resolve().parents[2];P=Path('/home/michael/DriveScene-phase5');K=Path('/home/michael/DriveScene-phase4/results/v2/phase4p_compact_cache');D=Path('/home/michael/datasets/nuscenes_trainval/v1.0-trainval')
ap=argparse.ArgumentParser();ap.add_argument('--cohort',choices=['test'],default='test');args=ap.parse_args();O=R/'results/v2'/'phase67_scaling_motion_test';O.mkdir(exist_ok=False)
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def js(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,q):p.write_text(json.dumps(q,indent=2,allow_nan=False)+'\n')
def write(p,rows):
 assert rows
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
protocol=js(R/'configs/v2/phase6_pilot_protocol.json');selection=js(R/'configs/v2/phase67_scaling_confirmation_selection.json');assert selection['source_sha']['src/v2/phase67_scaling_motion_test.py']==sha(Path(__file__));names=selection['test_scenes'];assert set(names).isdisjoint(protocol['train_scenes']+protocol['development_scenes'])
frames={};poses={};rows={};src=[]
for n in names:
 base=R/'results/v2/phase67_scaling_actor_test'/n;cache=R/'results/v2/phase67_scaling_test_cache'/n
 for root in [base,cache]:
  meta=js(root/'summary.json')
  for k,h in meta['sha256'].items():assert sha(root/k)==h,(root,k)
 frames[n]=[x for x in read(cache/'frames.csv') if x['camera']=='CAM_FRONT']
 poses[n]={int(x['frame']):x['ego_pose'] for x in js(cache/'frame_geometry.json') if x['camera']=='CAM_FRONT'}
 rows[n]=[r for r in read(base/'actors_gap0.csv') if r['variant']=='ttl_20']
 assert all(r['variant']=='ttl_20' for r in rows[n])
 for x in [base/'actors_gap0.csv',cache/'frames.csv',cache/'frame_geometry.json',cache/'summary.json']:src.append(dict(path=str(x),sha256=sha(x)))
 print('PILOT SOURCE',n,len(frames[n]),len(rows[n]),flush=True)
sample_tokens={f['sample_token'] for fs in frames.values() for f in fs};samples={s['token']:s for s in js(D/'sample.json') if s['token'] in sample_tokens}
# Ground truth annotations for only the pilot scenes. Full file read is metadata only, no test scoring.
annotations=[a for a in js(D/'sample_annotation.json') if a['sample_token'] in sample_tokens]
ann={a['token']:a for a in annotations}; lookup={(a['sample_token'],a['instance_token']):a for a in annotations}
def refvel(a,center):
 prev=ann.get(a['prev']);nxt=ann.get(a['next'])
 if center and prev and nxt:lo,hi=prev,nxt
 elif prev:lo,hi=prev,a
 elif center and nxt:lo,hi=a,nxt
 else:return None
 dt=(samples[hi['sample_token']]['timestamp']-samples[lo['sample_token']]['timestamp'])/1e6
 if not 0<dt<=1.6:return None
 return (np.array(hi['translation'][:2])-np.array(lo['translation'][:2]))/dt
def transform_rate(v,ego_v,rot,p):
 rel=v-ego_v
 return float((rot.T@np.r_[rel,0.])[0]),float(-np.dot(rel,p)/max(np.linalg.norm(p),1e-9))
def vec(r,keys):return np.array([float(r[k]) for k in keys])
methods=['zero','fd','ema','wls','cv_kf']
class State:
 def __init__(self):self.hist=[];self.ema=None;self.x=None;self.P=None
 def step(self,t,p,sigma):
  # p in global XY; no reference IDs or future frames passed in.
  if self.hist and t-self.hist[-1][0]>2.05:self.__init__()
  if self.hist:
   pt,pp,ps=self.hist[-1];dt=t-pt;assert dt>0
   fd=(p-pp)/dt;self.ema=fd.copy() if self.ema is None else .35*fd+.65*self.ema
   F=np.eye(4);F[:2,2:]=np.eye(2)*dt
   L=np.vstack((np.eye(2)*dt**2/2,np.eye(2)*dt))
   Q=L@L.T*4. # acceleration std 2 m/s^2, pilot fixed
   self.x=F@self.x;self.P=F@self.P@F.T+Q
   H=np.eye(4)[:2];V=np.eye(2)*sigma**2;gain=np.linalg.solve(H@self.P@H.T+V,H@self.P).T
   self.x=self.x+gain@(p-H@self.x);J=np.eye(4)-gain@H;self.P=J@self.P@J.T+gain@V@gain.T
  else:
   fd=None;self.x=np.r_[p,[0.,0.]];self.P=np.diag([sigma**2,sigma**2,100.,100.])
  self.hist.append((t,p.copy(),sigma));self.hist=[h for h in self.hist if t-h[0]<=2.05]
  wls=None
  if len(self.hist)>=2:
   tt=np.array([h[0]-t for h in self.hist]);zz=np.array([h[1]-p for h in self.hist]);w=np.sqrt(np.array([1/max(h[2]**2,1.) for h in self.hist]))
   X=np.column_stack((np.ones(len(tt)),tt));wls=np.linalg.lstsq(X*w[:,None],zz*w[:,None],rcond=None)[0][1]
  return dict(zero=np.zeros(2),fd=fd,ema=self.ema,wls=wls,cv_kf=self.x[2:].copy() if fd is not None else None)
# Synthetic causality sanity: noiseless 4,-2 m/s and stationary actor with 5 m/s moving ego.
st=State();r=st.step(0,np.array([100.,200.]),1.);assert r['fd'] is None
r=st.step(.5,np.array([102.,199.]),1.);assert np.allclose(r['fd'],[4,-2]) and np.allclose(r['wls'],[4,-2])
r=st.step(1.1,np.array([104.4,197.8]),1.);assert np.allclose(r['wls'],[4,-2])
assert np.allclose(transform_rate(np.zeros(2),np.array([5.,0]),np.eye(3),np.array([20.,0])),[-5.,5.])
r=st.step(4,np.array([120.,200.]),1.);assert r['fd'] is None
dump(O/'selftest.json',dict(passed=5,scope='first observation, exact constant velocity FD/WLS, irregular time, ego closing, gap reset'))
out=[];frame_rows=[];raw=[];counts=collections.Counter()
for n in names:
 fby={int(f['frame']):f for f in frames[n]};state={};last_ref={};last_pose=None;egos={}
 for i,f in sorted(fby.items()):
  pose=poses[n][i];p=np.array(pose['translation'][:2]);t=int(pose['timestamp'])/1e6;rot=Quaternion(pose['rotation']).rotation_matrix
  v=(p-last_pose[1])/(t-last_pose[0]) if last_pose else None
  last_pose=(t,p);egos[i]=(p,v,rot)
  frame_rows.append(dict(scene=n,frame=i,camera_timestamp_us=f['timestamp_us'],sample_timestamp_us=samples[f['sample_token']]['timestamp'],camera_minus_sample_s=(int(f['timestamp_us'])-samples[f['sample_token']]['timestamp'])/1e6,ego_x=p[0],ego_y=p[1],ego_vx=None if v is None else v[0],ego_vy=None if v is None else v[1]))
 for r in rows[n]:
  if r['status']!='observed':counts['hypothesis_not_update']+=1;continue
  counts['observed']+=1
  if not r['raw_surface_x'] or not r['raw_surface_y']:counts['no_current_metric']+=1;continue
  counts['current_metric']+=1
  i=int(r['frame']);f=fby[i];tid=r['id'];t=float(r['ts']);p=vec(r,['raw_surface_x','raw_surface_y']);sigma=math.sqrt(max(float(r['cov_xx']),1.))
  # estimator before any reference lookup
  st=state.setdefault(tid,State());pred=st.step(t,p,sigma)
  ego,ev,rot=egos[i];rid=r['reference_id'];a=lookup.get((f['sample_token'],rid));rv=refvel(a,True) if a else None;rb=refvel(a,False) if a else None
  prev=last_ref.get(tid);same=bool(prev and rid and prev==rid);last_ref[tid]=rid
  raw.append(dict(scene=n,frame=i,ts=t,id=tid,cls=r['cls'],raw_x=p[0],raw_y=p[1],sigma_proxy=sigma,reference_id=rid,prev_reference_same=int(same),reference_center_x=a['translation'][0] if a else None,reference_center_y=a['translation'][1] if a else None,ref_vx=rv[0] if rv is not None else None,ref_vy=rv[1] if rv is not None else None,ref_backward_vx=rb[0] if rb is not None else None,ref_backward_vy=rb[1] if rb is not None else None,ego_range_m=np.linalg.norm(p-ego),history_count=len(st.hist)))
  for method,v in pred.items():
   valid=v is not None;err=float(np.linalg.norm(v-rv)) if valid and rv is not None else None;speed_err=abs(np.linalg.norm(v)-np.linalg.norm(rv)) if err is not None else None
   # common LOS uses reference centroid for metric evaluation, estimate rate separately uses actual measured surface LOS.
   lon=closing=rlon=rclosing=None
   if ev is not None and valid:
    lon,closing=transform_rate(v,ev,rot,p-ego)
    if rv is not None:rlon,rclosing=transform_rate(rv,ev,rot,np.array(a['translation'][:2])-ego)
   out.append(dict(scene=n,frame=i,ts=t,id=tid,cls=r['cls'],method=method,valid=int(valid),reference_valid=int(rv is not None),prev_reference_same=int(same),common_history=int(pred['fd'] is not None),range_m=np.linalg.norm(p-ego),ref_speed_mps=np.linalg.norm(rv) if rv is not None else None,vx=v[0] if valid else None,vy=v[1] if valid else None,vector_error_mps=err,speed_error_mps=speed_err,relative_longitudinal_mps=lon,reference_longitudinal_mps=rlon,radial_closing_mps=closing,reference_radial_closing_mps=rclosing))
 print('PILOT SCENE COMPLETE',n,flush=True)
write(O/'motion_rows.csv',out);write(O/'measurement_rows.csv',raw);write(O/'frame_timing.csv',frame_rows);write(O/'source_manifest.csv',src)
summary=[]
for method in methods:
 a=[r for r in out if r['method']==method and r['reference_valid'] and r['common_history'] and r['valid']]
 e=np.array([r['vector_error_mps'] for r in a]);sp=np.array([r['speed_error_mps'] for r in a]);cl=[abs(r['radial_closing_mps']-r['reference_radial_closing_mps']) for r in a if r['reference_radial_closing_mps'] is not None]
 summary.append(dict(method=method,n=len(a),vector_mae_mps=float(e.mean()),vector_rmse_mps=float(np.sqrt(np.mean(e**2))),speed_mae_mps=float(sp.mean()),closing_mae_mps=float(np.mean(cl))))
write(O/'comparison.csv',summary);dump(O/'summary.json',dict(scope='Phase7 sealed test; fixed estimators only. No model selection or development/test scoring. Reference is sample-timestamp finite difference, camera timestamp offset retained. Common valid history subset. Ego rate uses backward pose derivative; reference rate uses same ego velocity, true annotation LOS vs measured surface LOS.',counts=dict(counts),scenes=names,frames=len(frame_rows),comparison=summary,timing_abs_max_s=max(abs(r['camera_minus_sample_s']) for r in frame_rows),sha256={p.name:sha(p) for p in O.iterdir()}))
print('PHASE6 PILOT COMPLETE',json.dumps(summary),flush=True)
