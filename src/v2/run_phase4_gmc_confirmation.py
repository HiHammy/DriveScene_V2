"""Phase4 GMC extension: predeclared development tests, no sealed holdout.
The original tracker and its results are unchanged."""
from pathlib import Path
import csv,json,collections,hashlib,time
import numpy as np,cv2
from scipy.optimize import linear_sum_assignment
from drivescene_tracker import Tracker,image_z,image_box,image_R
from drivescene_tracker_iteration2_expanded import Iteration2Tracker
from phase4_diagnostic_metrics import evaluate,iou
from trackeval.metrics import HOTA
R=Path(__file__).resolve().parents[2];V=R/'results/v2';E=V/'phase4_crossview_confirmation_appearance';I=V/'phase4_crossview_confirmation_cache';O=V/'phase4_gmc_confirmation';D=Path('/home/michael/datasets/nuscenes_trainval')
assert not O.exists();O.mkdir()
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,rows):
 if not rows:return
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)),lineterminator='\n');w.writeheader();w.writerows(rows)
def dump(p,x):p.write_text(json.dumps(x,indent=2,default=lambda z:z.tolist() if isinstance(z,np.ndarray) else z.item() if isinstance(z,np.generic) else str(z))+'\n')
def group(rows):
 g=collections.defaultdict(list)
 for r in rows:g[r['scene'],r['frame']].append(r)
 return g
def obj(r,k):return dict(id=r[k],class_id=int(r['class_id']),box=[float(r[a]) for a in ['x1','y1','x2','y2']])
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
cfg=json.loads((R/'configs/v2/phase4_gmc_confirmation.json').read_text());split=json.loads((R/'configs/v2/phase4_crossview_confirmation_split.json').read_text())
cohort={x['name']:k for k in ['confirmation'] for x in split[k]}
frames=[f for f in read(I/'frames.csv') if f['scene'] in cohort];refs=group(read(I/'references.csv'));dets=group(read(I/'detections.csv'))
labels={(r['scene'],r['frame'],r['detection_id']):int(r['embedding_index']) for r in read(E/'detection_labels.csv')};emb=np.load(E/'appearance_embeddings.npy')
packets=collections.defaultdict(list)
for f in frames:
 k=f['scene'],f['frame'];obs=[dict(obj(r,'detection_id'),confidence=float(r['confidence']),key=k+(r['detection_id'],),embedding=emb[labels[k+(r['detection_id'],)]],metric=None,R=None,depth=0.,sigma=0.) for r in dets[k]]
 gt=[obj(r,'instance_id') for r in refs[k] if r['status']=='eligible'];ig=[obj(r,'instance_id') for r in refs[k] if r['status']!='eligible']
 packets[k[0]].append((f,obs,gt,ig))
def mask(gray,obs):
 m=np.full(gray.shape,255,np.uint8)
 for d in obs:
  x1,y1,x2,y2=np.asarray(d['box'])*.5
  cv2.rectangle(m,(int(x1)-5,int(y1)-5),(int(x2)+5,int(y2)+5),0,-1)
 return m
def motion(prev,cur,pm,cm):
 identity=np.array([[1.,0.,0.],[0.,1.,0.]])
 def fail(reason,n=0,k=0):return identity,dict(valid=0,reason=reason,points=n,inliers=k,residual_px=0.)
 p=cv2.goodFeaturesToTrack(prev,maxCorners=600,qualityLevel=.015,minDistance=6,mask=pm)
 if p is None or len(p)<15:return fail('few_features')
 q,ok,_=cv2.calcOpticalFlowPyrLK(prev,cur,p,None)
 if q is None:return fail('flow_failed')
 back,ok2,_=cv2.calcOpticalFlowPyrLK(cur,prev,q,None)
 if back is None:return fail('backflow_failed')
 xy=q.reshape(-1,2);h,w=cur.shape
 safe=(xy[:,0]>=0)&(xy[:,0]<w)&(xy[:,1]>=0)&(xy[:,1]<h)
 ids=np.flatnonzero(safe);bg=np.zeros(len(xy),bool)
 bg[ids]=cm[xy[ids,1].astype(int),xy[ids,0].astype(int)]>0
 good=(ok.ravel()>0)&(ok2.ravel()>0)&bg&(np.linalg.norm(p.reshape(-1,2)-back.reshape(-1,2),axis=1)<=1.5)
 a=p.reshape(-1,2)[good];b=xy[good];n=len(a)
 if n<15:return fail('few_valid_tracks',n)
 H,inl=cv2.estimateAffinePartial2D(a,b,method=cv2.RANSAC,ransacReprojThreshold=2.,maxIters=2000,confidence=.99,refineIters=10)
 if H is None or inl is None:return fail('ransac_failed',n)
 ii=inl.ravel()>0;k=int(ii.sum());sc=np.linalg.norm(H[:,0]);ang=np.degrees(np.arctan2(H[1,0],H[0,0]))
 if k<15 or k/n<.5 or not .8<=sc<=1.25 or abs(ang)>15:return fail('quality_gate',n,k)
 res=float(2*np.median(np.linalg.norm(a[ii]@H[:,:2].T+H[:,2]-b[ii],axis=1)))
 H[:,2]*=2
 return H,dict(valid=1,reason='accepted',points=n,inliers=k,residual_px=res)
def warp(kf,H,res):
 A=H[:,:2];scale=np.linalg.norm(A[:,0]);J=np.eye(8);J[:2,:2]=A;J[4:6,4:6]=A
 kf.x[:2]=A@kf.x[:2]+H[:,2];kf.x[2:4]+=np.log(scale);kf.x[4:6]=A@kf.x[4:6]
 kf.P=J@kf.P@J.T
 kf.P[:2,:2]+=np.eye(2)*res**2;kf.check()
from drivescene_tracker import CV
test=CV([10,20,np.log(8),np.log(12)],np.eye(4),[2,2,.2,.2],[1,1,.1,.1]);test.x[4:6]=[3,4];warp(test,np.array([[1.1,0,5],[0,1.1,-2]]),1)
assert np.allclose(test.x[:2],[16,20]) and np.allclose(test.x[4:6],[3.3,4.4]) and np.linalg.eigvalsh(test.P).min()>0
# Estimate per-frame global image transform once, independent of reference.
cv2.setNumThreads(1);trans={};motionrows=[]
for si,(scene,fs) in enumerate(packets.items()):
 prev=pm=None
 for f,obs,g,ig in fs:
  im=cv2.imread(str(D/f['image']));assert im is not None
  cur=cv2.cvtColor(cv2.resize(im,None,fx=.5,fy=.5),cv2.COLOR_BGR2GRAY);cm=mask(cur,obs)
  H,info=motion(prev,cur,pm,cm) if prev is not None else (np.eye(2,3),dict(valid=0,reason='first',points=0,inliers=0,residual_px=0.))
  trans[scene,int(f['frame'])]=(H,info);motionrows.append(dict(scene=scene,frame=f['frame'],**info,**{f'h{i}{j}':H[i,j] for i in range(2) for j in range(3)}))
  prev,pm=cur,cm
 print('GMC estimates',si+1,'/',len(packets),scene,flush=True)
write(O/'motion_estimates.csv',motionrows)
# Soft assignment differs only in objective: leave unmatched if score not worth edge; no forced cardinality.
import drivescene_tracker_iteration2_expanded as module
class GMCTracker(Iteration2Tracker):
 def __init__(self,variant):
  super().__init__('appearance' if variant=='gmc_appearance_raw' else 'classical')
  self.test_variant=variant
 def step_gmc(self,obs,ts,H,info):
  if self.test_variant!='classical_raw' and info['valid']:
   for t in self.tracks:warp(t.image,H,info['residual_px'])
  old=module.linear_sum_assignment
  if self.test_variant=='gmc_soft_assignment_raw':
   # Existing augmented matrix: valid bonus-cost, dummy 0; replace bonus by .55.
   def soft(a,maximize=False):
    n=a.shape[0];positive=a>0
    if positive.any():
     # derive cardinality bonus from original matrix: integer ceiling of max score
     bonus=np.ceil(a[positive].max())
     a=a.copy();a[positive]+=.55-bonus
    return old(a,maximize=maximize)
   module.linear_sum_assignment=soft
  try:return super().step(obs,ts)
  finally:module.linear_sum_assignment=old
metric=HOTA({'PRINT_CONFIG':False})
src=(R/'src/v2/train_phase4_iteration2_expanded.py').read_text()
exec(src[src.index('def assess(seq):'):src.index("variants=[('classical'")])
def aggregate(allm,allh):
 keys=['gt','pred','tp','fp','fn','ignored_predictions','id_switches','fragments','idtp','idfp','idfn'];d={k:sum(x[k] for x in allm.values()) for k in keys}
 d.update(idf1=2*d['idtp']/(2*d['idtp']+d['idfp']+d['idfn']),mota=1-(d['fp']+d['fn']+d['id_switches'])/d['gt'])
 h=metric.combine_sequences(allh);d.update({k:float(np.mean(h[k])) for k in ['HOTA','DetA','AssA','LocA']});return d
summary={}
for variant in cfg['variants']:
 allm={};allh={};rows=[];events=[];states=[];costs=[]
 for scene,fs in packets.items():
  tracker=GMCTracker(variant);ts0=int(fs[0][0]['timestamp_us']);seq=[]
  for f,obs,g,ig in fs:
   H,info=trans[scene,int(f['frame'])];tracker.samples=[]
   q,st,co=tracker.step_gmc(obs,(int(f['timestamp_us'])-ts0)/1e6,H,info);p=[]
   for tr,j,b in q:
    d=obs[j];bb=np.clip(b if variant=='gmc_filtered' else d['box'],[0,0,0,0],[int(f['width']),int(f['height']),int(f['width']),int(f['height'])])
    if bb[2]<=bb[0] or bb[3]<=bb[1]:continue
    p.append(dict(id=tr.id,class_id=tr.cls,box=bb));rows.append(dict(scene=scene,frame=f['frame'],track_id=tr.id,detection_id=d['id'],class_id=tr.cls,confidence=d['confidence'],**dict(zip(['x1','y1','x2','y2'],bb))))
   for c in st:states.append(dict(scene=scene,frame=f['frame'],**{k:json.dumps(v) if isinstance(v,list) else v for k,v in c.items()}))
   for c in co:costs.append(dict(scene=scene,frame=f['frame'],**c))
   seq.append((scene,int(f['frame']),g,p,ig))
  d,e,h=assess(seq);allm[scene]=d;allh[scene]=h;events.extend(e)
 summary[variant]=dict(aggregate=aggregate(allm,allh),cohorts={c:aggregate({s:d for s,d in allm.items() if cohort[s]==c},{s:h for s,h in allh.items() if cohort[s]==c}) for c in set(cohort.values())},scenes=allm,hota_arrays=allh)
 for name,rr in [('tracks',rows),('events',events),('states',states),('costs',costs)]:write(O/(variant+'_'+name+'.csv'),rr)
 print('GMC',variant,summary[variant]['aggregate'],flush=True)
b=summary['classical_raw'];qualified=[]
for v,a in summary.items():
 if v=='classical_raw':continue
 m=a['aggregate'];n=b['aggregate']
 if m['HOTA']>=n['HOTA']+.01 and m['idf1']>=n['idf1'] and m['mota']>=n['mota']-.02 and all(a['cohorts'][c]['HOTA']>=b['cohorts'][c]['HOTA'] for c in b['cohorts']):qualified.append(v)
result=dict(frames=len(frames),scenes=len(packets),accepted_motion=sum(r['valid'] for r in motionrows),variants=summary,qualified=qualified,selected=max(qualified,key=lambda v:summary[v]['aggregate']['HOTA']) if qualified else None,scope='Independent eight-scene confirmation on four previously unused logs; no single-camera final holdout. No new training. Soft assignment threshold .55 in original normalized cost; GMC affine similarity approximation.')
dump(O/'summary.json',result);write(O/'comparison.csv',[dict(variant=k,**v['aggregate']) for k,v in summary.items()])
print('GMC COMPLETE',result['selected'],flush=True)
