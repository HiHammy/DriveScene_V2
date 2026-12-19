"""Original CARLA holdout: fixed-cohort actor continuity and uncertainty tradeoff audit.
Not a new evaluation, not a causal attribution, and never uses unfinished fresh data."""
from pathlib import Path
import collections,csv,hashlib,json,math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
B=Path('/mnt/c/Users/Michael/Downloads');P=B/'DriveScene_Phase9_Evidence';O=B/'DriveScene_Phase11_Audit/swarm_original_carla';O.mkdir(exist_ok=True)
def read(p):return json.loads(p.read_text())
def rows(p):return list(csv.DictReader(p.open(newline='')))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def write(name,rr):
 with (O/name).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rr[0]));w.writeheader();w.writerows(rr)
def index(rr,k):
 x={k(r):r for r in rr};assert len(x)==len(rr);return x
paths=[P/'9C/holdout/evaluation'/f for f in ('per_frame.csv','per_actor.csv','summary.json')]+[P/'9D/holdout/evaluation'/f for f in ('all_tracks.csv','events.csv','per_episode.csv','summary.json')]+[P/'9E/holdout/evaluation'/f for f in ('scored.csv','summary.json')]+[P/'9F/holdout'/f for f in ('coverage_risk.csv','summary.json')]
dump(O/'protocol.json',dict(scope='Fixed original holdout only; 80 episodes, 40 challenge/control pairs. Diagnostic actor-level join using exact simulator frame IDs, reference actor IDs, and tracking identifiers. Detection and tracking associations differ; raw detection match not required for tracking match. Futurity attrition and scenario support explicitly reported. Cluster bootstrap resamples paired scenarios (40), not frames; descriptive, no new test or promotion.',source_sha256=sha(Path(__file__)),planned_contrasts=['DS-Track-A vs classical_raw IDF1 and MOTA','CV-KF vs HGB absolute/displacement ADE on identical supported windows','conditioned ellipse vs fixed circle area, coverage, exact/outer disk and footprint decision tradeoff']))
fr,actors,cj,tracks,events,epmet,dj,motion,ej,regions,fj=[rows(p) if p.suffix=='.csv' else read(p) for p in paths]
fby=collections.defaultdict(list)
for r in fr:fby[r['episode']].append(int(r['frame']))
assert len(fby)==80 and all(len(set(q))==len(q)==40 for q in fby.values())
key_to_frame={(e,str(i)):str(f) for e,ff in fby.items() for i,f in enumerate(sorted(ff))}
pair=lambda e:e.rsplit('_',1)[0]
family=lambda e:e.rsplit('_',2)[0].replace('holdout_','',1)
assert len({pair(e) for e in fby})==40
assert all(key_to_frame[(r['episode'],r['keyframe'])]==r['frame'] for r in tracks)
def ak(r):return r['episode'],r['frame'],r['actor_id']
eligible=index([r for r in actors if r['eligible']=='1'],ak);assert len(eligible)==cj['overall']['visible_actors']
detected={k for k,r in eligible.items() if r['matched']=='1'};assert len(detected)==cj['overall']['matched_actors']
track_match=index([r for r in events if r['variant']=='ds_track_a' and r['reference_id'] and r['track_id']],lambda r:(r['scene'],key_to_frame[(r['scene'],r['frame'])],r['reference_id']))
assert set(track_match)<=set(eligible) and len(track_match)==dj['variants']['ds_track_a']['tp']
def mk(r):return r['episode'],r['frame'],r['reference_id']
m=index([r for r in motion if r['method']=='cv_kf'],mk)
h=index([r for r in motion if r['method']=='hgb'],mk)
assert m.keys()==h.keys() and set(m)<=set(track_match)
assert all(track_match[k]['track_id']==r['track_id'] and key_to_frame[(r['episode'],r['keyframe'])]==r['frame'] for k,r in m.items())
future={k:r for k,r in m.items() if r['future_supported']=='1'};assert len(future)==ej['methods']['cv_kf']['future_n']
assert set(future)=={k for k,r in h.items() if r['future_supported']=='1'}
u={v:index([r for r in regions if r['uncertainty_method']==v],mk) for v in ('fixed_circle','conditioned_propagated_ellipse')}
assert all(set(z)==set(future) for z in u.values())
assert all(r['track_id']==future[k]['track_id'] for z in u.values() for k,r in z.items())
funnel=[]
for k,a in eligible.items():
 r=m.get(k);t=track_match.get(k)
 # Nonmatching C/D is not assumed to be failure propagation; D can recover with distinct class association.
 funnel.append(dict(episode=k[0],pair=pair(k[0]),family=family(k[0]),condition=k[0].rsplit('_',1)[1],frame=k[1],actor_id=k[2],actor_class=a['actor_class'],role=a['role'],eligible=1,raw_detection_matched=int(k in detected),ds_track_a_matched=int(t is not None),forecast_history_scored=int(r is not None),future_supported=int(k in future),uncertainty_scored=int(k in u['fixed_circle']),raw_metric_surface_distance=a['visible_surface_xy_distance_m'],track_id=t['track_id'] if t else '',anchor_error=r['anchor_error'] if r else '',absolute_ade=r['ade'] if r and k in future else '',displacement_ade=r['displacement_ade'] if r and k in future else '',oracle_velocity_ade=r['oracle_velocity_ade'] if r and k in future else '',oracle_both_ade=r['oracle_both_ade'] if r and k in future else ''))
write('matched_actor_funnel.csv',funnel)
group_rows=[]
for scope in ['all',*sorted({x['family'] for x in funnel})]:
 for cond in ['both','challenge','control']:
  q=[r for r in funnel if (scope=='all' or r['family']==scope) and (cond=='both' or r['condition']==cond)]
  if not q:continue
  stats={c:sum(r[c] for r in q) for c in ('eligible','raw_detection_matched','ds_track_a_matched','forecast_history_scored','future_supported','uncertainty_scored')}
  stats.update(raw_only=sum(r['raw_detection_matched'] and not r['ds_track_a_matched'] for r in q),track_only=sum(r['ds_track_a_matched'] and not r['raw_detection_matched'] for r in q))
  group_rows.append(dict(family=scope,condition=cond,episodes=len({r['episode'] for r in q}),**stats))
write('actor_funnel_by_condition.csv',group_rows)
pairnames=sorted({pair(e) for e in fby});rng=np.random.default_rng(926110);draw=rng.integers(0,len(pairnames),(5000,len(pairnames)))
comparisons=[]
def contrast(name,a,b):
 # Each input maps pair -> (numerator, denominator); weighted metrics retain the denominator.
 x=np.array([a.get(p,(0,0)) for p in pairnames],float);y=np.array([b.get(p,(0,0)) for p in pairnames],float)
 q=x[draw].sum(1);z=y[draw].sum(1)
 ok=(q[:,1]>0)&(z[:,1]>0);delta=z[ok,0]/z[ok,1]-q[ok,0]/q[ok,1]
 av=float(x[:,0].sum()/x[:,1].sum());bv=float(y[:,0].sum()/y[:,1].sum())
 comparisons.append(dict(metric=name,baseline=av,candidate=bv,candidate_minus_baseline=bv-av,ci95_low=float(np.quantile(delta,.025)),ci95_high=float(np.quantile(delta,.975)),baseline_denominator=float(x[:,1].sum()),candidate_denominator=float(y[:,1].sum()),pairs=len(pairnames),valid_bootstrap_draws=int(ok.sum())))
def agg(rr,fun):
 z=collections.defaultdict(lambda:[0.,0.])
 for r in rr:
  a,b=fun(r);p=pair(r['episode']);z[p][0]+=a;z[p][1]+=b
 return z
for metric,fun in [('tracking_IDF1',lambda r:(2*int(r['idtp']),2*int(r['idtp'])+int(r['idfp'])+int(r['idfn']))),('tracking_MOTA',lambda r:(int(r['gt'])-int(r['fp'])-int(r['fn'])-int(r['id_switches']),int(r['gt'])))]:
 contrast(metric,agg([r for r in epmet if r['variant']=='classical_raw'],fun),agg([r for r in epmet if r['variant']=='ds_track_a'],fun))
for metric in ['ade','displacement_ade','fde','displacement_fde']:
 contrast('CV-KF_to_HGB_'+metric,agg(future.values(),lambda r:(float(r[metric]),1)),agg([h[k] for k in future],lambda r:(float(r[metric]),1)))
for metric in ['oracle_anchor_ade','oracle_velocity_ade','oracle_both_ade']:
 contrast('CV-KF_ADE_to_'+metric,agg(future.values(),lambda r:(float(r['ade']),1)),agg(future.values(),lambda r:(float(r[metric]),1)))
for metric in ['mean_area_m2','joint_covered']:
 contrast('circle_to_ellipse_'+metric,agg(u['fixed_circle'].values(),lambda r:(float(r[metric]),1)),agg(u['conditioned_propagated_ellipse'].values(),lambda r:(float(r[metric]),1)))
# Original decision truth, not probability, not independent safety outcomes.
risk=[]
for truth in ['truth_actual_disk','truth_target_footprint']:
 for selector in ['nominal','possible_exact','possible_outer']:
  for v,z in u.items():
   rr=[r for r in z.values() if r[truth]!=''];n=len(rr);q=collections.Counter((int(r[truth]),int(r[selector])) for r in rr)
   tp,fn,fp,tn=q[1,1],q[1,0],q[0,1],q[0,0]
   archived=fj['methods'][v][truth+'_'+selector]
   assert dict(n=n,tp=tp,fp=fp,fn=fn,tn=tn)==archived
   risk.append(dict(truth=truth,selector=selector,variant=v,n=n,tp=tp,fp=fp,fn=fn,tn=tn,recall=tp/(tp+fn),precision=tp/(tp+fp),false_positive_rate=fp/(fp+tn)))
  for outmetric,(num,den) in {'recall':(lambda r:int(r[truth]) and int(r[selector]),lambda r:int(r[truth])),'false_positive_rate':(lambda r:not int(r[truth]) and int(r[selector]),lambda r:1-int(r[truth]))}.items():
   contrast(truth+'_'+selector+'_'+outmetric,*[agg([r for r in u[v].values() if r[truth]!=''],lambda r:(num(r),den(r))) for v in ['fixed_circle','conditioned_propagated_ellipse']])
write('decision_tradeoff.csv',risk);write('paired_scenario_contrasts.csv',comparisons)
# Geometry and uncertainty arithmetic independently checked.
assert math.isclose(comparisons[0]['baseline'],dj['variants']['classical_raw']['idf1'])
assert math.isclose(comparisons[0]['candidate'],dj['variants']['ds_track_a']['idf1'])
assert math.isclose(comparisons[2]['baseline'],ej['methods']['cv_kf']['ade'])
assert math.isclose(comparisons[2]['candidate'],ej['methods']['hgb']['ade'])
g=group_rows[0]
fig,ax=plt.subplots(figsize=(9,4.5))
cols=['eligible','raw_detection_matched','ds_track_a_matched','forecast_history_scored','future_supported','uncertainty_scored']
labs=['Eligible actor rows','Raw detection match*','DS-Track-A match*','Motion history scored','Future labels available','Uncertainty scored']
ax.barh(labs[::-1],[g[c] for c in cols[::-1]],color=['#277da1']*6)
for i,c in enumerate(cols[::-1]):ax.text(g[c]+18,i,str(g[c]),va='center')
ax.set_xlim(0,3100);ax.set_xlabel('Original 80-episode CARLA holdout (actor-frame rows)');ax.set_title('Scoring support across stages (*not nested associations)');fig.tight_layout();fig.savefig(O/'actor_support_funnel.png',dpi=180);plt.close(fig)
fig,axs=plt.subplots(1,2,figsize=(10,4.6))
for ax,truth in zip(axs,['truth_actual_disk','truth_target_footprint']):
 for v,marker in [('fixed_circle','o'),('conditioned_propagated_ellipse','s')]:
  rr=[r for r in risk if r['truth']==truth and r['variant']==v];ax.plot([r['false_positive_rate']*100 for r in rr],[r['recall']*100 for r in rr],marker=marker,label=v)
  # Labels only show exact/outer where curves differ; avoid labeling identical points twice.
  for r in rr:
   if v=='conditioned_propagated_ellipse':ax.annotate(r['selector'].replace('possible_',''),(r['false_positive_rate']*100,r['recall']*100),xytext=(3,-12),textcoords='offset points',fontsize=8)
 ax.set_xlabel('False positive rate (%)');ax.set_ylabel('Recall (%)');ax.set_title(truth.replace('truth_','').replace('_',' '));ax.set_ylim(0,110)
axs[0].legend(fontsize=8,loc='lower right');fig.suptitle('Region-intersection decision tradeoff (not collision probability)');fig.tight_layout();fig.savefig(O/'risk_decision_tradeoff.png',dpi=180);plt.close(fig)
write('input_provenance.csv',[dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)) for p in paths])
dump(O/'summary.json',dict(status='PASS_NUMERIC_DESCRIPTIVE_REVIEW_PENDING',episodes=80,pairs=40,paired_bootstrap_draws=5000,funnel=g,contrasts=comparisons,risk=risk,limits='Original accessed holdout, repeated actor-frame observations within scenario pairs, reused CARLA assets; no safety claim. Missing histories/future labels not negative outcomes. Detection and tracker matching are different associations, non-nested. Oracle comparisons are label-only diagnostics. Exact region intersections are not collision probabilities.'))
print(json.dumps(dict(funnel=g,contrasts=comparisons[:11],risk_conditioned=[r for r in risk if r['variant']=='conditioned_propagated_ellipse' and r['selector']!='nominal']),indent=2))
