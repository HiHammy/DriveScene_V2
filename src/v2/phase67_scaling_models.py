"""Fixed-size learning curves, full log-OOF diagnostics, and frozen confirmation evaluation.
No retraining after opening confirmation. Model definitions/hyperparameters match original phases.
"""
from pathlib import Path
import csv,json,hashlib,collections,argparse,time
import numpy as np
import joblib,torch
from torch import nn
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.multioutput import MultiOutputRegressor
R=Path(__file__).resolve().parents[2];V=R/'results/v2';C=R/'configs/v2';A=V/'phase67_scaling_models';H=R.parent
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def js(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,q):p.write_text(json.dumps(q,indent=2,allow_nan=False)+'\n')
def write(p,a):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(a[0]),lineterminator='\n');w.writeheader();w.writerows(a)
ap=argparse.ArgumentParser();ap.add_argument('--cohort',choices=['train','test'],required=True);co=ap.parse_args().cohort
protocol=js(C/'phase67_scaling_model_protocol.json');split=js(C/'phase67_scaling_split.json')
assert protocol['split_sha']==sha(C/'phase67_scaling_split.json') and protocol['source_sha']==sha(Path(__file__))
src=(R/'src/v2/phase7_temporal_train.py').read_text();assert sha(R/'src/v2/phase7_temporal_train.py')==protocol['original_temporal_source_sha']
exec(src[src.index('class Model(nn.Module):'):src.index('torch.set_num_threads(1);')])
torch.set_num_threads(1)
class Data:
 def __init__(self,co):
  p=V/('phase67_scaling_data_'+co);s=js(p/'summary.json')
  for n,h in s['sha256'].items():assert sha(p/n)==h,(co,n)
  self.v=dict(np.load(p/'velocity.npz'));self.t=dict(np.load(p/'trajectory.npz'));self.vi=read(p/'velocity_index.csv');self.ti=read(p/'trajectory_index.csv')
  self.vknown=np.isfinite(self.v['Y']).all(1);self.tknown=np.isfinite(self.t['target_local_displacement']).all((1,2))
  self.vscene=np.array([r['scene'] for r in self.vi]);self.tscene=np.array([r['scene'] for r in self.ti]);self.vlog=np.array([r['log'] for r in self.vi]);self.tlog=np.array([r['log'] for r in self.ti])
  self.vtruth=np.einsum('nij,nj->ni',self.v['Q'],self.v['Y']);self.vspeed=np.linalg.norm(self.vtruth,axis=1)
  self.ttruth=self.t['reference']-self.t['reference_anchor'][:,None,:];self.tgroup=np.array([r['motion_group'] for r in self.ti])
  self.Z=np.concatenate([np.broadcast_to(self.t['X'][:,None,:],(len(self.ti),6,46)),self.t['query_times'][:,:,None]],axis=2)
  assert len(self.vi)==len(self.vknown) and len(self.ti)==len(self.tknown)
def vpred(d,m):return np.einsum('nij,nj->ni',d.v['Q'],m.predict(d.v['X']))
def hgb():return MultiOutputRegressor(HistGradientBoostingRegressor(loss='absolute_error',max_iter=100,max_leaf_nodes=15,min_samples_leaf=30,l2_regularization=3,random_state=42))
def cv(d,v):return d.t['anchor'][:,None,:]+d.t['query_times'][:,:,None]*v[d.t['velocity_index'],None,:]
def local_to_pos(d,v):return d.t['anchor'][:,None,:]+np.einsum('nij,ntj->nti',d.t['rotation'],v)
def vmetric(d,name,p,part,size):
 err=np.linalg.norm(p-d.vtruth,axis=1);cl=np.abs(-np.sum((p-d.v['ego'])*d.v['los'],axis=1)-d.v['ref_closing']);a=[]
 for g,m in [('all',d.vknown),('stationary',d.vknown&(d.vspeed<.5)),('slow',d.vknown&(d.vspeed>=.5)&(d.vspeed<2)),('moving',d.vknown&(d.vspeed>=2))]:
  if m.any():a.append(dict(partition=part,size=size,method=name,group=g,n=int(m.sum()),vector_mae_mps=float(err[m].mean()),closing_mae_mps=float(np.nanmean(cl[m]))))
 return a
def tmetric(d,name,p,part,size):
 ab=np.linalg.norm(p-d.t['reference'],axis=2);de=np.linalg.norm(p-d.t['anchor'][:,None,:]-d.ttruth,axis=2);a=[]
 for h in [2,4,6]:
  for g in ['all','stationary','slow','moving']:
   mask=d.tknown & ((d.tgroup==g) if g!='all' else True)
   if mask.any():a.append(dict(partition=part,size=size,method=name,horizon_s=h/2,group=g,n=int(mask.sum()),absolute_ade_m=float(ab[mask,:h].mean()),absolute_fde_m=float(ab[mask,h-1].mean()),displacement_ade_m=float(de[mask,:h].mean()),displacement_fde_m=float(de[mask,h-1].mean())))
 return a
def infer_nn(d,c):
 m=Model(c['kind']);m.load_state_dict(c['state_dict']);m.eval();t=d.t
 with torch.no_grad():
  chunks=[]
  for i in range(0,len(d.ti),2048):
   sl=slice(i,i+2048)
   chunks.append(m(torch.from_numpy(np.clip((t['X'][sl]-c['xm'])/c['xs'],-10,10)),torch.from_numpy(np.clip((t['sequence'][sl]-c['sm'])/c['ss'],-10,10)*t['mask'][sl,:,None]),torch.from_numpy(t['mask'][sl]),torch.from_numpy(t['query_times'][sl])).numpy())
 return local_to_pos(d,np.concatenate(chunks))
def fit_nn(d,kind,fit,p,label,history):
 torch.manual_seed(42);rng=np.random.default_rng(42);t=d.t
 xm=t['X'][fit].mean(0);xs=np.maximum(t['X'][fit].std(0),1e-3);ss0=t['sequence'][fit][t['mask'][fit]>0];sm=ss0.mean(0);ss=np.maximum(ss0.std(0),1e-3)
 xx=torch.from_numpy(np.clip((t['X']-xm)/xs,-10,10));sq=torch.from_numpy(np.clip((t['sequence']-sm)/ss,-10,10)*t['mask'][:,:,None]);mask=torch.from_numpy(t['mask']);tt=torch.from_numpy(t['query_times']);yy=torch.from_numpy(t['target_local_displacement'])
 m=Model(kind);opt=torch.optim.AdamW(m.parameters(),lr=.002,weight_decay=.001)
 for ep in range(1,31):
  m.train();total=0.
  for batch in np.array_split(rng.permutation(fit),int(np.ceil(len(fit)/128))):
   pred=m(xx[batch],sq[batch],mask[batch],tt[batch]);err=nn.functional.smooth_l1_loss(pred,yy[batch],beta=1.)+.5*nn.functional.smooth_l1_loss(pred[:,-1],yy[batch,-1],beta=1.)
   opt.zero_grad();err.backward();nn.utils.clip_grad_norm_(m.parameters(),5.);opt.step();total+=float(err.detach())*len(batch)
  history.append(dict(model=kind,fit=label,epoch=ep,fit_loss=total/len(fit)))
 c=dict(kind=kind,state_dict=m.state_dict(),xm=xm,xs=xs,sm=sm,ss=ss);torch.save(c,p);return c
def fit_tree(d,kind,fit,p):
 t=d.t;y=t['target_local_displacement'][fit]/t['query_times'][fit,:,None]
 if kind=='residual':y-=t['X'][fit,21:23][:,None,:]
 m=hgb();m.fit(d.Z[fit].reshape(-1,47),y.reshape(-1,2));joblib.dump(m,p,compress=3);return m
def infer_tree(d,kind,m):
 z=m.predict(d.Z.reshape(-1,47)).reshape(-1,6,2)
 if kind=='residual':z+=d.t['X'][:,21:23][:,None,:]
 return local_to_pos(d,z*d.t['query_times'][:,:,None])
def tget(rows,part,size,method,g='all'):return next(r for r in rows if r['partition']==part and r['size']==size and r['method']==method and r['group']==g and r['horizon_s']==3)
def vget(rows,part,size,method,g='all'):return next(r for r in rows if r['partition']==part and r['size']==size and r['method']==method and r['group']==g)
def vg(rows,part,size,name):
 a=vget(rows,part,size,name);z=vget(rows,part,size,'zero');m=vget(rows,part,size,name,'moving');zm=vget(rows,part,size,'zero','moving');k=vget(rows,part,size,'cv_kf','moving');st=vget(rows,part,size,name,'stationary')
 return dict(vector=a['vector_mae_mps']<=.95*z['vector_mae_mps'],closing=a['closing_mae_mps']<=.95*z['closing_mae_mps'],moving=m['vector_mae_mps']<=zm['vector_mae_mps']-.5*(zm['vector_mae_mps']-k['vector_mae_mps']),stationary=st['vector_mae_mps']<=1.25)
def tg(rows,part,size,name):
 a=tget(rows,part,size,name);b=tget(rows,part,size,'cv_hgb');z=tget(rows,part,size,'hold');m=tget(rows,part,size,name,'moving')
 return dict(displacement_ade=a['displacement_ade_m']<=.95*min(b['displacement_ade_m'],z['displacement_ade_m']),displacement_fde=a['displacement_fde_m']<=.95*min(b['displacement_fde_m'],z['displacement_fde_m']),absolute_ade=a['absolute_ade_m']<=1.02*b['absolute_ade_m'],absolute_fde=a['absolute_fde_m']<=1.02*b['absolute_fde_m'],moving=m['displacement_fde_m']<=1.05*min(tget(rows,part,size,'cv_hgb','moving')['displacement_fde_m'],tget(rows,part,size,'cv_kf','moving')['displacement_fde_m']))
def original(d):
 p=H/'DriveScene-phase6/results/v2/phase6_geometry_train/hgb_l1.joblib';assert sha(p)==protocol['original_hgb_sha']
 v=vpred(d,joblib.load(p));l=V/'phase7_temporal_train/lstm_full.pt';t=V/'phase7_refinement_train/direct_full.joblib'
 assert sha(l)==protocol['original_lstm_sha'] and sha(t)==protocol['original_direct_sha']
 return v,{'old_cv_hgb':cv(d,v),'old_lstm':infer_nn(d,torch.load(l,map_location='cpu',weights_only=False)),'old_blend':.5*(infer_tree(d,'direct',joblib.load(t))+cv(d,v))}
kinds=['mlp','gru','lstm','direct','residual','blend'];start=time.monotonic();vm=[];tm=[];history=[];counts=[]
if co=='train':
 A.mkdir(exist_ok=False);train=Data('train');dev=Data('development')
 # Verify original 32-scene parity by exact scene/track/frame, report instead of hiding differences.
 old=H/'DriveScene-phase6/results/v2/phase6_geometry_train';oi=read(old/'feature_index.csv');ox=np.load(old/'features.npz')['X'];keys=lambda r:(r['scene'],r['frame'],r['id'])
 m={keys(r):i for i,r in enumerate(train.vi)};common=[(i,m[keys(r)]) for i,r in enumerate(oi) if keys(r) in m]
 maxdiff=float(max(np.max(np.abs(ox[i]-train.v['X'][j])) for i,j in common)) if common else None
 dump(A/'original32_parity.json',dict(original_rows=len(oi),matched_rows=len(common),max_feature_difference=maxdiff,scope='Replay order may affect GMC; controlled nested curves all use same expanded extraction; original frozen models separately evaluated.'))
 ov,ot=original(dev)
 vm+=vmetric(dev,'old_hgb',ov,'development',32)
 for k,p in ot.items():tm+=tmetric(dev,k,p,'development',32)
 for size in split['nested_sizes']:
  scenes=set(split['nested_train_names'][str(size)]);vf=np.where(train.vknown&np.isin(train.vscene,list(scenes)))[0];tf=np.where(train.tknown&np.isin(train.tscene,list(scenes)))[0]
  counts.append(dict(size=size,velocity_labeled=len(vf),trajectory_labeled=len(tf),logs=len(set(train.vlog[vf]))))
  print('CURVE',size,'velocity',len(vf),'trajectory',len(tf),flush=True)
  m=hgb();m.fit(train.v['X'][vf],train.v['Y'][vf]);joblib.dump(m,A/f'velocity_{size}.joblib',compress=3);v=vpred(dev,m)
  for k,p in [('zero',np.zeros_like(v)),('cv_kf',dev.v['kf']),('hgb',v)]:vm+=vmetric(dev,k,p,'development',size)
  base=cv(dev,v);pred={'hold':cv(dev,np.zeros_like(v)),'cv_kf':cv(dev,dev.v['kf']),'cv_hgb':base}
  for k in ['mlp','gru','lstm']:
   c=fit_nn(train,k,tf,A/f'{k}_{size}.pt',str(size),history);pred[k]=infer_nn(dev,c);print('CURVE',size,k,'complete',flush=True)
  for k in ['direct','residual']:
   m=fit_tree(train,k,tf,A/f'{k}_{size}.joblib');pred[k]=infer_tree(dev,k,m)
  pred['blend']=.5*(pred['direct']+base)
  for k,p in pred.items():tm+=tmetric(dev,k,p,'development',size)
  np.savez_compressed(A/f'development_predictions_{size}.npz',velocity=v,**pred)
  write(A/'learning_curve_velocity.csv',vm);write(A/'learning_curve_trajectory.csv',tm);write(A/'training_history.csv',history);write(A/'sample_counts.csv',counts)
 # Full data out-of-fold: only fit on other logs, never stack learned HGB as predictor input.
 oofv=np.empty_like(train.vtruth);oof={k:np.empty_like(train.t['reference']) for k in kinds if k!='blend'}
 for i,l in enumerate(sorted(set(train.vlog))):
  vf=np.where(train.vknown&(train.vlog!=l))[0];vh=np.where(train.vlog==l)[0];tf=np.where(train.tknown&(train.tlog!=l))[0];th=np.where(train.tlog==l)[0]
  m=hgb();m.fit(train.v['X'][vf],train.v['Y'][vf]);joblib.dump(m,A/f'velocity_fold{i}.joblib',compress=3);oofv[vh]=vpred(train,m)[vh]
  for k in ['mlp','gru','lstm']:
   c=fit_nn(train,k,tf,A/f'{k}_fold{i}.pt','fold'+str(i),history);oof[k][th]=infer_nn(train,c)[th]
  for k in ['direct','residual']:
   m=fit_tree(train,k,tf,A/f'{k}_fold{i}.joblib');oof[k][th]=infer_tree(train,k,m)[th]
  print('FULL OOF',i+1,'/12 complete',flush=True)
 base=cv(train,oofv);oof['blend']=.5*(oof['direct']+base);oof.update(hold=cv(train,np.zeros_like(oofv)),cv_kf=cv(train,train.v['kf']),cv_hgb=base)
 for k,p in [('zero',np.zeros_like(oofv)),('cv_kf',train.v['kf']),('hgb',oofv)]:vm+=vmetric(train,k,p,'train_oof',194)
 for k,p in oof.items():tm+=tmetric(train,k,p,'train_oof',194)
 np.savez_compressed(A/'train_oof_predictions.npz',velocity=oofv,**oof)
 write(A/'learning_curve_velocity.csv',vm);write(A/'learning_curve_trajectory.csv',tm);write(A/'training_history.csv',history)
 vgates={k:vg(vm,k,194,'hgb') for k in ['train_oof','development']}
 old=vget(vm,'development',32,'old_hgb');new=vget(vm,'development',194,'hgb')
 vqualified=all(all(v.values()) for v in vgates.values()) and new['vector_mae_mps']<=.95*old['vector_mae_mps'] and new['closing_mae_mps']<=.95*old['closing_mae_mps']
 gates={k:{part:tg(tm,part,194,k) for part in ['train_oof','development']} for k in kinds}
 qualified=[k for k in kinds if all(all(v.values()) for v in gates[k].values())]
 best=min(qualified or kinds,key=lambda k:tget(tm,'development',194,k)['displacement_ade_m'])
 q=dict(scope='Train OOF and development only. Full 194 training candidate; test never overrides failed prior gates.',velocity_qualified=bool(vqualified),velocity_gates=vgates,trajectory_qualified=qualified,trajectory_candidate=best,trajectory_gates=gates,counts=counts,old_velocity_dev=old,new_velocity_dev=new,old_trajectory_dev=tget(tm,'development',32,'old_cv_hgb'),new_trajectory_baseline_dev=tget(tm,'development',194,'cv_hgb'),candidate_dev=tget(tm,'development',194,best),model_hashes={p.name:sha(p) for p in A.iterdir() if p.is_file() and (p.suffix in ['.pt','.joblib'])},runtime_s=time.monotonic()-start)
 dump(A/'train_selection.json',q);print('SCALING TRAIN COMPLETE',json.dumps(q),flush=True)
else:
 f=js(C/'phase67_scaling_confirmation_selection.json');assert f['split_sha']==protocol['split_sha'];assert f['training_selection_sha']==sha(A/'train_selection.json')
 for n,h in f['model_hashes'].items():assert sha(A/n)==h
 O=V/'phase67_scaling_confirmation';O.mkdir(exist_ok=False);d=Data('test')
 old,ot=original(d);new=vpred(d,joblib.load(A/'velocity_194.joblib'))
 for k,p in [('zero',np.zeros_like(new)),('cv_kf',d.v['kf']),('old_hgb',old),('hgb',new)]:vm+=vmetric(d,k,p,'confirmation',194)
 base=cv(d,new);pred={'hold':cv(d,np.zeros_like(new)),'cv_kf':cv(d,d.v['kf']),'cv_hgb':base,**ot}
 for k in ['mlp','gru','lstm']:pred[k]=infer_nn(d,torch.load(A/f'{k}_194.pt',map_location='cpu',weights_only=False))
 for k in ['direct','residual']:pred[k]=infer_tree(d,k,joblib.load(A/f'{k}_194.joblib'))
 pred['blend']=.5*(pred['direct']+base)
 for k,p in pred.items():tm+=tmetric(d,k,p,'confirmation',194)
 write(O/'velocity_metrics.csv',vm);write(O/'trajectory_metrics.csv',tm);np.savez_compressed(O/'predictions.npz',old_velocity=old,new_velocity=new,**pred)
 # Paired recording-log bootstrap on the fixed confirmation cohort.
 ci=[];rng=np.random.default_rng(42)
 for domain,groups,known in [('velocity',d.vlog,d.vknown),('trajectory',d.tlog,d.tknown)]:
  logs=sorted(set(groups));assert len(logs)==7;draw=rng.integers(0,7,(10000,7))
  if domain=='velocity':
   def errs(v):
    return np.stack([np.linalg.norm(v-d.vtruth,axis=1),np.abs(-np.sum((v-d.v['ego'])*d.v['los'],axis=1)-d.v['ref_closing'])],1)
   comparisons=[('old_hgb','hgb',errs(old),errs(new),['vector_mae','closing_mae'])]
  else:
   def errs(p):
    ab=np.linalg.norm(p-d.t['reference'],axis=2);de=np.linalg.norm(p-d.t['anchor'][:,None,:]-d.ttruth,axis=2)
    return np.stack([ab.mean(1),ab[:,-1],de.mean(1),de[:,-1]],1)
   comparisons=[('old_cv_hgb','cv_hgb',errs(pred['old_cv_hgb']),errs(base),['absolute_ade','absolute_fde','displacement_ade','displacement_fde']),('cv_hgb',f['trajectory_candidate'],errs(base),errs(pred[f['trajectory_candidate']]),['absolute_ade','absolute_fde','displacement_ade','displacement_fde'])]
  for b,k,be,ke,names in comparisons:
   for j,n in enumerate(names):
    mask=known&np.isfinite(be[:,j])&np.isfinite(ke[:,j]);bs=np.array([be[mask&(groups==l),j].sum() for l in logs]);ks=np.array([ke[mask&(groups==l),j].sum() for l in logs]);dist=1-ks[draw].sum(1)/bs[draw].sum(1);lo,hi=np.quantile(dist,[.025,.975])
    ci.append(dict(domain=domain,baseline=b,candidate=k,metric=n,relative_improvement=float(1-ks.sum()/bs.sum()),ci_low=float(lo),ci_high=float(hi),clusters=7,draws=10000))
 write(O/'paired_log_bootstrap.csv',ci)
 vgate=vg(vm,'confirmation',194,'hgb');oldm=vget(vm,'confirmation',194,'old_hgb');newm=vget(vm,'confirmation',194,'hgb')
 vpass=f['velocity_qualified'] and all(vgate.values()) and newm['vector_mae_mps']<=.95*oldm['vector_mae_mps'] and newm['closing_mae_mps']<=.95*oldm['closing_mae_mps']
 tgate=tg(tm,'confirmation',194,f['trajectory_candidate']);tpass=f['trajectory_candidate'] in f['trajectory_qualified'] and all(tgate.values())
 q=dict(scope='Frozen confirmation only, no fitting or tuning. Seven-log bootstrap descriptive; research disposition only. Absolute prediction inherits surface error.',velocity_pass=bool(vpass),velocity_gates=vgate,trajectory_pass=bool(tpass),trajectory_gates=tgate,trajectory_candidate=f['trajectory_candidate'],velocity_metrics=vm,trajectory_metrics=tm,bootstrap=ci,sha256={p.name:sha(p) for p in O.iterdir()})
 dump(O/'summary.json',q);print('SCALING CONFIRMATION COMPLETE',json.dumps({k:v for k,v in q.items() if k not in ['velocity_metrics','trajectory_metrics']}),flush=True)
