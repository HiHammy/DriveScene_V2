"""Iteration2 supervised association pilot using only pre-existing development scenes."""
from pathlib import Path
import csv,json,hashlib,collections,time,math
import numpy as np,torch
from scipy.stats import rankdata
from torch import nn
from drivescene_tracker_iteration2_expanded import Iteration2Tracker,FEATURES
from phase4_diagnostic_metrics import evaluate,iou
from trackeval.metrics import HOTA
R=Path(__file__).resolve().parents[2];O=R/'results/v2/phase4_iteration2_expanded';I=O/'combined_inputs'
assert not (O/'pilot_summary.json').exists()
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
cfg=json.loads((R/'configs/v2/phase4_iteration2_expanded_split.json').read_text());cohort={x['name']:k for k in ['train','development','fresh_development'] for x in cfg[k]}
frames=read(I/'frames.csv');refs=group(read(I/'references.csv'));dets=group(read(I/'detections.csv'))
geo={(x['scene'],x['frame'],x['detection_id']):x for x in read(I/'measurements.csv')}
labels={(x['scene'],x['frame'],x['detection_id']):x for x in read(O/'detection_labels.csv')};emb=np.load(O/'appearance_embeddings.npy')
assert len(labels)==len(emb) and set(cohort)=={f['scene'] for f in frames}
# Empirical radial error proxy from matched training detections only; bias retained.
edges=[0,10,20,40,60,1000]
cal=[];allerr=[]
for k,r in labels.items():
 if r['cohort']=='train' and r['center_residual_x']!='':
  allerr.append((float(r['pred_z']),np.hypot(float(r['center_residual_x']),float(r['center_residual_y']))))
a=np.asarray(allerr);pooled=np.mean(a[:,1]**2)
for lo,hi in zip(edges,edges[1:]):
 e=a[(a[:,0]>=lo)&(a[:,0]<hi),1];sigma=np.sqrt((np.sum(e**2)+15*pooled)/(len(e)+15)+1)
 cal.append(dict(lo=lo,hi=hi,n=len(e),radial_rmse=float(np.sqrt(np.mean(e**2))) if len(e) else None,sigma_proxy=float(sigma),median=float(np.median(e)) if len(e) else None))
dump(O/'metric_reliability.json',dict(bins=cal,train_rows=len(a),method='Regularized radial RMS of predicted surface minus annotation center, binned by predicted depth. Not calibrated covariance or a probability model. Training only.'))
def sigma(z):return cal[int(np.clip(np.searchsorted(edges,z,side='right')-1,0,4))]['sigma_proxy']
packets=collections.defaultdict(list)
for f in frames:
 k=f['scene'],f['frame'];obs=[]
 for r in dets[k]:
  key=k+(r['detection_id'],);m=geo[key];z=float(m['z']) if int(m['valid']) else 0.
  obs.append(dict(obj(r,'detection_id'),key=key,confidence=float(r['confidence']),embedding=emb[int(labels[key]['embedding_index'])],metric=np.array([float(m['global_x']),float(m['global_y'])]) if int(m['valid']) else None,R=None,depth=z,sigma=sigma(z) if z else 0.))
 g=[obj(r,'instance_id') for r in refs[k] if r['status']=='eligible'];ig=[obj(r,'instance_id') for r in refs[k] if r['status']!='eligible']
 packets[k[0]].append((f,obs,g,ig))
# Collect candidate pairs from the unchanged classical online policy; labels looked up only after tracking.
pairrows=[];X=[];Y=[];partition=[]
seen=set()
for scene,fs in packets.items():
 if cohort[scene]=='fresh_development':continue
 policies=['classical','appearance','classical_drop'] if cohort[scene]=='train' else ['classical']
 for policy in policies:
  tr=Iteration2Tracker('classical' if policy=='classical_drop' else policy);ts0=int(fs[0][0]['timestamp_us'])
  for f,obs,g,ig in fs:
   tr.samples=[]
   tr.step([] if policy=='classical_drop' and int(f['frame'])%5==2 else obs,(int(f['timestamp_us'])-ts0)/1e6)
   for p,d,x,low,tid in tr.samples:
    pa=labels[p]['reference_id'];pb=labels[d]['reference_id']
    if not pa or not pb:continue
    key=(p,d,np.round(x,5).tobytes(),low)
    if key in seen:continue
    seen.add(key);y=int(pa==pb)
    X.append(x);Y.append(y);partition.append(cohort[scene]);pairrows.append(dict(scene=scene,cohort=cohort[scene],rollout=policy,prior_frame=p[1],prior_detection=p[2],current_frame=d[1],current_detection=d[2],track_id=tid,low_stage=int(low),prior_reference=pa,current_reference=pb,label=y,**dict(zip(FEATURES,map(float,x)))))
write(O/'training_pairs.csv',pairrows);X=np.stack(X);Y=np.array(Y,dtype=np.float32);partition=np.array(partition)
np.savez_compressed(O/'training_arrays.npz',features=X,labels=Y,cohort=partition,feature_names=np.array(FEATURES))
tr=partition=='train';va=partition=='development';assert len(np.unique(Y[tr]))==len(np.unique(Y[va]))==2
print('Pair dataset',len(Y),'train',int(tr.sum()),'val',int(va.sum()),'positive train/val',int(Y[tr].sum()),int(Y[va].sum()),flush=True)
def scores(y,p):
 pos=y==1;neg=~pos
 ranks=rankdata(p);auc=(ranks[pos].sum()-pos.sum()*(pos.sum()+1)/2)/(pos.sum()*neg.sum())
 order=np.argsort(-p,kind='stable');yy=y[order];ap=float((np.cumsum(yy)/np.arange(1,len(yy)+1)*yy).sum()/pos.sum())
 pred=p>=.5;tp=int(np.sum(pred&pos));fp=int(np.sum(pred&neg));fn=int(np.sum(~pred&pos))
 return dict(auc=float(auc),ap=ap,precision=tp/max(1,tp+fp),recall=tp/max(1,tp+fn),accuracy=float(np.mean(pred==pos)),n=len(y))
# Training uses CPU, tiny networks and fixed seeds. Balanced BCE is not calibrated posterior probability.
torch.set_num_threads(1);torch.manual_seed(42)
models={};hist=[];metrics={};rng=np.random.default_rng(42)
specs={'logistic_full':(list(range(len(FEATURES))),[]),'mlp_motion':([0,1,2,3,4,6,7,8,9],[32,16]),'mlp_appearance':(list(range(10)),[32,16]),'mlp_full':(list(range(len(FEATURES))),[32,16])}
for name,(cols,hidden) in specs.items():
 torch.manual_seed(42);rng=np.random.default_rng(42)
 mu=X[tr][:,cols].mean(0);sd=np.maximum(X[tr][:,cols].std(0),1e-4);Z=np.clip((X[:,cols]-mu)/sd,-8,8).astype(np.float32)
 layers=[];d=len(cols)
 for h in hidden:layers.extend([nn.Linear(d,h),nn.ReLU()]);d=h
 layers.append(nn.Linear(d,1));net=nn.Sequential(*layers);opt=torch.optim.AdamW(net.parameters(),lr=.002,weight_decay=.001)
 xt=torch.from_numpy(Z[tr]);yt=torch.from_numpy(Y[tr]);xv=torch.from_numpy(Z[va]);yv=torch.from_numpy(Y[va]);pw=torch.tensor(float((1-Y[tr]).sum()/Y[tr].sum()))
 loss=nn.BCEWithLogitsLoss(pos_weight=pw);best=float('inf');state=None;bestep=0
 for epoch in range(1,41):
  net.train()
  for ids in np.array_split(rng.permutation(len(yt)),max(1,int(np.ceil(len(yt)/128)))):
   opt.zero_grad();l=loss(net(xt[ids]).squeeze(1),yt[ids]);l.backward();opt.step()
  net.eval()
  with torch.no_grad():tl=float(loss(net(xt).squeeze(1),yt));vl=float(loss(net(xv).squeeze(1),yv))
  hist.append(dict(model=name,epoch=epoch,train_loss=tl,development_loss=vl))
  if vl<best:best=vl;bestep=epoch;state={k:v.detach().clone() for k,v in net.state_dict().items()}
 net.load_state_dict(state);net.eval()
 with torch.no_grad():p=torch.sigmoid(net(torch.from_numpy(Z)).squeeze(1)).numpy()
 metrics[name]=dict(train=scores(Y[tr],p[tr]),development=scores(Y[va],p[va]),best_epoch=bestep,parameter_count=sum(t.numel() for t in net.parameters()),pos_weight=float(pw))
 print(name,metrics[name],flush=True)
 # Exact numpy export for fast online CPU inference and original torch checkpoint.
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
 assert max(abs(models[name](X[i])-p[i]) for i in range(min(100,len(X))))<1e-5
 torch.save(dict(state_dict=state,cols=cols,mu=mu,sd=sd,hidden=hidden,features=FEATURES,best_epoch=bestep),O/(name+'.pt'))
 dump(O/(name+'_numpy.json'),dict(cols=cols,mu=mu,sd=sd,params=[dict(weight=w,bias=b) for w,b in params]))
 write(O/(name+'_pair_predictions.csv'),[dict(pair_index=i,cohort=partition[i],label=int(Y[i]),score=float(p[i])) for i in range(len(Y))])
write(O/'training_history.csv',hist);dump(O/'pair_metrics.json',metrics)
# Online validation. No ground-truth label attached to observation packets passed to trackers.
metric=HOTA({'PRINT_CONFIG':False})
def assess(seq):
 d,e=evaluate(seq);ignored={(x['scene'],x['frame'],x['track_id']) for x in e if x.get('ignored',0)}
 a=[(g,[x for x in p if (s,f,x['id']) not in ignored]) for s,f,g,p,ig in seq]
 gi={v:i for i,v in enumerate(dict.fromkeys(x['id'] for g,p in a for x in g))};pi={v:i for i,v in enumerate(dict.fromkeys(x['id'] for g,p in a for x in p))}
 data=dict(num_timesteps=len(a),num_gt_ids=len(gi),num_tracker_ids=len(pi),num_gt_dets=sum(len(g) for g,p in a),num_tracker_dets=sum(len(p) for g,p in a),gt_ids=[np.array([gi[x['id']] for x in g],int) for g,p in a],tracker_ids=[np.array([pi[x['id']] for x in p],int) for g,p in a],similarity_scores=[np.array([[iou(x['box'],y['box']) if x['class_id']==y['class_id'] else 0. for y in p] for x in g],float).reshape(len(g),len(p)) for g,p in a])
 h=metric.eval_sequence(data);d.update({k:float(np.mean(h[k])) for k in ['HOTA','DetA','AssA','LocA']});return d,e,h
variants=[('classical','classical',None,.5,False),('classical_raw','classical',None,.5,True),('appearance_heuristic','appearance',None,.5,False),('selective_geometry','selective',None,.5,False)]
for name in models:
 for thresh in [.3,.4,.5,.6]:variants.append((name+'_'+str(int(thresh*100)),name,models[name],thresh,False))
 variants.append((name+'_rerank','rerank',models[name],.4,False))
 variants.append((name+'_rerank_veto','rerank_veto',models[name],.4,False))
 if name.startswith('mlp'):variants.append((name+'_40_raw',name,models[name],.4,True))
def online(variants,cohort_name,out):
 out.mkdir(exist_ok=False);summary={}
 for label,mode,scorer,threshold,raw in variants:
  allm={};allh={};rows=[];events=[];costs=[];states=[]
  for scene,fs in packets.items():
   if cohort[scene]!=cohort_name:continue
   tracker=Iteration2Tracker(mode,score=scorer,threshold=threshold);seq=[];ts0=int(fs[0][0]['timestamp_us'])
   for f,obs,g,ig in fs:
    tracker.samples=[];q,st,co=tracker.step(obs,(int(f['timestamp_us'])-ts0)/1e6);p=[]
    for trk,j,b in q:
     d=obs[j]
     b=np.clip(d['box'] if raw else b,[0,0,0,0],[int(f['width']),int(f['height']),int(f['width']),int(f['height'])])
     if b[2]<=b[0] or b[3]<=b[1]:continue
     p.append(dict(id=trk.id,class_id=trk.cls,box=b));rows.append(dict(scene=scene,frame=f['frame'],track_id=trk.id,detection_id=d['id'],class_id=trk.cls,confidence=d['confidence'],**dict(zip(['x1','y1','x2','y2'],b))))
    for c in co:costs.append(dict(scene=scene,frame=f['frame'],**c))
    for c in st:states.append(dict(scene=scene,frame=f['frame'],**{k:json.dumps(v) if isinstance(v,list) else v for k,v in c.items()}))
    seq.append((scene,int(f['frame']),g,p,ig))
   d,e,h=assess(seq);allm[scene]=d;allh[scene]=h;events.extend(e)
  keys=['gt','pred','tp','fp','fn','ignored_predictions','id_switches','fragments','idtp','idfp','idfn'];d={k:sum(x[k] for x in allm.values()) for k in keys}
  d.update(idf1=2*d['idtp']/(2*d['idtp']+d['idfp']+d['idfn']),mota=1-(d['fp']+d['fn']+d['id_switches'])/d['gt'])
  h=metric.combine_sequences(allh);d.update({k:float(np.mean(h[k])) for k in ['HOTA','DetA','AssA','LocA']})
  summary[label]=dict(aggregate=d,scenes=allm,hota_arrays=allh)
  write(out/(label+'_tracks.csv'),rows);write(out/(label+'_events.csv'),events);write(out/(label+'_costs.csv'),costs);write(out/(label+'_states.csv'),states)
  print(cohort_name,label,'HOTA',round(d['HOTA'],4),'IDF1',round(d['idf1'],4),'MOTA',round(d['mota'],4),flush=True)
 dump(out/'summary.json',summary);write(out/'comparison.csv',[dict(variant=k,**v['aggregate']) for k,v in summary.items()])
 return summary
summary=online(variants,'development',O/'online_development')
base=summary['classical']['aggregate'];raw=summary['classical_raw']['aggregate']
def qualifies(m,b,r):
 return m['HOTA']>=b['HOTA']+.01 and m['HOTA']>r['HOTA'] and m['idf1']>=b['idf1'] and m['mota']>=b['mota']-.02
learned=[v for v in variants if v[0].startswith(('mlp','logistic'))]
qualified=[v for v in learned if qualifies(summary[v[0]]['aggregate'],base,raw)]
winner=max(qualified or learned,key=lambda v:summary[v[0]]['aggregate']['HOTA'])
model_name=next(k for k in models if winner[2] is models[k])
decision=dict(selected=winner[0],model=model_name,mode=winner[1],threshold=winner[3],raw_boxes=winner[4],old_development_pass=bool(qualified),old_development_candidates=[v[0] for v in qualified],note='If no candidate passes, best learned variant is diagnostic only; frozen before fresh development metrics.')
dump(O/'confirmation_selection.json',decision)
print('FROZEN CONFIRMATION CANDIDATE',decision,flush=True)
fresh=online([variants[0],variants[1],winner],'fresh_development',O/'fresh_development_confirmation')
freshpass=qualifies(fresh[winner[0]]['aggregate'],fresh['classical']['aggregate'],fresh['classical_raw']['aggregate'])
dump(O/'expanded_summary.json',dict(pair_metrics=metrics,online_selection=summary,confirmation_selection=decision,fresh_development=fresh,fresh_pass=freshpass,eligible_for_final_holdout=bool(qualified) and freshpass,n_pairs=len(Y),train_pairs=int(tr.sum()),val_pairs=int(va.sum()),train_positive=int(Y[tr].sum()),val_positive=int(Y[va].sum()),scope='Expanded training and two-stage development confirmation; no final holdout. Learned scores not calibrated probabilities. Exact repeated candidate pairs deduplicated by feature vector, correlated samples remain.'))
print('EXPANDED PILOT COMPLETE; eligible for holdout',bool(qualified) and freshpass,flush=True)
