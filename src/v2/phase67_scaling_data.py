"""Construct exact Phase6 velocity and Phase7 trajectory targets on scaling cohorts.
Original causal feature schema and future-chain eligibility; no fit, no test read unless explicitly called after frozen selection.
"""
from pathlib import Path
import csv,json,hashlib,collections,argparse
import numpy as np
R=Path(__file__).resolve().parents[2];V=R/'results/v2';C=R/'configs/v2';H=R.parent;D=H/'datasets/nuscenes_trainval/v1.0-trainval';K=H/'DriveScene-phase4/results/v2/phase4p_compact_cache'
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def js(p):return json.loads(p.read_text())
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def dump(p,q):p.write_text(json.dumps(q,indent=2,allow_nan=False)+'\n')
def write(p,rows):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def key(r):return (r['scene'],r['frame'],r['id'])
def build(co):
 split=js(C/'phase67_scaling_split.json');names=[r['name'] for r in split[co]];log={r['name']:r['log_token'] for r in split[co]}
 if co=='development':
  G=H/'DriveScene-phase6/results/v2/phase6_geometry_development';M=H/'DriveScene-phase6/results/v2/phase6_motion_development';cache=K
 elif co=='train':
  G=V/'phase67_scaling_geometry_train';M=V/'phase67_scaling_motion_train';cache=K
 else:
  f=js(C/'phase67_scaling_confirmation_selection.json');assert f['split_sha']==sha(C/'phase67_scaling_split.json')
  G=V/'phase67_scaling_geometry_test';M=V/'phase67_scaling_motion_test';cache=V/'phase67_scaling_test_cache'
 O=V/('phase67_scaling_data_'+co);O.mkdir(exist_ok=False)
 sources=[]
 for p in [G,M]:
  for n,h in js(p/'summary.json')['sha256'].items():assert sha(p/n)==h,(p,n);sources.append(dict(path=str(p/n),sha256=h))
 idx=read(G/'feature_index.csv');gx=np.load(G/'features.npz');X=gx['X'];Y=gx['Y'];assert X.shape==(len(idx),46) and Y.shape==(len(idx),2)
 assert set(r['scene'] for r in idx)<=set(names)
 assert js(G/'feature_schema.json')==js(C/'phase6_geometry_train_selection.json')['features']
 assert len({key(r) for r in idx})==len(idx)
 rot=np.array([[[float(r['q00']),float(r['q01'])],[float(r['q10']),float(r['q11'])]] for r in idx])
 ego=np.array([[float(r['ego_vx']),float(r['ego_vy'])] for r in idx]);los=np.array([[float(r['los_x']),float(r['los_y'])] for r in idx]);los/=np.maximum(np.linalg.norm(los,axis=1)[:,None],1e-9)
 closing=np.array([float(r['ref_closing']) if r['ref_closing'] else np.nan for r in idx])
 kf=np.array([[float(r['kf_x']),float(r['kf_y'])] for r in idx])
 np.savez_compressed(O/'velocity.npz',X=X,Y=Y,Q=rot,ego=ego,los=los,ref_closing=closing,kf=kf)
 write(O/'velocity_index.csv',idx)
 ix={key(r):i for i,r in enumerate(idx)};raw=read(M/'measurement_rows.csv')
 fr={}
 for n in names:
  p=cache/n/'frames.csv';assert sha(p)==js(cache/n/'summary.json')['sha256']['frames.csv']
  sources.append(dict(path=str(p),sha256=sha(p)))
  fr[n]={int(r['frame']):r for r in read(p) if r['camera']=='CAM_FRONT'}
 tokens={r['sample_token'] for rows in fr.values() for r in rows.values()}
 samples={r['token']:r for r in js(D/'sample.json') if r['token'] in tokens}
 ann={r['token']:r for r in js(D/'sample_annotation.json') if r['sample_token'] in tokens}
 by={(r['sample_token'],r['instance_token']):r for r in ann.values()}
 hist=collections.defaultdict(list);feat=[];seqs=[];masks=[];times=[];targets=[];anchors=[];refs=[];ref0s=[];rots=[];meta=[];elig=[];counts=collections.Counter();velrows=[]
 for r in raw:
  k=key(r);scene=r['scene'];f=int(r['frame']);t=float(r['ts']);a=np.array([float(r['raw_x']),float(r['raw_y'])]);h=hist[scene,r['id']]
  if h and t-h[-1][0]>2.05:h.clear()
  h.append((t,a,float(r['sigma_proxy']),float(r['ego_range_m'])));h[:]=[x for x in h if t-x[0]<=2.05]
  assert len(h)==int(r['history_count']);counts['metric_rows']+=1
  if k not in ix:counts['no_history']+=1;continue
  counts['history_rows']+=1;i=ix[k];Q=rot[i];cur=fr[scene][f];ct=int(cur['timestamp_us']);st=samples[cur['sample_token']]['timestamp']
  nxt=[fr[scene].get(f+j) for j in range(1,7)]
  dt=np.array([(samples[x['sample_token']]['timestamp']-ct)/1e6 for x in nxt if x is not None])
  status='no_complete_query_window'
  if len(dt)!=6 or not (dt[0]>0 and 2.8<=dt[-1]<=3.2 and np.max(np.diff(np.r_[0.,dt]))<=.65):
   counts[status]+=1;elig.append(dict(scene=scene,frame=f,id=r['id'],status=status));continue
  assert np.all(np.diff(dt)>0)
  counts['complete_query_window']+=1
  seq=np.zeros((5,5),np.float32);mask=np.zeros(5,np.float32)
  for j,(tt,pp,sig,rng) in enumerate(h[-5:]):
   seq[j]=[* (Q.T@(pp-a)),tt-t,sig,rng];mask[j]=1
  # All features extracted before label join.
  feat.append(X[i]);seqs.append(seq);masks.append(mask);times.append(dt);anchors.append(a);rots.append(Q);velrows.append(i)
  a0=by.get((cur['sample_token'],r['reference_id']));chain=[]
  if a0:
   last=a0
   for x in nxt:
    b=ann.get(last['next'])
    if b is None or b['sample_token']!=x['sample_token'] or b['instance_token']!=a0['instance_token']:break
    chain.append(b);last=b
  status='supported' if len(chain)==6 else 'no_anchor_reference' if a0 is None else 'incomplete_future_reference';counts[status]+=1
  elig.append(dict(scene=scene,frame=f,id=r['id'],status=status))
  if status=='supported':
   ref=np.array([b['translation'][:2] for b in chain]);ref0=np.array(a0['translation'][:2]);tar=(ref-ref0)@Q
   speed=np.linalg.norm(ref[-1]-ref0)/((samples[chain[-1]['sample_token']]['timestamp']-st)/1e6);group='stationary' if speed<.5 else 'slow' if speed<2 else 'moving'
  else:ref=np.full((6,2),np.nan);ref0=np.full(2,np.nan);tar=ref.copy();group='unlabeled'
  targets.append(tar);refs.append(ref);ref0s.append(ref0);meta.append(dict(scene=scene,frame=f,id=r['id'],log=log[scene],cls=r['cls'],range_m=float(r['ego_range_m']),history_count=len(h),reference_valid=int(status=='supported'),motion_group=group,reference_id=r['reference_id'],sample_token=cur['sample_token']))
 assert len(meta)==counts['complete_query_window'];assert sum(r['reference_valid'] for r in meta)==counts['supported']
 np.savez_compressed(O/'trajectory.npz',X=np.array(feat,np.float32),sequence=np.array(seqs),mask=np.array(masks),query_times=np.array(times,np.float32),target_local_displacement=np.array(targets,np.float32),anchor=np.array(anchors),reference=np.array(refs),reference_anchor=np.array(ref0s),rotation=np.array(rots),velocity_index=np.array(velrows))
 write(O/'trajectory_index.csv',meta);write(O/'eligibility.csv',elig)
 for n in ['sample.json','sample_annotation.json']:sources.append(dict(path=str(D/n),sha256=sha(D/n)))
 write(O/'source_manifest.csv',sources)
 q=dict(cohort=co,scenes=len(names),frames=sum(len(fr[n]) for n in names),logs=len(set(log.values())),velocity_history_rows=len(X),velocity_labeled=int(np.isfinite(Y).all(1).sum()),trajectory_counts=dict(counts),scope='Same Phase6 feature schema and Phase7 complete six-step future reference eligibility. No reference as input. Raw surface anchor. No learned fit.',sha256={p.name:sha(p) for p in O.iterdir()})
 dump(O/'summary.json',q);print('DATA READY',co,{k:v for k,v in q.items() if k!='sha256'},flush=True)
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--cohort',choices=['train','development','test'],required=True);build(a.parse_args().cohort)
