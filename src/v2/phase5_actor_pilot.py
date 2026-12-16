"""Phase 5A-D/F pilot: frozen front-camera DS-A replay and actor-memory comparison.
References are not passed to tracker or memory. No test access.
Stationary global surface proxy, not a centroid or learned world model.
"""
from pathlib import Path
import argparse,csv,json,collections,hashlib,math,time
import numpy as np,cv2
from pyquaternion import Quaternion
from drivescene_tracker_iteration2_expanded import Iteration2Tracker
from phase4_diagnostic_metrics import assign
from phase3_occupancy_grid import DEFAULT_PHASE3_GRID as GRID
R=Path(__file__).resolve().parents[2];V=R/'results/v2';C=R/'configs/v2';P4=Path('/home/michael/DriveScene-phase4');CACHE=P4/'results/v2/phase4p_compact_cache';D=Path('/home/michael/datasets/nuscenes_trainval')
S=R/'src/v2';src=(S/'run_phase4_iteration3_final_holdout.py').read_text();exec(src[src.index('def mask('):src.index('from drivescene_tracker import CV')])
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def dump(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def write(p,rows,fields=None):
 fields=fields or list(dict.fromkeys(k for r in rows for k in r))
 with p.open('w',newline='') as f:
  if fields:
   w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader();w.writerows(rows)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def group(rows,key):
 d=collections.defaultdict(list)
 for r in rows:d[r[key]].append(r)
 return d
def obj(r,k):return dict(id=r[k],class_id=int(r['class_id']),box=[float(r[a]) for a in ['x1','y1','x2','y2']])
def load(s):
 a=CACHE/s
 for f,h in json.loads((a/'summary.json').read_text())['sha256'].items():assert sha(a/f)==h
 fr=[r for r in read(a/'frames.csv') if r['camera']=='CAM_FRONT'];dd=group([r for r in read(a/'detections.csv') if r['camera']=='CAM_FRONT'],'frame');rr=group([r for r in read(a/'references.csv') if r['camera']=='CAM_FRONT'],'frame')
 ge={str(r['frame']):r for r in json.loads((a/'frame_geometry.json').read_text()) if r['camera']=='CAM_FRONT'}
 return fr,dd,rr,ge,np.load(a/'appearance_embeddings.npy')
def binidx(z):return min(4,max(0,int(np.searchsorted([0,10,20,40,60,1000],z,side='right')-1)))
def fit_proxy(names):
 errs=[[] for _ in range(5)]
 for s in names:
  fr,dd,rr,_,_=load(s)
  for f in fr:
   k=f['frame'];a=[r for r in rr[k] if r['status']=='eligible'];b=[r for r in dd[k] if r['valid']=='1']
   for i,j in assign([obj(r,'instance_id') for r in a],[obj(r,'detection_id') for r in b]):
    g,d=a[i],b[j];v=np.array([float(d['global_x'])-float(g['center_global_x']),float(d['global_y'])-float(g['center_global_y'])]);errs[binidx(float(d['z']))].append(v.tolist())
 rows=[];sig=[]
 for i,e in enumerate(errs):
  a=np.asarray(e).reshape(-1,2);n=len(a);rms=float(np.sqrt((a*a).sum(1).mean())) if n else 15.;s=max(1.,rms/np.sqrt(2));sig.append(s);rows.extend(dict(bin=i,dx=x,dy=y) for x,y in e)
 return sig,rows
def measure(d):
 if d['valid']!='1':return None
 p=np.array([float(d[k]) for k in ['global_x','global_y','global_z']],float)
 assert np.isfinite(p).all()
 return p
class Memory:
 def __init__(self,mode,sigma,ttl=2.,q=4.):
  self.mode=mode;self.sigma=sigma;self.ttl=ttl;self.q=q;self.a={};self.time=None
 def step(self,ts,observations):
  assert self.time is None or ts>self.time
  dt=0. if self.time is None else ts-self.time;self.time=ts
  for a in self.a.values():
   if a['P'] is not None:a['P']+=np.eye(2)*self.q*dt
  for o in observations:
   tid=o['id'];d=o['det'];a=self.a.setdefault(tid,dict(last=ts,first=ts,hits=0,point=None,P=None,last_metric=None,cls=o['class_id'],box=None,confidence=0.))
   a['last']=ts;a['hits']+=1;a['box']=o['box'];a['confidence']=float(d['confidence']);p=measure(d)
   if p is not None:
    noise=np.eye(2)*self.sigma[binidx(float(d['z']))]**2
    if a['point'] is None or self.mode!='adaptive':
     a['point']=p.copy();a['P']=noise.copy()
    else:
     prior=a['P'];K=np.linalg.solve((prior+noise).T,prior.T).T
     a['point'][:2]+=K@(p[:2]-a['point'][:2]);a['point'][2]=p[2]
     J=np.eye(2)-K;a['P']=J@prior@J.T+K@noise@K.T;a['P']=(a['P']+a['P'].T)/2
    a['last_metric']=ts
  ids={o['id'] for o in observations};out=[]
  for tid,a in list(self.a.items()):
   age=ts-a['last'];metric_age=ts-a['last_metric'] if a['last_metric'] is not None else None
   observed=tid in ids
   uncertainty=float(np.sqrt(np.trace(a['P']))) if a['P'] is not None else None
   # Heuristic survival score, not calibrated existence probability.
   score=float(np.clip(a['confidence']*math.exp(-age/1.5)*(1-math.exp(-a['hits'])),0,1))
   allow=observed or (self.mode!='observed' and age<=self.ttl+1e-8)
   if not observed and self.mode=='adaptive':
    allow=allow and a['hits']>=2 and score>=.18 and uncertainty is not None and uncertainty<=12 and metric_age<=self.ttl
   if age>3.05:del self.a[tid]
   if not allow:continue
   p=a['point'];cov=a['P'];assert cov is None or np.linalg.eigvalsh(cov).min()>=-1e-8
   out.append(dict(id=tid,cls=a['cls'],status='observed' if observed else 'hypothesis',age_s=age,metric_age_s=metric_age,hits=a['hits'],score=score,global_x=float(p[0]) if p is not None else None,global_y=float(p[1]) if p is not None else None,global_z=float(p[2]) if p is not None else None,cov_xx=float(cov[0,0]) if cov is not None else None,cov_xy=float(cov[0,1]) if cov is not None else None,cov_yy=float(cov[1,1]) if cov is not None else None,radial_std_proxy=uncertainty,last_box=a['box']))
  assert len({r['id'] for r in out})==len(out);return out
def selftest():
 d=dict(valid='1',global_x='10',global_y='0',global_z='1',z='10',confidence='.9')
 obs=dict(id=1,class_id=2,box=[0,0,20,20],det=d)
 a=Memory('fixed',[2]*5,1);b=Memory('adaptive',[2]*5,2)
 x=a.step(0,[obs]);assert x[0]['status']=='observed';x=a.step(.5,[]);assert x[0]['status']=='hypothesis' and x[0]['age_s']==.5 and x[0]['cov_xx']>4
 assert a.step(1.5,[])==[]
 b.step(0,[obs]);assert b.step(.5,[])==[];b.step(1,[obs]);x=b.step(1.5,[]);assert x[0]['status']=='hypothesis' and x[0]['hits']==2
 c=Memory('observed',[2]*5);c.step(0,[obs]);assert c.step(.5,[])==[]
 z=Memory('fixed',[2]*5);z.step(0,[dict(obs,det=dict(d,valid='0'))]);assert z.step(.5,[])[0]['global_x'] is None
 return dict(observed_label=True,missing_uncertainty_growth=True,ttl_expiry=True,adaptive_hit_gate=True,observed_only=True,missing_metric=True)
def replay(fr,dd,ge,emb,gap):
 # Mask detections, not camera imagery. GMC still uses the frozen clean image/detection mask.
 tr=Iteration2Tracker('appearance');prev=pm=None;t0=int(fr[0]['timestamp_us']);out=[];motionrows=[]
 for f in fr:
  k=f['frame'];obs=[]
  for d in dd[k]:
   p=measure(d);z=float(d['z']) if p is not None else 0.
   obs.append(dict(obj(d,'detection_id'),confidence=float(d['confidence']),key=(f['scene'],k,d['detection_id']),embedding=emb[int(d['embedding_index'])],metric=None,R=None,depth=z,sigma=0.))
  im=cv2.imread(str(D/f['image']));assert im is not None
  cur=cv2.cvtColor(cv2.resize(im,None,fx=.5,fy=.5),cv2.COLOR_BGR2GRAY);cm=mask(cur,obs)
  H,info=motion(prev,cur,pm,cm) if prev is not None else (np.eye(2,3),dict(valid=0,reason='first',points=0,inliers=0,residual_px=0.))
  prev,pm=cur,cm
  if info['valid']:
   for t in tr.tracks:warp(t.image,H,info['residual_px'])
  idx=int(k);drop=gap>0 and any(start<=idx<start+gap for start in [10,26]);ts=(int(f['timestamp_us'])-t0)/1e6
  tr.samples=[];q,_,_=tr.step([] if drop else obs,ts);rows=[]
  for t,j,_ in q:
   d=dd[k][j];b=np.clip(obs[j]['box'],[0,0,0,0],[int(f['width']),int(f['height']),int(f['width']),int(f['height'])])
   if b[2]<=b[0] or b[3]<=b[1]:continue
   rows.append(dict(id=t.id,class_id=t.cls,box=list(map(float,b)),det=d))
  out.append((ts,drop,rows));motionrows.append(dict(frame=k,**info,**{f'h{i}{j}':H[i,j] for i in range(2) for j in range(3)}))
 return out,motionrows
def evaluate(s,fr,rr,ge,replayed,mode,sig,ttl):
 mem=Memory(mode,sig,ttl);anchors={};rows=[];events=[];counts=collections.Counter()
 for f,(ts,drop,obs) in zip(fr,replayed):
  k=f['frame'];ref=rr[k];elig=[r for r in ref if r['status']=='eligible'];matched={obs[j]['id']:elig[i]['instance_id'] for i,j in assign([obj(r,'instance_id') for r in elig],obs)}
  # Evaluation only: previous independently matched reference anchors.
  for o in obs:
   tid=o['id'];r=matched.get(tid)
   if r:
    if tid in anchors and anchors[tid]['ref']!=r:counts['observed_anchor_switch']+=1
    anchors[tid]=dict(ref=r,last=ts)
   else:anchors.pop(tid,None)
  pred=mem.step(ts,obs);predmap={p['id']:p for p in pred};obset={o['id'] for o in obs};refs={r['instance_id']:r for r in ref}
  pose=ge[k]['ego_pose'];rotation=Quaternion(pose['rotation']).rotation_matrix;translation=np.asarray(pose['translation'])
  for p in pred:
   tid=p['id'];a=anchors.get(tid);g=refs.get(a['ref']) if a else None;point=np.array([p['global_x'],p['global_y'],p['global_z']]) if p['global_x'] is not None else None
   if point is not None:
    ego=rotation.T@(point-translation);ri,ci,valid=GRID.ego_xy_to_grid(*ego[:2]);eg=ego.tolist();ri,ci=(int(ri),int(ci)) if valid else (None,None)
   else:eg=[None]*3;ri=ci=None
   r=dict(scene=s,frame=k,ts=ts,drop=int(drop),mode=mode,ttl_s=ttl,**{key:value for key,value in p.items() if key!='last_box'},last_box=json.dumps(p['last_box']),ego_x=eg[0],ego_y=eg[1],ego_z=eg[2],grid_row=ri,grid_col=ci,anchor_ref=a['ref'] if a else '',reference_status=g['status'] if g else 'unsupported',center_error_m=float(np.linalg.norm(point[:2]-[float(g['center_global_x']),float(g['center_global_y'])])) if point is not None and g else None)
   rows.append(r);counts[p['status']]+=1
  for tid,a in list(anchors.items()):
   age=ts-a['last']
   if age>3.05:del anchors[tid];continue
   if tid in obset:continue
   g=refs.get(a['ref']);p=predmap.get(tid);status=g['status'] if g else 'unsupported'
   # All projected references including low visibility are supported actor presence, not dense truth.
   counts['gap_opportunity']+=1;counts['gap_supported' if g else 'gap_unsupported']+=1
   counts['gap_supported_emitted' if g else 'gap_unsupported_emitted']+=bool(p)
   events.append(dict(scene=s,frame=k,ts=ts,drop=int(drop),mode=mode,ttl_s=ttl,actor_id=tid,anchor_ref=a['ref'],age_s=age,reference_status=status,emitted=int(p is not None),center_error_m=float(np.linalg.norm(np.array([p['global_x'],p['global_y']])-[float(g['center_global_x']),float(g['center_global_y'])])) if p and p['global_x'] is not None and g else None))
  # Hypotheses not previously matched have unknown support, not declared negatives.
  counts['unanchored_hypotheses']+=sum(p['status']=='hypothesis' and p['id'] not in anchors for p in pred)
 return rows,events,dict(counts)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--cohort',choices=['pilot','development'],default='pilot');args=ap.parse_args()
 split=json.loads((C/'phase5_frozen_split.json').read_text());assert not {x['name'] for x in split[args.cohort]}&{x['name'] for x in split['test']}
 O=V/('phase5_actor_'+args.cohort);O.mkdir(exist_ok=False);cv2.setNumThreads(1);cv2.setRNGSeed(42)
 dump(O/'selftest.json',selftest())
 # Fit radial error proxy on Phase5 training only, not P4 radial proxy.
 sig,errors=fit_proxy([x['name'] for x in split['train']]);dump(O/'radial_proxy.json',dict(sigma_per_axis_m=sig,counts=dict(collections.Counter(r['bin'] for r in errors)),scope='Matched predicted surface vs projected annotation centroid residuals; isotropic heuristic, not calibrated covariance.'));write(O/'radial_proxy_residuals.csv',errors)
 variants=[('observed',0.),('fixed',.5),('fixed',1.),('fixed',2.),('fixed',3.),('adaptive',2.)]
 summary=[]
 for i,s in enumerate(split[args.cohort]):
  name=s['name'];fr,dd,rr,ge,emb=load(name);folder=O/name;folder.mkdir()
  for gap in [0,1,2,4,6]:
   rep,motionrows=replay(fr,dd,ge,emb,gap)
   if gap==0:write(folder/'motion.csv',motionrows)
   records=[];events=[]
   for mode,ttl in variants:
    a,b,ct=evaluate(name,fr,rr,ge,rep,mode,sig,ttl);records.extend(a);events.extend(b);summary.append(dict(scene=name,gap_frames=gap,mode=mode,ttl_s=ttl,**ct))
   write(folder/f'actors_gap{gap}.csv',records);write(folder/f'events_gap{gap}.csv',events)
  print('ACTOR PILOT',i+1,'/',len(split[args.cohort]),name,flush=True)
 write(O/'scene_metrics.csv',summary);dump(O/'summary.json',dict(cohort=args.cohort,scenes=len(split[args.cohort]),variants=len(variants),scenarios=5,scope='Natural and deterministic whole-front-detection outage (GMC imagery stays available), reference-anchored gap opportunities, no dense truth, no test access. Stationary global surface proxy only.'))
 print('PILOT COMPLETE',flush=True)
if __name__=='__main__':main()
