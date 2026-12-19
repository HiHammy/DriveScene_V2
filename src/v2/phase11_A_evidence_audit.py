"""Phase11A: retrospective paired evidence verification, not new model tuning.
CPU-only. Read immutable Phase3-8 results, do not access unfinished Phase9.
"""
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
from pathlib import Path
import csv,json,hashlib,datetime,collections,math,time
import numpy as np
H=Path('/home/michael')
OUT=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase11_Audit')/'11A'
OUT.mkdir(parents=True,exist_ok=True)
def root(n):return H/f'DriveScene-phase{n}'/'results/v2'
def rows(p):
 with p.open(newline='') as f:return list(csv.DictReader(f))
def read(p):return json.loads(p.read_text())
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def dump(p,x):
 q=p.with_suffix('.tmp');q.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n');q.replace(p)
def csvout(p,a):
 assert a,p
 with p.open('w',newline='') as f:
  keys=list(dict.fromkeys(k for r in a for k in r));w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(a)
def status(stage,**kw):dump(OUT/'status.json',dict(stage=stage,status='RUNNING',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),**kw));print(stage,kw,flush=True)
sources={};contrasts=[];clusters=[];failures=[];parity=[];rng=np.random.default_rng(1102026)
def register(p):
 p=Path(p);assert p.is_file();sources[str(p)]=dict(bytes=p.stat().st_size,sha256=sha(p));return p
def collect(rs,cluster,num,den):
 g=collections.defaultdict(lambda:[0.,0.])
 for r in rs:
  a,b=num(r),den(r)
  if np.isfinite(a) and np.isfinite(b) and b>0:g[cluster(r)][0]+=float(a);g[cluster(r)][1]+=float(b)
 return g
def estimate(a,b):
 if not len(a):return None
 return float(a[:,0].sum()/a[:,1].sum())
def metric(phase,comparison,metric,unit,lower,a,b,scope,source):
 ks=sorted(set(a)&set(b));assert ks,(phase,comparison,metric)
 aa=np.array([a[k] for k in ks]);bb=np.array([b[k] for k in ks]);x=estimate(aa,None);y=estimate(bb,None)
 ix=rng.integers(0,len(ks),(3000,len(ks)))
 sa=aa[ix].sum(1);sb=bb[ix].sum(1)
 delta=sb[:,0]/sb[:,1]-sa[:,0]/sa[:,1]
 lo,hi=np.quantile(delta,[.025,.975]);cid=f'{phase}:{comparison}:{metric}'
 row=dict(id=cid,phase=phase,comparison=comparison,metric=metric,lower_is_better=lower,cluster_unit=unit,clusters=len(ks),baseline_only_clusters=len(set(a)-set(ks)),candidate_only_clusters=len(set(b)-set(ks)),baseline_denominator=float(aa[:,1].sum()),candidate_denominator=float(bb[:,1].sum()),baseline=x,candidate=y,delta=y-x,ci_low=float(lo),ci_high=float(hi),scope=scope,source=str(source))
 contrasts.append(row)
 for k,v,w in zip(ks,aa,bb):clusters.append(dict(id=cid,cluster=k,baseline_num=v[0],baseline_den=v[1],candidate_num=w[0],candidate_den=w[1]))
 return x,y
def fail(phase,kind,scene,frame,actor,value,unit,severity,source,observation,downstream,key='',next_step=''):
 failures.append(dict(phase=phase,failure_type=kind,scene=scene,frame=frame,actor_id=actor,value=value,unit=unit,severity=severity,reference_key=key,source=str(source),observation=observation,possible_downstream_effect=downstream,cause_status='UNVERIFIED unless paired causal comparison explicitly establishes mechanism',next_experiment=next_step))
def check_close(label,a,b,tol=1e-8):
 parity.append(dict(check=label,recalculated=float(a),archived=float(b),absolute_difference=abs(float(a)-float(b)),pass_check=abs(float(a)-float(b))<=tol))
def p3():
 p=root(3)/'phase3_independent_validation';summ=read(register(p/'summary.json'));rs=[]
 for f in sorted((p/'scenes').glob('*.csv')):rs.extend(r for r in rows(register(f)) if r['range']=='all')
 assert len({r['token'] for r in rs})==summ['frames']==5857
 by=lambda v:[r for r in rs if r['variant']==v]
 for a,b in [('point','surface_1'),('surface_1','aligned_carry'),('unaligned_carry','aligned_carry')]:
  assert {r['token'] for r in by(a)}=={r['token'] for r in by(b)}
  for m,n,d,l in [('free_recall','free_tp','reference_free',False),('occupied_recall','occupied_tp','reference_occupied',False),('false_free','false_free_cells','reference_occupied',True),('false_occupied','false_occupied_cells','reference_free',True)]:
   groups=[collect(by(v),lambda r:r['scene'],lambda r:float(r[n]),lambda r:float(r[d])) for v in (a,b)]
   x,y=metric(3,a+' -> '+b,m,'scene',l,*groups,'Matched frames; sparse ground and actor support, unknown excluded. Scene bootstrap descriptive; shared logs possible.',p/'scenes')
   for v,z in ((a,x),(b,y)):check_close(v+' '+m,z,summ['variants'][v]['micro'][m])
 for r in by('surface_1'):
  d=int(float(r['reference_occupied']));n=int(float(r['false_free_cells']))
  if d>=20 and n/d>=.10:fail(3,'false_free_visible_support',r['scene'],r['token'],'',n/d,'fraction','high' if n/d>=.25 else 'medium',p/'scenes'/(r['scene']+'.csv'),f'{n} false-free cells among {d} supported occupied cells','Could hide a supported occupied surface in the BEV; not a measured collision',r['token'],'Review calibrated depth, surface support and FREE veto ablations')
 status('P3_COMPLETE',frames=5857,rows=len(rs))
def p4():
 p=root(4)/'phase4p_audit';rs=rows(register(p/'scene_metrics.csv'));audit=rows(register(p/'verified_test_single.csv'))
 for a,b in [('classical_raw','ds_track_a'),('large_full','large_full_gmc')]:
  by=lambda v:[r for r in rs if r['variant']==v]
  assert {r['scene'] for r in by(a)}=={r['scene'] for r in by(b)}
  for m,n,d,l in [('IDF1',lambda r:2*float(r['idtp']),lambda r:2*float(r['idtp'])+float(r['idfp'])+float(r['idfn']),False),('ID_switches_per_gt',lambda r:float(r['id_switches']),lambda r:float(r['gt']),True),('MOTA_errors_per_gt',lambda r:sum(float(r[k]) for k in ('fp','fn','id_switches')),lambda r:float(r['gt']),True)]:
   gs=[collect(by(v),lambda r:r['scene'],n,d) for v in (a,b)]
   x,y=metric(4,a+' -> '+b,m,'scene',l,*gs,'Identical frozen detector/evaluation scene cohort; bundled tracker variant contrast, not proof of a single mechanism.',p/'scene_metrics.csv')
   if m=='IDF1':
    for v,z in [(a,x),(b,y)]:check_close('phase4 '+v+' IDF1',z,next(float(r['idf1']) for r in audit if r['variant']==v))
 for r in rs:
  if r['variant']=='ds_track_a' and float(r['id_switches'])>0:fail(4,'scene_identity_switch',r['scene'],'','',int(float(r['id_switches'])),'count','high',p/'scene_metrics.csv','Evaluated identity switches in selected tracker','Corrupts actor history; downstream trajectory attribution may change',next_step='Locate exact association event and inspect track recovery')
 for r in rows(register(p/'duplicate_events.csv')):
  fail(4,'cross_view_duplicate_global_id',r['scene'],r['frame'],r['global_id'],len(r['local_ids'].split(';')),'local IDs','high',p/'duplicate_events.csv','Global ID mapped to multiple local IDs in '+r['camera']+' ('+r['variant']+')','Potential duplicate/merged history; not necessarily final selected tracker',r['reference_ids'],'Audit one-to-one cross-view matching')
 status('P4_COMPLETE',scene_rows=len(rs))
def p5():
 p=root(5)/'phase5_final_audit';rs=rows(register(p/'verified_actor_scene_metrics.csv'));gold=rows(register(p/'verified_comparison.csv'))
 rs=[r for r in rs if int(r['gap_frames'])==0]
 for a,b in [('observed_only','ttl_10'),('ttl_10','ttl_20'),('ttl_10','learned_selected')]:
  by=lambda v:[r for r in rs if r['variant']==v]
  assert {r['scene'] for r in by(a)}=={r['scene'] for r in by(b)}
  for m,n,d,l in [('supported_coverage','supported_emitted','supported_projected',False),('annotation_absent_per_observed','annotation_absent_emitted','observed',True),('unanchored_per_observed','unanchored_hypotheses','observed',True)]:
   gs=[collect(by(v),lambda r:r['log'],lambda r:float(r[n]),lambda r:float(r[d])) for v in (a,b)]
   x,y=metric(5,a+' -> '+b,m,'log',l,*gs,'Natural gaps, identical selected scene cohort; annotation absent/unanchored are reference statuses, not established ghost-object rate.',p/'verified_actor_scene_metrics.csv')
   if m=='supported_coverage':
    for v,z in ((a,x),(b,y)):check_close('phase5 '+v+' coverage',z,next(float(r['supported_coverage']) for r in gold if r['variant']==v and int(r['gap_frames'])==0))
 for r in rs:
  if r['variant']=='learned_selected' and int(r['annotation_absent_emitted'])>0:
   fail(5,'annotation_absent_hypothesis',r['scene'],'','',int(r['annotation_absent_emitted']),'count','medium',p/'verified_actor_scene_metrics.csv','Emitted hypotheses with annotation absent; not definitive false persistence','May retain an actor after departure; inspect actual visibility and annotation',next_step='Check visibility, coverage and expiry tradeoff')
 status('P5_COMPLETE',scene_rows=len(rs))
def p6():
 p=root(6)/'phase6_geometry_test'/'predictions.csv';rs=rows(register(p));by={}
 for r in rs:
  if r['reference_valid']=='1' and r['vector_error_mps'] and r['closing_error_mps']:
   by.setdefault(r['method'],{})[(r['scene'],r['frame'],r['id'])]=r
 for a,b in [('zero','hgb_l1'),('cv_kf','hgb_l1')]:
  assert set(by[a])==set(by[b]);keys=sorted(by[a])
  for m in ('vector_error_mps','closing_error_mps'):
   gs=[collect([by[v][k] for k in keys],lambda r:r['log'],lambda r:float(r[m]),lambda r:1.) for v in (a,b)]
   metric(6,a+' -> '+b,m,'log',True,*gs,'Same valid actor-window keys and pose-derived reference; no inferred cross-phase identity.',p)
 for k,r in by['hgb_l1'].items():
  v=float(r['vector_error_mps']);c=float(r['closing_error_mps'])
  if v>=3 or c>=2:fail(6,'velocity_or_closing_error',r['scene'],r['frame'],r['id'],max(v,c),'m/s','high' if v>=5 or c>=4 else 'medium',p,f'vector error {v:.3f}, closing error {c:.3f} m/s','May displace future path or bias TTC estimate',next_step='Compare stationary/moving subgroup, depth and ego-motion compensation')
 status('P6_COMPLETE',matched_windows=len(by['hgb_l1']))
def p7():
 p=root(7)/'phase67_scaling_confirmation';data=root(7)/'phase67_scaling_data_test'
 ir=rows(register(data/'trajectory_index.csv'));rs=rows(register(p/'trajectory_metrics.csv'))
 with np.load(register(data/'trajectory.npz'),allow_pickle=False) as z:
  ref=z['reference'];anchor=z['anchor'];ra=z['reference_anchor']
 with np.load(register(p/'predictions.npz'),allow_pickle=False) as z:pred={n:z[n] for n in ('cv_kf','cv_hgb','lstm')}
 valid=np.array([r['reference_valid']=='1' for r in ir]);assert len(ir)==len(ref) and valid.sum()==3370
 assert np.isfinite(ref[valid]).all()
 errs={n:np.linalg.norm(v-ref,axis=2) for n,v in pred.items()}
 disp={n:np.linalg.norm(v-anchor[:,None,:]-(ref-ra[:,None,:]),axis=2) for n,v in pred.items()}
 for a,b in [('cv_kf','cv_hgb'),('lstm','cv_hgb')]:
  for h in (2,4,6):
   for name,ar in [('absolute_ade_m',errs),('displacement_ade_m',disp)]:
    val={n:ar[n][:,:h].mean(1) for n in (a,b)}
    g=[collect([(r,val[n][i]) for i,r in enumerate(ir) if valid[i]],lambda t:t[0]['log'],lambda t:float(t[1]),lambda t:1.) for n in (a,b)]
    x,y=metric(7,a+' -> '+b,name+'_'+str(h/2)+'s','log',True,*g,'Matched 194-training expansion confirmation cohort; raw saved world-coordinate predictions and reference centers. Absolute error includes anchor error; displacement removes initial offset.',p/'predictions.npz')
    for n,v in [(a,x),(b,y)]:check_close('phase7 '+n+' '+name+' '+str(h/2),v,next(float(r[name]) for r in rs if r['method']==n and float(r['horizon_s'])==h/2 and r['group']=='all'))
 for i,r in enumerate(ir):
  if not valid[i]:continue
  a=float(errs['cv_hgb'][i].mean());d=float(disp['cv_hgb'][i].mean())
  if a>=5 or d>=3:
   fail(7,'trajectory_anchor_or_motion_error',r['scene'],r['frame'],r['id'],a,'m ADE','high' if a>=10 or d>=5 else 'medium',p/'predictions.npz',f'3s absolute ADE {a:.3f}m; displacement ADE {d:.3f}m; array row {i}','Forecast may be spatially misplaced; large anchor contribution is diagnostic, not proved cause',r['sample_token']+'/'+r['reference_id'],'Compare anchor and velocity errors on this exact sample')
 status('P7_COMPLETE',matched_windows=int(valid.sum()))
def p8():
 p=root(8)/'phase8_G';a=rows(register(p/'fixed_circle_rows.csv'));b=rows(register(p/'conditioned_propagated_ellipse_rows.csv'));gold=rows(register(p/'8G_future_coverage.csv'))
 def key(r):return (r['scene'],r['frame'],r['id'],r['reference_id'],r['sample_token'])
 aa={key(r):r for r in a if r['covered'] and r['reference_valid']=='1'};bb={key(r):r for r in b if r['covered'] and r['reference_valid']=='1'};assert set(aa)==set(bb) and len(aa)>0
 for m in ('covered','mean_area_m2'):
  gs=[collect([q[k] for k in sorted(aa)],lambda r:r['log'],lambda r:float(r[m]),lambda r:1.) for q in (aa,bb)]
  x,y=metric(8,'fixed_circle -> conditioned_propagated_ellipse',m,'log',m!='covered',*gs,'Matched reference-valid actor windows; joint coverage and region size are different objectives. Conditioned bundle is a comparative design, not a single-variable ablation.',p)
  col='joint_coverage' if m=='covered' else 'mean_area_m2'
  for v,z in [('fixed_circle',x),('conditioned_propagated_ellipse',y)]:
   matches=[r for r in gold if r['method']==v and float(r['nominal'])==.9 and r['group_kind']=='all' and r['group']=='all']
   if matches:check_close('phase8 '+v+' '+m,z,float(matches[0][col]))
 for r in bb.values():
  if float(r['covered'])==0:fail(8,'trajectory_region_miss',r['scene'],r['frame'],r['id'],float(r['mean_area_m2']),'m2 region area','high',p/'conditioned_propagated_ellipse_rows.csv','Entire reference trajectory does not lie inside predicted joint region','Uncertainty may be overconfident; proxy conflict decisions require cautious interpretation',r['sample_token']+'/'+r['reference_id'],'Review residual distributions by log, range and motion')
 status('P8_COMPLETE',matched_windows=len(bb))
def main():
 started=time.monotonic()
 for f in (p3,p4,p5,p6,p7,p8):f()
 csvout(OUT/'paired_ablation_metrics.csv',contrasts);csvout(OUT/'paired_cluster_inputs.csv',clusters);csvout(OUT/'failure_database.csv',failures);csvout(OUT/'numeric_parity_checks.csv',parity)
 csvout(OUT/'input_provenance.csv',[dict(path=k,**v) for k,v in sources.items()])
 counts=collections.Counter((r['phase'],r['failure_type'],r['severity']) for r in failures)
 csvout(OUT/'failure_counts.csv',[dict(phase=k[0],failure_type=k[1],severity=k[2],count=v) for k,v in sorted(counts.items())])
 bad=[r for r in parity if not r['pass_check']]
 dump(OUT/'summary.json',dict(status='PASS_EXECUTION_REVIEW_PENDING' if not bad else 'NUMERICAL_DISCREPANCIES_REVIEW_REQUIRED',elapsed_s=time.monotonic()-started,contrasts=len(contrasts),failure_records=len(failures),source_files=len(sources),parity_checks=len(parity),failed_parity_checks=bad,scope='Phase 11A retrospective evidence only; preliminary Phase3-8. No training, tuning, new inference, fresh Phase9 access, or phase10 footage. Metrics pooled over matching evaluation clusters, 3000 cluster bootstrap draws descriptive and not independent-frame intervals. Multiple comparisons exploratory; no significance-based promotion. No causal attribution from file joins; thresholds used for prioritization, not safety or performance certification. Phase1/2 provenance, Phase9/10 integration and final visual review outstanding.'))
 import matplotlib
 matplotlib.use('Agg')
 import matplotlib.pyplot as plt
 # Separate units and subsystem tests; never combine them into a meaningless single global score.
 for phase in range(3,9):
  rr=[r for r in contrasts if r['phase']==phase]
  fig,axs=plt.subplots(len(rr),1,figsize=(9,max(3,len(rr)*.7)),squeeze=False)
  for ax,r in zip(axs[:,0],rr):
   d=r['delta'];lo=r['ci_low'];hi=r['ci_high'];ax.errorbar(d,0,xerr=[[max(0,d-lo)],[max(0,hi-d)]],fmt='o',color='#15803d' if (d<0)==r['lower_is_better'] else '#b45309');ax.axvline(0,color='gray',linewidth=1);ax.set_yticks([]);ax.set_xlabel(r['comparison']+' | '+r['metric'],fontsize=7);ax.tick_params(axis='x',labelsize=7)
  fig.suptitle(f'Phase {phase}: paired candidate minus baseline (cluster bootstrap, native metric units)');fig.tight_layout();fig.savefig(OUT/f'phase{phase}_paired_contrasts.png',dpi=160);plt.close(fig)
 dump(OUT/'status.json',dict(stage='11A',status=read(OUT/'summary.json')['status'],contrasts=len(contrasts),failure_records=len(failures),parity_checks=len(parity),failed=len(bad)))
 print('FINISHED',read(OUT/'summary.json'),flush=True)
if __name__=='__main__':main()
