"""Explicit Phase 4A diagnostic metrics (not official nuScenes or TrackEval HOTA).
Class-compatible IoU threshold, preserve prior matches where possible, then max-cardinality assignment.
IDs are scene-scoped. Ignore unmatched predictions overlapping ignored same-class reference.
"""
from collections import Counter,defaultdict
import numpy as np
from scipy.optimize import linear_sum_assignment
def iou(a,b):
 a=np.array(a,float);b=np.array(b,float)
 w=np.maximum(0,np.minimum(a[2:],b[2:])-np.maximum(a[:2],b[:2]))
 inter=w.prod();den=np.prod(a[2:]-a[:2])+np.prod(b[2:]-b[:2])-inter
 return float(inter/den) if den>0 else 0.
def valid(g,p,thr):
 return g['class_id']==p['class_id'] and iou(g['box'],p['box'])>=thr
def assign(g,p,thr=.5,prev=None):
 prev=prev or {};matches=[];usedg=set();usedp=set();pid={q['id']:j for j,q in enumerate(p)}
 for i,q in enumerate(g):
  j=pid.get(prev.get(q['id']))
  if j is not None and j not in usedp and valid(q,p[j],thr):matches.append((i,j));usedg.add(i);usedp.add(j)
 gi=[i for i in range(len(g)) if i not in usedg];pj=[j for j in range(len(p)) if j not in usedp]
 if gi and pj:
  # Bonus dominates the total possible overlap, so maximize valid pair count before IoU.
  bonus=min(len(gi),len(pj))+1
  cost=np.zeros((len(gi),len(pj)))
  for ii,i in enumerate(gi):
   for jj,j in enumerate(pj):
    if valid(g[i],p[j],thr):cost[ii,jj]=bonus+iou(g[i]['box'],p[j]['box'])
  a,b=linear_sum_assignment(cost,maximize=True)
  matches.extend((gi[i],pj[j]) for i,j in zip(a,b) if cost[i,j]>0)
 return matches
def evaluate(frames,thr=.5):
 counts=Counter();pairs=Counter();ng=Counter();npred=Counter();prev={};last={};seen=set();gap=set();scene=None;lastframe=None;events=[]
 for s,f,g,p,ignore in frames:
  if s!=scene:prev={};last={};seen=set();gap=set();lastframe=None;scene=s
  assert lastframe is None or f==lastframe+1,'Missing or unordered frame'
  lastframe=f
  assert len({x['id'] for x in g})==len(g) and len({x['id'] for x in p})==len(p)
  m=assign(g,p,thr,prev);gi={i for i,j in m};pj={j for i,j in m}
  ignored={j for j,q in enumerate(p) if j not in pj and any(valid(z,q,thr) for z in ignore)}
  counts.update(dict(gt=len(g),pred=len(p)-len(ignored),tp=len(m),fn=len(g)-len(m),fp=len(p)-len(m)-len(ignored),ignored_predictions=len(ignored)))
  # IDF1 uses all valid potential pair co-occurrences, not only selected frame matches.
  for i,q in enumerate(g):
   a=(s,q['id']);ng[a]+=1
   if i not in gi and q['id'] in seen:gap.add(q['id'])
   for j,z in enumerate(p):
    if j not in ignored and valid(q,z,thr):pairs[a,(s,z['id'])]+=1
  for j,q in enumerate(p):
   if j not in ignored:npred[s,q['id']]+=1
  prev={}
  for i,j in m:
   a,b=g[i]['id'],p[j]['id'];sw=a in last and last[a]!=b;frag=a in gap
   counts['id_switches']+=int(sw);counts['fragments']+=int(frag)
   gap.discard(a);seen.add(a);last[a]=b;prev[a]=b
   events.append(dict(scene=s,frame=f,reference_id=a,track_id=b,iou=iou(g[i]['box'],p[j]['box']),id_switch=int(sw),fragment=int(frag)))
  for i,q in enumerate(g):
   if i not in gi:events.append(dict(scene=s,frame=f,reference_id=q['id'],track_id='',iou='',id_switch=0,fragment=0))
  for j,q in enumerate(p):
   if j not in pj:events.append(dict(scene=s,frame=f,reference_id='',track_id=q['id'],iou='',id_switch=0,fragment=0,ignored=int(j in ignored)))
 # Sparse connected identity components not needed on initial smoke; global Hungarian with scene-scoped IDs.
 aa=list(ng);bb=list(npred);mat=np.zeros((len(aa),len(bb)),dtype=np.int64);ai={a:i for i,a in enumerate(aa)};bi={b:j for j,b in enumerate(bb)}
 for (a,b),n in pairs.items():mat[ai[a],bi[b]]=n
 if aa and bb:
  x,y=linear_sum_assignment(mat,maximize=True);idtp=int(mat[x,y].sum())
 else:idtp=0
 idfn=sum(ng.values())-idtp;idfp=sum(npred.values())-idtp
 result={k:counts[k] for k in ['gt','pred','tp','fp','fn','ignored_predictions','id_switches','fragments']}
 result.update(idtp=idtp,idfp=idfp,idfn=idfn,idf1=2*idtp/(2*idtp+idfp+idfn) if idtp+idfp+idfn else None,mota=1-(counts['fp']+counts['fn']+counts['id_switches'])/counts['gt'] if counts['gt'] else None)
 return result,events
def synthetic():
 def o(i,x=0,c=2):return dict(id=i,class_id=c,box=[x,0,x+10,10])
 a,b=o('a'),o('b',20)
 def run(seq):return evaluate(seq)[0]
 def f(t,g,p,ig=(),s='s'):return(s,t,g,p,ig)
 tests={}
 tests['perfect']=run([f(i,[a,b],[o(1),o(2,20)]) for i in range(3)])
 assert tests['perfect']['idf1']==1 and tests['perfect']['mota']==1
 tests['switch']=run([f(0,[a,b],[o(1),o(2,20)]),f(1,[a,b],[o(2),o(1,20)])])
 assert tests['switch']['id_switches']==2 and tests['switch']['idf1']==.5
 tests['miss_and_reacquire']=run([f(0,[a],[o(1)]),f(1,[a],[]),f(2,[a],[o(1)])])
 assert tests['miss_and_reacquire']['fragments']==1 and tests['miss_and_reacquire']['fn']==1 and tests['miss_and_reacquire']['id_switches']==0 and tests['miss_and_reacquire']['idf1']==.8
 tests['scene_reset']=run([f(0,[a],[o(1)]),f(0,[a],[o(2)],s='s2')])
 assert tests['scene_reset']['id_switches']==0 and tests['scene_reset']['idf1']==1
 tests['ignore_and_class']=run([f(0,[a],[o(1,c=7),o(2,20)],ig=[b])])
 assert tests['ignore_and_class']['fn']==1 and tests['ignore_and_class']['fp']==1 and tests['ignore_and_class']['ignored_predictions']==1
 tests['empty']=run([f(0,[],[])]);assert tests['empty']['idf1'] is None
 # Crossing/overlap: retain valid previous identities despite ambiguous overlap.
 tests['crossing']=run([f(0,[a,b],[o(1),o(2,20)]),f(1,[o('a',8),o('b',9)],[o(2,8),o(1,9)])])
 assert tests['crossing']['id_switches']==0 and tests['crossing']['idf1']==1
 # Rigid translation cancels ego movement (fixed global actor, ego +5 m).
 from pyquaternion import Quaternion
 from math import pi
 rot=Quaternion(axis=[0,0,1],angle=pi/3).rotation_matrix
 target=np.array([25.,8.,0.]);ego=np.array([5.,2.,0.])
 obs=rot.T@(target-ego)
 assert np.allclose(rot@obs+ego,target)
 tests['ego_transform']={'passed':True,'roundtrip_error':float(np.linalg.norm(rot@obs+ego-target))}
 return tests
if __name__=='__main__':
 import json
 from pathlib import Path
 p=Path(__file__).resolve().parents[2]/'results/v2/phase4a_smoke/synthetic_eval_tests.json'
 t=synthetic();p.write_text(json.dumps(t,indent=2)+'\n');print('PASS',len(t),'synthetic cases',json.dumps(t),flush=True)
