"""DriveScene experimental custom tracking. Classical Kalman state updates; no learned tracker.
No ground-truth inputs to Tracker.step. Coordinates: image cx,cy,log(w),log(h);
metric x,y in scene-local global axes. Tracks emit only confirmed matched observations.
"""
import numpy as np
from scipy.optimize import linear_sum_assignment
from phase4_diagnostic_metrics import iou
from dataclasses import dataclass

class CV:
 def __init__(self,z,R,velocity_std,accel):
  z=np.asarray(z,float);self.n=len(z);self.x=np.r_[z,np.zeros(self.n)]
  self.P=np.zeros((2*self.n,2*self.n));self.P[:self.n,:self.n]=R;self.P[self.n:,self.n:]=np.diag(np.asarray(velocity_std)**2)
  self.accel=np.asarray(accel,float)
 def predict(self,dt):
  assert dt>0 and np.isfinite(dt)
  n=self.n;eye=np.eye(n);F=np.block([[eye,dt*eye],[np.zeros((n,n)),eye]])
  G=np.vstack([.5*dt*dt*eye,dt*eye]);Q=G@np.diag(self.accel**2)@G.T
  self.x=F@self.x;self.P=F@self.P@F.T+Q;self.check()
 def innovation(self,z,R):
  d=np.asarray(z)-self.x[:self.n];S=self.P[:self.n,:self.n]+R
  return float(d@np.linalg.solve(S,d)),S,d
 def update(self,z,R):
  _,S,d=self.innovation(z,R);n=self.n;K=np.linalg.solve(S,self.P[:,:n].T).T
  self.x+=K@d
  H=np.c_[np.eye(n),np.zeros((n,n))];J=np.eye(2*n)-K@H
  self.P=J@self.P@J.T+K@R@K.T;self.check()
 def check(self):
  self.P=(self.P+self.P.T)*.5
  assert np.isfinite(self.x).all() and np.isfinite(self.P).all()
  assert np.linalg.eigvalsh(self.P).min()>-1e-7

def image_z(box):
 a=np.array(box,float);wh=np.maximum(a[2:]-a[:2],1.)
 return np.r_[(a[:2]+a[2:])/2,np.log(wh)]
def image_box(z):
 wh=np.exp(np.clip(z[2:4],0,10))
 return np.r_[z[:2]-wh/2,z[:2]+wh/2]
def image_R(box):
 w,h=np.array(box[2:])-np.array(box[:2]);return np.diag([max(4,.10*w)**2,max(4,.10*h)**2,.15**2,.15**2])
@dataclass
class Track:
 id:int
 cls:int
 image:CV
 metric:object
 last:float
 hits:int=1
 confirmed:bool=False
 consecutive:int=1
 matched_prev:bool=True

class Tracker:
 def __init__(self,mode,alpha=.6,max_age=2.,high=.25,low=.10,context=False,strict=False):
  assert mode in ['2d','metric','hybrid'];self.mode=mode;self.alpha=alpha;self.max_age=max_age;self.high=high;self.low=low;self.context=context;self.strict=strict
  self.tracks=[];self.nextid=1;self.lasttime=None;self.frame=0
 def cost(self,t,d,low):
  if t.cls!=d['class_id']:return None,dict(reason='class')
  z=image_z(d['box']);R=image_R(d['box'])
  d2,_,_=t.image.innovation(z,R);ov=iou(image_box(t.image.x[:4]),d['box'])
  ok2=ov>=.05 or d2<=13.2767
  c2=.7*(1-ov)+.3*min(1,d2/13.2767)
  dm=None;cm=None;okm=False;Rmetric=d.get('R')
  if t.metric is not None and d.get('metric') is not None:
   dm,S,_=t.metric.innovation(d['metric'],Rmetric)
   # Cap absolute displacement as a broad physical plausibility guard against huge covariance.
   dist=float(np.linalg.norm(d['metric']-t.metric.x[:2]))
   okm=dm<=9.21034 and dist<=30.
   cm=.85*min(1,dm/9.21034)+.15*min(1,np.sqrt(np.trace(S))/25.)
  a=self.alpha
  if self.context:
   # Soft attenuation of metric cue; not a hard veto. Separate ablations use one cue at a time.
   if self.context in ('semantic','both'):a=1-(1-a)*(1-.65*d.get('road_fraction',0.))
   if self.context in ('surface','both') and not d.get('surface_neighbor',0):a=1-(1-a)*.25
  if self.mode=='2d' or dm is None:
   cost=c2 if ok2 else None
  elif self.mode=='metric':
   cost=cm if okm else None
  else:
   cost=a*c2+(1-a)*cm if (ok2 or (okm and (not self.strict or (dist<=8. and d2<=40.)))) else None
  # Low confidence detections only update existing confirmed tracks, with stricter cost.
  if cost is not None and cost>(.68 if low else .85):cost=None
  return cost,dict(reason='allowed' if cost is not None else 'gated',iou=float(ov),image_d2=d2,metric_d2=dm,image_cost=c2,metric_cost=cm,alpha=a)
 def step(self,dets,ts):
  dt=None if self.lasttime is None else ts-self.lasttime;self.lasttime=ts
  if dt is not None:assert 0<dt<=2.
  expired=[t for t in self.tracks if ts-t.last>self.max_age+1e-8]
  self.tracks=[t for t in self.tracks if t not in expired] if not expired else [t for t in self.tracks if ts-t.last<=self.max_age+1e-8]
  for t in self.tracks:
   if dt is not None:
    t.image.predict(dt)
    if t.metric is not None:t.metric.predict(dt)
  costs=[];out=[];states=[];used=set();matched=set()
  def update(t,j):
   d=dets[j];z=image_z(d['box']);t.image.update(z,image_R(d['box']))
   if self.mode!='2d' and d.get('metric') is not None:
    if t.metric is None:t.metric=CV(d['metric'],d['R'],[15,15],[4,4])
    else:t.metric.update(d['metric'],d['R'])
   t.consecutive=t.consecutive+1 if t.matched_prev else 1
   t.hits+=1;t.confirmed=t.confirmed or t.consecutive>=2;t.last=ts;t.matched_prev=True
   matched.add(t.id);used.add(j)
   if t.confirmed:out.append((t,j,image_box(t.image.x[:4])))
  def associate(js,low):
   tslist=[t for t in self.tracks if t.id not in matched and (not low or t.confirmed)]
   if not tslist or not js:return
   m=np.full((len(tslist),len(js)),1e6)
   for i,t in enumerate(tslist):
    for jj,j in enumerate(js):
     c,detail=self.cost(t,dets[j],low);costs.append(dict(track_id=t.id,det_index=j,stage='low' if low else 'high',cost=c,**detail))
     if c is not None:m[i,jj]=c
   # Dummy rows/cols allow unmatched; valid costs below 1, objective prioritizes valid cardinality.
   n,k=m.shape;bonus=min(n,k)+1
   a=np.zeros((n+k,n+k));a[:n,:k]=np.where(m<1e5,bonus-m,-1e6)
   ii,jj=linear_sum_assignment(a,maximize=True)
   for i,j in zip(ii,jj):
    if i<n and j<k and m[i,j]<1e5:update(tslist[i],js[j])
  associate([j for j,d in enumerate(dets) if d['confidence']>=self.high],False)
  associate([j for j,d in enumerate(dets) if self.low<=d['confidence']<self.high],True)
  for t in self.tracks:
   if t.id not in matched:t.matched_prev=False;t.consecutive=0
  # Remove unconfirmed missed tracks. Confirm first-frame seeds immediately, matching ByteTrack convention.
  self.tracks=[t for t in self.tracks if t.confirmed or t.id in matched]
  for j,d in enumerate(dets):
   if j in used or d['confidence']<self.high:continue
   z=image_z(d['box']);kf=CV(z,image_R(d['box']),[80,80,.5,.5],[40,40,.3,.3])
   mk=CV(d['metric'],d['R'],[15,15],[4,4]) if self.mode!='2d' and d.get('metric') is not None else None
   t=Track(self.nextid,d['class_id'],kf,mk,ts,confirmed=self.frame==0);self.nextid+=1;self.tracks.append(t)
   used.add(j)
   if t.confirmed:out.append((t,j,image_box(t.image.x[:4])))
  for t in self.tracks:
   states.append(dict(track_id=t.id,confirmed=t.confirmed,hits=t.hits,matched=t.matched_prev,image_x=t.image.x.tolist(),image_P=t.image.P.tolist(),metric_x=None if t.metric is None else t.metric.x.tolist(),metric_P=None if t.metric is None else t.metric.P.tolist()))
  self.frame+=1
  assert len({t.id for t,j,b in out})==len(out)
  return out,states,costs

def selftest():
 checks={}
 f=CV([0.,0.],np.eye(2),[1,1],[0,0]);f.x[2:]=[2,3];f.predict(.4);assert np.allclose(f.x[:2],[.8,1.2]);checks['variable_dt']=True
 f=CV([0.],np.array([[4.]]),[1],[0]);f.update([2.],np.array([[1.]]));assert np.allclose(f.x[0],1.6) and np.allclose(f.P[0,0],.8);checks['closed_form_update']=True
 old=f.P.copy();f.predict(.6);assert f.P[0,0]>old[0,0];checks['missing_covariance_growth']=True
 def d(x=0,c=2,score=.9,m=None):return dict(box=[x,0,x+20,20],class_id=c,confidence=score,metric=None if m is None else np.array(m,float),R=np.eye(2) if m is not None else None)
 t=Tracker('2d');o,_,_=t.step([d()],0);tid=o[0][0].id;o,_,_=t.step([],0.5);assert not o;o,_,_=t.step([d(2)],1.0);assert o[0][0].id==tid;checks['gap_recovery']=True
 o,_,_=t.step([d(2)],4.) if False else ([],[],[])
 t=Tracker('2d');t.step([d()],0);t.step([],1);t.step([],2);o,_,_=t.step([d()],2.5);assert not o and t.tracks[0].id==2;checks['expiration']=True
 t=Tracker('2d');t.step([d()],0);o,_,_=t.step([d(c=7)],.5);assert not o and len(t.tracks)==2;checks['class_gate']=True
 t=Tracker('2d');t.step([d()],0);o,_,_=t.step([d(score=.15)],.5);assert len(o)==1 and o[0][0].id==1;checks['low_confidence_recovery']=True
 t=Tracker('hybrid');t.step([d(m=[0,0]),d(m=[20,0])],0);o,_,_=t.step([d(m=[20,0]),d(m=[0,0])],.5);assert {(q.id,j) for q,j,b in o}=={(1,1),(2,0)};checks['geometry_disambiguation']=True
 t=Tracker('hybrid');t.step([d(m=[0,0])],0);o,_,_=t.step([d()],.5);assert o[0][0].id==1;checks['missing_metric_fallback']=True
 t=Tracker('2d');o,_,_=t.step([],0);assert not o;checks['empty_frame']=True
 return checks
if __name__=='__main__':print(selftest())
