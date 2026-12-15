"""Phase 4P online evaluation. Development only by default; independent test requires frozen selection.
All models scored without reference inputs; references only used for diagnostic evaluation."""
from pathlib import Path
import csv,json,collections,hashlib,time,argparse
import numpy as np,cv2,torch
from scipy.optimize import linear_sum_assignment
from drivescene_tracker import Tracker
from drivescene_tracker_iteration2_expanded import Iteration2Tracker,FEATURES
from phase4_diagnostic_metrics import evaluate,iou
from trackeval.metrics import HOTA
R=Path(__file__).resolve().parents[2];V=R/'results/v2';C=R/'configs/v2';S=R/'src/v2';D=Path('/home/michael/datasets/nuscenes_trainval')
p=argparse.ArgumentParser();p.add_argument('--cohort',choices=['development','test'],default='development');args=p.parse_args()
split=json.loads((C/'phase4p_frozen_split.json').read_text());names=[s['name'] for s in split[args.cohort]];T=V/'phase4p_training';I=V/('phase4p_compact_cache' if args.cohort=='development' else 'phase4p_test_cache');P=V/('phase4p_pairs' if args.cohort=='development' else 'phase4p_test_pairs');O=V/('phase4p_online_'+args.cohort)
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,rr,fields=None):
 if fields is None:fields=list(dict.fromkeys(k for r in rr for k in r))
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader();w.writerows(rr)
def dump(p,j):p.write_text(json.dumps(j,indent=2,default=lambda x:x.tolist() if isinstance(x,np.ndarray) else x.item() if isinstance(x,np.generic) else str(x))+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
policy=json.loads((C/'phase4p_online_protocol.json').read_text())
if args.cohort=='development':
 assert all(not (I/s['name']).exists() for s in split['test'])
 single=policy['single_variants'];cross=policy['cross_variants']
else:
 q=json.loads((C/'phase4p_frozen_test_selection.json').read_text());assert q['protocol_sha']==sha(C/'phase4p_online_protocol.json')
 single=q['single_variants'];cross=q['cross_variants']
assert all((I/s/'summary.json').exists() and (P/s/'summary.json').exists() for s in names)
for name,h in policy['model_hashes'].items():assert sha(T/name/'model.pt')==h
O.mkdir(exist_ok=True)
prov=dict(cohort=args.cohort,source_sha=sha(Path(__file__)),protocol_sha=sha(C/'phase4p_online_protocol.json'),split_sha=sha(C/'phase4p_frozen_split.json'),single=single,cross=cross)
if (O/'provenance.json').exists():assert json.loads((O/'provenance.json').read_text())==prov
else:dump(O/'provenance.json',prov)
torch.set_num_threads(1);cv2.setNumThreads(1);cv2.setRNGSeed(42)
scorers={}
def get(name):
 if name not in scorers:
  ck=torch.load(T/name/'model.pt',map_location='cpu',weights_only=False);cols=ck['cols'];mu=ck['mu'];sd=ck['sd'];params=[]
  for k in sorted((k for k in ck['state_dict'] if k.endswith('.weight')),key=lambda k:int(k.split('.')[0])):
   params.append((ck['state_dict'][k].numpy(),ck['state_dict'][k.replace('weight','bias')].numpy()))
  def score(x):
   z=np.clip((np.asarray(x,np.float32)[cols]-mu)/sd,-8,8)
   for i,(w,b) in enumerate(params):
    z=w@z+b
    if i<len(params)-1:z=np.maximum(z,0)
   return float(1/(1+np.exp(-np.clip(float(z[0]),-40,40))))
  scorers[name]=(score,ck['features'])
 return scorers[name]
# Reuse the frozen motion functions and HOTA evaluator exactly.
src=(S/'run_phase4_iteration3_final_holdout.py').read_text();exec(src[src.index('def mask('):src.index('from drivescene_tracker import CV')])
src=(S/'train_phase4_iteration2_expanded.py').read_text();metric=HOTA({'PRINT_CONFIG':False});exec(src[src.index('def assess(seq):'):src.index("variants=[('classical'")])
src=(S/'run_phase4g_front_right_pilot.py').read_text();exec(src[src.index('class Linker:'):src.index('# Analytical conflict test')])
cal=json.loads((V/'phase4p_pairs/metric_reliability.json').read_text())['bins'];edges=[0,10,20,40,60,1000]
def sigma(z):return cal[int(np.clip(np.searchsorted(edges,z,side='right')-1,0,4))]['sigma_proxy']
def obj(r,k):return dict(id=r[k],class_id=int(r['class_id']),box=[float(r[a]) for a in ['x1','y1','x2','y2']])
def group(rr,fields):
 a=collections.defaultdict(list)
 for r in rr:a[tuple(r[f] for f in fields)].append(r)
 return a
def assign_matrix(m):
 n,k=m.shape
 if not n or not k:return []
 a=np.zeros((n+k,n+k));a[:n,:k]=np.where(m<1e5,min(n,k)+1-m,-1e6);ii,jj=linear_sum_assignment(a,maximize=True)
 return [(i,j) for i,j in zip(ii,jj) if i<n and j<k and m[i,j]<1e5]
def cross_eval(s,local,cp,hp,n,variant):
 # Reference strings never enter the costs or root checks.
 l=Linker();glob={};links=[];grows=[];mode=variant['overlap'];hm=variant.get('handoff','none');th=variant.get('overlap_threshold',.7);ht=variant.get('handoff_threshold',.7)
 cp=group(cp,['frame']);hp=group(hp,['frame']);local=group(local,['frame'])
 for i in range(n):
  cur={(r['camera'],int(r['local_id'])):r for r in local[(str(i),)]}
  for k in cur:glob[k]=l.key(*k,i)
  f=[k for k in cur if k[0]=='CAM_FRONT'];b=[k for k in cur if k[0]=='CAM_FRONT_RIGHT'];fi={k[1]:j for j,k in enumerate(f)};bi={k[1]:j for j,k in enumerate(b)}
  m=np.full((len(f),len(b)),1e6);detail={}
  for r in cp[(str(i),)]:
   j,k=fi[int(r['front_local_id'])],bi[int(r['right_local_id'])]
   if mode in ['metric','metric_appearance']:
    d2,dist,cos=map(float,[r['d2'],r['dist'],r['cosine']]);ok=d2<=5.991 and dist<=6;cost=d2/5.991
    if mode=='metric_appearance':ok=ok and cos>=.55;cost=.65*cost+.35*(1-cos)
    score=1-cost
   else:
    fn,features=get(mode);score=fn([float(r[k]) for k in features]);ok=score>=th;cost=1-score
   if ok:m[j,k]=cost;detail[j,k]=(r,score)
  def safe(a,b):
   a,b=l.root(a),l.root(b)
   if a==b:return True
   ca={k[0] for k in cur if l.root(glob[k])==a};cb={k[0] for k in cur if l.root(glob[k])==b}
   return not ca&cb and l.link(a,b)
  for j,k in assign_matrix(m):
   r,score=detail[j,k];ok=safe(glob[f[j]],glob[b[k]]);links.append(dict(frame=i,kind='overlap',source_camera=f[j][0],source_id=f[j][1],target_camera=b[k][0],target_id=b[k][1],score=score,label=int(r['label']),accepted=int(ok)))
  if hm!='none':
   candidates=[]
   for r in hp[(str(i),)]:
    src=(r['source_camera'],int(r['source_id']));dst=(r['target_camera'],int(r['target_id']))
    if src not in glob or dst not in cur:continue
    a,z=l.root(glob[src]),l.root(glob[dst])
    if a==z or any(l.root(glob[k])==a for k in cur) or sum(l.root(glob[k])==z for k in cur)!=1:continue
    if hm=='heuristic':score=float(r['cosine']);ok=score>=.75 and float(r['distance_m'])<=8
    else:
     fn,features=get(hm);score=fn([float(r[k]) for k in features]);ok=score>=ht
    if ok:candidates.append((score,r,src,dst))
   ua=set();ub=set()
   for score,r,src,dst in sorted(candidates,key=lambda x:-x[0]):
    a,z=l.root(glob[src]),l.root(glob[dst])
    if a==z or a in ua or z in ub or any(l.root(glob[k])==a for k in cur):continue
    ok=safe(a,z);links.append(dict(frame=i,kind='handoff',source_camera=src[0],source_id=src[1],target_camera=dst[0],target_id=dst[1],score=score,label=int(r['label']),accepted=int(ok)))
    if ok:ua.add(a);ub.add(z)
  for k,r in cur.items():grows.append(dict(frame=i,camera=k[0],local_id=k[1],global_id=l.root(glob[k]),reference_id=r['reference_id']))
 g=collections.defaultdict(dict)
 for r in grows:
  if r['reference_id']:g[r['frame'],r['reference_id']][r['camera']]=r['global_id']
 overlap=[x for x in g.values() if len(x)==2];handoff=[]
 for (i,ref),a in g.items():
  b=g.get((i+1,ref),{})
  if len(a)==len(b)==1 and set(a).isdisjoint(b):handoff.append(int(next(iter(a.values()))==next(iter(b.values()))))
 dup=sum(v-1 for v in collections.Counter((r['frame'],r['camera'],r['global_id']) for r in grows).values() if v>1)
 q=dict(shared=sum(len(set(x.values()))==1 for x in overlap),overlap_opportunities=len(overlap),handoff_correct=sum(handoff),handoff_opportunities=len(handoff),duplicates=dup)
 for kind in ['overlap','handoff']:
  c=collections.Counter(r['label'] for r in links if r['accepted'] and r['kind']==kind)
  for k,v in [('same',1),('different',0),('unknown',-1)]:q[kind+'_'+k]=c[v]
 return q,links,grows
start=time.monotonic()
for si,s in enumerate(names):
 out=O/s;tmp=O/(s+'.partial')
 if out.exists():
  q=json.loads((out/'summary.json').read_text())
  for f,h in q['sha256'].items():assert sha(out/f)==h
  continue
 assert not tmp.exists(),f'Inspect partial shard {tmp}';tmp.mkdir()
 a=I/s;b=P/s
 for base in [a,b]:
  for f,h in json.loads((base/'summary.json').read_text())['sha256'].items():assert sha(base/f)==h
 fr=[r for r in read(a/'frames.csv') if r['camera']=='CAM_FRONT'];dd=group(read(a/'detections.csv'),['frame','camera']);rr=group(read(a/'references.csv'),['frame','camera']);emb=np.load(a/'appearance_embeddings.npy');pack=[];prev=pm=None;motions=[]
 for f in fr:
  k=f['frame'],f['camera'];obs=[]
  for r in dd[k]:
   z=float(r['z']) if int(r['valid']) else 0.;obs.append(dict(obj(r,'detection_id'),key=(s,f['frame'],r['detection_id']),confidence=float(r['confidence']),embedding=emb[int(r['embedding_index'])],metric=np.array([float(r['global_x']),float(r['global_y'])]) if z else None,R=None,depth=z,sigma=sigma(z) if z else 0.))
  g=[obj(r,'instance_id') for r in rr[k] if r['status']=='eligible'];ig=[obj(r,'instance_id') for r in rr[k] if r['status']!='eligible']
  im=cv2.imread(str(D/f['image']));assert im is not None;cur=cv2.cvtColor(cv2.resize(im,None,fx=.5,fy=.5),cv2.COLOR_BGR2GRAY);cm=mask(cur,obs)
  H,info=motion(prev,cur,pm,cm) if prev is not None else (np.eye(2,3),dict(valid=0,reason='first',points=0,inliers=0,residual_px=0.))
  prev,pm=cur,cm;pack.append((f,obs,g,ig,H,info));motions.append(dict(frame=f['frame'],**info,**{f'h{i}{j}':H[i,j] for i in range(2) for j in range(3)}))
 write(tmp/'motion.csv',motions)
 sm={};cm={};tracks=[];events=[];links=[];globalrows=[];t0=int(fr[0]['timestamp_us'])
 for v in single:
  name=v['name'];fn=get(v['model'])[0] if v.get('model') else None
  tr=Iteration2Tracker(v['mode'],score=fn,threshold=v.get('threshold',.4));seq=[]
  for f,obs,g,ig,H,info in pack:
   if v.get('gmc') and info['valid']:
    for t in tr.tracks:warp(t.image,H,info['residual_px'])
   q,_,_=tr.step(obs,(int(f['timestamp_us'])-t0)/1e6);pred=[]
   for t,j,box in q:
    d=obs[j];box=np.clip(d['box'] if v.get('raw',True) else box,[0,0,0,0],[int(f['width']),int(f['height']),int(f['width']),int(f['height'])])
    if box[2]<=box[0] or box[3]<=box[1]:continue
    pred.append(dict(id=t.id,class_id=t.cls,box=box));tracks.append(dict(variant=name,frame=f['frame'],track_id=t.id,detection_id=d['id'],class_id=t.cls,**dict(zip(['x1','y1','x2','y2'],map(float,box)))))
   seq.append((s,int(f['frame']),g,pred,ig))
  d,e,h=assess(seq);sm[name]=dict(metrics=d,hota=h);events.extend(dict(variant=name,**x) for x in e)
 local=read(b/'local_tracks.csv');cp=read(b/'cross_pairs.csv');hp=read(b/'handoff_pairs.csv')
 for v in cross:
  q,l,g=cross_eval(s,local,cp,hp,len(fr),v);cm[v['name']]=q;links.extend(dict(variant=v['name'],**r) for r in l);globalrows.extend(dict(variant=v['name'],**r) for r in g)
 for n,rr in [('tracks',tracks),('events',events),('links',links),('global_ids',globalrows)]:
  if rr:write(tmp/(n+'.csv'),rr)
 q=dict(scene=s,single=sm,cross=cm,sha256={p.name:sha(p) for p in tmp.iterdir()});dump(tmp/'summary.json',q);tmp.rename(out)
 if (si+1)%5==0 or si+1==len(names):print('ONLINE',args.cohort,si+1,'/',len(names),s,'elapsed',round(time.monotonic()-start,1),flush=True)
summaries={s:json.loads((O/s/'summary.json').read_text()) for s in names}
singleout=[];crossout=[]
for v in single:
 name=v['name'];m=[r['single'][name]['metrics'] for r in summaries.values()];keys=['gt','pred','tp','fp','fn','ignored_predictions','id_switches','fragments','idtp','idfp','idfn'];d={k:sum(x[k] for x in m) for k in keys};d.update(idf1=2*d['idtp']/(2*d['idtp']+d['idfp']+d['idfn']),mota=1-(d['fp']+d['fn']+d['id_switches'])/d['gt'])
 h=metric.combine_sequences({s:{k:np.asarray(x) if isinstance(x,list) else x for k,x in r['single'][name]['hota'].items()} for s,r in summaries.items()});d.update({k:float(np.mean(h[k])) for k in ['HOTA','DetA','AssA','LocA']});singleout.append(dict(variant=name,**d))
for v in cross:
 name=v['name'];m=[r['cross'][name] for r in summaries.values()];d={k:sum(x[k] for x in m) for k in m[0]};d.update(shared_rate=d['shared']/max(1,d['overlap_opportunities']),handoff_rate=d['handoff_correct']/max(1,d['handoff_opportunities']),overlap_precision=d['overlap_same']/max(1,d['overlap_same']+d['overlap_different']),handoff_precision=d['handoff_same']/max(1,d['handoff_same']+d['handoff_different']));crossout.append(dict(variant=name,**d))
write(O/'single_comparison.csv',singleout);write(O/'cross_comparison.csv',crossout);dump(O/'summary.json',dict(cohort=args.cohort,scenes=len(names),single=singleout,cross=crossout,scope='Class-compatible projected boxes; cross/handoff conditional among doubly matched local observations; same-view conflict guards applied equally; unknown links not verified false. No official 3D MOT.'))
print('ONLINE COMPLETE',args.cohort,flush=True)
