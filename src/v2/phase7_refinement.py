"""Phase7D train-only refinement, then frozen candidate development comparison."""
from pathlib import Path
import csv,json,hashlib,collections,argparse,time
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.multioutput import MultiOutputRegressor
import joblib
R=Path(__file__).resolve().parents[2];V=R/'results/v2';C=R/'configs/v2'
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def js(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def write(p,a):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(a[0]),lineterminator='\n');w.writeheader();w.writerows(a)
ap=argparse.ArgumentParser();ap.add_argument('--cohort',choices=['train','development'],required=True);co=ap.parse_args().cohort
protocol=js(C/'phase7_development_protocol.json');assert sha(C/'phase7_frozen_split.json')==protocol['split_sha']
O=V/('phase7_refinement_'+co);O.mkdir(exist_ok=False)
P=V/('phase7_temporal_'+co);B=V/('phase7_kinematic_'+co)
for root in [P,B]:
 for n,h in js(root/'summary.json')['sha256'].items():assert sha(root/n)==h
d=np.load(P/'features.npz');X=d['X'];T=d['query_times'];Y=d['target_local_displacement'];A=d['anchor'];Ref=d['reference'];Q=d['rotation'];Base=d['baseline']
meta=read(P/'feature_index.csv');known=np.isfinite(Y).all((1,2));logs=np.array([r['log'] for r in meta]);schema=js(P/'feature_schema.json')['static']
assert schema[21:23]==['cv_kf_x','cv_kf_y'];kf=X[:,21:23];assert np.isfinite(X).all()
Z=np.concatenate([np.broadcast_to(X[:,None,:],(len(X),6,46)),T[:,:,None]],axis=2)
target=Y/T[:,:,None];assert np.isfinite(target[known]).all()
def est():return MultiOutputRegressor(HistGradientBoostingRegressor(loss='absolute_error',max_iter=100,max_leaf_nodes=15,min_samples_leaf=30,l2_regularization=3,random_state=42))
def train(kind,fit,hold,label):
 y=target[fit]-(kf[fit,None,:] if kind=='residual' else 0)
 model=est();model.fit(Z[fit].reshape(-1,47),y.reshape(-1,2))
 pred=model.predict(Z[hold].reshape(-1,47)).reshape(-1,6,2)
 if kind=='residual':pred+=kf[hold,None,:]
 joblib.dump(model,O/(kind+'_'+label+'.joblib'),compress=3)
 return pred*T[hold,:,None]
def world(local):return np.einsum('nij,ntj->nti',Q,local)
def evaluate(m,p):
 ab=np.linalg.norm(p-Ref,axis=2);de=np.linalg.norm((p-A[:,None,:])-world(Y),axis=2)
 mm=[];rows=[]
 for h in [2,4,6]:
  for g in ['all','stationary','slow','moving']:
   mask=known & np.array([g=='all' or r['motion_group']==g for r in meta])
   if mask.any():mm.append(dict(method=m,horizon_s=h/2,group=g,n=int(mask.sum()),absolute_ade_m=float(ab[mask,:h].mean()),absolute_fde_m=float(ab[mask,h-1].mean()),displacement_ade_m=float(de[mask,:h].mean()),displacement_fde_m=float(de[mask,h-1].mean())))
 for i,r in enumerate(meta):
  for j in range(6):rows.append(dict(method=m,**r,step=j+1,elapsed_s=float(T[i,j]),pred_x=float(p[i,j,0]),pred_y=float(p[i,j,1]),absolute_error_m=float(ab[i,j]) if known[i] else '',displacement_error_m=float(de[i,j]) if known[i] else ''))
 return mm,rows
start=time.monotonic();preds={}
if co=='train':
 for kind in ['direct','residual']:
  pred=np.zeros_like(Y)
  for j,l in enumerate(sorted(set(logs))):
   fit=np.where(known&(logs!=l))[0];hold=np.where(logs==l)[0]
   pred[hold]=train(kind,fit,hold,f'fold{j}');print('REFINEMENT',kind,'fold',j+1,'/8',flush=True)
  preds[kind]=A[:,None,:]+world(pred)
  train(kind,np.where(known)[0],np.arange(len(X)),'full')
 preds['blend']=.5*(preds['direct']+Base)
else:
 f=js(C/'phase7_refinement_selection.json');kind='direct' if f['candidate']=='blend' else f['candidate'];p=V/'phase7_refinement_train'/(kind+'_full.joblib');assert sha(p)==f['model_sha']
 model=joblib.load(p);pred=model.predict(Z.reshape(-1,47)).reshape(-1,6,2)
 if kind=='residual':pred+=kf[:,None,:]
 pos=A[:,None,:]+world(pred*T[:,:,None])
 preds[f['candidate']]=.5*(pos+Base) if f['candidate']=='blend' else pos
metrics=[];rows=[]
for r in read(B/'comparison.csv')+read(P/'metrics.csv'):
 if r['method'] in ['hold','cv_hgb','cv_kf','mlp','gru','lstm','lstm_last2_stress'] and (co!='train' or r in [] or r['method'] not in ['hold','cv_hgb','cv_kf'] or 'initial_anchor_error_m' in r):
  metrics.append({k:float(r[k]) if k.endswith('_m') or k=='horizon_s' else int(r[k]) if k=='n' else r[k] for k in ['method','horizon_s','group','n','absolute_ade_m','absolute_fde_m','displacement_ade_m','displacement_fde_m']})
for m,p in preds.items():
 a,b=evaluate(m,p);metrics+=a;rows+=b
get=lambda m,g='all':next(r for r in metrics if r['method']==m and r['group']==g and r['horizon_s']==3)
b=get('cv_hgb');z=get('hold')
def gate(m):
 a=get(m);mov=get(m,'moving');bm=get('cv_hgb','moving')
 return dict(displacement_ade=a['displacement_ade_m']<=.95*min(b['displacement_ade_m'],z['displacement_ade_m']),displacement_fde=a['displacement_fde_m']<=.95*min(b['displacement_fde_m'],z['displacement_fde_m']),absolute_ade=a['absolute_ade_m']<=1.02*b['absolute_ade_m'],absolute_fde=a['absolute_fde_m']<=1.02*b['absolute_fde_m'],moving=mov['displacement_fde_m']<=1.05*min(bm['displacement_fde_m'],get('cv_kf','moving')['displacement_fde_m']))
gates={m:gate(m) for m in list(preds)+['lstm']};qualified=[m for m in preds if all(gates[m].values())]
if co=='train':
 best=min(qualified or list(preds),key=lambda m:get(m)['displacement_ade_m']);kind='direct' if best=='blend' else best
 dump(O/'proposed_selection.json',dict(candidate=best,qualified=qualified,gates=gates,model_sha=sha(O/(kind+'_full.joblib')),scope='Refinement candidate selected by train OOF only. No promotion.'))
write(O/'metrics.csv',metrics);write(O/'predictions.csv',rows)
dump(O/'summary.json',dict(cohort=co,rows=len(X),labeled=int(known.sum()),qualified=qualified,gates=gates,runtime_s=time.monotonic()-start,scope='Time-conditioned direct and CVKF-residual HGB absolute loss, plus fixed direct/CVHGB blend. Training OOF, dev selected frozen candidate only. HGB blend not fitted stacking; phase6 OOF upstream selection not nested. No test.',sha256={p.name:sha(p) for p in O.iterdir()}))
print('REFINEMENT',co,'gates',gates,flush=True)
for m in preds:print(get(m),get(m,'moving'),flush=True)
