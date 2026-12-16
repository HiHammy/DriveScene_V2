"""Phase5 sealed test scoring. No training or threshold changes.
Evaluate only the frozen MLP threshold and declared fixed-memory comparators.
"""
from pathlib import Path
import json,csv,collections,time,hashlib,math
import numpy as np,cv2,torch
from torch import nn
from pyquaternion import Quaternion
from nuscenes.nuscenes import NuScenes
from sklearn.metrics import roc_auc_score,average_precision_score
import phase5_actor_pilot as pilot
from phase5_actor_pilot import R,V,C,D,load,replay,Memory,read,write,dump,sha,obj,assign,measure,GRID
S=R/'src/v2';M=V/'phase5_learned_models';O=V/'phase5_actor_test';pilot.CACHE=V/'phase5_test_cache'
frozen=json.loads((C/'phase5_frozen_test_selection.json').read_text());split=json.loads((C/'phase5_frozen_split.json').read_text())
assert frozen['split_sha']==sha(C/'phase5_frozen_split.json') and frozen['test_scenes']==[s['name'] for s in split['test']]
for p,h in frozen['source_sha'].items():assert sha(R/p)==h,p
for p,h in frozen['model_sha'].items():assert sha(M/p)==h,p
assert sha(V/'phase5_actor_pilot/radial_proxy.json')==frozen['radial_proxy_sha']
assert json.loads((pilot.CACHE/'test_summary.json').read_text())['scenes']==len(split['test'])
dev=(S/'phase5_actor_development.py').read_text()
exec(dev[dev.index('def present('):dev.index('start=time.monotonic();summary=')])
train=(S/'phase5_train_learned_gate.py').read_text()
exec(train[train.index('F=['):train.index('def extract(')])
exec(train[train.index('class Gate('):train.index('base_support=')])
sig=json.loads((V/'phase5_actor_pilot/radial_proxy.json').read_text())['sigma_per_axis_m']
cv2.setNumThreads(1);cv2.setRNGSeed(42);torch.set_num_threads(1)
norm=np.load(M/'normalization.npz');mu,sd,hm,hs=[norm[k] for k in ['mu','sd','hm','hs']]
model=Gate(frozen['selected']['model']);model.load_state_dict(torch.load(M/(frozen['selected']['model']+'.pt'),weights_only=True)['state_dict']);model.eval()
threshold=frozen['selected']['threshold']
def score(rows):
 hist=collections.defaultdict(lambda:collections.deque(maxlen=4));X=[];H=[];ix=[];last=-1
 for i,r0 in enumerate(rows):
  r={k:('' if v is None else str(v)) for k,v in r0.items()}
  f=int(r['frame']);assert f>=last;last=f;tid=r['id']
  if r['status']=='observed':hist[tid].append(r);continue
  x,h=feat(r,hist[tid]);X.append(x);H.append(h);ix.append(i)
 if not ix:return {}
 x=np.asarray(X,np.float32);h=np.asarray(H,np.float32);hh=(h-hm)/hs;hh[h[:,:,0]==0]=0
 with torch.no_grad():p=torch.sigmoid(model(torch.from_numpy((x-mu)/sd),torch.from_numpy(hh))).numpy()
 return dict(zip(ix,map(float,p)))
# Reproduce selected development scores on saved rows before evaluating test scenes.
dr=V/'phase5_actor_development';saved=read(M/'development_scores.csv');target={(r['scene'],r['gap'],r['frame'],r['actor_id']):float(r['score']) for r in saved if r['model']==frozen['selected']['model']}
parity=0;maxdiff=0.
for s in split['development']:
 for gap in [0,1,2,4,6]:
  a=[r for r in read(dr/s['name']/f'actors_gap{gap}.csv') if r['variant']=='ttl_20']
  for i,p in score(a).items():
   r=a[i];q=target[s['name'],str(gap),r['frame'],r['id']];maxdiff=max(maxdiff,abs(p-q));parity+=1
assert parity==len(target) and maxdiff<2e-6,(parity,len(target),maxdiff)
print('SEALED scorer dev parity',parity,'max diff',maxdiff,flush=True)
assert not O.exists();O.mkdir()
dump(O/'provenance.json',dict(selection_sha=sha(C/'phase5_frozen_test_selection.json'),cache_provenance_sha=sha(pilot.CACHE/'provenance.json'),dev_scorer_parity_n=parity,dev_scorer_max_abs_difference=maxdiff))
nusc=NuScenes(version='v1.0-trainval',dataroot=str(D),verbose=False)
start=time.monotonic();summary=[];endpoints=[];delayed=[];scores=[]
variants=[dict(name='observed_only',mode='observed',ttl=0.),dict(name='ttl_10',mode='fixed',ttl=1.),dict(name='ttl_20',mode='fixed',ttl=2.)]
def summarize_rows(rows,events,variant):
 c=collections.Counter()
 for r in rows:
  c[r['status']]+=1
  if r['status']=='hypothesis':c['hypothesis_'+r['reference_status']]+=1
 for r in events:
  c['opportunity_'+r['status']]+=1;c['emitted_'+r['status']]+=int(r['emitted'])
 support=sum(c[k] for k in c if k.startswith('opportunity_projected_'));emit=sum(c[k] for k in c if k.startswith('emitted_projected_'))
 return dict(supported_projected=support,supported_emitted=emit,annotation_absent_emitted=c['hypothesis_annotation_absent'],unanchored_hypotheses=c['hypothesis_unanchored'],out_of_projection_emitted=c['hypothesis_annotated_outside_projection'],hypotheses=c['hypothesis'],observed=c['observed'])
for si,s in enumerate(split['test']):
 name=s['name'];fr,dd,rr,ge,emb=load(name);ann=[present(f) for f in fr];tmp=O/(name+'.partial');tmp.mkdir()
 for gap in [0,1,2,4,6]:
  rep,motion=replay(fr,dd,ge,emb,gap);matched=match(fr,rr,rep);endpoints+=endpoint(fr,rr,rep,matched,gap)
  for start_idx in [10,26]:
   if gap==0 or start_idx+gap>=len(fr):continue
   res=start_idx+gap;bef={v:k for k,v in matched[start_idx-1].items()};current={r['instance_id'] for r in rr[fr[res]['frame']] if r['status']=='eligible'}
   for rid,tid in bef.items():
    if rid not in current:continue
    a=[(j, next((k for k,v in matched[res+j].items() if v==rid),None)) for j in range(min(4,len(fr)-res))]
    hits=[(j,k) for j,k in a if k is not None]
    delayed.append(dict(scene=name,gap_frames=gap,mask_start=start_idx,ref=rid,prior_id=tid,followup_frames=len(a),first_matched_delay=hits[0][0] if hits else '',first_matched_id=hits[0][1] if hits else '',first_same_id_delay=next((j for j,k in hits if k==tid),'')))
  records=[];events=[];b=None
  for v in variants:
   a,e,_=eval_variant(fr,rr,ge,rep,matched,ann,v,gap);records+=a;events+=e
   summary.append(dict(scene=name,log=s['log_token'],gap_frames=gap,variant=v['name'],**summarize_rows(a,e,v['name'])))
   if v['name']=='ttl_20':b=a;be=e
  assert b is not None
  sc=score(b);chosen=[];keep=set()
  for i,r in enumerate(b):
   if r['status']=='observed':chosen.append(dict(r,variant='learned_selected',gate_score=''));continue
   p=sc[i];status=r['reference_status'];y=1 if status.startswith('projected_') else 0 if status in ['annotated_outside_projection','annotation_absent'] else -1
   accept=p>=threshold;scores.append(dict(scene=name,gap_frames=gap,frame=r['frame'],actor_id=r['id'],reference_status=status,label=y,score=p,accepted=int(accept)))
   if accept:chosen.append(dict(r,variant='learned_selected',gate_score=p));keep.add((r['frame'],r['id']))
  ce=[dict(e,variant='learned_selected',emitted=int((e['frame'],e['actor_id']) in keep),has_metric=e['has_metric'] if (e['frame'],e['actor_id']) in keep else 0) for e in be]
  # Compare the observed output row payload, excluding only variant and score.
  cols=lambda r:{k:v for k,v in r.items() if k not in ['variant','gate_score']}
  assert [cols(r) for r in chosen if r['status']=='observed']==[cols(r) for r in b if r['status']=='observed']
  assert len({(r['frame'],r['id']) for r in chosen})==len(chosen)
  records+=chosen;events+=ce;summary.append(dict(scene=name,log=s['log_token'],gap_frames=gap,variant='learned_selected',**summarize_rows(chosen,ce,'learned_selected')))
  write(tmp/f'actors_gap{gap}.csv',records);write(tmp/f'events_gap{gap}.csv',events)
  if gap==0:write(tmp/'motion.csv',motion)
 dump(tmp/'summary.json',dict(scene=name,frames=len(fr),sha256={p.name:sha(p) for p in tmp.iterdir()}));tmp.rename(O/name)
 print('5H TEST',si+1,'/',len(split['test']),name,'elapsed',round(time.monotonic()-start,1),flush=True)
write(O/'scene_metrics.csv',summary);write(O/'reacquisition_endpoints.csv',endpoints);write(O/'delayed_reacquisition.csv',delayed);write(O/'learned_scores.csv',scores)
keys=['supported_projected','supported_emitted','annotation_absent_emitted','unanchored_hypotheses','out_of_projection_emitted','hypotheses','observed']
def aggregate(g):
 return {k:sum(r[k] for r in g) for k in keys}
comparison=[]
for gap in [0,1,2,4,6,'all']:
 for v in ['observed_only','ttl_10','ttl_20','learned_selected']:
  a=aggregate([r for r in summary if r['variant']==v and (gap=='all' or r['gap_frames']==gap)]);comparison.append(dict(gap_frames=gap,variant=v,**a,supported_coverage=a['supported_emitted']/a['supported_projected'] if a['supported_projected'] else None))
write(O/'comparison.csv',comparison)
b=next(r for r in comparison if r['gap_frames']=='all' and r['variant']=='ttl_20');a=next(r for r in comparison if r['gap_frames']=='all' and r['variant']=='learned_selected')
ret=a['supported_emitted']/b['supported_emitted'];red=1-(a['annotation_absent_emitted']+a['unanchored_hypotheses'])/(b['annotation_absent_emitted']+b['unanchored_hypotheses'])
# Bootstrap log clusters of paired scenarios, not individual actor rows.
logs=sorted({s['log_token'] for s in split['test']});pairs=[]
for l in logs:
 d=aggregate([r for r in summary if r['log']==l and r['variant']=='ttl_20']);n=aggregate([r for r in summary if r['log']==l and r['variant']=='learned_selected']);pairs.append([d['supported_emitted'],n['supported_emitted'],d['annotation_absent_emitted']+d['unanchored_hypotheses'],n['annotation_absent_emitted']+n['unanchored_hypotheses']])
q=np.array(pairs);rng=np.random.default_rng(42);boot=q[rng.integers(0,len(q),(10000,len(q)))].sum(axis=1);rt=boot[:,1]/np.maximum(boot[:,0],1);rd=1-boot[:,3]/np.maximum(boot[:,2],1)
y=np.array([r['label'] for r in scores]);p=np.array([r['score'] for r in scores]);m=metric(y,p)
res=dict(scenes=len(split['test']),keyframes=sum(s['nbr_samples'] for s in split['test']),selected=frozen['selected'],test_retention=ret,test_unsupported_reduction=red,test_auc=m['auc'],test_ap=m['ap'],labeled_count=m['n'],unknown_count=int((y<0).sum()),duplicate_outputs=0,observed_exact_parity=True,retention_ci95=np.percentile(rt,[2.5,97.5]).tolist(),unsupported_reduction_ci95=np.percentile(rd,[2.5,97.5]).tolist(),log_count=len(logs),gate_pass=bool(ret>=.9 and red>=.2),baseline=b,learned=a,scope='Phase5-specific test; scene-level new per documented allocation audit, prior project log exposure. Bootstrap 5 clusters; uncertainty limited. Unknowns are not true negatives. No post-test tuning. Metric/association unchanged; no physical extent or calibrated existence claim.')
dump(O/'summary.json',res);print('5H ACTOR TEST COMPLETE',json.dumps(res),flush=True)
