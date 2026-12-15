"""Phase 4P nested scale training. Train/dev only; no selection or test inference."""
from pathlib import Path
import csv,json,hashlib,collections,time,subprocess
import numpy as np,torch
from torch import nn
from scipy.stats import rankdata
R=Path(__file__).resolve().parents[2];V=R/'results/v2';C=R/'configs/v2';I=V/'phase4p_pairs';O=V/'phase4p_training'
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,rr):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rr[0]),lineterminator='\n');w.writeheader();w.writerows(rr)
def dump(p,j):p.write_text(json.dumps(j,indent=2)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
# Explicitly depend on completed on-device pair job, fail rather than consume partial data.
while not (I/'summary.json').exists():
 if subprocess.run(['pgrep','-f','^/home/michael/DriveScene/.venv-phase2/bin/python -u src/v2/prepare_phase4p_pairs.py'],stdout=subprocess.DEVNULL).returncode:raise RuntimeError('Pair job ended without completed summary')
 time.sleep(5)
split=json.loads((C/'phase4p_frozen_split.json').read_text());summary=json.loads((I/'summary.json').read_text());names={x['name']:k for k in ['train','development'] for x in split[k]};test={x['name'] for x in split['test']}
assert summary['scenes']==len(names) and not names.keys()&test and all(not (I/s).exists() for s in test)
O.mkdir(exist_ok=True);prov=dict(split_sha=sha(C/'phase4p_frozen_split.json'),pair_summary_sha=sha(I/'summary.json'),source_sha=sha(Path(__file__)),seed=42,scope='Nested regenerated training subsets, same development set. Fixed epochs/batch; optimization steps grow with dataset size. No test inference or promotion. Shared train-only uncertainty proxy for metric features.')
if (O/'provenance.json').exists():assert json.loads((O/'provenance.json').read_text())==prov
else:dump(O/'provenance.json',prov)
torch.set_num_threads(1);allmetrics=[]
oldsingle={x['name'] for x in json.loads((C/'phase4_iteration2_expanded_split.json').read_text())['train']}
oldcross={x['name'] for x in json.loads((C/'phase4_iteration2_crossview_split.json').read_text())['train']}
train={s for s,k in names.items() if k=='train'};assert oldsingle<=train and oldcross<=train
def key(s):return hashlib.sha256(('4P-nested-42:'+s).encode()).hexdigest()
def metrics(y,p):
 pos=y==1;neg=~pos;n=int(pos.sum());m=int(neg.sum());assert n and m
 rank=rankdata(p);auc=(rank[pos].sum()-n*(n+1)/2)/(n*m);order=np.argsort(-p,kind='stable');yy=y[order];ap=float((np.cumsum(yy)/np.arange(1,len(yy)+1)*yy).sum()/n);pred=p>=.5;tp=int(np.sum(pred&pos));fp=int(np.sum(pred&neg));fn=int(np.sum(~pred&pos))
 return dict(n=len(y),positive=n,auc=float(auc),ap=ap,accuracy=float(np.mean(pred==pos)),precision=tp/max(1,tp+fp),recall=tp/max(1,tp+fn))
for task in ['single','cross','handoff']:
 d=O/task;d.mkdir(exist_ok=True);features=summary['features'][task];rows=[]
 for s,c in names.items():
  p=I/s;q=json.loads((p/'summary.json').read_text());f=task+'_pairs.csv';assert sha(p/f)==q['sha256'][f]
  for i,r in enumerate(read(p/f)):
   if int(r['label'])<0:continue
   assert r['scene']==s and r['cohort']==c
   rows.append(dict(row_index=i,**r))
 X=np.array([[float(r[k]) for k in features] for r in rows],np.float32);Y=np.array([int(r['label']) for r in rows],np.float32);sc=np.array([r['scene'] for r in rows]);va=np.array([r['cohort']=='development' for r in rows]);assert np.isfinite(X).all() and va.any()
 write(d/'labeled_row_index.csv',[dict(pair_index=i,scene=r['scene'],cohort=r['cohort'],shard_row_index=r['row_index'],label=r['label']) for i,r in enumerate(rows)])
 small=oldsingle if task=='single' else oldcross
 middle=small|set(sorted(train-small,key=key)[:(100 if task=='single' else 64)-len(small)])
 scales={'small':small,'intermediate':middle,'large':train};dump(d/'nested_scenes.json',{k:sorted(v) for k,v in scales.items()})
 if task=='single':specs=[('logistic_full',list(range(15)),[],False,40),('motion',[0,1,2,3,4,6,7,8,9],[32,16],False,40),('appearance',list(range(10)),[32,16],False,40),('full',list(range(15)),[32,16],False,40),('appearance_bce30',list(range(10)),[32,16],False,30),('appearance_rank',list(range(10)),[32,16],True,30)]
 elif task=='cross':specs=[('cross_mlp',list(range(13)),[32,16],False,30)]
 else:specs=[('handoff_logistic',list(range(11)),[],False,30),('handoff_mlp',list(range(11)),[16,8],False,30)]
 for scale,subset in scales.items():
  tr=np.isin(sc,list(subset));assert not (tr&va).any() and 0<Y[tr].sum()<tr.sum()
  print('DATA',task,scale,len(subset),'pairs',int(tr.sum()),'positive',int(Y[tr].sum()),'dev',int(va.sum()),flush=True)
  rankpairs=[]
  if task=='single':
   g=collections.defaultdict(list)
   for i in np.flatnonzero(tr):
    r=rows[i];g[tuple(r[k] for k in ['scene','rollout','current_frame','track_id','low_stage'])].append(i)
   for ids in g.values():
    pos=[i for i in ids if Y[i]==1];neg=[i for i in ids if Y[i]==0];rankpairs.extend((a,b) for a in pos for b in neg)
   rankpairs=np.array(rankpairs,dtype=np.int32).reshape(-1,2);assert len(rankpairs)>0 and tr[rankpairs].all();np.save(d/(scale+'_ranking_indices.npy'),rankpairs)
  for name,cols,hidden,ranking,epochs in specs:
   if task=='single' and name in ['logistic_full','motion','full'] and scale=='intermediate':continue
   target=d/(scale+'_'+name);tmp=d/(scale+'_'+name+'.partial')
   if target.exists():
    q=json.loads((target/'metrics.json').read_text());assert sha(target/'model.pt')==q['checkpoint_sha'];allmetrics.append(q);continue
   assert not tmp.exists(),f'Inspect partial {tmp}';tmp.mkdir();torch.manual_seed(42);rng=np.random.default_rng(42)
   mu=X[tr][:,cols].mean(0);sd=np.maximum(X[tr][:,cols].std(0),1e-4);Z=np.clip((X[:,cols]-mu)/sd,-8,8).astype(np.float32)
   layers=[];width=len(cols)
   for h in hidden:layers.extend([nn.Linear(width,h),nn.ReLU()]);width=h
   layers.append(nn.Linear(width,1));net=nn.Sequential(*layers);opt=torch.optim.AdamW(net.parameters(),lr=.002,weight_decay=.001);loss=nn.BCEWithLogitsLoss(pos_weight=torch.tensor(float((1-Y[tr]).sum()/Y[tr].sum())));xt=torch.from_numpy(Z);yt=torch.from_numpy(Y);ti=np.flatnonzero(tr);vi=np.flatnonzero(va);batch=128 if task!='handoff' else 64
   best=float('inf');state=None;history=[];started=time.monotonic()
   for ep in range(1,epochs+1):
    net.train()
    for ids in np.array_split(rng.permutation(ti),max(1,int(np.ceil(len(ti)/batch)))):
     opt.zero_grad();l=loss(net(xt[ids]).squeeze(1),yt[ids])
     if ranking:
      q=rankpairs[rng.integers(len(rankpairs),size=128)];l=l+.5*nn.functional.softplus(net(xt[q[:,1]]).squeeze(1)-net(xt[q[:,0]]).squeeze(1)).mean()
     l.backward();opt.step()
    net.eval()
    with torch.no_grad():tl=float(loss(net(xt[ti]).squeeze(1),yt[ti]));vl=float(loss(net(xt[vi]).squeeze(1),yt[vi]))
    history.append(dict(epoch=ep,train_bce=tl,development_bce=vl))
    if vl<best:best=vl;bestep=ep;state={k:v.detach().clone() for k,v in net.state_dict().items()}
    if ep%10==0 or ep==epochs:print('TRAIN',task,scale,name,ep,'/',epochs,'dev_bce',round(vl,5),flush=True)
   net.load_state_dict(state);net.eval()
   with torch.no_grad():p=torch.sigmoid(net(xt).squeeze(1)).numpy()
   torch.save(dict(state_dict=state,cols=cols,mu=mu,sd=sd,std=sd,hidden=hidden,features=features,best_epoch=bestep),tmp/'model.pt')
   np.savez_compressed(tmp/'scores.npz',scores=p,train_mask=tr,development_mask=va,labels=Y.astype(np.uint8));write(tmp/'history.csv',history)
   q=dict(task=task,scale=scale,model=name,scenes=len(subset),train=metrics(Y[tr],p[tr]),development=metrics(Y[va],p[va]),best_epoch=bestep,epochs=epochs,batch_size=batch,ranking=ranking,ranking_pairs=len(rankpairs) if ranking else 0,parameters=sum(x.numel() for x in net.parameters()),elapsed_s=time.monotonic()-started,checkpoint_sha=sha(tmp/'model.pt'))
   dump(tmp/'metrics.json',q);tmp.rename(target);allmetrics.append(q)
   print('MODEL COMPLETE',task,scale,name,'AUC',round(q['development']['auc'],5),'AP',round(q['development']['ap'],5),flush=True)
dump(O/'summary.json',dict(models=allmetrics,scope=prov['scope']))
write(O/'comparison.csv',[dict(task=q['task'],scale=q['scale'],model=q['model'],scenes=q['scenes'],train_pairs=q['train']['n'],train_positive=q['train']['positive'],development_pairs=q['development']['n'],development_auc=q['development']['auc'],development_ap=q['development']['ap'],development_accuracy=q['development']['accuracy'],best_epoch=q['best_epoch'],ranking_pairs=q['ranking_pairs'],elapsed_s=q['elapsed_s']) for q in allmetrics])
print('TRAINING COMPLETE',len(allmetrics),'models; test still sealed',flush=True)
