"""Temporal cross-view handoff pilot using cached local tracks and past observations.
Frozen overlap network unchanged. Train only on prior 8 cross-view training scenes.
Both evaluation cohorts are exploratory (overlap outcomes previously inspected).
"""
from pathlib import Path
import csv,json,collections,hashlib
import numpy as np,torch
from torch import nn
from scipy.optimize import linear_sum_assignment
from scipy.stats import rankdata
R=Path(__file__).resolve().parents[2];V=R/'results/v2';O=V/'phase4_crossview_handoff_pilot';assert not O.exists();O.mkdir()
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,rows,fields=None):
 if not rows:return
 if fields is None:fields=list(dict.fromkeys(k for r in rows for k in r))
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader();w.writerows(rows)
def dump(p,j):p.write_text(json.dumps(j,indent=2,default=lambda z:z.tolist() if isinstance(z,np.ndarray) else z.item() if isinstance(z,np.generic) else str(z))+'\n')
split=json.loads((R/'configs/v2/phase4_iteration2_crossview_split.json').read_text());cohort={x['name']:k for k in ['train','development'] for x in split[k]}
for x in json.loads((R/'configs/v2/phase4_crossview_confirmation_split.json').read_text())['confirmation']:cohort[x['name']]='confirmation'
features=['cosine','log_distance','log_predicted_distance','gap_s','log_prior_depth','log_current_depth','log_height_ratio','log_width_ratio','prior_conf','current_conf','velocity_valid']
frames={};pack={};sim={};allpairs=[];pairlookup=collections.defaultdict(list)
for folder,frontcache,frontapp in [('phase4_iteration2_cross_view_learned','phase4_iteration2_expanded/combined_inputs','phase4_iteration2_expanded'),('phase4_crossview_confirmation','phase4_crossview_confirmation_cache','phase4_crossview_confirmation_appearance')]:
 p=V/folder;A=V/frontcache;E=V/frontapp
 fd={(r['scene'],r['frame'],r['detection_id']):r for r in read(A/'detections.csv')};fm={(r['scene'],r['frame'],r['detection_id']):r for r in read(A/'measurements.csv')};fe={(r['scene'],r['frame'],r['detection_id']):int(r['embedding_index']) for r in read(E/'detection_labels.csv')};emb=np.load(E/'appearance_embeddings.npy')
 rd={(r['scene'],r['frame'],r['detection_id']):r for r in read(p/'right_detections.csv')};re=np.load(p/'right_embeddings.npy')
 t={(r['scene'],r['frame'],r['camera']):int(r['timestamp_us']) for r in read(p/'camera_frames.csv')}
 for s,f,c in t:frames.setdefault(s,set()).add(int(f))
 for r in read(p/'local_tracks.csv'):
  s,f,c=r['scene'],r['frame'],r['camera'];k=s,f,r['detection_id']
  if c=='CAM_FRONT':d=fd[k];m=fm[k];vec=emb[fe[k]]
  else:d=m=rd[k];vec=re[int(d['embedding_index'])]
  point=np.array([float(m['global_x']),float(m['global_y'])]) if m['global_x']!='' else None
  q=dict(id=(c,int(r['local_id'])),ref=r['reference_id'],cls=r['class_id'],ts=t[s,f,c]/1e6,p=point,z=float(m['z']) if point is not None else 0.,emb=vec,conf=float(d['confidence']),w=float(d['x2'])-float(d['x1']),h=float(d['y2'])-float(d['y1']))
  pack.setdefault((s,int(f)),[]).append(q)
 for r in read(p/'scored_candidate_pairs.csv'):sim.setdefault((r['scene'],int(r['frame'])),[]).append(r)
# Candidate generation: new/recent target, dormant opposite-camera source, 0.5-2 sec.
# Past velocities estimated from last two observations only; labels attached after feature creation.
for s,ff in sorted(frames.items()):
 memory={};first={};history={}
 for i in sorted(ff):
  cur={r['id']:r for r in pack.get((s,i),[])}
  for k,q in cur.items():
   first.setdefault(k,i)
   if i-first[k]>1 or q['p'] is None:continue
   for prev,(j,a) in memory.items():
    if prev[0]==k[0] or prev in cur or not 1<=i-j<=4 or a['cls']!=q['cls'] or a['p'] is None:continue
    dt=q['ts']-a['ts']
    if not 0<dt<=2.25:continue
    dist=float(np.linalg.norm(q['p']-a['p']))
    if dist>35:continue
    pred=a['p'];valid=False
    if prev in history:
     h=history[prev];delta=a['ts']-h['ts']
     if h['p'] is not None and 0<delta<=1.1:
      vel=(a['p']-h['p'])/delta
      if np.linalg.norm(vel)<=25:pred=a['p']+vel*dt;valid=True
    v=np.array([float(a['emb']@q['emb']),np.log1p(dist),np.log1p(np.linalg.norm(q['p']-pred)),dt,np.log1p(a['z']),np.log1p(q['z']),np.log(max(1,q['h'])/max(1,a['h'])),np.log(max(1,q['w'])/max(1,a['w'])),a['conf'],q['conf'],float(valid)],np.float32)
    label=-1 if not a['ref'] or not q['ref'] else int(a['ref']==q['ref'])
    row=dict(scene=s,frame=i,cohort=cohort[s],source_camera=prev[0],source_id=prev[1],source_frame=j,target_camera=k[0],target_id=k[1],source_ref=a['ref'],target_ref=q['ref'],label=label,distance_m=dist,**dict(zip(features,map(float,v))))
    allpairs.append(row);pairlookup[s,i].append(row)
  for k,q in cur.items():
   if k in memory:history[k]=memory[k][1]
   memory[k]=(i,q)
write(O/'handoff_candidates.csv',allpairs)
counts=collections.Counter((r['cohort'],r['label']) for r in allpairs);print('Handoff candidate support',dict(counts),flush=True)
train=[r for r in allpairs if r['cohort']=='train' and r['label']>=0];X=np.array([[r[k] for k in features] for r in train],np.float32);Y=np.array([r['label'] for r in train],np.float32);assert 0<Y.sum()<len(Y)
mu=X.mean(0);std=np.maximum(X.std(0),1e-4);Z=np.clip((X-mu)/std,-8,8)
torch.set_num_threads(1);hist=[];scorers={};pairmetrics={}
for name,hidden in [('logistic',[]),('mlp',[16,8])]:
 torch.manual_seed(42);rng=np.random.default_rng(42);layers=[];d=len(features)
 for h in hidden:layers.extend([nn.Linear(d,h),nn.ReLU()]);d=h
 layers.append(nn.Linear(d,1));net=nn.Sequential(*layers);opt=torch.optim.AdamW(net.parameters(),lr=.002,weight_decay=.001);loss=nn.BCEWithLogitsLoss(pos_weight=torch.tensor(float((1-Y).sum()/Y.sum())));xt=torch.from_numpy(Z);yt=torch.from_numpy(Y)
 for epoch in range(1,31):
  for ids in np.array_split(rng.permutation(len(Y)),max(1,int(np.ceil(len(Y)/64)))):
   opt.zero_grad();l=loss(net(xt[ids]).squeeze(1),yt[ids]);l.backward();opt.step()
  with torch.no_grad():hist.append(dict(model=name,epoch=epoch,train_loss=float(loss(net(xt).squeeze(1),yt))))
 net.eval();torch.save(dict(state_dict=net.state_dict(),mu=mu,std=std,features=features,hidden=hidden),O/(name+'.pt'))
 params=[(l.weight.detach().numpy().copy(),l.bias.detach().numpy().copy()) for l in net if isinstance(l,nn.Linear)]
 def make(params):
  def score(r):
   z=np.clip((np.array([r[k] for k in features],np.float32)-mu)/std,-8,8)
   for i,(w,b) in enumerate(params):
    z=w@z+b
    if i<len(params)-1:z=np.maximum(z,0)
   return 1/(1+np.exp(-np.clip(float(z[0]),-40,40)))
  return score
 scorers[name]=make(params);pairmetrics[name]={}
 for c in ['train','development','confirmation']:
  rr=[r for r in allpairs if r['cohort']==c and r['label']>=0];y=np.array([r['label'] for r in rr]);p=np.array([scorers[name](r) for r in rr]);n=y.sum()
  pairmetrics[name][c]=dict(n=len(y),positive=int(n),auc=float((rankdata(p)[y==1].sum()-n*(n+1)/2)/(n*(len(y)-n))) if 0<n<len(y) else None)
 for r in allpairs:r[name+'_score']=scorers[name](r)
write(O/'scored_handoff_candidates.csv',allpairs);write(O/'training_history.csv',hist);dump(O/'pair_metrics.json',pairmetrics)
# Use the same original overlap network scores and original Linker. Handoff links
# considered after simultaneous links; conservative conflict checks on current roots.
source=(R/'src/v2/run_phase4g_front_right_pilot.py').read_text();exec(source[source.index('class Linker:'):source.index('# Analytical conflict test')])
def assign_matrix(m):
 if not m.size:return []
 n,k=m.shape;z=np.zeros((n+k,n+k));z[:n,:k]=np.where(m<1e5,min(n,k)+1-m,-1e6)
 a,b=linear_sum_assignment(z,maximize=True);return [(i,j) for i,j in zip(a,b) if i<n and j<k and m[i,j]<1e5]
variants=['overlap_only','handoff_heuristic','handoff_logistic_070','handoff_mlp_070','handoff_mlp_090']
links=[];globalrows=[];summary={}
for variant in variants:
 for s,ff in sorted(frames.items()):
  if cohort[s]=='train':continue
  linker=Linker();local={}
  for i in sorted(ff):
   rr=pack.get((s,i),[]);cur={x['id']:x for x in rr}
   for k in cur:local[k]=linker.key(k[0],k[1],i)
   F=[k for k in cur if k[0]=='CAM_FRONT'];B=[k for k in cur if k[0]=='CAM_FRONT_RIGHT'];fi={k[1]:j for j,k in enumerate(F)};bi={k[1]:j for j,k in enumerate(B)}
   m=np.full((len(F),len(B)),1e6)
   for r in sim.get((s,i),[]):
    if float(r['learned_score'])>=.7:m[fi[int(r['front_local_id'])],bi[int(r['right_local_id'])]]=1-float(r['learned_score'])
   def safe_link(a,b):
    aa,bb=linker.root(a),linker.root(b)
    if aa==bb:return True
    ca={k[0] for k in cur if linker.root(local[k])==aa};cb={k[0] for k in cur if linker.root(local[k])==bb}
    if ca&cb:return False
    return linker.link(a,b)
   for j,k in assign_matrix(m):safe_link(local[F[j]],local[B[k]])
   if variant!='overlap_only':
    candidates=[]
    for r in pairlookup[s,i]:
     src=(r['source_camera'],int(r['source_id']));dst=(r['target_camera'],int(r['target_id']))
     if src not in local or dst not in cur:continue
     a,b=linker.root(local[src]),linker.root(local[dst])
     if a==b:continue
     # Source root must be dormant; target root must be active in one camera only.
     if any(linker.root(local[k])==a for k in cur):continue
     if sum(linker.root(local[k])==b for k in cur)!=1:continue
     if variant=='handoff_heuristic':score=float(r['cosine']);ok=score>=.75 and r['distance_m']<=8
     else:score=r['logistic_score'] if 'logistic' in variant else r['mlp_score'];ok=score>=(.9 if variant.endswith('090') else .7)
     if ok:candidates.append((score,r,src,dst))
    # Greedy descending score; one dormant root and one target root per step.
    useda=set();usedb=set()
    for score,r,src,dst in sorted(candidates,key=lambda x:-x[0]):
     a,b=linker.root(local[src]),linker.root(local[dst])
     if a==b or a in useda or b in usedb:continue
     if any(linker.root(local[k])==a for k in cur):continue
     ok=safe_link(a,b);links.append(dict(variant=variant,cohort=cohort[s],scene=s,frame=i,source_camera=src[0],source_id=src[1],target_camera=dst[0],target_id=dst[1],score=score,label=r['label'],accepted=int(ok)))
     if ok:useda.add(a);usedb.add(b)
   for k,r in cur.items():globalrows.append(dict(variant=variant,cohort=cohort[s],scene=s,frame=i,camera=k[0],local_id=k[1],global_id=linker.root(local[k]),reference_id=r['ref']))
 for c in ['development','confirmation']:
  q=[r for r in links if r['variant']==variant and r['cohort']==c and r['accepted']];cc=collections.Counter(r['label'] for r in q);obs=[r for r in globalrows if r['variant']==variant and r['cohort']==c];g=collections.defaultdict(dict)
  for r in obs:
   if r['reference_id']:g[r['scene'],r['frame'],r['reference_id']][r['camera']]=r['global_id']
  overlap=[x for x in g.values() if len(x)==2];hand=[]
  for (s,i,ref),a in g.items():
   b=g.get((s,i+1,ref),{})
   if len(a)==len(b)==1 and set(a).isdisjoint(b):hand.append(int(next(iter(a.values()))==next(iter(b.values()))))
  dup=sum(n-1 for n in collections.Counter((r['scene'],r['frame'],r['camera'],r['global_id']) for r in obs).values() if n>1)
  summary.setdefault(variant,{})[c]=dict(accepted_handoff=len(q),verified_same=cc[1],verified_different=cc[0],unverified=cc[-1],shared=sum(len(set(x.values()))==1 for x in overlap),overlap_opportunities=len(overlap),handoff_correct=sum(hand),handoff_opportunities=len(hand),duplicates=dup)
 print(variant,summary[variant],flush=True)
write(O/'handoff_links.csv',links);write(O/'global_ids.csv',globalrows)
dump(O/'summary.json',dict(counts=[dict(cohort=k[0],label=k[1],n=v) for k,v in counts.items()],pair_metrics=pairmetrics,variants=summary,scope='Exploratory temporal handoff on cached local tracks. 8 original training scenes only; both evaluation cohorts previously inspected for overlap, not independent final handoff test. Labels attached only for supervised training and evaluation. Small positive support and handoff denominators; no promotion to full surround. Fixed 30 epochs. Overlap scorer unchanged, additional current-root conflict guard. No single-camera holdout touched.'))
print('HANDOFF PILOT COMPLETE',flush=True)
