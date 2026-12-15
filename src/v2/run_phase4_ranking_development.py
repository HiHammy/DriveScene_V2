"""Train and evaluate within-track ranking loss on fixed expanded labels."""
from pathlib import Path
import csv,json,collections,time
import numpy as np,torch
from torch import nn
from scipy.stats import rankdata
from drivescene_tracker_iteration2_expanded import Iteration2Tracker,FEATURES
from phase4_diagnostic_metrics import evaluate,iou
from trackeval.metrics import HOTA
R=Path(__file__).resolve().parents[2];V=R/'results/v2';E=V/'phase4_iteration2_expanded';I=E/'combined_inputs';O=V/'phase4_ranking_development'
assert not O.exists();O.mkdir()
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,rows,fields=None):
 if fields is None:fields=list(dict.fromkeys(k for r in rows for k in r))
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader();w.writerows(rows)
def dump(p,x):p.write_text(json.dumps(x,indent=2,default=lambda z:z.tolist() if isinstance(z,np.ndarray) else z.item() if isinstance(z,np.generic) else str(z))+'\n')
def group(rows):
 d=collections.defaultdict(list)
 for r in rows:d[r['scene'],r['frame']].append(r)
 return d
def obj(r,k):return dict(id=r[k],class_id=int(r['class_id']),box=[float(r[a]) for a in ['x1','y1','x2','y2']])
rows=read(E/'training_pairs.csv');X=np.array([[float(r[k]) for k in FEATURES] for r in rows],np.float32);Y=np.array([int(r['label']) for r in rows],np.float32)
tr=np.array([r['cohort']=='train' for r in rows]);va=~tr
groups=collections.defaultdict(list)
for i,r in enumerate(rows):
 if tr[i]:groups[tuple(r[k] for k in ['scene','rollout','current_frame','track_id','low_stage'])].append(i)
rankpairs=[]
for ids in groups.values():
 p=[i for i in ids if Y[i]==1];n=[i for i in ids if Y[i]==0]
 rankpairs.extend((a,b) for a in p for b in n)
rankpairs=np.array(rankpairs,int)
assert len(rankpairs)>1000 and tr[rankpairs].all()
write(O/'ranking_pair_indices.csv',[dict(positive_index=a,negative_index=b) for a,b in rankpairs])
print('Ranking examples',len(rankpairs),'train',tr.sum(),'dev',va.sum(),flush=True)
torch.set_num_threads(1)
models={};metrics={};hist=[]
for name,cols,ranking in [('motion_bce',[0,1,2,3,4,6,7,8,9],False),('motion_rank',[0,1,2,3,4,6,7,8,9],True),('appearance_bce',list(range(10)),False),('appearance_rank',list(range(10)),True)]:
 torch.manual_seed(42);rng=np.random.default_rng(42);mu=X[tr][:,cols].mean(0);sd=np.maximum(X[tr][:,cols].std(0),1e-4);Z=np.clip((X[:,cols]-mu)/sd,-8,8).astype(np.float32)
 net=nn.Sequential(nn.Linear(len(cols),32),nn.ReLU(),nn.Linear(32,16),nn.ReLU(),nn.Linear(16,1));opt=torch.optim.AdamW(net.parameters(),lr=.002,weight_decay=.001)
 xt=torch.from_numpy(Z);yt=torch.from_numpy(Y);loss=nn.BCEWithLogitsLoss(pos_weight=torch.tensor(float((1-Y[tr]).sum()/Y[tr].sum())))
 for epoch in range(1,31):
  net.train()
  for ids in np.array_split(rng.permutation(np.flatnonzero(tr)),max(1,int(np.ceil(tr.sum()/128)))):
   opt.zero_grad();l=loss(net(xt[ids]).squeeze(1),yt[ids])
   if ranking:
    q=rankpairs[rng.integers(len(rankpairs),size=128)];p=net(xt[q[:,0]]).squeeze(1);n=net(xt[q[:,1]]).squeeze(1);l=l+.5*nn.functional.softplus(n-p).mean()
   l.backward();opt.step()
  net.eval()
  with torch.no_grad():logits=net(xt).squeeze(1);tl=float(loss(logits[tr],yt[tr]));vl=float(loss(logits[va],yt[va]));ra=float((logits[rankpairs[:,0]]>logits[rankpairs[:,1]]).float().mean())
  hist.append(dict(model=name,epoch=epoch,train_bce=tl,dev_bce=vl,train_rank_accuracy=ra))
 with torch.no_grad():p=torch.sigmoid(net(xt).squeeze(1)).numpy()
 y=Y[va];pr=p[va];n=y.sum();auc=float((rankdata(pr)[y==1].sum()-n*(n+1)/2)/(n*(len(y)-n)))
 metrics[name]=dict(dev_auc=auc,dev_accuracy=float(np.mean((pr>=.5)==y)),train_rank_accuracy=ra,parameters=sum(q.numel() for q in net.parameters()),epochs=30)
 params=[(l.weight.detach().numpy().copy(),l.bias.detach().numpy().copy()) for l in net if isinstance(l,nn.Linear)]
 def make(cols,mu,sd,params):
  def score(x):
   z=np.clip((x[cols]-mu)/sd,-8,8)
   for i,(w,b) in enumerate(params):
    z=w@z+b
    if i<len(params)-1:z=np.maximum(z,0)
   return 1/(1+np.exp(-np.clip(float(z[0]),-40,40)))
  return score
 models[name]=make(cols,mu,sd,params)
 assert max(abs(models[name](X[i])-p[i]) for i in range(100))<1e-5
 torch.save(dict(state_dict=net.state_dict(),cols=cols,mu=mu,sd=sd,features=FEATURES),O/(name+'.pt'));dump(O/(name+'_numpy.json'),dict(cols=cols,mu=mu,sd=sd,params=[dict(weight=w,bias=b) for w,b in params]))
 write(O/(name+'_predictions.csv'),[dict(pair_index=i,label=int(Y[i]),cohort=rows[i]['cohort'],score=float(p[i])) for i in range(len(Y))])
 print(name,metrics[name],flush=True)
write(O/'training_history.csv',hist);dump(O/'pair_metrics.json',metrics)
# Same frozen observations and calibration as prior expanded experiment, no new labels.
cfg=json.loads((R/'configs/v2/phase4_iteration2_expanded_split.json').read_text());cohort={x['name']:k for k in ['development','fresh_development'] for x in cfg[k]}
frames=[f for f in read(I/'frames.csv') if f['scene'] in cohort];refs=group(read(I/'references.csv'));dets=group(read(I/'detections.csv'));geo={(x['scene'],x['frame'],x['detection_id']):x for x in read(I/'measurements.csv')};labels={(x['scene'],x['frame'],x['detection_id']):x for x in read(E/'detection_labels.csv')};emb=np.load(E/'appearance_embeddings.npy')
cal=json.loads((E/'metric_reliability.json').read_text())['bins'];edges=[0,10,20,40,60,1000]
def sigma(z):return cal[int(np.clip(np.searchsorted(edges,z,side='right')-1,0,4))]['sigma_proxy']
packets=collections.defaultdict(list)
for f in frames:
 k=f['scene'],f['frame'];obs=[]
 for r in dets[k]:
  key=k+(r['detection_id'],);m=geo[key];z=float(m['z']) if int(m['valid']) else 0.
  obs.append(dict(obj(r,'detection_id'),key=key,confidence=float(r['confidence']),embedding=emb[int(labels[key]['embedding_index'])],metric=np.array([float(m['global_x']),float(m['global_y'])]) if int(m['valid']) else None,R=None,depth=z,sigma=sigma(z) if z else 0.))
 g=[obj(r,'instance_id') for r in refs[k] if r['status']=='eligible'];ig=[obj(r,'instance_id') for r in refs[k] if r['status']!='eligible'];packets[k[0]].append((f,obs,g,ig))
metric=HOTA({'PRINT_CONFIG':False})
src=(R/'src/v2/train_phase4_iteration2_expanded.py').read_text()
exec(src[src.index('def assess(seq):'):src.index("variants=[('classical'")])
exec(src[src.index('def online(variants,cohort_name,out):'):src.index("summary=online(variants,'development'")])
variants=[('classical_raw','classical',None,.5,True)]
for name in models:
 variants.append((name+'_40',name,models[name],.4,True))
 if name.endswith('rank'):variants.append((name+'_rerank','rerank',models[name],.4,True))
old=online(variants,'development',O/'old_development');fresh=online(variants,'fresh_development',O/'fresh_development')
def aggregate(a,b):
 keys=['gt','pred','tp','fp','fn','ignored_predictions','id_switches','fragments','idtp','idfp','idfn'];d={k:a['aggregate'][k]+b['aggregate'][k] for k in keys}
 d.update(idf1=2*d['idtp']/(2*d['idtp']+d['idfp']+d['idfn']),mota=1-(d['fp']+d['fn']+d['id_switches'])/d['gt'])
 h=metric.combine_sequences(a['hota_arrays']|b['hota_arrays']);d.update({k:float(np.mean(h[k])) for k in ['HOTA','DetA','AssA','LocA']});return d
summary={k:dict(aggregate=aggregate(old[k],fresh[k]),old=old[k]['aggregate'],fresh=fresh[k]['aggregate']) for k in old}
b=summary['classical_raw'];qualified=[]
for k,v in summary.items():
 a=v['aggregate'];n=b['aggregate']
 if k!='classical_raw' and a['HOTA']>=n['HOTA']+.01 and a['idf1']>=n['idf1'] and a['mota']>=n['mota']-.02 and all(v[c]['HOTA']>=b[c]['HOTA'] for c in ['old','fresh']):qualified.append(k)
dump(O/'summary.json',dict(pair_metrics=metrics,ranking_examples=len(rankpairs),variants=summary,qualified=qualified,selected=max(qualified,key=lambda k:summary[k]['aggregate']['HOTA']) if qualified else None,scope='Known development cohorts only, not independent. No holdout, scores not calibrated probabilities.'))
write(O/'comparison.csv',[dict(variant=k,**v['aggregate']) for k,v in summary.items()])
print('RANKING COMPLETE',qualified,[(k,v['aggregate']['HOTA']) for k,v in summary.items()],flush=True)
