"""4P: generate supervised pairs from frozen compact cache, test only, frozen training calibration.
Local tracking policies and cross-view feature definitions preserved from iteration 2/3.
No training. Each scene is an independently verified, resumable shard."""
from pathlib import Path
import csv,json,collections,hashlib,time
import numpy as np
from pyquaternion import Quaternion
from drivescene_tracker import Tracker
from drivescene_tracker_iteration2_expanded import Iteration2Tracker,FEATURES
from phase4_diagnostic_metrics import assign
R=Path(__file__).resolve().parents[2];V=R/'results/v2';I=V/'phase4p_test_cache';O=V/'phase4p_test_pairs';C=R/'configs/v2'
O.mkdir(exist_ok=True)
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,rr,fields):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader();w.writerows(rr)
def dump(p,j):p.write_text(json.dumps(j,indent=2)+'\n')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def obj(r,k):return dict(id=r[k],class_id=int(r['class_id']),box=[float(r[a]) for a in ['x1','y1','x2','y2']])
def group(rr):
 d=collections.defaultdict(list)
 for r in rr:d[int(r['frame']),r['camera']].append(r)
 return d
split=json.loads((C/'phase4p_frozen_split.json').read_text());names={s['name']:'test' for s in split['test']};test={s['name'] for s in split['test']}
selection=json.loads((C/'phase4p_frozen_test_selection.json').read_text());assert set(names)==test==set(selection['test_scenes']);assert selection['split_sha']==sha(C/'phase4p_frozen_split.json');assert (V/'phase4p_pairs/metric_reliability.json').exists()
prov=dict(split_sha=sha(C/'phase4p_frozen_split.json'),source_sha=sha(Path(__file__)),cache_provenance_sha=sha(I/'provenance.json'),scope='Class-compatible IoU 0.5 matching; unknown labels not negative; supervision separate from features. Front-only single-camera, both views cross/handoff.')
if (O/'provenance.json').exists():assert json.loads((O/'provenance.json').read_text())==prov
else:dump(O/'provenance.json',prov)
edges=[0,10,20,40,60,1000]
def readscene(s):
 p=I/s;meta=json.loads((p/'summary.json').read_text())
 for f,h in meta['sha256'].items():assert sha(p/f)==h
 fr=read(p/'frames.csv');rr=group(read(p/'references.csv'));dd=group(read(p/'detections.csv'));emb=np.load(p/'appearance_embeddings.npy')
 assert emb.shape==(meta['detections'],512)
 return fr,rr,dd,emb
def radial():
 err=[]
 for s,c in names.items():
  if c!='train':continue
  fr,rr,dd,emb=readscene(s)
  for f in fr:
   if f['camera']!='CAM_FRONT':continue
   k=int(f['frame']),f['camera'];g=[r for r in rr[k] if r['status']=='eligible'];d=dd[k]
   for a,b in assign([obj(r,'instance_id') for r in g],[obj(r,'detection_id') for r in d]):
    q=d[b];r=g[a]
    if int(q['valid']):err.append((float(q['z']),np.hypot(float(q['global_x'])-float(r['center_global_x']),float(q['global_y'])-float(r['center_global_y']))))
 a=np.array(err);pooled=np.mean(a[:,1]**2);cal=[]
 for lo,hi in zip(edges,edges[1:]):
  e=a[(a[:,0]>=lo)&(a[:,0]<hi),1];cal.append(dict(lo=lo,hi=hi,n=len(e),sigma_proxy=float(np.sqrt((np.sum(e**2)+15*pooled)/(len(e)+15)+1)),median=float(np.median(e)) if len(e) else None))
 dump(O/'metric_reliability.json',dict(bins=cal,train_rows=len(a),method='Regularized radial RMS proxy; train front only; not calibrated covariance.'))
 print('TRAIN-ONLY RELIABILITY',len(a),flush=True);return cal
cal=json.loads((V/'phase4p_pairs/metric_reliability.json').read_text())['bins'];assert sha(V/'phase4p_pairs/metric_reliability.json')==selection['radial_proxy_sha']
def sigma(z):return cal[int(np.clip(np.searchsorted(edges,z,side='right')-1,0,4))]['sigma_proxy']
oldcal=json.loads((V/'phase4cdef_smoke/measurement_uncertainty.json').read_text());covs=[np.array(x['second_moment']) for x in oldcal['bins']];ce=[x['lo'] for x in oldcal['bins']]+[1000]
def cov(z,rot):return rot[:2]@covs[int(np.clip(np.searchsorted(ce,z,side='right')-1,0,len(covs)-1))]@rot[:2].T+np.eye(2)*.25
def projected(p,rot,t,K,box):
 q=rot.T@(p-t)
 if q[2]<=.1:return False
 u,v=(K@q)[:2]/q[2];x1,y1,x2,y2=box;w=x2-x1;h=y2-y1
 return bool(x1-.25*w<=u<=x2+.25*w and y1-.25*h<=v<=y2+.25*h)
crossfeatures=['cosine','log_distance','log_mahalanobis2','log_height_delta','front_projection','right_projection','front_conf','right_conf','log_front_depth','log_right_depth','log_width_ratio','log_height_ratio','time_delta']
handofffeatures=['cosine','log_distance','log_predicted_distance','gap_s','log_prior_depth','log_current_depth','log_height_ratio','log_width_ratio','prior_conf','current_conf','velocity_valid']
singlekeys=['scene','cohort','rollout','prior_frame','prior_detection','current_frame','current_detection','track_id','low_stage','prior_reference','current_reference','label']+FEATURES
crosskeys=['scene','cohort','frame','front_local_id','right_local_id','front_ref','right_ref','label','dist','d2']+crossfeatures
handkeys=['scene','cohort','frame','source_camera','source_id','source_frame','target_camera','target_id','source_ref','target_ref','label','distance_m']+handofffeatures
def label(a,b):return -1 if not a or not b else int(a==b)
for si,(s,c) in enumerate(names.items()):
 out=O/s;tmp=O/(s+'.partial')
 if out.exists():
  q=json.loads((out/'summary.json').read_text())
  for f,h in q['sha256'].items():assert sha(out/f)==h
  continue
 assert not tmp.exists(),f'Inspect partial {tmp}'
 tmp.mkdir();fr,rr,dd,emb=readscene(s);geom={(int(r['frame']),r['camera']):r for r in json.loads((I/s/'frame_geometry.json').read_text())};pack={};labels={};ctx={}
 for f in fr:
  i=int(f['frame']);cam=f['camera'];k=i,cam;geo=geom[k];ca=geo['calibration'];po=geo['ego_pose'];re=Quaternion(po['rotation']).rotation_matrix;rot=re@Quaternion(ca['rotation']).rotation_matrix;t=re@np.array(ca['translation'])+np.array(po['translation']);ctx[k]=rot,t,np.array(ca['camera_intrinsic']),int(f['timestamp_us'])
  g=[obj(r,'instance_id') for r in rr[k] if r['status']=='eligible'];obs=[]
  for r in dd[k]:
   p=np.array([float(r['global_'+a]) for a in 'xyz']) if int(r['valid']) else None;z=float(r['z']) if p is not None else 0.;vec=emb[int(r['embedding_index'])]
   key=(s,str(i),r['detection_id']);obs.append(dict(obj(r,'detection_id'),key=key,confidence=float(r['confidence']),embedding=vec,emb=vec,metric=p[:2] if p is not None else None,R=None,depth=z,sigma=sigma(z) if z else 0.,p=p,z=z,cov=cov(z,rot) if p is not None else None))
  if cam=='CAM_FRONT':
   matched={b:g[a]['id'] for a,b in assign(g,obs)}
   for j,d in enumerate(obs):labels[d['key']]=matched.get(j,'')
  pack[k]=(f,obs,g)
 single=[];seen=set();front=[k for k in sorted(pack) if k[1]=='CAM_FRONT']
 for policy in (['classical','appearance','classical_drop'] if c=='train' else ['classical']):
  tr=Iteration2Tracker('classical' if policy=='classical_drop' else policy);ts0=int(pack[front[0]][0]['timestamp_us'])
  for k in front:
   f,obs,g=pack[k];tr.samples=[];tr.step([] if policy=='classical_drop' and k[0]%5==2 else obs,(int(f['timestamp_us'])-ts0)/1e6)
   for p,d,x,low,tid in tr.samples:
    pa,pb=labels[p],labels[d]
    if not pa or not pb:continue
    key=p,d,np.round(x,5).tobytes(),low
    if key in seen:continue
    seen.add(key);single.append(dict(scene=s,cohort=c,rollout=policy,prior_frame=p[1],prior_detection=p[2],current_frame=d[1],current_detection=d[2],track_id=tid,low_stage=int(low),prior_reference=pa,current_reference=pb,label=int(pa==pb),**dict(zip(FEATURES,map(float,x)))))
 # Original 2D local tracker, same output geometry and cross-view candidate features.
 trackers={cam:Tracker('2d',high=.4) for cam in split['camera_channels']};ts0=min(int(f['timestamp_us']) for f in fr);cross=[];hand=[];local=[];memory={};first={};history={}
 for i in range(len(front)):
  qcam={}
  for cam,tr in trackers.items():
   f,obs,g=pack[i,cam];outp,_,_=tr.step(obs,(int(f['timestamp_us'])-ts0)/1e6);q=[]
   for t,j,bb in outp:
    b=np.clip(bb,[0,0,0,0],[int(f['width']),int(f['height']),int(f['width']),int(f['height'])])
    if b[2]<=b[0] or b[3]<=b[1]:continue
    q.append(dict(id=t.id,class_id=t.cls,box=b,det=obs[j]))
   matched={b:g[a]['id'] for a,b in assign(g,q)}
   for j,x in enumerate(q):
    x['ref']=matched.get(j,'');local.append(dict(scene=s,frame=i,camera=cam,local_id=x['id'],class_id=x['class_id'],reference_id=x['ref'],detection_id=x['det']['id'],**dict(zip(['x1','y1','x2','y2'],map(float,x['box'])))))
   qcam[cam]=q
  F=qcam['CAM_FRONT'];B=qcam['CAM_FRONT_RIGHT'];rf,tf,Kf,tsf=ctx[i,'CAM_FRONT'];rb,tb,Kb,tsb=ctx[i,'CAM_FRONT_RIGHT']
  for a in F:
   for b in B:
    x,y=a['det'],b['det']
    if a['class_id']!=b['class_id'] or x['p'] is None or y['p'] is None:continue
    delta=x['p'][:2]-y['p'][:2];dist=float(np.linalg.norm(delta));d2=float(delta@np.linalg.solve(x['cov']+y['cov'],delta));pf=projected(y['p'],rf,tf,Kf,a['box']);pb=projected(x['p'],rb,tb,Kb,b['box'])
    if dist>25 and not (pf and pb):continue
    aw,ah=a['box'][2:]-a['box'][:2];bw,bh=b['box'][2:]-b['box'][:2]
    v=[float(x['emb']@y['emb']),np.log1p(dist),np.log1p(d2),np.log1p(abs(x['p'][2]-y['p'][2])),float(pf),float(pb),x['confidence'],y['confidence'],np.log1p(x['z']),np.log1p(y['z']),np.log(aw/bw),np.log(ah/bh),abs(tsf-tsb)/1e6]
    cross.append(dict(scene=s,cohort=c,frame=i,front_local_id=a['id'],right_local_id=b['id'],front_ref=a['ref'],right_ref=b['ref'],label=label(a['ref'],b['ref']),dist=dist,d2=d2,**dict(zip(crossfeatures,map(float,v)))))
  cur={}
  for cam,qq in qcam.items():
   for x in qq:
    d=x['det'];b=d['box'];cur[cam,x['id']]=dict(ref=x['ref'],cls=x['class_id'],ts=ctx[i,cam][3]/1e6,p=d['metric'],z=d['z'],emb=d['emb'],conf=d['confidence'],w=b[2]-b[0],h=b[3]-b[1])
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
    v=[float(a['emb']@q['emb']),np.log1p(dist),np.log1p(np.linalg.norm(q['p']-pred)),dt,np.log1p(a['z']),np.log1p(q['z']),np.log(max(1,q['h'])/max(1,a['h'])),np.log(max(1,q['w'])/max(1,a['w'])),a['conf'],q['conf'],float(valid)]
    hand.append(dict(scene=s,cohort=c,frame=i,source_camera=prev[0],source_id=prev[1],source_frame=j,target_camera=k[0],target_id=k[1],source_ref=a['ref'],target_ref=q['ref'],label=label(a['ref'],q['ref']),distance_m=dist,**dict(zip(handofffeatures,map(float,v)))))
  for k,q in cur.items():
   if k in memory:history[k]=memory[k][1]
   memory[k]=(i,q)
 for n,rr,fields in [('single_pairs',single,singlekeys),('cross_pairs',cross,crosskeys),('handoff_pairs',hand,handkeys),('local_tracks',local,['scene','frame','camera','local_id','class_id','reference_id','detection_id','x1','y1','x2','y2'])]:write(tmp/(n+'.csv'),rr,fields)
 counts={n:dict(collections.Counter(str(r['label']) for r in a)) for n,a in [('single',single),('cross',cross),('handoff',hand)]}
 q=dict(scene=s,cohort=c,counts=counts,sha256={p.name:sha(p) for p in tmp.iterdir()});dump(tmp/'summary.json',q);tmp.rename(out)
 if (si+1)%10==0 or si+1==len(names):print('PAIR SHARDS',si+1,'/',len(names),s,counts,flush=True)
tot={c:{n:collections.Counter() for n in ['single','cross','handoff']} for c in ['test']}
for s,c in names.items():
 for n,v in json.loads((O/s/'summary.json').read_text())['counts'].items():tot[c][n].update(v)
dump(O/'summary.json',dict(scenes=len(names),counts=tot,features=dict(single=FEATURES,cross=crossfeatures,handoff=handofffeatures),scope=prov['scope']))
print('PAIR CONSTRUCTION COMPLETE',json.dumps(tot),flush=True)
