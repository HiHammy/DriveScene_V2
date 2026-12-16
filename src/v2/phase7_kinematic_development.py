"""Phase 7 initial causal kinematic baseline, training partition only.
Future sample timestamps are offline forecast query times; future positions are scoring labels.
No Phase 7 development/test data access, no reference position as forecast input.
"""
from pathlib import Path
import argparse,csv,json,hashlib,collections,math,time
import numpy as np
R=Path(__file__).resolve().parents[2];V=R/'results/v2';C=R/'configs/v2'
P=Path('/home/michael/DriveScene-phase6/results/v2');K=Path('/home/michael/DriveScene-phase4/results/v2/phase4p_compact_cache');D=Path('/home/michael/datasets/nuscenes_trainval/v1.0-trainval')
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def js(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,a):
 assert a,p
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(a[0]),lineterminator='\n');w.writeheader();w.writerows(a)
def dump(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
ap=argparse.ArgumentParser();ap.add_argument('--cohort',choices=['development'],required=True);args=ap.parse_args()
q=js(C/'phase7_baseline_protocol.json');split=js(C/'phase7_frozen_split.json');assert sha(C/'phase7_frozen_split.json')==q['split_sha']
names=[r['name'] for r in split['development']]
logs={r['name']:r['log_token'] for r in split['development']};assert set(names)<=set(logs)
O=V/('phase7_kinematic_'+args.cohort);O.mkdir(exist_ok=False)
methods={'hold':'zero','finite_difference':'fd','ema':'ema','wls':'wls','cv_kf':'cv_kf','cv_hgb':'hgb_l1'}
# Sanity checks independent of data.
a=np.array([4.,-2.]);v=np.array([3.,1.]);dt=np.array([.5,1,1.5,2,2.5,3]);traj=a+dt[:,None]*v
assert np.allclose(traj[-1],[13,1]);assert np.allclose(traj-a,dt[:,None]*v)
assert np.mean(np.linalg.norm(traj-traj,axis=1))==0
assert np.isclose(np.linalg.norm(traj[-1]-(traj[-1]+[3,4])),5)
# Verify exact upstream outputs before use.
sources=[]
for d in [P/'phase6_motion_development',P/'phase6_geometry_development']:
 for n,h in js(d/'summary.json')['sha256'].items():assert sha(d/n)==h,(d,n)
 for n in ['summary.json','measurement_rows.csv','motion_rows.csv','predictions.csv','frame_timing.csv']:
  if (d/n).is_file():sources.append(dict(path=str(d/n),sha256=sha(d/n)))
raw=[r for r in read(P/'phase6_motion_development/measurement_rows.csv') if r['scene'] in names]
motion=collections.defaultdict(dict)
for r in read(P/'phase6_motion_development/motion_rows.csv'):
 if r['scene'] in names:motion[r['scene'],r['frame'],r['id']][r['method']]=r
hgb={(r['scene'],r['frame'],r['id']):r for r in read(P/'phase6_geometry_development/predictions.csv') if r['scene'] in names and r['method']=='hgb_l1'}
frames={}
for n in names:
 p=K/n/'frames.csv';assert sha(p)==js(K/n/'summary.json')['sha256']['frames.csv'];sources.append(dict(path=str(p),sha256=sha(p)))
 frames[n]={int(r['frame']):r for r in read(p) if r['camera']=='CAM_FRONT'}
tokens={r['sample_token'] for f in frames.values() for r in f.values()}
# Only load annotation rows belonging to pilot/training scenes. No reserved reference scoring.
samples={r['token']:r for r in js(D/'sample.json') if r['token'] in tokens}
ann={r['token']:r for r in js(D/'sample_annotation.json') if r['sample_token'] in tokens}
by={(r['sample_token'],r['instance_token']):r for r in ann.values()}
for n in ['sample.json','sample_annotation.json']:sources.append(dict(path=str(D/n),sha256=sha(D/n)))
counts=collections.Counter();elig=[];predrows=[];metrics=[];start=time.monotonic()
for r in raw:
 scene=r['scene'];f=int(r['frame']);key=(scene,r['frame'],r['id']);cur=frames[scene][f];counts['metric_rows']+=1
 if key not in hgb:counts['no_history']+=1;continue
 counts['history_rows']+=1
 p0=np.array([float(r['raw_x']),float(r['raw_y'])]);t0=int(cur['timestamp_us']);s0=samples[cur['sample_token']]['timestamp']
 vv={}
 for method,m in methods.items():
  rr=hgb[key] if m=='hgb_l1' else motion[key][m]
  assert rr.get('valid','1')=='1',(key,m)
  vv[method]=np.array([float(rr['vx']),float(rr['vy'])]);assert np.isfinite(vv[method]).all()
 # Forecast at requested offline evaluation timestamps; no future actor information.
 nxt=[frames[scene].get(f+j) for j in range(1,7)]
 has_time=all(x is not None for x in nxt)
 times=[(samples[x['sample_token']]['timestamp']-t0)/1e6 for x in nxt if x is not None]
 if has_time:
  dt=np.array(times);assert np.all(np.diff(dt)>0)
  has_time=bool(dt[0]>0 and 2.8<=dt[-1]<=3.2 and np.max(np.diff(np.r_[0.,dt]))<=.65)
 if not has_time:
  counts['no_complete_query_window']+=1;elig.append(dict(scene=scene,frame=f,id=r['id'],reference_id=r['reference_id'],status='no_complete_query_window'));continue
 pred={m:p0+dt[:,None]*v for m,v in vv.items()}
 counts['complete_query_window']+=1
 # Reference joined only after all forecasts are generated.
 a=by.get((cur['sample_token'],r['reference_id']));chain=[]
 if a is not None:
  last=a
  for x in nxt:
   b=ann.get(last['next'])
   if b is None or b['sample_token']!=x['sample_token'] or b['instance_token']!=a['instance_token']:break
   chain.append(b);last=b
 status='supported' if len(chain)==6 else 'no_anchor_reference' if a is None else 'incomplete_future_reference'
 counts[status]+=1
 elig.append(dict(scene=scene,frame=f,id=r['id'],reference_id=r['reference_id'],status=status))
 supported=status=='supported'
 if supported:
  c0=np.array(a['translation'][:2]);target=np.array([x['translation'][:2] for x in chain]);disp=target-c0
  # Reference displacement starts at sample timestamp rather than camera timestamp. Offset saved.
  span=(samples[chain[-1]['sample_token']]['timestamp']-s0)/1e6
  speed=np.linalg.norm(disp[-1])/span
  group='stationary' if speed<.5 else 'slow' if speed<2 else 'moving'
  initial=float(np.linalg.norm(p0-c0))
 for m,xy in pred.items():
  if supported:
   ab=np.linalg.norm(xy-target,axis=1);de=np.linalg.norm((xy-p0)-disp,axis=1)
  for j,(x,y) in enumerate(xy):
   predrows.append(dict(scene=scene,log=logs[scene],frame=f,id=r['id'],cls=r['cls'],method=m,step=j+1,elapsed_s=dt[j],sample_elapsed_s=(samples[nxt[j]['sample_token']]['timestamp']-s0)/1e6,anchor_x=p0[0],anchor_y=p0[1],vx=vv[m][0],vy=vv[m][1],pred_x=x,pred_y=y,reference_valid=int(supported),ref_x=target[j,0] if supported else '',ref_y=target[j,1] if supported else '',reference_anchor_x=c0[0] if supported else '',reference_anchor_y=c0[1] if supported else '',absolute_error_m=ab[j] if supported else '',displacement_error_m=de[j] if supported else ''))
  if supported:
   for h in [2,4,6]:
    metrics.append(dict(scene=scene,log=logs[scene],frame=f,id=r['id'],cls=r['cls'],method=m,horizon_nominal_s=h/2,actual_horizon_s=dt[h-1],range_m=float(r['ego_range_m']),motion_group=group,reference_net_speed_mps=speed,initial_anchor_error_m=initial,absolute_ade_m=float(ab[:h].mean()),absolute_fde_m=float(ab[h-1]),displacement_ade_m=float(de[:h].mean()),displacement_fde_m=float(de[h-1])))
assert len(elig)==counts['history_rows']
assert counts['supported']+counts['no_anchor_reference']+counts['incomplete_future_reference']==counts['complete_query_window']
assert len(predrows)==counts['complete_query_window']*6*len(methods)
assert len(metrics)==counts['supported']*3*len(methods)
write(O/'eligibility.csv',elig);write(O/'trajectory_points.csv',predrows);write(O/'window_metrics.csv',metrics);write(O/'source_manifest.csv',sources)
agg=[]
for m in methods:
 for h in [1.,2.,3.]:
  for g in ['all','stationary','slow','moving']:
   a=[r for r in metrics if r['method']==m and r['horizon_nominal_s']==h and (g=='all' or r['motion_group']==g)]
   if not a:continue
   agg.append(dict(method=m,horizon_s=h,group=g,n=len(a),**{k:float(np.mean([r[k] for r in a])) for k in ['absolute_ade_m','absolute_fde_m','displacement_ade_m','displacement_fde_m','initial_anchor_error_m']}))
write(O/'comparison.csv',agg)
dump(O/'summary.json',dict(cohort=args.cohort,scenes=names,frames=sum(len(frames[n]) for n in names),counts=dict(counts),methods=list(methods),runtime_s=time.monotonic()-start,synthetic_checks=4,scope='Exploratory development natural observations. HGB frozen Phase6 full-training model. Query times use actual future sample timestamps for offline scoring, not actor future information; online forecasts can be queried on a fixed grid. All methods share complete six-step references. Absolute center error includes measured surface anchor error. Displacement error evaluates motion relative to reference anchor but does not use it in inference. Motion groups by future 3s net reference displacement divided by actual sample span; diagnostic only. No test or learned forecasting fits.',sha256={p.name:sha(p) for p in O.iterdir()}))
print('PHASE7',args.cohort,'counts',dict(counts),flush=True)
for r in agg:
 if r['group']=='all' and r['horizon_s']==3.:print(r,flush=True)
