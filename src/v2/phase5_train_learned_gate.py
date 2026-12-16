"""Train and score causal persistence gates. No test access.
Training features contain no reference-derived variables; labels separate.
"""
import csv,collections,hashlib,json,time,math
from pathlib import Path
import numpy as np,torch
from torch import nn
from sklearn.metrics import roc_auc_score,average_precision_score
from phase5_actor_pilot import R,V,C,read,write,dump,sha
P=V/'phase5_learned_train';D=V/'phase5_actor_development';O=V/'phase5_learned_models'
SPLIT=json.loads((C/'phase5_frozen_split.json').read_text());PROTOCOL=json.loads((C/'phase5_learned_protocol.json').read_text())
assert (P/'summary.json').exists() and (D/'summary.json').exists()
O.mkdir(exist_ok=False);torch.set_num_threads(1);torch.manual_seed(42);np.random.seed(42)
F=['age','metric_age','has_metric','log_hits','last_conf','std_proxy','ego_x','ego_y','ego_z','grid_valid','box_cx','box_cy','box_w','box_h','class_ped','class_bike','class_car','class_motorcycle','class_bus','class_truck','history_count','dx1','dy1','dt1','dx2','dy2','dt2','dx3','dy3','dt3']
HF=['valid','age','metric_valid','dx_from_last','dy_from_last','confidence','width','height']
def num(r,k,d=0.):
 v=r.get(k,'');return float(v) if v not in ('',None) else d
def box(r):
 a=np.asarray(json.loads(r['last_box']),float);return [(a[0]+a[2])/3200,(a[1]+a[3])/1800,(a[2]-a[0])/1600,(a[3]-a[1])/900]
def conf(r):
 return float(np.clip(num(r,'score')*math.exp(num(r,'age_s')/1.5)/max(1e-8,1-math.exp(-num(r,'hits'))),0,1))
def raw(r):
 return np.array([num(r,'raw_surface_x'),num(r,'raw_surface_y')]) if r.get('raw_surface_x') not in ('',None) and r.get('raw_surface_y') not in ('',None) else None
def feat(r,hist):
 age=num(r,'age_s');has=r['global_x'] not in ('',None);b=box(r);cls=int(r['cls']);ts=num(r,'ts');h=list(hist)[-4:]
 x=[age,num(r,'metric_age_s',4.),float(has),math.log1p(num(r,'hits')),conf(r),num(r,'radial_std_proxy',25.),num(r,'ego_x'),num(r,'ego_y'),num(r,'ego_z'),float(r['grid_row']!=''),*b,*[float(cls==k) for k in [0,1,2,3,5,7]],float(len(h))]
 for j in [1,2,3]:
  if len(h)>j:
   a,c=raw(h[-j]),raw(h[-j-1]);delta=(a-c) if a is not None and c is not None else np.zeros(2);x.extend([*delta,num(h[-j],'ts')-num(h[-j-1],'ts')])
  else:x.extend([0.,0.,0.])
 seq=np.zeros((4,len(HF)),np.float32);last=raw(h[-1]) if h else None
 for i,a in enumerate(h,4-len(h)):
  p=raw(a);delta=p-last if p is not None and last is not None else np.zeros(2);bb=box(a)
  seq[i]=[1.,ts-num(a,'ts'),float(p is not None),*delta,conf(a),bb[2],bb[3]]
 assert len(x)==len(F) and np.isfinite(x).all() and np.isfinite(seq).all()
 return x,seq
def extract(root,cohort):
 X=[];H=[];Y=[];meta=[];logs={s['name']:s['log_token'] for s in SPLIT[cohort]}
 for s in SPLIT[cohort]:
  folder=root/s['name'];q=json.loads((folder/'summary.json').read_text())
  for n,h in q['sha256'].items():assert sha(folder/n)==h
  for gap in [0,1,2,4,6]:
   hist=collections.defaultdict(lambda:collections.deque(maxlen=4));last_frame=-1
   for r in read(folder/f'actors_gap{gap}.csv'):
    if r['variant']!='ttl_20':continue
    frame=int(r['frame']);assert frame>=last_frame;last_frame=frame;tid=r['id']
    if r['status']=='observed':
     hist[tid].append(r);continue
    status=r['reference_status'];y=1 if status.startswith('projected_') else 0 if status in ['annotated_outside_projection','annotation_absent'] else -1
    x,h=feat(r,hist[tid]);X.append(x);H.append(h);Y.append(y);meta.append(dict(scene=s['name'],log=logs[s['name']],gap=gap,frame=frame,actor_id=tid,label=y,reference_status=status))
 return np.array(X,np.float32),np.array(H,np.float32),np.array(Y,np.int64),meta
X,H,Y,M=extract(P,'train');DX,DH,DY,DM=extract(D,'development')
assert len(X)==len(Y)==len(M) and len(DX)==len(DY)==len(DM)
# Verify the deployment candidate counts against the frozen TTL2 comparison.
a=[r for r in read(D/'comparison.csv') if r['variant']=='ttl_20']
assert len(DY)==sum(int(r['hypotheses']) for r in a) and int((DY==1).sum())==sum(int(r['supported_emitted']) for r in a)
np.savez_compressed(O/'train_features.npz',X=X,H=H,y=Y);np.savez_compressed(O/'development_features.npz',X=DX,H=DH,y=DY);write(O/'train_index.csv',M);write(O/'development_index.csv',DM)
dump(O/'feature_schema.json',dict(static=F,sequence=HF,scope='Causal TTL2 candidate rows only; raw metric point and observed history; no label-derived features. Unknown labels excluded from BCE.'))
logs=sorted({m['log'] for m in M},key=lambda x:hashlib.sha256(('DriveScene-5G-v1:'+x).encode()).hexdigest());val=set(logs[-2:]);fit=np.array([m['log'] not in val for m in M])&(Y>=0);valid=np.array([m['log'] in val for m in M])&(Y>=0)
assert len(logs)==8 and set(Y[fit])=={0,1} and set(Y[valid])=={0,1}
mu=X[fit].mean(0);sd=np.maximum(X[fit].std(0),1e-4)
hrows=H[fit].reshape(-1,len(HF));hm=hrows[hrows[:,0]>0].mean(0);hs=np.maximum(hrows[hrows[:,0]>0].std(0),1e-4);hm[0]=0;hs[0]=1
def tensors(x,h):
 hh=(h-hm)/hs;hh[h[:,:,0]==0]=0
 return torch.from_numpy((x-mu)/sd),torch.from_numpy(hh)
tx,th=tensors(X,H);dx,dh=tensors(DX,DH);ty=torch.from_numpy(Y.astype(np.float32));pos_weight=float((Y[fit]==0).sum()/(Y[fit]==1).sum())
np.savez(O/'normalization.npz',mu=mu,sd=sd,hm=hm,hs=hs,fit=fit,valid=valid)
dump(O/'split_summary.json',dict(fit_logs=logs[:-2],internal_validation_logs=logs[-2:],train_labels={str(k):int((Y==k).sum()) for k in [-1,0,1]},dev_labels={str(k):int((DY==k).sum()) for k in [-1,0,1]},fit_count=int(fit.sum()),internal_validation_count=int(valid.sum()),positive_weight=pos_weight))
class Gate(nn.Module):
 def __init__(self,kind):
  super().__init__();self.kind=kind
  if kind=='logistic':self.net=nn.Linear(len(F),1)
  elif kind=='mlp':self.net=nn.Sequential(nn.Linear(len(F),32),nn.ReLU(),nn.Linear(32,16),nn.ReLU(),nn.Linear(16,1))
  elif kind=='gru':
   self.gru=nn.GRU(len(HF),16,batch_first=True);self.net=nn.Sequential(nn.Linear(len(F)+16,16),nn.ReLU(),nn.Linear(16,1))
  else:raise ValueError(kind)
 def forward(self,x,h):
  if self.kind=='gru':_,z=self.gru(h);x=torch.cat([x,z[0]],dim=1)
  return self.net(x).squeeze(-1)
def metric(y,p):
 k=y>=0;return dict(n=int(k.sum()),auc=float(roc_auc_score(y[k],p[k])),ap=float(average_precision_score(y[k],p[k])))
base_support=int((DY==1).sum());base_unknown=sum(m['reference_status'] in ['annotation_absent','unanchored'] for m in DM)
comp=[];metrics=[];score_rows=[]
for kind in ['logistic','mlp','gru']:
 torch.manual_seed(42);model=Gate(kind);opt=torch.optim.AdamW(model.parameters(),lr=.002,weight_decay=.001);lossfn=nn.BCEWithLogitsLoss(pos_weight=torch.tensor(pos_weight));history=[];best=float('inf');best_epoch=None;inds=torch.from_numpy(np.flatnonzero(fit));vi=torch.from_numpy(np.flatnonzero(valid))
 for ep in range(1,31):
  model.train();s=0.;n=0
  for ix in inds[torch.randperm(len(inds))].split(128):
   opt.zero_grad();loss=lossfn(model(tx[ix],th[ix]),ty[ix]);loss.backward();opt.step();s+=float(loss.item())*len(ix);n+=len(ix)
  model.eval()
  with torch.no_grad():vl=float(lossfn(model(tx[vi],th[vi]),ty[vi]).item())
  history.append(dict(epoch=ep,train_bce=s/n,internal_validation_bce=vl))
  if vl<best:best=vl;best_epoch=ep;torch.save(dict(kind=kind,state_dict=model.state_dict(),epoch=ep),O/f'{kind}.pt')
  if ep%10==0:print('5G FIT',kind,'epoch',ep,'val BCE',round(vl,4),flush=True)
 model.load_state_dict(torch.load(O/f'{kind}.pt',weights_only=True)['state_dict']);model.eval()
 with torch.no_grad():dp=torch.sigmoid(model(dx,dh)).numpy();vp=torch.sigmoid(model(tx[vi],th[vi])).numpy()
 write(O/f'{kind}_history.csv',history);np.save(O/f'{kind}_development_scores.npy',dp)
 metrics.append(dict(model=kind,best_epoch=best_epoch,params=sum(p.numel() for p in model.parameters()),internal_validation=metric(Y[valid],vp),development=metric(DY,dp)))
 for i,m in enumerate(DM):score_rows.append(dict(model=kind,**m,score=float(dp[i])))
 for t in PROTOCOL['thresholds']:
  keep=dp>=t;support=int((keep&(DY==1)).sum());unsupported=sum(bool(k) and m['reference_status'] in ['annotation_absent','unanchored'] for k,m in zip(keep,DM));outside=sum(bool(k) and m['reference_status']=='annotated_outside_projection' for k,m in zip(keep,DM));ret=support/base_support;red=1-unsupported/base_unknown
  comp.append(dict(model=kind,threshold=t,supported=support,retention=ret,unsupported=unsupported,unsupported_reduction=red,out_of_projection=outside,hypotheses=int(keep.sum()),qualified=int(ret>=.9 and red>=.2)))
write(O/'development_scores.csv',score_rows);write(O/'comparison.csv',comp);dump(O/'classification_metrics.json',metrics)
qualified=[r for r in comp if r['qualified']];chosen=sorted(qualified,key=lambda r:(-r['supported'],r['unsupported'],r['out_of_projection'],r['model'],r['threshold']))[0] if qualified else None
dump(O/'development_selection.json',dict(selected=chosen,qualified_count=len(qualified),fallback='ttl_10' if chosen is None else None,base_support=base_support,base_unsupported=base_unknown,scope='Selection on development only. Scores uncalibrated; not physical existence probability. Only filters TTL2 hypotheses, preserves observed outputs by construction. Test remains sealed.'))
print('5G COMPLETE',json.dumps(dict(metrics=metrics,selected=chosen,qualified=len(qualified))),flush=True)
