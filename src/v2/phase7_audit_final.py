"""Phase7E sealed-test scoring audit, no fitting or architecture changes."""
from pathlib import Path
import csv,json,hashlib,collections,shutil,subprocess,math
import numpy as np
import joblib,torch
from torch import nn
R=Path(__file__).resolve().parents[2];V=R/'results/v2';C=R/'configs/v2';A=R/'docs/V2/artifacts/phase7';W=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase7_Evidence')
P=Path('/home/michael/DriveScene-phase6/results/v2');D=Path('/home/michael/datasets/nuscenes_trainval/v1.0-trainval')
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def js(p):return json.loads(p.read_text())
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def dump(p,q):p.write_text(json.dumps(q,indent=2,allow_nan=False)+'\n')
def write(p,a):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(a[0]),lineterminator='\n');w.writeheader();w.writerows(a)
f=js(C/'phase7_frozen_test_selection.json');split=js(C/'phase7_frozen_split.json')
assert not f['test_promotion_allowed'] and f['split_sha']==sha(C/'phase7_frozen_split.json')
for n,h in f['source_sha'].items():assert sha(R/n)==h,n
for k,p in [('hgb_l1',P/'phase6_geometry_train/hgb_l1.joblib'),('lstm',V/'phase7_temporal_train/lstm_full.pt'),('direct',V/'phase7_refinement_train/direct_full.joblib')]:assert sha(p)==f['model_sha'][k]
roots=['phase7_test_cache','phase7_actor_test','phase7_motion_test','phase7_geometry_test','phase7_kinematic_test','phase7_temporal_test','phase7_refinement_test']
O=V/'phase7_final_audit';O.mkdir(exist_ok=False)
nshard=0
for name in roots:
 p=V/name
 for q in p.rglob('summary.json'):
  for n,h in js(q).get('sha256',{}).items():assert sha(q.parent/n)==h,(q,n);nshard+=1
# Reconstruct reference trajectories directly from exact annotation chains, never use their future values for features.
fr={};logs={s['name']:s['log_token'] for s in split['test']}
for scene in f['test_scenes']:
 for r in read(V/'phase7_test_cache'/scene/'frames.csv'):fr[scene,int(r['frame'])]=r
tokens={r['sample_token'] for r in fr.values()}
samples={r['token']:r for r in js(D/'sample.json') if r['token'] in tokens}
ann={r['token']:r for r in js(D/'sample_annotation.json') if r['sample_token'] in tokens}
lookup={(r['sample_token'],r['instance_token']):r for r in ann.values()}
key=lambda r:(r['scene'],r['frame'],r['id'])
raw={key(r):r for r in read(V/'phase7_motion_test/measurement_rows.csv')}
p=V/'phase7_temporal_test';d=np.load(p/'features.npz');X=d['X'];S=d['sequence'];Mask=d['mask'];T=d['query_times'];Y=d['target_local_displacement'];Anchor=d['anchor'];Ref=d['reference'];Q=d['rotation'];Base=d['baseline'];known=np.isfinite(Y).all((1,2))
meta=read(p/'feature_index.csv');ix={key(r):i for i,r in enumerate(meta)}
assert len(ix)==len(X) and np.isfinite(X).all() and np.all(Mask.sum(1)>=2)
assert np.allclose(np.einsum('nji,njk->nik',Q,Q),np.eye(2),atol=1e-12)
assert np.all(np.diff(T,axis=1)>0) and np.all(np.diff(Mask,axis=1)<=0)
for i,r in enumerate(meta):
 scene=r['scene'];j=int(r['frame']);rr=raw[key(r)];cur=fr[scene,j];tok=cur['sample_token'];t0=int(cur['timestamp_us'])
 nxt=[fr[scene,j+k]['sample_token'] for k in range(1,7)]
 dt=np.array([(samples[x]['timestamp']-t0)/1e6 for x in nxt]);assert np.allclose(T[i],dt,atol=2e-7,rtol=0)
 assert np.allclose(Anchor[i],[float(rr['raw_x']),float(rr['raw_y'])],atol=1e-10,rtol=0)
 a=lookup.get((tok,rr['reference_id']));chain=[]
 if a:
  last=a
  for x in nxt:
   b=ann.get(last['next'])
   if b is None or b['sample_token']!=x or b['instance_token']!=a['instance_token']:break
   chain.append(b);last=b
 assert known[i]==(len(chain)==6)
 if known[i]:
  ref=np.array([x['translation'][:2] for x in chain]);ref0=np.array(a['translation'][:2]);assert np.array_equal(Ref[i],ref)
  assert np.allclose(Y[i],(ref-ref0)@Q[i],atol=8e-6,rtol=0)
# Recompute the exact HGB global velocity from saved Phase6 features and original frozen estimator.
g=V/'phase7_geometry_test';gx=np.load(g/'features.npz')['X'];gi=read(g/'feature_index.csv')
rot=np.array([[[float(r['q00']),float(r['q01'])],[float(r['q10']),float(r['q11'])]] for r in gi])
vel=np.einsum('nij,nj->ni',rot,joblib.load(P/'phase6_geometry_train/hgb_l1.joblib').predict(gx))
vv={key(r):vel[i] for i,r in enumerate(gi)}
# Compare every saved forecast to the kinematic formula.
pred={};seen=set();nbase=0
for r in read(V/'phase7_kinematic_test/trajectory_points.csv'):
 i=ix[key(r)];j=int(r['step'])-1;m=r['method'];k=(m,i,j);assert k not in seen;seen.add(k)
 a=np.array([float(r['anchor_x']),float(r['anchor_y'])]);v=np.array([float(r['vx']),float(r['vy'])]);xy=np.array([float(r['pred_x']),float(r['pred_y'])])
 assert np.allclose(xy,a+v*float(r['elapsed_s']),atol=1e-10,rtol=0)
 if m=='cv_hgb':assert np.allclose(v,vv[key(r)],atol=1e-10,rtol=0)
 pred.setdefault(m,np.full(Ref.shape,np.nan))[i,j]=xy;nbase+=1
 if known[i]:
  ab=np.linalg.norm(xy-Ref[i,j]);dr=np.linalg.norm(xy-a-Q[i]@Y[i,j]);assert abs(ab-float(r['absolute_error_m']))<1e-9 and abs(dr-float(r['displacement_error_m']))<1e-5
assert np.array_equal(Base,pred['cv_hgb'])
# Frozen temporal model replay.
src=(R/'src/v2/phase7_temporal_train.py').read_text();exec(src[src.index('class Model(nn.Module):'):src.index('torch.set_num_threads(1);')]);torch.set_num_threads(1)
c=torch.load(V/'phase7_temporal_train/lstm_full.pt',map_location='cpu',weights_only=False);m=Model('lstm');m.load_state_dict(c['state_dict']);m.eval()
with torch.no_grad():local=m(torch.from_numpy(np.clip((X-c['xm'])/c['xs'],-10,10)),torch.from_numpy(np.clip((S-c['sm'])/c['ss'],-10,10)*Mask[:,:,None]),torch.from_numpy(Mask),torch.from_numpy(T)).numpy()
pred['lstm']=Anchor[:,None,:]+np.einsum('nij,ntj->nti',Q,local)
Z=np.concatenate([np.broadcast_to(X[:,None,:],(len(X),6,46)),T[:,:,None]],2)
local=joblib.load(V/'phase7_refinement_train/direct_full.joblib').predict(Z.reshape(-1,47)).reshape(-1,6,2)*T[:,:,None]
pred['blend']=.5*(Anchor[:,None,:]+np.einsum('nij,ntj->nti',Q,local)+Base)
mx=0.;nlearn=0
for folder in [p,V/'phase7_refinement_test']:
 for r in read(folder/'predictions.csv'):
  i=ix[key(r)];j=int(r['step'])-1;name=r['method'];xy=np.array([float(r['pred_x']),float(r['pred_y'])]);k=(name,i,j);assert k not in seen;seen.add(k);nlearn+=1
  mx=max(mx,float(np.max(np.abs(xy-pred[name][i,j]))))
  if known[i]:
   assert abs(np.linalg.norm(xy-Ref[i,j])-float(r['absolute_error_m']))<1e-9
   assert abs(np.linalg.norm(xy-Anchor[i]-Q[i]@Y[i,j])-float(r['displacement_error_m']))<1e-8
assert mx<1e-5 and len(seen)==8*len(meta)*6 and all(np.isfinite(x).all() for x in pred.values())
# Recompute all per-window metrics, use exact annotation centers for absolute and exact displacement (not float32 targets).
ref0=np.full_like(Anchor,np.nan)
for i,r in enumerate(meta):
 if known[i]:
  cur=fr[r['scene'],int(r['frame'])];a=lookup[cur['sample_token'],raw[key(r)]['reference_id']];ref0[i]=a['translation'][:2]
truth=Ref-ref0[:,None,:];metrics=[];window=[];sub=[];errors={}
for name,pos in pred.items():
 ab=np.linalg.norm(pos-Ref,axis=2);de=np.linalg.norm(pos-Anchor[:,None,:]-truth,axis=2)
 for h in [2,4,6]:
  e=np.stack([ab[:,:h].mean(1),ab[:,h-1],de[:,:h].mean(1),de[:,h-1]],1);errors[name,h]=e
  for i,r in enumerate(meta):
   if known[i]:window.append(dict(method=name,**r,horizon_s=h/2,absolute_ade_m=e[i,0],absolute_fde_m=e[i,1],displacement_ade_m=e[i,2],displacement_fde_m=e[i,3]))
  groups=collections.defaultdict(list)
  for i,r in enumerate(meta):
   if not known[i]:continue
   rr=raw[key(r)];rng=float(rr['ego_range_m']);hist=int(Mask[i].sum())
   for g in ['all',r['motion_group'],'range_0_10' if rng<10 else 'range_10_30' if rng<30 else 'range_30plus','history_2' if hist==2 else 'history_3plus','same_prior_reference' if rr['prev_reference_same']=='1' else 'other_prior_reference','class_'+r['cls'],'scene_'+r['scene'],'log_'+r['log']]:groups[g].append(i)
  for g,ids in sorted(groups.items()):
   x=e[ids].mean(0);r=dict(method=name,horizon_s=h/2,group=g,n=len(ids),absolute_ade_m=x[0],absolute_fde_m=x[1],displacement_ade_m=x[2],displacement_fde_m=x[3]);sub.append(r)
   if g in ['all','stationary','slow','moving']:metrics.append(r)
for folder,name in [(V/'phase7_kinematic_test','comparison.csv'),(V/'phase7_temporal_test','metrics.csv'),(V/'phase7_refinement_test','metrics.csv')]:
 for r in read(folder/name):
  a=next(a for a in metrics if a['method']==r['method'] and a['horizon_s']==float(r['horizon_s']) and a['group']==r['group'])
  assert a['n']==int(r['n'])
  for k in ['absolute_ade_m','absolute_fde_m','displacement_ade_m','displacement_fde_m']:assert abs(a[k]-float(r[k]))<1e-5,(folder,k,a,r)
write(O/'verified_metrics.csv',metrics);write(O/'window_metrics.csv',window);write(O/'subgroups.csv',sub)
# Paired log bootstrap, test diagnostic only. Relative reductions against CVHGB and stationary.
logsarr=np.array([r['log'] for r in meta]);unique=sorted(set(logsarr));assert len(unique)==5
rng=np.random.default_rng(42);draw=rng.integers(0,5,(10000,5));ci=[];paired=[]
for b,m in [('hold','cv_hgb'),('cv_hgb','lstm'),('cv_hgb','blend')]:
 bsum=np.array([errors[b,6][known&(logsarr==l)].sum(0) for l in unique]);msum=np.array([errors[m,6][known&(logsarr==l)].sum(0) for l in unique])
 for j,k in enumerate(['absolute_ade','absolute_fde','displacement_ade','displacement_fde']):
  dist=1-msum[draw,j].sum(1)/bsum[draw,j].sum(1);est=1-msum[:,j].sum()/bsum[:,j].sum();lo,hi=np.quantile(dist,[.025,.975])
  ci.append(dict(baseline=b,candidate=m,metric=k,relative_improvement=est,ci_low=lo,ci_high=hi,clusters=5,draws=10000))
  for i,l in enumerate(unique):paired.append(dict(baseline=b,candidate=m,metric=k,log=l,n=int((known&(logsarr==l)).sum()),baseline_sum=bsum[i,j],candidate_sum=msum[i,j]))
write(O/'paired_log_bootstrap.csv',ci);write(O/'log_paired_counts.csv',paired)
get=lambda m,g='all':next(r for r in metrics if r['method']==m and r['horizon_s']==3 and r['group']==g)
b=get('cv_hgb');z=get('hold')
gates={}
for m in ['lstm','blend']:
 a=get(m);mv=get(m,'moving');gates[m]=dict(displacement_ade=bool(a['displacement_ade_m']<=.95*min(b['displacement_ade_m'],z['displacement_ade_m'])),displacement_fde=bool(a['displacement_fde_m']<=.95*min(b['displacement_fde_m'],z['displacement_fde_m'])),absolute_ade=bool(a['absolute_ade_m']<=1.02*b['absolute_ade_m']),absolute_fde=bool(a['absolute_fde_m']<=1.02*b['absolute_fde_m']),moving=bool(mv['displacement_fde_m']<=1.05*min(get('cv_hgb','moving')['displacement_fde_m'],get('cv_kf','moving')['displacement_fde_m'])))
report=dict(scope='Sealed diagnostic test. No learned promotion allowed irrespective of test performance. Replayed frozen HGB velocity, LSTM and direct model; independently reconstructed future annotation chains, query timestamps and metrics from saved inputs. Not independent detector/tracker inference or feature extraction.',scenes=len(f['test_scenes']),frames=len(fr),verified_source_files=nshard,query_windows=len(meta),supported=int(known.sum()),verified_kinematic_points=nbase,verified_learned_points=nlearn,max_replay_difference_m=mx,anchor_mae_m=float(np.linalg.norm(Anchor[known]-ref0[known],axis=1).mean()),counts=js(V/'phase7_kinematic_test/summary.json')['counts'],gates=gates,three_second_metrics=[get(m) for m in pred],bootstrap=ci,sha256={p.name:sha(p) for p in O.iterdir()})
dump(O/'summary.json',report)
print('FINAL AUDIT',json.dumps(report),flush=True)
