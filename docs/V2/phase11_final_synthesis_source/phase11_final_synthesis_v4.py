"""Phase 11 synthesis: frozen archive reconciliation, no new model training or tuning."""
from pathlib import Path
import csv,json,hashlib,collections,math,time,os
import pandas as pd
import numpy as np
ROOT=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase11_Audit')
P10=ROOT.parent/'DriveScene_Phase10_Footage'
REPO=Path('/home/michael/DriveScene-phase10')
DOC=REPO/'docs/V2'
OUT=ROOT/'Final_Synthesis_20261218_v4'
OUT.mkdir(exist_ok=False)
T=time.monotonic()
def dump(name,x):
    (OUT/name).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n',encoding='utf-8')
def status(s,**kw):
    x={'stage':s,'elapsed_s':round(time.monotonic()-T,1),**kw}
    dump('progress.json',x);print(x,flush=True)
def read(p):
    return pd.read_csv(p,keep_default_na=False)
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    return h.hexdigest()
def csvout(name,data):
    pd.DataFrame(data).to_csv(OUT/name,index=False)
def assert_true(x,msg):
    if not x:raise AssertionError(msg)
def checkclose(x,y,label,atol=1e-8):
    assert_true(np.isclose(float(x),float(y),atol=atol,rtol=1e-9),f'{label}: {x} != {y}')
sources={}
def source(p):
    p=Path(p);assert_true(p.is_file(),str(p))
    if str(p) not in sources:sources[str(p)]={'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)}
    return str(p)
def loadcsv(p):
    source(p);return read(p)
def loadjson(p):
    source(p);return json.loads(p.read_text())
# 11A: inventory existing artifacts and recheck expected hashes; preserve multiple provenance origins.
status('11A_START_INVENTORY')
provs=[ROOT/x/'input_provenance.csv' for x in ('11A','11B_early_phases','phase9_integration','swarm_failure_review','swarm_propagation','swarm_original_carla')]
checks=[]
for p in provs:
    for r in loadcsv(p).to_dict('records'):
        checks.append({'archive':p.parent.name,'path':r['path'],'expected':r['sha256'],'expected_bytes':int(r['bytes']),'type':'prior_source_hash'})
cl=P10/'Phase10_FinalClosure_20261218'
receipt=loadjson(cl/'aggregate_closure_receipt.json')
p10checks=loadcsv(cl/'final_integrity_checks.csv')
assert len(p10checks)==receipt['verified_checks']==416
assert sources[str(cl/'final_integrity_checks.csv')]['sha256']==receipt['checks_csv_sha']
for r in p10checks.to_dict('records'):
    checks.append({'archive':'phase10_'+r['group'],'path':str(P10/r['file']),'expected':r['expected'],'expected_bytes':None,'type':'prior_snapshot' if 'snapshot' in r['group'] else 'prior_source_hash'})
status('11A_REHASHING',entries=len(checks),unique_paths=len(set(q['path'] for q in checks)))
cache={}
for i,q in enumerate(checks,1):
    p=Path(q['path'])
    if p.is_file():
        if str(p) not in cache:
            before=p.stat()
            digest=sha(p);after=p.stat()
            cache[str(p)]=(digest,after.st_size,before.st_size==after.st_size and before.st_mtime_ns==after.st_mtime_ns)
        dig,n,stable=cache[str(p)]
        q.update(actual=dig,actual_bytes=n,status='PASS' if dig==q['expected'] and (q['expected_bytes'] is None or n==q['expected_bytes']) and stable else 'MISMATCH')
    else:q.update(actual='',actual_bytes='',status='MISSING')
    if i%100==0:status('11A_REHASHING',checked=i,total=len(checks))
csvout('historical_hash_rechecks.csv',checks)
bad=[q for q in checks if q['status']!='PASS']
summary={'provenance_entries':len(checks),'unique_files':len(cache),'unique_bytes':sum(v[1] for v in cache.values()),'status_counts':dict(collections.Counter(q['status'] for q in checks)),'phase10_rows':len(p10checks),'phase10_snapshot_rows':int(p10checks.group.str.contains('snapshot').sum()),'scope':'Current hashes compared against archived provenance, not new accuracy certification; duplicated references not independent files. Sources outside these selected manifests are not exhaustively rehashed.'}
dump('11A_integrity_summary.json',summary)
status('11A_HASH_CHECK_DONE',**summary)
# Inventory logs and numerical records used by audit; not every video or dataset.
inv=[]
for ph in range(1,11):
    p=DOC/f'phase{ph}_project_log.md'
    if p.is_file():
        source(p);inv.append({'phase':ph,'artifact_kind':'project_log','path':str(p),'bytes':p.stat().st_size,'sha256':sources[str(p)]['sha256'],'scope':'historical narrative; numerical claims reconciled separately'})
for directory,phase in [(ROOT/'11A','3-8'),(ROOT/'11B_early_phases','1-2'),(ROOT/'phase9_integration','9'),(ROOT/'swarm_propagation','7-8'),(ROOT/'swarm_failure_review','3-8'),(ROOT/'swarm_original_carla','9'),(ROOT/'swarm_benchmark','7'),(ROOT/'swarm_reproduction','6-7')]:
    for p in sorted(directory.glob('*')):
        if p.is_file() and p.suffix in ('.csv','.json','.md','.py'):
            inv.append({'phase':phase,'artifact_kind':'prior_analysis','path':str(p),'bytes':p.stat().st_size,'sha256':source(p) and sources[str(p)]['sha256'],'scope':'retained preliminary evidence, see original method scope'})
for p in sorted(P10.glob('Phase10_*/result.json')):
    source(p);inv.append({'phase':10,'artifact_kind':'experiment_receipt','path':str(p),'bytes':p.stat().st_size,'sha256':sources[str(p)]['sha256'],'scope':'original run receipt; executed status not promotion'})
p=DOC/'phase9_review_evidence/uncertainty_coverage_all_cohorts_summary.csv'
source(p);inv.append({'phase':9,'artifact_kind':'corrected_coverage','path':str(p),'bytes':p.stat().st_size,'sha256':sources[str(p)]['sha256'],'scope':'supersedes archived Phase9 double-scaled coverage; do not reuse old values'})
csvout('experiment_artifact_inventory.csv',inv)
# Do not claim scientific closure if any source references changed; still produce an explicitly blocked diagnostic.
if bad:
    dump('11A_blocked_sources.json',bad)
    status('11A_BLOCKED_HASH_DISCREPANCIES',mismatches=len(bad))
    raise SystemExit(2)
# 11B: normalize comparisons while preserving units, scope, reference denominator, and historical provenance.
rows=[]
def add(phase,cohort,control,candidate,metric,unit,base,cand,lo,den0,den1,cluster,ncluster,src,scope,ci0=None,ci1=None,kind='controlled_contrast',notes=''):
    base=float(base);cand=float(cand)
    assert np.isfinite(base) and np.isfinite(cand)
    d=cand-base
    if lo is None: direction='diagnostic_only'
    elif abs(d)<1e-12:direction='equal'
    else:direction='favorable_metric_only' if ((d<0)==lo) else 'unfavorable_metric_only'
    rows.append(dict(phase=phase,cohort=cohort,kind=kind,baseline=control,candidate=candidate,metric=metric,unit=unit,baseline_value=base,candidate_value=cand,delta_candidate_minus_baseline=d,lower_is_better=lo,baseline_denominator=den0,candidate_denominator=den1,cluster_unit=cluster,clusters=ncluster,ci_low=ci0,ci_high=ci1,direction=direction,scope=scope,interpretation=notes,source=str(src)))
early=ROOT/'11B_early_phases'
e2=loadjson(early/'phase2_summary.json')
for b in e2['bin_results']:
    for metric,unit,lo in [('mae_m','m',True),('delta1','fraction',False)]:
        add(2,f"frozen holdout {b['min_depth_m']}-{b['max_depth_m']} m",'raw','adapted',metric,unit,b['raw_'+metric],b['adapted_'+metric],lo,b['count'],b['count'],'scene',2,early/'phase2_summary.json','81 frames; 2 old nuScenes mini scenes; projected LiDAR points correlated; no interval')
for m,k,lo,u in [('mae','mae',True,'m'),('delta1','delta1',False,'fraction')]:
    add(2,'frozen holdout all depth bins','raw','adapted',m,u,e2['raw_'+k],e2['adapted_'+k],lo,212778,212778,'scene',2,early/'phase2_summary.json','Point-weighted; aggregate archive; no raw independent point error arrays')
for m in e2['development'][1:]:
    base=e2['development'][0]
    for metric,unit,lo in [('mae_m','m',True),('rmse_m','m',True),('delta1','fraction',False)]:
        add(2,'internal development calibration',base['method'],m['method'],metric,unit,base[metric],m[metric],lo,base['count'],m['count'],'not recorded','',early/'phase2_summary.json','Internal development only; not pooled with holdout')
prior=ROOT/'11A/paired_ablation_metrics.csv'
old=loadcsv(prior)
assert len(old)==45
for r in old.to_dict('records'):
    control,candidate=r['comparison'].split(' -> ',1)
    metric=r['metric'];u='m²' if 'area_m2' in metric else 'm/s' if 'mps' in metric else 'm' if '_m_' in metric else 'fraction_or_rate'
    lo=str(r['lower_is_better']).lower()=='true'
    checkclose(r['candidate']-r['baseline'],r['delta'],r['id'])
    add(int(r['phase']),r['scope'],control,candidate,metric,u,r['baseline'],r['candidate'],lo,r['baseline_denominator'],r['candidate_denominator'],r['cluster_unit'],r['clusters'],prior,r['scope'],r['ci_low'],r['ci_high'],notes='Exploratory paired cluster bootstrap; no multiplicity adjustment or promotion inferred.')
carla=ROOT/'swarm_original_carla/paired_scenario_contrasts.csv'
for r in loadcsv(carla).to_dict('records'):
    # Old coverage fields are superseded. Other paired contrasts preserved with original labels.
    m=r['metric']
    if any(x in m.lower() for x in ['coverage','covered','joint','point_coverage']):continue
    if m.startswith('tracking_'): control,candidate,unit,lo='classical_raw','DS-Track-A','fraction',False
    elif m.startswith('CV-KF_to_HGB'): control,candidate,unit,lo='CV-KF','HGB','m',True
    elif 'to_oracle_' in m: control,candidate,unit,lo='CV-KF',m.split('to_')[1].removesuffix('_ade'),'m',True
    elif m.startswith('circle_to_ellipse'): control,candidate,unit,lo='fixed_circle','conditioned_propagated_ellipse','m²',True
    elif m.startswith('truth_'): control,candidate,unit,lo='fixed_circle','conditioned_propagated_ellipse','fraction',m.endswith('false_positive_rate')
    else: raise ValueError(m)
    add(9,'original CARLA 40 pairs',control,candidate,m,unit,r['baseline'],r['candidate'],lo,r['baseline_denominator'],r['candidate_denominator'],'scenario_pair',r['pairs'],carla,'Original holdout; controls per archived protocol; corrected coverage handled separately. Oracle rows diagnostic only.',r['ci95_low'],r['ci95_high'],kind='historical_metric_contrast',notes='Region flags not collision probabilities; paired bootstrap exploratory.')
p9=ROOT/'phase9_integration'
g=loadcsv(p9/'geometry_all_and_supported.csv')
for (cohort,family,metric),d in g.groupby(['cohort','family','metric']):
    z=d.set_index('variant')
    if not {'original','adapted'}<=set(z.index):continue
    assert z.index.is_unique
    a,b=z.loc['original'],z.loc['adapted']
    lo=True if any(s in metric for s in ['mae','rmse','false_free','false_occupied','error']) else False if 'recall' in metric else None
    add(9,f'fresh CARLA {cohort} {family}','original','adapted',metric,'m' if '_m' in metric else 'fraction',a.value,b.value,lo,a.denominator,b.denominator,'episode',a.episodes,p9/'geometry_all_and_supported.csv','Matched pre-frozen original/adapted RGB cohort; supported-pair sensitivity separate; no CI here')
guard=loadcsv(p9/'guard_metric_parity.csv').set_index('variant')
for j,r in guard.iterrows():
    if j=='none':continue
    for m in ['free_recall','false_free','occupied_recall']:
        add(9,'fresh adapted geometry guard','none',j,m,'fraction',guard.loc['none',m],r[m],m=='false_free',None,None,'episode',80,p9/'guard_metric_parity.csv','Guard only withdraws FREE to UNKNOWN; all frozen candidate gates missed; no post hoc selection')
stress=loadcsv(p9/'stress_all_method_ade_checks.csv')
for r in stress.to_dict('records'):
    add(9,f"fresh {r['variant']} {r['family']} {r['method']}",'nominal',r['condition'],r['metric'],'m',r['baseline_matched_mean'],r['stress_matched_mean'],True,r['metric_matched_rows'],r['metric_matched_rows'],'matched row','',p9/'stress_all_method_ade_checks.csv',f"Surviving windows only; history retained {r['intersection_rows']}/{r['baseline_rows']}; not effect on missing rows",notes='Attrition reported separately; no IID window inference.')
corrected=DOC/'phase9_review_evidence/uncertainty_coverage_all_cohorts_summary.csv'
cov=loadcsv(corrected)
for r in cov.to_dict('records'):
    add(9,r['cohort'],'historical wrong threshold','correct unit membership',r['method']+' joint coverage','fraction',r['archived_joint'],r['ellipse_joint'],None,r['windows'],r['windows'],'window','',corrected,'Evaluator correction, NOT model improvement. Archived scores superseded; area/risk flags independently reconciled.',kind='measurement_correction')
for cohort,d in cov.groupby('cohort'):
    z=d.set_index('method')
    if {'fixed_circle','conditioned_propagated_ellipse'}<=set(z.index):
        a,b=z.loc['fixed_circle'],z.loc['conditioned_propagated_ellipse']
        assert a.windows==b.windows
        add(9,cohort,'fixed_circle','conditioned_propagated_ellipse','corrected_joint_coverage','fraction',a.ellipse_joint,b.ellipse_joint,False,a.windows,b.windows,'window','',corrected,'Correct region membership, matched support; coverage alone not sharpness or calibration')
A=P10/'Phase10_Closure_ReferenceValidation_v1'
B=P10/'Phase10_Closure_Forecast_v2'
BT=P10/'Phase10_Closure_Forecast_TeslaCoordinate_v2'
C=P10/'Phase10_Closure_AdaptiveCadence_v1'
ar=loadcsv(A/'summary.csv')
ar=ar[(ar.cohort=='common_unobserved_odd')&(ar.group_type=='aggregate')].set_index('arm')
for j,r in ar.iterrows():
    add(10,'historical nuScenes common unobserved odd frames',j+' projected-reference recall',j+' dense detector agreement','proxy_minus_reference','percentage points',r.gt_recall_pct,r.proxy_agreement_pct,None,r['gt'],r['dense'],'log',7,A/'summary.csv','Different target populations; contrast descriptive, not an estimator bias or causal ablation.',kind='reference_diagnostic')
    if j=='D2_age2':continue
    for metric,den in [('gt_recall_pct','gt'),('proxy_agreement_pct','dense'),('dual_miss_gt_pct','gt')]:
        a=ar.loc['D2_age2']
        add(10,'historical nuScenes common unobserved odd frames','D2_age2',j,metric,'percentage points',a[metric],r[metric],metric=='dual_miss_gt_pct',a[den],r[den],'log',7,A/'summary.csv','Matched frame/reference population; projected official boxes vs separate detector proxy; no Tesla validation')
for r in loadcsv(B/'paired_log_bootstrap.csv').to_dict('records'):
    checkclose(r['mean_candidate_m']-r['mean_baseline_m'],r['mean_delta_m'],'P10 metric forecast delta')
    add(10,r['partition']+' 3 s metric forecast',r['baseline'],r['candidate'],r['metric'],'m',r['mean_baseline_m'],r['mean_candidate_m'],True,r['n'],r['n'],'log',r['logs'],B/'paired_log_bootstrap.csv','Reference-supported nuScenes temporal prediction; historical confirmation not a newly independent dataset',r['p025_delta_m'],r['p975_delta_m'])
ts=loadcsv(BT/'summary.csv');ts=ts[ts.group=='ALL'].set_index('method')
for r in loadcsv(BT/'paired_deltas.csv').to_dict('records'):
    a,b=ts.loc[r['baseline']],ts.loc[r['candidate']]
    checkclose(b.mean_FDE_px-a.mean_FDE_px,r['mean_delta_px'],'Tesla paired delta')
    add(10,'Tesla coordinate diagnostic same anchors',r['baseline'],r['candidate'],'mean_FDE_px','px',a.mean_FDE_px,b.mean_FDE_px,True,r['anchors'],r['anchors'],'clip',r['clips'],BT/'paired_deltas.csv',r['scope'],notes='No independent target truth or calibrated metric motion.')
ps=loadcsv(C/'proxy_summary.csv');tt=loadcsv(C/'timing_summary.csv').set_index('arm')
for group,d in ps.groupby('scope'):
    base=d.set_index('arm').loc['D8']
    for j,r in d.set_index('arm').iterrows():
        if j=='D8':continue
        for metric,den,lo in [('agreement_pct','references',False),('measurement_frames','frames',True),('all_arm_common_mean_px','all_arm_common_count',True)]:
            unit='percentage points' if 'pct' in metric else 'px' if 'px' in metric else 'calls'
            add(10,'Tesla cadence '+group,'D8',j,metric,unit,base[metric],r[metric],lo,base[den],r[den],'clip',r.clips,C/'proxy_summary.csv','Matched frame support; common-center error only conditional on successful matching; dense detector proxy, not GT')
for j,r in tt.iterrows():
    if j=='D8':continue
    a=tt.loc['D8']
    add(10,'Tesla scoped measured timing separate cohort','D8',j,'mean_latency_ms','ms',a.mean_latency_ms,r.mean_latency_ms,True,a.timed_samples,r.timed_samples,'clip/repeat',4,C/'timing_summary.csv','4 deterministic clips, two repeated 48-sample runs each; timed RTX 2080 SUPER CPU+GPU subset, not end-to-end')
csvout('master_ablation_matrix.csv',rows)
status('11B_MATRIX_BUILT',rows=len(rows),old_contrasts=len(old))
# 11C: targeted fresh analysis of retained ledgers, not inference. Cross-reference unique support.
af=loadcsv(A/'frame_metrics.csv'); af=af[af.frame%2==1].copy()
assert len(af)==4608
keys=['scene','log','frame']
assert not af.duplicated(keys+['arm']).any()
for col in ['gt','dense']:
    assert af.groupby(keys)[col].nunique().max()==1
counts=['gt','dense','gt_tp','proxy_tp','gt_direct_dense_tp','both_gt_miss','both_gt_hit','only_track_gt_hit','only_dense_gt_hit']
agg=af.groupby(['arm','log'])[counts].sum().reset_index()
logs=sorted(agg.log.unique()); assert len(logs)==7
def metric_row(v):
    return {'gt_recall_pct':100*v['gt_tp']/v['gt'],'proxy_agreement_pct':100*v['proxy_tp']/v['dense'],'proxy_minus_reference_pp':100*(v['proxy_tp']/v['dense']-v['gt_tp']/v['gt']),'dual_miss_pct':100*v['both_gt_miss']/v['gt'],'dense_reference_recall_pct':100*v['gt_direct_dense_tp']/v['gt']}
logrows=[];loo=[]
for arm,d in agg.groupby('arm'):
    allv=d[counts].sum();assert len(d)==7
    for k,v in metric_row(allv).items():
        archkey={'proxy_minus_reference_pp':None,'dual_miss_pct':'dual_miss_gt_pct','dense_reference_recall_pct':'dense_gt_recall_pct'}.get(k,k)
        if archkey:checkclose(v,ar.loc[arm,archkey],arm+' '+k)
    for r in d.itertuples(index=False):
        logrows.append({'arm':arm,'log':r.log,**{c:getattr(r,c) for c in counts},**metric_row(r._asdict())})
    for idx,r in d.iterrows():
        v=allv-r[counts].astype(float)
        loo.append({'arm':arm,'excluded_log':r.log,'gt':int(v['gt']),'dense':int(v['dense']),**metric_row(v)})
csvout('measurement_truth_per_log.csv',logrows);csvout('measurement_truth_leave_one_log_out.csv',loo)
rng=np.random.default_rng(20261218); draws=rng.integers(0,len(logs),size=(10000,len(logs)))
boot=[]
for arm,d in agg.groupby('arm'):
    z=d.set_index('log').loc[logs]
    sampled=z[counts].to_numpy()[draws].sum(axis=1);idx={k:i for i,k in enumerate(counts)}
    truth=100*sampled[:,idx['gt_tp']]/sampled[:,idx['gt']]
    proxy=100*sampled[:,idx['proxy_tp']]/sampled[:,idx['dense']]
    both=100*sampled[:,idx['both_gt_miss']]/sampled[:,idx['gt']]
    for m,v in [('gt_recall_pct',truth),('proxy_agreement_pct',proxy),('proxy_minus_reference_pp',proxy-truth),('dual_miss_pct',both)]:
        boot.append({'arm':arm,'metric':m,'p025':float(np.quantile(v,.025)),'p975':float(np.quantile(v,.975)),'draws':10000,'logs':7,'scope':'Exploratory paired log bootstrap; historically used cohort, not proof of generalization; proxy/reference denominators differ'})
csvout('measurement_truth_log_bootstrap.csv',boot)
# Exact per-window geometry error identity, compare absolute versus displacement and locate cancellation.
tr=loadcsv(ROOT/'swarm_propagation/trajectory_window_errors.csv')
res=tr.absolute_sq_m2-(tr.anchor_sq_m2+tr.displacement_sq_m2+tr.cross_m2)
assert np.max(np.abs(res))<1e-5
prop=[]
for (coh,method),d in tr.groupby(['cohort','method']):
    prop.append({'cohort':coh,'method':method,'rows':len(d),'logs':d.log.nunique(),'mean_anchor_sq_m2':d.anchor_sq_m2.mean(),'mean_disp_sq_m2':d.displacement_sq_m2.mean(),'mean_cross_m2':d.cross_m2.mean(),'mean_absolute_sq_m2':d.absolute_sq_m2.mean(),'cross_negative_fraction':(d.cross_m2<0).mean(),'oracle_anchor_worsened_fraction':(d.oracle_anchor_change_ade_m>0).mean(),'absolute_ade_m':d.absolute_ade_m.mean(),'displacement_ade_m':d.displacement_ade_m.mean(),'scope':'Exact vector identity on frozen metric observations; oracle diagnosis nondeployable, not upstream causal isolation'})
csvout('trajectory_error_reconciliation.csv',prop)
# Phase10 metric baseline relative sensitivity to individual logs (no new fit).
hist=loadcsv(B/'historical_confirmation_anchor_metrics.csv')
assert len(hist)==3370 and hist.log.nunique()==7
mrows=[]
for comparator in ['old_gated_kf','prior_cv_hgb','prior_lstm','hold','kf']:
    for metric,suffix in [('disp_FDE','disp_FDE_m'),('disp_ADE','disp_ADE_m'),('abs_FDE','abs_FDE_m')]:
        base=comparator+'_3s_'+suffix; cand='robust_gate_3s_'+suffix
        for outlog in ['ALL']+sorted(hist.log.unique()):
            d=hist if outlog=='ALL' else hist[hist.log!=outlog]
            mrows.append({'comparator':comparator,'metric':metric,'excluded_log':outlog,'anchors':len(d),'logs':d.log.nunique(),'baseline':d[base].mean(),'candidate':d[cand].mean(),'delta':(d[cand]-d[base]).mean(),'scope':'Historical reference-supported 3s forecast; descriptive leave-one-log-out, no new training'})
csvout('metric_forecast_leave_one_log_out.csv',mrows)
ta=loadcsv(BT/'matched_anchor_metrics.csv')
assert len(ta)==15941 and ta['clip'].nunique()==63 and not ta.duplicated(['clip','anchor_idx','anchor_det']).any()
tb='M8_raw_robust_1s_FDE_px';tc='M8_coordinate_robust_1s_FDE_px'
clip=ta.assign(delta=ta[tc]-ta[tb]).groupby(['group','clip']).agg(anchors=('delta','size'),baseline=(tb,'mean'),candidate=(tc,'mean'),delta=('delta','mean')).reset_index()
assert (clip.delta>0).sum()==54
checkclose(ta[tb].mean(),ts.loc['M8_raw_robust_1s','mean_FDE_px'],'raw')
checkclose(ta[tc].mean(),ts.loc['M8_coordinate_robust_1s','mean_FDE_px'],'coordinate')
clip.to_csv(OUT/'tesla_forecast_per_clip_reconciled.csv',index=False)
sensitivity=[]
for group in ['ALL']+sorted(clip.group.unique()):
    z=clip if group=='ALL' else clip[clip.group==group]
    assert len(z)
    sensitivity.append({'group':group,'clips':len(z),'anchors':int(z.anchors.sum()),'pooled_delta_px':np.average(z.delta,weights=z.anchors),'equal_clip_delta_px':z.delta.mean(),'clips_candidate_worse':int((z.delta>0).sum()),'scope':'Provisional chronology group; not independent drive or ground truth'})
for clipid in clip['clip']:
    z=clip[clip['clip']!=clipid]
    sensitivity.append({'group':'exclude '+clipid,'clips':len(z),'anchors':int(z.anchors.sum()),'pooled_delta_px':np.average(z.delta,weights=z.anchors),'equal_clip_delta_px':z.delta.mean(),'clips_candidate_worse':int((z.delta>0).sum()),'scope':'Leave-one-clip-out descriptive; no independent-drive inference'})
csvout('tesla_forecast_weight_sensitivity.csv',sensitivity)
# C cadence quality and timing separately, no conflation of timing with quality samples.
pc=loadcsv(C/'proxy_per_clip.csv');pc=pc[pc.group.isin(['candidate_drive_02','candidate_drive_03'])]
assert pc['clip'].nunique()==65 and len(pc)==260
for col in ['references','matched','reference_agreement_pct','measurement_frames']:
    pc[col]=pd.to_numeric(pc[col],errors='coerce')
assert not pc[['references','matched','measurement_frames']].isna().any().any()
assert pc.loc[pc.references>0,'reference_agreement_pct'].notna().all()
a=pc[pc.arm=='D8'].set_index('clip')
qrows=[]
for j in ['D6','D4','A4to8']:
    b=pc[pc.arm==j].set_index('clip').loc[a.index]
    assert (a.references==b.references).all()
    for ix in a.index:
        qrows.append({'clip':ix,'group':a.loc[ix,'group'],'arm':j,'references':a.loc[ix,'references'],'baseline_matched':a.loc[ix,'matched'],'candidate_matched':b.loc[ix,'matched'],'loss_pp':a.loc[ix,'reference_agreement_pct']-b.loc[ix,'reference_agreement_pct'],'measurement_calls_saved':a.loc[ix,'measurement_frames']-b.loc[ix,'measurement_frames']})
q=pd.DataFrame(qrows);q.to_csv(OUT/'cadence_paired_clip_quality.csv',index=False)
cad=[]
for arm,z in q.groupby('arm'):
    for group,d in [('ALL',z),*list(z.groupby('group'))]:
        cad.append({'arm':arm,'group':group,'clips':len(d),'references':int(d.references.sum()),'pooled_loss_pp':100*(d.baseline_matched.sum()-d.candidate_matched.sum())/d.references.sum(),'equal_clip_loss_pp':d.loss_pp.mean(),'clips_with_nonzero_reference':int((d.references>0).sum()),'clips_without_reference':int((d.references==0).sum()),'clips_loss_over_2pp':int((d.loss_pp>2).sum()),'scope':'2pp gate applies to pooled eval cohort; per-clip exceedance is descriptive only'})
for r in cad:
    if r['group']=='ALL':checkclose(r['pooled_loss_pp'],ps[(ps.scope=='evaluation')&(ps.arm==r['arm'])].iloc[0].loss_vs_D8_pp,'cadence loss')
csvout('cadence_quality_weight_sensitivity.csv',cad)
tim=loadcsv(C/'timing_frames.csv');tim=tim[tim.warmup==0]
assert len(tim)==1536 and tim['clip'].nunique()==4
trows=[]
for (clipid,repeat),d in tim.groupby(['clip','repeat']):
    z=d.groupby('arm').compute_ms.mean()
    for j in ['D6','D4','A4to8']:
        trows.append({'clip':clipid,'repeat':repeat,'arm':j,'timed_samples_per_arm':48,'baseline_ms':z.D8,'candidate_ms':z[j],'delta_ms':z[j]-z.D8,'saving_pct':100*(z.D8-z[j])/z.D8})
csvout('cadence_timing_pair_reconciliation.csv',trows)
# Normalize diagnostic flags without pretending different metrics are an incident prevalence.
fd=loadcsv(ROOT/'11A/failure_database.csv');assert len(fd)==3603
case=loadcsv(ROOT/'swarm_failure_review/case_assessments.csv');assert len(case)==38
vis=loadcsv(ROOT/'11A/failure_visual_review/visual_provenance.csv');assert len(vis)==38
case=case.merge(vis[['review_id','visual_status','visual','visual_sha256']],on='review_id',validate='one_to_one')
case.to_csv(OUT/'targeted_case_review_register.csv',index=False)
fd['cohort']='prior Phase3-8 flagged diagnostic records'
fd['reference_scope']='see source row; flags not incidents or causal proof'
fd.to_csv(OUT/'historical_failure_flags.csv',index=False)
# Add distinct phase10 failure evidence: each sample key retained; not summed with original flags.
p10f=af[['scene','log','frame','arm','gt','dense','both_gt_miss','gt_tp','proxy_tp']].copy()
p10f['reference_miss_count']=p10f['gt']-p10f['gt_tp']
p10f['proxy_miss_count']=p10f.dense-p10f.proxy_tp
p10f['scope']='reference-supported historical nuScenes; row arm/frame, same reference repeated across arms'
p10f.to_csv(OUT/'phase10_reference_frame_diagnostics.csv',index=False)
# Manifest inputs, exact provenance.
csvout('analysis_input_manifest.csv',list(sources.values()))
out_summary={'integrity':summary,'artifact_inventory_rows':len(inv),'matrix_rows':len(rows),'matrix_by_phase':dict(collections.Counter(str(r['phase']) for r in rows)),'original_paired_contrasts':len(old),'historical_failure_flags':len(fd),'targeted_review_cases':len(case),'exact_visual_rows':int((case.visual!='').sum()),'trajectory_rows_reconciled':len(tr),'max_squared_identity_residual_m2':float(np.max(np.abs(res))),'measurement_log_rows':len(logrows),'measurement_leave_one_log_rows':len(loo),'metric_forecast_leave_one_log_rows':len(mrows),'tesla_matched_anchors':len(ta),'tesla_clip_rows':len(clip),'cadence_quality_pairs':len(q),'cadence_timing_pairs':len(trows),'phase10_frame_arm_diagnostic_rows':len(p10f),'analysis_inputs':len(sources),'scope':'Retrospective analysis only; no new inference, training, calibration or independent data. No pooling unlike units or cohorts; no new promotion. Final interpretation and visual QA are separate.'}
dump('analysis_summary.json',out_summary)
status('11A_11B_11C_NUMERICAL_ANALYSIS_COMPLETE',**out_summary)
