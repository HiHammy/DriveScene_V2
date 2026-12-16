"""Phase6 adaptive motion estimator: train-only grouped out-of-fold selection.
All model inputs are causal; evaluation reference is joined after feature extraction.
"""
from pathlib import Path
import csv,json,hashlib,collections,math,argparse
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import LeaveOneGroupOut
import joblib
R=Path(__file__).resolve().parents[2];V=R/'results/v2';C=R/'configs/v2'
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,rows):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def js(p):return json.loads(p.read_text())
def dump(p,q):p.write_text(json.dumps(q,indent=2,allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
features=['sigma','range','history_count','history_span','kf_speed','fd_speed','ema_speed','wls_speed','net_displacement','net_over_noise','path_length','direction_consistency','kf_wls_disagreement','car','truck','bus','pedestrian','bicycle','motorcycle']
def extract(root):
 measurements=read(root/'measurement_rows.csv');motion=read(root/'motion_rows.csv');frames={(r['scene'],r['frame']):r for r in read(root/'frame_timing.csv')}
 mm=collections.defaultdict(dict)
 for r in motion:mm[r['scene'],r['frame'],r['id']][r['method']]=r
 histories=collections.defaultdict(list);X=[];meta=[]
 for r in measurements:
  key=r['scene'],r['id'];p=np.array([float(r['raw_x']),float(r['raw_y'])]);t=float(r['ts']);s=float(r['sigma_proxy']);h=histories[key]
  if h and t-h[-1][0]>2.05:h.clear()
  h.append((t,p,s));h[:]=[x for x in h if t-x[0]<=2.05]
  assert len(h)==int(r['history_count'])
  rows=mm[r['scene'],r['frame'],r['id']];k=rows['cv_kf']
  if k['valid']!='1':continue
  vec=lambda m:np.array([float(rows[m]['vx']),float(rows[m]['vy'])])
  vv=vec('cv_kf');fd=vec('fd');ema=vec('ema');wls=vec('wls');net=np.linalg.norm(p-h[0][1]);path=sum(np.linalg.norm(y[1]-x[1]) for x,y in zip(h,h[1:]));span=t-h[0][0]
  vals=[s,float(r['ego_range_m']),len(h),span,np.linalg.norm(vv),np.linalg.norm(fd),np.linalg.norm(ema),np.linalg.norm(wls),net,net/math.sqrt(s*s+h[0][2]**2),path,net/max(path,1e-9),np.linalg.norm(vv-wls)]+[float(int(r['cls'])==i) for i in [2,7,5,0,1,3]]
  X.append(vals);meta.append(dict(**r,kf_vx=vv[0],kf_vy=vv[1],kf_closing=k['radial_closing_mps'],zero_closing=rows['zero']['radial_closing_mps'],ref_closing=k['reference_radial_closing_mps']))
 return np.array(X),meta
def scores(meta,weights):
 vv=np.array([[r['kf_vx'],r['kf_vy']] for r in meta]);pred=vv*weights[:,None]
 out=[]
 for i,r in enumerate(meta):
  ref=np.array([float(r['ref_vx']),float(r['ref_vy'])]) if r['ref_vx'] else None
  e=float(np.linalg.norm(pred[i]-ref)) if ref is not None else None
  c=float(r['zero_closing'])+weights[i]*(float(r['kf_closing'])-float(r['zero_closing'])) if r['kf_closing'] else None
  out.append(dict(scene=r['scene'],frame=r['frame'],id=r['id'],weight=float(weights[i]),vx=float(pred[i,0]),vy=float(pred[i,1]),reference_valid=int(ref is not None),ref_speed_mps=float(np.linalg.norm(ref)) if ref is not None else None,vector_error_mps=e,radial_closing_mps=c,closing_error_mps=abs(c-float(r['ref_closing'])) if c is not None and r['ref_closing'] else None))
 return out
def metrics(rows,method):
 rr=[r for r in rows if r['reference_valid']];out=[]
 for name,f in [('all',lambda r:True),('stationary',lambda r:r['ref_speed_mps']<.5),('slow',lambda r:.5<=r['ref_speed_mps']<2),('moving',lambda r:r['ref_speed_mps']>=2)]:
  a=[r for r in rr if f(r)];e=[r['vector_error_mps'] for r in a];c=[r['closing_error_mps'] for r in a if r['closing_error_mps'] is not None]
  out.append(dict(method=method,group=name,n=len(a),vector_mae_mps=float(np.mean(e)),vector_rmse_mps=float(np.sqrt(np.mean(np.square(e)))),closing_mae_mps=float(np.mean(c))))
 return out
ap=argparse.ArgumentParser();ap.add_argument('--cohort',choices=['train','development'],required=True);args=ap.parse_args()
split=js(C/'phase6_frozen_split.json');protocol=js(C/'phase6_adaptive_protocol.json')
root=V/('phase6_motion_train' if args.cohort=='train' else 'phase6_motion_development');O=V/('phase6_adaptive_'+args.cohort);O.mkdir(exist_ok=False)
X,meta=extract(root);logs={s['name']:s['log_token'] for s in split[args.cohort]};assert set(r['scene'] for r in meta)<=set(logs)
known=np.array([bool(r['ref_vx']) for r in meta]);y=np.array([int(np.hypot(float(r['ref_vx']),float(r['ref_vy']))>=2) if r['ref_vx'] else -1 for r in meta]);groups=np.array([logs[r['scene']] for r in meta])
# deterministic physics-inspired noise-aware shrinkage, and supervised probability of motion.
speed=X[:,4];support=X[:,9];weights={'zero':np.zeros(len(X)),'cv_kf':np.ones(len(X))}
for c in [.5,1.,2.]:weights['shrink_'+str(c)]=np.clip((support-c)/max(c,.5),0,1)
for c in [.5,1.,2.]:weights['speed_gate_'+str(c)]=(speed>=c).astype(float)
for c in [.25,.5,.75]:weights['fixed_scale_'+str(c)]=np.full(len(X),c)
if args.cohort=='train':
 p=np.zeros(len(X));folds=[]
 for fit,hold in LeaveOneGroupOut().split(X,y,groups):
  fit=fit[known[fit]];model=make_pipeline(StandardScaler(),LogisticRegression(C=1,max_iter=1000))
  model.fit(X[fit],y[fit]);p[hold]=model.predict_proba(X[hold])[:,1]
  folds.append(dict(held_log=str(groups[hold[0]]),fit_labeled=len(fit),hold_rows=len(hold)))
 final=make_pipeline(StandardScaler(),LogisticRegression(C=1,max_iter=1000));final.fit(X[known],y[known]);joblib.dump(final,O/'motion_gate.joblib')
 dump(O/'folds.json',folds)
else:
 freeze=js(C/'phase6_adaptive_frozen_train_selection.json');train=V/'phase6_adaptive_train'
 assert sha(train/'motion_gate.joblib')==freeze['model_sha']
 final=joblib.load(train/'motion_gate.joblib');p=final.predict_proba(X)[:,1]
weights['learned_soft']=p
for c in [.3,.5,.7]:weights['learned_gate_'+str(c)]=(p>=c).astype(float)
if args.cohort=='development':
 allowed=js(C/'phase6_adaptive_frozen_train_selection.json')['variants'];weights={k:weights[k] for k in allowed}
allmetrics=[];allrows=[]
for k,w in weights.items():
 rr=scores(meta,w);allmetrics.extend(metrics(rr,k));allrows.extend([dict(method=k,**r) for r in rr])
write(O/'metrics.csv',allmetrics);write(O/'predictions.csv',allrows)
write(O/'features.csv',[dict(scene=r['scene'],frame=r['frame'],id=r['id'],label=int(y[i]),motion_score=float(p[i]),**dict(zip(features,X[i]))) for i,r in enumerate(meta)])
def get(k,g):return next(r for r in allmetrics if r['method']==k and r['group']==g)
z=get('zero','all');zm=get('zero','moving');kf=get('cv_kf','moving')
# Gate before development: pooled vector and closing MAE must improve over stationary >=5%;
# moving MAE must retain >=50% of KF improvement over zero. Stationary MAE <=1.25 m/s.
def qualifies(k):
 a=get(k,'all');b=get(k,'moving');c=get(k,'stationary')
 return a['vector_mae_mps']<=.95*z['vector_mae_mps'] and a['closing_mae_mps']<=.95*z['closing_mae_mps'] and b['vector_mae_mps']<=zm['vector_mae_mps']-.5*(zm['vector_mae_mps']-kf['vector_mae_mps']) and c['vector_mae_mps']<=1.25
qualified=[k for k in weights if k not in ['zero','cv_kf'] and qualifies(k)]
rank=sorted(qualified,key=lambda k:get(k,'all')['vector_mae_mps'])
summary=dict(cohort=args.cohort,common_labeled=int(known.sum()),all_history_rows=len(X),auc=float(roc_auc_score(y[known],p[known])),qualified=rank,metrics=allmetrics,scope='Training uses log-out-of-fold learned scores. Development uses model refit on all training logs only. No reference at inference. Same common valid history rows; no test. Motion probability is uncalibrated relevance to speed >=2 m/s.')
dump(O/'summary.json',summary)
if args.cohort=='train':
 # freeze one best heuristic and one best learned candidate by pooled MAE, regardless of whether they pass training gate, for diagnostic comparison
 heuristic=min([k for k in weights if k not in ['zero','cv_kf'] and not k.startswith('learned')],key=lambda k:get(k,'all')['vector_mae_mps'])
 learned=min([k for k in weights if k.startswith('learned')],key=lambda k:get(k,'all')['vector_mae_mps'])
 dump(O/'proposed_selection.json',dict(variants=['zero','cv_kf',heuristic,learned],model_sha=sha(O/'motion_gate.joblib'),train_summary_sha=sha(O/'summary.json'),train_qualified=rank))
print('ADAPTIVE',args.cohort,'qualified',rank,'auc',summary['auc'])
for r in allmetrics:
 if r['group']=='all':print(r)
