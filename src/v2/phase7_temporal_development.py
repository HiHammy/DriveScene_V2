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
O=V/'phase7_temporal_development';O.mkdir(exist_ok=False)
B=V/'phase7_kinematic_development';G=P/'phase6_geometry_development';M=P/'phase6_motion_development'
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
known=np.isfinite(Y).all((1,2));groups=np.array([r['log'] for r in meta]);assert len(X)>0 and known.sum()>0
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

selection=js(C/'phase7_temporal_train_selection.json');p=V/'phase7_temporal_train'/('lstm_full.pt')
assert selection['candidate']=='lstm' and sha(p)==selection['model_sha']
assert sha(V/'phase7_temporal_train/feature_schema.json')==selection['feature_schema_sha']
assert js(O/'feature_schema.json')==js(V/'phase7_temporal_train/feature_schema.json')
c=torch.load(p,map_location='cpu',weights_only=False);model=Model('lstm');model.load_state_dict(c['state_dict']);model.eval()
def infer(seq,mask):
 with torch.no_grad():
  return model(torch.from_numpy(np.clip((X-c['xm'])/c['xs'],-10,10)),torch.from_numpy(np.clip((seq-c['sm'])/c['ss'],-10,10)*mask[:,:,None]),torch.from_numpy(mask),torch.from_numpy(T)).numpy()
pred=infer(S,Mask);short=np.zeros_like(S);smask=np.zeros_like(Mask)
for i in range(len(S)):
 n=int(Mask[i].sum());short[i,:2]=S[i,n-2:n];smask[i,:2]=1
shortpred=infer(short,smask)
metrics=[];rows=[]
for method,local in [('lstm',pred),('lstm_last2_stress',shortpred)]:
 world=np.einsum('nij,ntj->nti',Qall,local);pos=Anchor[:,None,:]+world
 ab=np.linalg.norm(pos-Ref,axis=2);de=np.linalg.norm(world-np.einsum('nij,ntj->nti',Qall,Y),axis=2)
 for h in [2,4,6]:
  for g in ['all','stationary','slow','moving']:
   mask=known & np.array([g=='all' or r['motion_group']==g for r in meta])
   if mask.any():metrics.append(dict(method=method,horizon_s=h/2,group=g,n=int(mask.sum()),absolute_ade_m=float(ab[mask,:h].mean()),absolute_fde_m=float(ab[mask,h-1].mean()),displacement_ade_m=float(de[mask,:h].mean()),displacement_fde_m=float(de[mask,h-1].mean())))
 for i,r in enumerate(meta):
  for j in range(6):rows.append(dict(method=method,**r,step=j+1,elapsed_s=float(T[i,j]),pred_x=float(pos[i,j,0]),pred_y=float(pos[i,j,1]),absolute_error_m=float(ab[i,j]) if known[i] else '',displacement_error_m=float(de[i,j]) if known[i] else ''))
write(O/'metrics.csv',metrics);write(O/'predictions.csv',rows)
dump(O/'summary.json',dict(rows=len(X),labeled=int(known.sum()),scope='Frozen LSTM development diagnostic; last2 recurrent history stress test retains full static history features, not retrained ablation. No test.',metrics=metrics,sha256={p.name:sha(p) for p in O.iterdir()}))
print('DEV LSTM',[r for r in metrics if r['horizon_s']==3 and r['group'] in ['all','moving']],flush=True)
