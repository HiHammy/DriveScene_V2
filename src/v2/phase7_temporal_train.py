"""Phase7C: causal supervised future displacement models, grouped training OOF only."""
from pathlib import Path
import csv,json,hashlib,collections,time,random
import numpy as np
import torch
from torch import nn
R=Path(__file__).resolve().parents[2];V=R/'results/v2';C=R/'configs/v2';P=Path('/home/michael/DriveScene-phase6/results/v2')
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def js(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def write(p,a):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(a[0]),lineterminator='\n');w.writeheader();w.writerows(a)
protocol=js(C/'phase7_temporal_protocol.json');assert sha(C/'phase7_frozen_split.json')==protocol['split_sha']
O=V/'phase7_temporal_train';O.mkdir(exist_ok=False)
B=V/'phase7_kinematic_train';G=P/'phase6_geometry_train';M=P/'phase6_motion_train'
for p in [B,G,M]:
 for n,h in js(p/'summary.json')['sha256'].items():assert sha(p/n)==h,(p,n)
index=read(G/'feature_index.csv');X0=np.load(G/'features.npz')['X'];schema=js(G/'feature_schema.json')
assert len(index)==len(X0) and X0.shape[1]==46
keys=lambda r:(r['scene'],r['frame'],r['id'])
idx={keys(r):i for i,r in enumerate(index)}
raw=read(M/'measurement_rows.csv');hist=collections.defaultdict(list);causal={}
for r in raw:
 k=r['scene'],r['id'];h=hist[k];t=float(r['ts']);p=np.array([float(r['raw_x']),float(r['raw_y'])])
 if h and t-h[-1][0]>2.05:h.clear()
 h.append((t,p,float(r['sigma_proxy']),float(r['ego_range_m'])))
 h[:]=[x for x in h if t-x[0]<=2.05]
 assert len(h)==int(r['history_count'])
 if keys(r) not in idx:continue
 i=idx[keys(r)];a=index[i];Q=np.array([[float(a['q00']),float(a['q01'])],[float(a['q10']),float(a['q11'])]])
 seq=np.zeros((5,5),np.float32);mask=np.zeros(5,np.float32)
 for j,(tt,pp,sig,rng) in enumerate(h[-5:]):
  # relative to current measured point in current yaw axes; no future/reference fields.
  seq[j]=[* (Q.T@(pp-p)),tt-t,sig,rng];mask[j]=1
 causal[keys(r)]=(seq,mask,Q)
points=collections.defaultdict(list)
for r in read(B/'trajectory_points.csv'):
 if r['method']=='cv_hgb':points[keys(r)].append(r)
X=[];S=[];Mask=[];T=[];Y=[];Anchor=[];Ref=[];Qall=[];Base=[];meta=[]
for k,rr in points.items():
 rr=sorted(rr,key=lambda r:int(r['step']));assert len(rr)==6
 seq,mask,Q=causal[k];r=rr[0];a=np.array([float(r['anchor_x']),float(r['anchor_y'])]);times=np.array([float(x['elapsed_s']) for x in rr])
 valid=r['reference_valid']=='1';assert all((x['reference_valid']=='1')==valid for x in rr)
 # Extract all features before reading labels.
 X.append(X0[idx[k]]);S.append(seq);Mask.append(mask);T.append(times);Anchor.append(a);Qall.append(Q)
 Base.append(np.array([[float(x['pred_x']),float(x['pred_y'])] for x in rr]))
 if valid:
  ref=np.array([[float(x['ref_x']),float(x['ref_y'])] for x in rr]);ref0=np.array([float(r['reference_anchor_x']),float(r['reference_anchor_y'])]);target=(ref-ref0)@Q
  speed=np.linalg.norm(ref[-1]-ref0)/float(rr[-1]['sample_elapsed_s']);group='stationary' if speed<.5 else 'slow' if speed<2 else 'moving'
 else:ref=np.full((6,2),np.nan);target=ref.copy();group='unlabeled'
 Y.append(target);Ref.append(ref);meta.append(dict(scene=k[0],frame=k[1],id=k[2],log=r['log'],cls=r['cls'],reference_valid=int(valid),motion_group=group))
X=np.array(X,np.float32);S=np.array(S,np.float32);Mask=np.array(Mask);T=np.array(T,np.float32);Y=np.array(Y,np.float32);Anchor=np.array(Anchor);Ref=np.array(Ref);Qall=np.array(Qall);Base=np.array(Base)
known=np.isfinite(Y).all((1,2));groups=np.array([r['log'] for r in meta]);assert len(X)==4587 and known.sum()==2733
assert np.isfinite(X).all() and np.isfinite(S).all()
np.savez_compressed(O/'features.npz',X=X,sequence=S,mask=Mask,query_times=T,target_local_displacement=Y,anchor=Anchor,reference=Ref,rotation=Qall,baseline=Base)
write(O/'feature_index.csv',meta);dump(O/'feature_schema.json',dict(static=schema,sequence=['local_dx_from_current','local_dy_from_current','relative_time_s','sigma_proxy','range_m'],history_steps=5,query_times='actual elapsed seconds',no_hgb_input=True))
class Model(nn.Module):
 def __init__(self,kind):
  super().__init__();self.kind=kind;self.static=nn.Sequential(nn.Linear(46,48),nn.ReLU(),nn.Linear(48,32),nn.ReLU())
  if kind!='mlp':self.rnn=(nn.GRU if kind=='gru' else nn.LSTM)(5,32,batch_first=True)
  self.decoder=nn.Sequential(nn.Linear((32 if kind=='mlp' else 64)+1,48),nn.ReLU(),nn.Linear(48,2))
 def forward(self,x,s,mask,t):
  h=self.static(x)
  if self.kind!='mlp':
   r,_=self.rnn(s);last=r[torch.arange(len(r),device=r.device),mask.sum(1).long()-1];h=torch.cat([h,last],1)
  z=torch.cat([h[:,None,:].expand(-1,t.shape[1],-1),t[:,:,None]/3],-1)
  return self.decoder(z)*t[:,:,None]
torch.set_num_threads(1);device=torch.device('cpu')
def fit(kind,fit,hold,label):
 seed=42;torch.manual_seed(seed);rng=np.random.default_rng(seed)
 xm=X[fit].mean(0);xs=np.maximum(X[fit].std(0),1e-3);seqfit=S[fit][Mask[fit]>0];sm=seqfit.mean(0);ss=np.maximum(seqfit.std(0),1e-3)
 xx=torch.from_numpy(np.clip((X-xm)/xs,-10,10));sq=torch.from_numpy(np.clip((S-sm)/ss,-10,10)*Mask[:,:,None]);ma=torch.from_numpy(Mask);tt=torch.from_numpy(T);yy=torch.from_numpy(Y)
 model=Model(kind);opt=torch.optim.AdamW(model.parameters(),lr=.002,weight_decay=.001);history=[]
 for epoch in range(1,31):
  model.train();total=0.
  for batch in np.array_split(rng.permutation(fit),math_ceil(len(fit)/128)):
   pred=model(xx[batch],sq[batch],ma[batch],tt[batch]);err=nn.functional.smooth_l1_loss(pred,yy[batch],beta=1.)+.5*nn.functional.smooth_l1_loss(pred[:,-1],yy[batch,-1],beta=1.)
   opt.zero_grad();err.backward();nn.utils.clip_grad_norm_(model.parameters(),5.);opt.step();total+=float(err.detach())*len(batch)
  history.append(dict(model=kind,fold=label,epoch=epoch,fit_loss=total/len(fit)))
 model.eval()
 with torch.no_grad():p=model(xx[hold],sq[hold],ma[hold],tt[hold]).numpy()
 # Save fold models and scaling, not just final weights.
 torch.save(dict(kind=kind,state_dict=model.state_dict(),xm=xm,xs=xs,sm=sm,ss=ss),O/f'{kind}_{label}.pt')
 return p,history,sum(p.numel() for p in model.parameters())
def math_ceil(v):return int(np.ceil(v))
def evaluate(method,local):
 world=np.einsum('nij,ntj->nti',Qall,local);pred=Anchor[:,None,:]+world
 target_world=np.einsum('nij,ntj->nti',Qall,Y)
 ab=np.linalg.norm(pred-Ref,axis=2);de=np.linalg.norm(world-target_world,axis=2)
 metrics=[];rows=[]
 for horizon,h in [(1,2),(2,4),(3,6)]:
  for g in ['all','stationary','slow','moving']:
   mask=known & np.array([g=='all' or r['motion_group']==g for r in meta])
   metrics.append(dict(method=method,horizon_s=horizon,group=g,n=int(mask.sum()),absolute_ade_m=float(ab[mask,:h].mean()),absolute_fde_m=float(ab[mask,h-1].mean()),displacement_ade_m=float(de[mask,:h].mean()),displacement_fde_m=float(de[mask,h-1].mean())))
 for i,r in enumerate(meta):
  for j in range(6):rows.append(dict(method=method,**r,step=j+1,elapsed_s=float(T[i,j]),pred_x=float(pred[i,j,0]),pred_y=float(pred[i,j,1]),absolute_error_m=float(ab[i,j]) if known[i] else '',displacement_error_m=float(de[i,j]) if known[i] else ''))
 return metrics,rows
start=time.monotonic();allmetrics=[];allrows=[];histories=[];params={}
# Comparison baselines use saved Phase7 kinematic records (HGB OOF from Phase6).
for r in read(B/'comparison.csv'):
 if r['method'] in ['hold','cv_hgb','cv_kf']:allmetrics.append({k:float(r[k]) if k.endswith('_m') else int(float(r[k])) if k in ['horizon_s','n'] else r[k] for k in ['method','horizon_s','group','n','absolute_ade_m','absolute_fde_m','displacement_ade_m','displacement_fde_m']})
for kind in ['mlp','gru','lstm']:
 pred=np.zeros_like(Y)
 for j,l in enumerate(sorted(set(groups))):
  fitidx=np.where(known & (groups!=l))[0];hold=np.where(groups==l)[0]
  pp,hh,n=fit(kind,fitidx,hold,f'fold{j}');pred[hold]=pp;histories+=hh;params[kind]=n
  print('OOF',kind,'fold',j+1,'/8',flush=True)
 met,rows=evaluate(kind,pred);allmetrics+=met;allrows+=rows
 _,hh,_=fit(kind,np.where(known)[0],np.arange(len(X)),'full');histories+=hh
 print('MODEL',kind,[r for r in met if r['group']=='all' and r['horizon_s']==3],flush=True)
write(O/'metrics.csv',allmetrics);write(O/'predictions.csv',allrows);write(O/'training_history.csv',histories)
def get(m,g='all'):return next(r for r in allmetrics if r['method']==m and r['group']==g and r['horizon_s']==3)
b=get('cv_hgb');z=get('hold')
# Require 5% relative improvement against best kinematic metric, guard moving/absolute accuracy.
def gate(m):
 a=get(m);mov=get(m,'moving');bm=get('cv_hgb','moving')
 return dict(displacement_ade=a['displacement_ade_m']<=.95*min(b['displacement_ade_m'],z['displacement_ade_m']),displacement_fde=a['displacement_fde_m']<=.95*min(b['displacement_fde_m'],z['displacement_fde_m']),absolute_ade=a['absolute_ade_m']<=1.02*b['absolute_ade_m'],absolute_fde=a['absolute_fde_m']<=1.02*b['absolute_fde_m'],moving=mov['displacement_fde_m']<=1.05*min(bm['displacement_fde_m'],get('cv_kf','moving')['displacement_fde_m']))
gates={m:gate(m) for m in ['mlp','gru','lstm']};qualified=[m for m,g in gates.items() if all(g.values())]
best=min(qualified or list(gates),key=lambda m:get(m)['displacement_ade_m'])
dump(O/'proposed_selection.json',dict(candidate=best,qualified=qualified,gates=gates,model_sha=sha(O/(best+'_full.pt')),scope='Training OOF only, candidate for exploratory development; no promotion.'))
dump(O/'summary.json',dict(rows=len(X),labeled=int(known.sum()),parameters=params,metrics=allmetrics,gates=gates,qualified=qualified,candidate=best,runtime_s=time.monotonic()-start,scope='8 recording-log folds; fit-only normalization; fixed 30 epochs; 46 causal static features plus 5x5 sequence for GRU/LSTM. HGB is comparator only, not an input. Previous phase upstream choices not nested within folds. No Phase7 dev/test access. Deterministic single forecast, no maps/interactions/probabilities.',sha256={p.name:sha(p) for p in O.iterdir()}))
print('PHASE7C COMPLETE',best,gates,'runtime',time.monotonic()-start,flush=True)
