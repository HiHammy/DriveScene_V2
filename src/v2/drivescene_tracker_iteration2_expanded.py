"""Iteration2 tracker extension. Original DS-Track-C source remains frozen."""
import numpy as np
from scipy.optimize import linear_sum_assignment
from drivescene_tracker import Tracker,CV,Track,image_z,image_R,image_box
from phase4_diagnostic_metrics import iou
FEATURES=['iou','log_image_mahalanobis','center_delta_norm','log_width_ratio','log_height_ratio','cosine','detection_conf','previous_conf','gap_s','log_hits','metric_valid','log_metric_distance','log_metric_residual_scaled','log_depth','log_depth_uncertainty']
class Iteration2Tracker(Tracker):
 def __init__(self,variant='classical',score=None,threshold=.5):
  super().__init__('2d',high=.4)
  self.variant=variant;self.score=score;self.threshold=threshold;self.memory={};self.samples=[]
 def remember(self,t,d):
  self.memory[t.id]=d
 def cost(self,t,d,low):
  if t.cls!=d['class_id']:return None,dict(reason='class')
  z=image_z(d['box']);d2,_,_=t.image.innovation(z,image_R(d['box']));p=image_box(t.image.x[:4]);ov=iou(p,d['box'])
  prev=self.memory[t.id];zp=image_z(prev['box']);gap=self.lasttime-t.last
  valid=d['metric'] is not None and prev['metric'] is not None
  dist=float(np.linalg.norm(d['metric']-prev['metric'])) if valid else 0.
  sig=np.hypot(d['sigma'],prev['sigma']) if valid else 0.
  cosine=float(np.dot(d['embedding'],prev['embedding']))
  v=np.array([ov,np.log1p(d2),np.linalg.norm(z[:2]-t.image.x[:2])/max(8,np.exp(t.image.x[3])),z[2]-zp[2],z[3]-zp[3],cosine,d['confidence'],prev['confidence'],gap,np.log1p(t.hits),float(valid),np.log1p(dist),np.log1p(dist/max(1,sig+5*gap)) if valid else 0.,np.log1p(d['depth']),np.log1p(d['sigma'])],np.float32)
  c,info=super().cost(t,d,low)
  broad=bool(ov>=.01 or d2<=40.)
  if broad:self.samples.append((prev['key'],d['key'],v,low,t.id))
  if self.variant=='classical':return c,info
  if not broad:return None,dict(reason='broad_gate')
  if self.variant=='appearance':
   cost=.65*(.7*(1-ov)+.3*min(1,d2/13.2767))+.35*(1-cosine)
   return (cost if cost<=(.60 if low else .75) else None),dict(reason='appearance',cost_value=float(cost))
  if self.variant=='selective':
   c2=.7*(1-ov)+.3*min(1,d2/13.2767)
   weight=.25*max(0.,1-sig/12.) if valid and d['depth']<30 and dist<12 else 0.
   cost=(1-weight)*c2+weight*min(1,dist/max(1,sig+5*gap))
   return (cost if (ov>=.05 or d2<=13.2767) and cost<=(.68 if low else .85) else None),dict(reason='selective',cost_value=float(cost))
  prob=float(self.score(v))
  if self.variant.startswith('rerank'):
   if c is None:return None,dict(reason='classical_gate',probability=prob)
   if self.variant=='rerank_veto' and prob<self.threshold+(0.1 if low else 0.):return None,dict(reason='learned_veto',probability=prob)
   return .5*c+.5*(1-prob),dict(reason='learned_rerank',probability=prob)
  return (1-prob if prob>=self.threshold+(0.1 if low else 0.) else None),dict(reason='learned',probability=prob)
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
   self.remember(t,d);matched.add(t.id);used.add(j)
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
   t=Track(self.nextid,d['class_id'],kf,mk,ts,confirmed=self.frame==0);self.nextid+=1;self.tracks.append(t);self.remember(t,d)
   used.add(j)
   if t.confirmed:out.append((t,j,image_box(t.image.x[:4])))
  for t in self.tracks:
   states.append(dict(track_id=t.id,confirmed=t.confirmed,hits=t.hits,matched=t.matched_prev,image_x=t.image.x.tolist(),image_P=t.image.P.tolist(),metric_x=None if t.metric is None else t.metric.x.tolist(),metric_P=None if t.metric is None else t.metric.P.tolist()))
  self.frame+=1
  assert len({t.id for t,j,b in out})==len(out)
  return out,states,costs

