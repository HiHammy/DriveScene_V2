"""Paired scenario-group bootstrap and propagation study, no adaptation or selection."""
import csv,sys,json,time,collections
from pathlib import Path
import numpy as np
from phase9_X_adapt import X,COLLECTION,check,read,dump,sha,rows,save_csv
def audit():
 plan=read(COLLECTION/'fresh_plan.json');proto=read(COLLECTION/'protocol.json');assert sha(COLLECTION/'fresh_plan.json')==proto['plan_sha256']
 assert len(plan)==80 and read(COLLECTION/'summary.json')['status']=='PASS'
 assert {p.name for p in (COLLECTION/'holdout').iterdir()}=={s['id'] for s in plan}
 hashes=0;out=[]
 for i,spec in enumerate(plan):
  p=COLLECTION/'holdout'/spec['id'];s=read(p/'summary.json');g=read(p/'reference_gate.json')
  assert s['spec']==spec and g['status']=='PASS'
  assert s['ticks']==400 and s['rgb_frames']==200 and s['primary_rgb_depth_pairs']==40
  for f,h in s['sha256'].items():assert sha(p/f)==h,(p,f);hashes+=1
  a=rows(p/'input/sensor_frames.csv');b=rows(p/'reference/reference_sensor_index.csv');events=rows(p/'reference/events.csv')
  assert len(a)==len(b)==200 and len(events)==400
  assert [int(x['frame']) for x in a]==[int(x['frame']) for x in b]
  assert all(int(y['frame'])-int(x['frame'])==2 for x,y in zip(a,a[1:]))
  assert sum(int(x['primary_2hz']) for x in a)==40
  assert max(float(x['timestamp_error_s']) for x in a)<1e-4 and max(float(x['rgb_depth_pose_error']) for x in a)<1e-4 and max(float(x['camera_mount_matrix_error']) for x in a)<1e-3
  overlap=sum(int(x['ego_target_footprint_overlap']) for x in events);occ=sum(int(x['scripted_actor_point_occlusion_proxy']) for x in b)
  assert overlap==s['footprint_overlap_ticks'] and occ==s['occlusion_proxy_rgb_frames']
  support=True
  if spec['family'] in ('lead_braking','pedestrian_crossing','merge_cut_in'):support=(overlap>0)==spec['challenge']
  if spec['family']=='occlusion_reappearance':support=(0<occ<200) if spec['challenge'] else occ==0
  if spec['family']=='weather':
   support=overlap==0
   if not spec['challenge']:assert read(p/'weather_pair_gate.json')['max_position_diff_m']<1e-3
  assert bool(g.get('event_supported',True))==bool(support)
  out.append(dict(episode=spec['id'],pair=spec['pair_id'],family=spec['family'],challenge=spec['challenge'],overlap_ticks=overlap,occluded_rgb_frames=occ,event_supported=bool(support)))
  print('FRESH AUDIT',i+1,'/80',flush=True)
 save_csv(COLLECTION/'integrity.csv',out)
 dump(COLLECTION/'audit.json',dict(status='PASS',episodes=80,primary_frames=3200,hashes=hashes,plan_sha256=sha(COLLECTION/'fresh_plan.json'),unsupported_episodes=[r['episode'] for r in out if not r['event_supported']],unsupported_pairs=sorted({r['pair'] for r in out if not r['event_supported']}),supported_episodes=sum(r['event_supported'] for r in out),scope='Sensor integrity only; scenario support separately reported. No learned predictions or model selection'))
def metric_rows():
 check();plan={s['id']:s for s in read(COLLECTION/'fresh_plan.json')};pairs=sorted({s['pair_id'] for s in plan.values()})
 results={};rr=[]
 for v in ('original','adapted'):
  b=X/v;results[v]={}
  for phase,rel in [('geometry','9C/holdout/evaluation/summary.json'),('tracking','9D/holdout/evaluation/summary.json'),('motion','9E/holdout/evaluation/summary.json'),('uncertainty','9F/holdout/summary.json')]:
   results[v][phase]=read(b/rel)
  d=collections.defaultdict(list)
  for r in rows(b/'9C/holdout/evaluation/per_frame.csv'):d[r['episode']].append(r)
  for e,s in plan.items():
   a=d[e];assert len(a)==40
   def calc(n,d):
    den=sum(float(r[d]) for r in a);return sum(float(r[n]) for r in a)/den if den else None
   rr.append(dict(variant=v,episode=e,pair=s['pair_id'],family=s['family'],challenge=s['challenge'],mae=calc('abs_sum','depth_n'),free=calc('free_tp','ground_ref'),occupied=calc('occ_tp','surface_ref'),false_free=calc('false_free_surface','surface_ref')))
 save_csv(X/'paired_geometry.csv',rr)
 by={(r['variant'],r['episode']):r for r in rr};deltas=[]
 for e,s in plan.items():
  a=by['original',e];b=by['adapted',e]
  z={m:None if a[m] is None or b[m] is None else b[m]-a[m] for m in ('mae','free','occupied','false_free')}
  deltas.append(dict(episode=e,pair=s['pair_id'],family=s['family'],challenge=s['challenge'],**z))
 save_csv(X/'paired_deltas.csv',deltas)
 rng=np.random.default_rng(92617);boot={}
 for group in ['overall',*sorted({s['family'] for s in plan.values()})]:
  ds=[r for r in deltas if group=='overall' or r['family']==group]
  boot[group]={}
  for m in ('mae','free','occupied','false_free'):
   data=[]
   for pair in sorted({r['pair'] for r in ds}):
    v=[r[m] for r in ds if r['pair']==pair and r[m] is not None]
    if v:data.append(float(np.mean(v)))
   q=np.array(data)
   if len(q):
    draws=q[rng.integers(0,len(q),(5000,len(q)))].mean(1)
    boot[group][m]=dict(pairs=len(q),mean_delta=float(q.mean()),ci95=[float(x) for x in np.quantile(draws,[.025,.975])])
 # Explicit control versus challenge breakdown, and matched actor-window support for downstream error propagation.
 differences={}
 for g in sorted({s['family'] for s in plan.values()}):
  differences[g]={}
  for m in ('mae','free','occupied','false_free'):
   dc=[]
   for pair in sorted({r['pair'] for r in deltas if r['family']==g}):
    a=[r[m] for r in deltas if r['pair']==pair and r['challenge']];b=[r[m] for r in deltas if r['pair']==pair and not r['challenge']]
    if a and b and a[0] is not None and b[0] is not None:dc.append(a[0]-b[0])
   differences[g][m]=dict(n=len(dc),challenge_minus_control_delta=float(np.mean(dc)) if dc else None)
 support_audit=read(COLLECTION/'audit.json')
 unsupported=set(support_audit['unsupported_pairs'])
 support_boot={}
 for group in ['overall',*sorted({s['family'] for s in plan.values()})]:
  ds=[r for r in deltas if r['pair'] not in unsupported and (group=='overall' or r['family']==group)]
  support_boot[group]={}
  for m in ('mae','free','occupied','false_free'):
   q=np.array([np.mean([r[m] for r in ds if r['pair']==pair and r[m] is not None]) for pair in sorted({r['pair'] for r in ds}) if all(r[m] is not None for r in ds if r['pair']==pair)])
   if len(q):
    draws=q[rng.integers(0,len(q),(5000,len(q)))].mean(1)
    support_boot[group][m]=dict(pairs=len(q),mean_delta=float(q.mean()),ci95=[float(x) for x in np.quantile(draws,[.025,.975])])
 gate=read(X/'fit/summary.json')['development_gate'];sel=check()['selected']
 a=results['original']['geometry']['overall'];b=results['adapted']['geometry']['overall']
 accepted=bool(not unsupported and gate[sel] and b['depth_mae_m']<=.9*a['depth_mae_m'] and b['free_recall']>=a['free_recall']+.05 and b['occupied_surface_recall']>=a['occupied_surface_recall']+.05 and b['false_free_visible_surface']<=.02)
 dump(X/'summary.json',dict(status='PASS_EXECUTION',promotion='CANDIDATE_FOR_REVIEW' if accepted else 'NO_PROMOTION',development_gate=gate,selected=sel,fresh_gate_pass=accepted,scope='80 fresh episodes, 40 pairs, 3200 primary frames; same map assets, no real-world validity. Pair-bootstrap intervals describe scenario variability, not IID frames. Exact original frozen gates on both variants; adapted metric depth upsampled from stride-four adapter. All downstream methods frozen, no new calibration or threshold tuning. Numerical execution is not a safety claim.',pair_bootstrap=boot,challenge_control=differences,results=results,scenario_support=support_audit,supported_pairs_sensitivity=support_boot,promotion_requires_all_preregistered_scenario_support=True))
 try:
  import matplotlib
  matplotlib.use('Agg')
  import matplotlib.pyplot as plt
  for m in ('mae','free','occupied','false_free'):
   gs=[g for g in boot if m in boot[g]];q=[boot[g][m] for g in gs];mean=np.array([v['mean_delta'] for v in q]);lo=np.array([v['ci95'][0] for v in q]);hi=np.array([v['ci95'][1] for v in q])
   fig,ax=plt.subplots(figsize=(9,4));ax.barh(gs,mean,xerr=np.stack([np.maximum(0,mean-lo),np.maximum(0,hi-mean)]));ax.axvline(0,color='black');ax.set_xlabel('Adapted minus original '+m);ax.set_title('Paired CARLA scenario groups, 95% bootstrap intervals');fig.tight_layout();fig.savefig(X/(m+'_paired.png'),dpi=180);plt.close(fig)
 except Exception as e:print('PLOT EXPORT ERROR',repr(e),flush=True);raise
 print('FRESH PAIRED ANALYSIS COMPLETE',accepted,flush=True)
if __name__=='__main__':{'audit':audit,'analyze':metric_rows}[sys.argv[1]]()
