"""Additional frozen measurement robustness experiment after 9X.
No new training, no fresh reference used to design corruptions or select methods."""
import collections,hashlib,json,os,sys,time,traceback,shutil,datetime
from pathlib import Path
import numpy as np
from phase9_X_adapt import X,COLLECTION,ROOT,read,dump,rows,sha,save_csv
from phase9_carla_geometry import ds_ego_from_optical
import phase9_EFG_transfer as E
S=X/'stress';S.mkdir(exist_ok=True)
CONDS=('iid20','burst2s','depth_bias20')
VARIANTS=('original','adapted')
def stable(s):return int.from_bytes(hashlib.sha256(s.encode()).digest()[:8],'big')
def prepare():
 p=S/'protocol.json'
 if p.exists():assert read(p)['source_sha256']==sha(Path(__file__));return
 dump(p,dict(status='FROZEN_BEFORE_FRESH_STRESS',source_sha256=sha(Path(__file__)),fresh_plan_sha256=sha(COLLECTION/'fresh_plan.json'),conditions={'iid20':'Independently mask ~20% of metric measurements (deterministic episode/frame/detection-index hash); keep 2D observations and association.', 'burst2s':'Four consecutive 2 Hz primary frames with all metric measurements masked; deterministic onset in frames 5–31, same for variants.', 'depth_bias20':'Multiply valid optical depth by 1.2 along original calibrated box center ray, retaining 2D boxes and original tracks.'},scope='Measurement-channel stress, not raw-camera failure or retrained model; no reference input to corruption; identical deterministic masks for both variants; frozen 9E/F methods and parameters. Interruption coverage counts and intersection-only error reported separately.'))
def status(stage,state,**kw):
 x=dict(stage=stage,status=state,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),**kw);dump(S/'status.json',x);print(x,flush=True)
def make_inputs(v,c):
 dest=S/v/c/'9C'/'holdout'/'predictions';dest.mkdir(parents=True,exist_ok=True)
 source=X/v/'9C'/'holdout'/'predictions';counts=collections.Counter()
 for ep in sorted((COLLECTION/'holdout').iterdir()):
  e=dest/ep.name;e.mkdir(exist_ok=True);fr=[f for f in rows(ep/'input/sensor_frames.csv') if f['primary_2hz']=='1']
  onset=5+stable('burst92617:'+ep.name)%27
  for i,f in enumerate(fr):
   j=read(source/ep.name/(f['frame']+'.json'));T=ds_ego_from_optical(json.loads(f['ego_world_matrix']),json.loads(f['camera_world_matrix']))
   for k,b in enumerate(j['detections']):
    if b.get('measurement_valid')!='True':continue
    counts['valid_original']+=1
    drop=(c=='iid20' and stable('iid92617:'+ep.name+':'+str(i)+':'+str(k))%10000<2000) or (c=='burst2s' and onset<=i<onset+4)
    if drop:b['measurement_valid']='False';b['grid_valid']='False';counts['masked']+=1
    elif c=='depth_bias20':
     xy=np.array([b['pred_forward_m'],b['pred_left_m']]);xy=T[:2,3]+1.2*(xy-T[:2,3]);b['pred_forward_m'],b['pred_left_m']=map(float,xy);counts['biased']+=1
   dump(e/(f['frame']+'.json'),j)
 dump(dest/'stress_counts.json',dict(status='PASS',**counts))
 return dest.parent.parent
def analyze():
 result=[]
 for v in VARIANTS:
  base=rows(X/v/'9E/holdout/evaluation/scored.csv')
  def index(rr):return {(r['episode'],r['keyframe'],r['reference_id'],r['method']):r for r in rr}
  a=index(base);assert len(a)==len(base)
  for c in CONDS:
   p=S/v/c;z=rows(p/'9E/holdout/evaluation/scored.csv');b=index(z);assert len(b)==len(z)
   for family in ['all','lead_braking','pedestrian_crossing','occlusion_reappearance','merge_cut_in','weather']:
    for method in sorted({k[-1] for k in a}):
     aa={k for k in a if k[-1]==method and (family=='all' or '_'+family+'_' in k[0])};bb={k for k in b if k[-1]==method and (family=='all' or '_'+family+'_' in k[0])};common=aa&bb
     for metric in ('anchor_error','closing_error','velocity_error','ade','fde','oracle_anchor_ade'):
      keys=[k for k in common if a[k][metric] and b[k][metric]]
      delta=[float(b[k][metric])-float(a[k][metric]) for k in keys]
      result.append(dict(variant=v,condition=c,family=family,method=method,metric=metric,baseline_rows=len(aa),stress_rows=len(bb),intersection_rows=len(common),metric_matched_rows=len(keys),retained_fraction=len(common)/len(aa) if aa else None,baseline_matched_mean=float(np.mean([float(a[k][metric]) for k in keys])) if keys else None,stress_matched_mean=float(np.mean([float(b[k][metric]) for k in keys])) if keys else None,mean_delta=float(np.mean(delta)) if delta else None))
 save_csv(S/'matched_error_propagation.csv',result)
 import matplotlib
 matplotlib.use('Agg')
 import matplotlib.pyplot as plt
 fig,axs=plt.subplots(1,2,figsize=(12,5))
 for v in VARIANTS:
  rr=[r for r in result if r['family']=='all' and r['method']=='cv_kf' and r['metric']=='ade' and r['variant']==v]
  axs[0].plot([r['condition'] for r in rr],[r['retained_fraction'] for r in rr],marker='o',label=v)
  axs[1].plot([r['condition'] for r in rr],[r['mean_delta'] for r in rr],marker='o',label=v)
 axs[0].set_ylabel('Matched history retention');axs[1].set_ylabel('Matched ADE change (m)');axs[1].axhline(0,color='black')
 for ax in axs:ax.legend();ax.tick_params(axis='x',rotation=20)
 fig.tight_layout();fig.savefig(S/'stress_propagation.png',dpi=180);plt.close(fig)
 dump(S/'summary.json',dict(status='PASS_EXECUTION',scope='Measurement stress only. Scores use matched reference actor, frame and method; dropped histories and intersection-only errors reported separately; no tuning or promotion.',conditions=list(CONDS),variants=list(VARIANTS),comparisons=len(result),results={v:{c:{'motion':read(S/v/c/'9E/holdout/evaluation/summary.json'),'uncertainty':read(S/v/c/'9F/holdout/summary.json')} for c in CONDS} for v in VARIANTS}))
def main():
 prepare()
 if '--prepare' in sys.argv:print('STRESS PROTOCOL FROZEN');return
 lock=S/'lock'
 if lock.exists():
  p=Path('/proc')/lock.read_text().strip()/'cmdline'
  if p.exists() and b'phase9_X_stress.py' in p.read_bytes():raise RuntimeError('duplicate')
  lock.rename(S/('stale_'+str(time.time_ns())))
 lock.write_text(str(os.getpid()))
 try:
  status('wait_9X','QUEUED')
  started=time.monotonic()
  while True:
   q=read(X/'supervisor/status.json')
   if q['status']=='NUMERICAL_AND_EXPORTS_COMPLETE_REVIEW_PENDING':break
   if q['status']=='STOPPED_WITH_ERROR':raise RuntimeError('9X predecessor stopped; preserve stress protocol, do not use incomplete fresh data')
   if time.monotonic()-started>10*3600:raise TimeoutError('9X predecessor timeout')
   time.sleep(45)
  for v in VARIANTS:
   for c in CONDS:
    d=S/v/c;marker=d/'9F/holdout/summary.json'
    if marker.exists() and read(marker)['status']=='PASS_EXECUTION':continue
    assert shutil.disk_usage(X).free>80*1024**3
    status(v+'_'+c,'RUNNING')
    E.BASE=X/v;E.DATA=COLLECTION;E.P=make_inputs(v,c);E.O=d/'9E';E.F=d/'9F'
    E.predict('holdout');E.score('holdout')
  analyze()
  status('stress','NUMERICAL_AND_EXPORTS_COMPLETE_REVIEW_PENDING')
 except BaseException as e:traceback.print_exc();status('stress','STOPPED_WITH_ERROR',error=repr(e));raise
 finally:lock.unlink(missing_ok=True)
if __name__=='__main__':main()
