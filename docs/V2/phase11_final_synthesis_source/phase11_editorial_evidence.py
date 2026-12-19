"""Add controlled phase10 history, decision register and locally saved individual figures."""
from pathlib import Path
import json,hashlib,csv,collections,shutil,math
import pandas as pd,numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase11_Audit')
O=R/'Final_Synthesis_20261218_v4'
P=R.parent/'DriveScene_Phase10_Footage'
D=Path('/home/michael/DriveScene-phase10/docs/V2')
assert json.loads((O/'analysis_summary.json').read_text())['matrix_rows']==338
S=O/'editorial_evidence'
S.mkdir(exist_ok=False)
F=S/'individual_figures';F.mkdir()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return pd.read_csv(p)
def out(name,rows):pd.DataFrame(rows).to_csv(S/name,index=False)
def js(name,v):(S/name).write_text(json.dumps(v,indent=2,allow_nan=False)+'\n')
# Retain all named historical phase10 summary files as evidence-indexed metrics
# and extract only controlled comparisons whose support is explicitly common.
sup=[]; hist=[]
def add(f,cohort,baseline,candidate,metric,unit,base,cand,den,scope):
    sup.append(dict(source=str(f),cohort=cohort,baseline=baseline,candidate=candidate,metric=metric,unit=unit,baseline_value=float(base),candidate_value=float(cand),delta=float(cand-base),matched_denominator=int(den),scope=scope))
for dirname in ['Phase10_Research_Motion_v1','Phase10_Research_SIFT_v1','Phase10_Research_LowCadence_v1','Phase10_Research_MixedCadence_v1','Phase10_Research_Forecast_v1','Phase10_Research_Kalman_v1']:
    p=P/dirname/'summary.csv'; a=read(p)
    hist.append({'path':str(p),'rows':len(a),'sha256':sha(p),'schema':' | '.join(a.columns),'scope':'Historical development proxy; use exact matched cohorts only'})
    if 'threshold_halfres_px' in a:
        if 'common_three_pairs' in a:
            metrics=[('common_mean_pair_median_px','common_three_pairs')]
        elif 'common_accepted_heldout_pairs' in a:
            metrics=[('common_mean_pair_median_px','common_accepted_heldout_pairs')]
        else:metrics=[('within_gap_common_mean_median_px','within_gap_common'),('all_rates_common_mean_median_px','all_rates_common')]
        for (gap,thr),z in a.groupby(['gap','threshold_halfres_px']):
            z=z.set_index('method')
            if 'LK' not in z.index:continue
            b=z.loc['LK']
            for j,r in z.iterrows():
                if j=='LK':continue
                for m,den in [('accepted','pairs')]+metrics:
                    if b[den]!=r[den] or b[den]<=0 or not np.isfinite([b[m],r[m]]).all():continue
                    add(p,f'gap {gap}; threshold {thr} halfres px','LK',j,m,'count' if m=='accepted' else 'px',b[m],r[m],b[den],'Pairs acceptance or exact common accepted support; never compare unmatched own-method residuals; camera-plane diagnostic not metric pose')
        # Cross-rate comparison on all-rates-common anchors, fixed method/threshold, if explicit support agrees.
        if 'all_rates_common' in a:
            for (method,thr),z in a.groupby(['method','threshold_halfres_px']):
                z=z.set_index('nominal_hz')
                if not z.index.is_unique or 8.0 not in z.index:continue
                b=z.loc[8.0]
                for rate,r in z.iterrows():
                    if rate==8.0 or r.all_rates_common!=b.all_rates_common or b.all_rates_common<=0:continue
                    if np.isfinite([b.all_rates_common_mean_median_px,r.all_rates_common_mean_median_px]).all():
                        add(p,f'method {method}; threshold {thr} halfres px','8 Hz',f'{rate:g} Hz','all_rates_common_mean_median_px','px',b.all_rates_common_mean_median_px,r.all_rates_common_mean_median_px,b.all_rates_common,'Different motion interval; common accepted anchors selected, not unconditional rate performance')
    elif dirname.endswith('MixedCadence_v1'):
        for coh,z in a.groupby('cohort'):
            z=z.set_index('arm')
            if not z.index.is_unique or 'D8_M0_age2' not in z.index:continue
            b=z.loc['D8_M0_age2']
            for method,r in z.iterrows():
                if method=='D8_M0_age2':continue
                for m,den in [('agreement_pct','references'),('common_mean_px','common_count')]:
                    if b[den]==r[den] and b[den]>0 and np.isfinite([b[m],r[m]]).all():
                        add(p,coh,'D8_M0_age2',method,m,'percentage points' if m=='agreement_pct' else 'px',b[m],r[m],b[den],'Same reference support; compound rate/GMC/age differences where applicable. Dense detector proxy, not ground truth')
    elif dirname.endswith('Forecast_v1'):
        a=a[a.group=='ALL']
        for (coh,h,variant),z in a.groupby(['cohort','horizon_s','variant']):
            z=z.set_index('method')
            if not z.index.is_unique or 'CV' not in z.index:continue
            b=z.loc['CV']
            for method,r in z.iterrows():
                if method=='CV' or b.anchors!=r.anchors or b.clips!=r.clips:continue
                for m in ['mean_FDE_px','mean_ADE_px']:
                    add(p,f'{coh}; {h:g}s; {variant}','CV',method,m,'px',b[m],r[m],b.anchors,'Same explicitly common archived cohort and variant; identical count is not independent GT; causal source protocol defines common anchors')
    # Kalman summary has repeated baseline rows with metric-specific matched sets; index rather than infer pairing.
out('phase10_historical_summary_index.csv',hist)
out('phase10_historical_matched_contrasts.csv',sup)
# Select meaningful decision-level comparisons; not 338 independent experiments.
M=read(O/'master_ablation_matrix.csv')
def selected(pid,a,b,metric,contains=None):
    z=M[(M.phase==pid)&(M.baseline==a)&(M.candidate==b)&(M.metric==metric)]
    if contains:z=z[z.cohort.str.contains(contains,regex=False)]
    assert len(z)==1,(pid,a,b,metric,contains,len(z))
    return z.iloc[0]
specs=[
('AB01',2,'raw','adapted','mae','frozen holdout all depth bins','Depth calibration','Same two scenes and LiDAR support; change calibration pipeline','Lower metric MAE with range-stratified check','Retain calibrated interface as research only; 40–60 m regression and two-scene support limit generalization'),
('AB02',3,'point','surface_1','occupied_recall',None,'Occupancy evidence representation','Same frames and sparse occupancy labels; point vs surface policy','Increase supported occupancy recall while examining false-FREE/false-OCC','Retain surface representation as research; observe false-occupied trade-off'),
('AB03',4,'large_full','large_full_gmc','IDF1',None,'Global motion compensation','Same full tracker with versus without GMC','Improve IDF1 and ID-switch rate on common support','No global GMC promotion: interval spans zero and ID switches do not improve'),
('AB04',5,'ttl_10','ttl_20','supported_coverage',None,'Persistence horizon','Same reference-supported natural-gap opportunities; TTL setting only','Increase supported gap retention without burdening unsupported hypotheses','Keep observed/hypothesis separation; longer retention raises unsupported burden'),
('AB05',6,'cv_kf','hgb_l1','vector_error_mps',None,'Velocity estimator','Same supported feature/target rows; swap velocity method','Lower vector and closing error; original gate retains moving/stationary checks','HGB research integration only; original gates and cluster limits apply'),
('AB06',7,'cv_kf','cv_hgb','displacement_ade_m_3.0s',None,'Kinematic forecast velocity input','Identical reference-valid windows, compare same CV form with alternate velocity','Lower displacement and absolute error; keep strongest learned comparator','Retain CV-HGB provisional research default, not a globally validated predictor'),
('AB07',8,'fixed_circle','conditioned_propagated_ellipse','covered',None,'Uncertainty design bundle','Matched reference-valid windows; changes shape and conditioning together','Coverage and sharpness both matter; no collision-risk acceptance','Research ellipse only; joint coverage falls and inverse calibration not established'),
('AB08',9,'none','clearance','false_free','fresh adapted geometry guard','Clearance veto','Same adapted inputs, one FREE-to-UNKNOWN guard toggle','Frozen false-FREE <=2% criterion; occupancy unchanged','Reject as promotion: false-FREE remains 10.55%'),
('AB09',10,'M8_raw_robust_1s','M8_coordinate_robust_1s','mean_FDE_px','Tesla coordinate diagnostic','Causal coordinate restoration','Same 1s history and matched 2s proxy anchors','Lower pixel FDE against strong raw robust baseline','Reject coordinate candidate; no metric or true Tesla forecast claim'),
('AB10',10,'D8','A4to8','agreement_pct','Tesla cadence evaluation','Adaptive detector cadence','Same cached detector references and nominal state grid; frozen schedule','Pooled loss <=2 percentage points plus measured scoped saving','Reject; 2.27 pp loss exceeds gate; D8 reference retained'),
]
reg=[]
for id,p,a,b,m,c,topic,isolated,gate,decision in specs:
    z=selected(p,a,b,m,c)
    reg.append({'ablation_id':id,'topic':topic,'phase':p,'isolated_variable_or_bundle':isolated,'criterion':gate,'decision':decision,**z.to_dict()})
out('selected_controlled_ablation_register.csv',reg)
architecture=[
(1,'Semantic segmentation','Retain research baseline / improve lane topology','SegFormer recovered checkpoint per-image evidence; 0.3501 pixel IoU on 1000 development images, 8 no-overlap positive images.','Recovered checkpoint distinct from original; independent lane topology and ego lane association remain open.','phase1_project_log.md; 11B_early_phases/phase1_summary.json'),
(2,'Depth and metric geometry','Retain calibrated research interface; improve range','Calibrated point-weighted MAE down on two-scene holdout; 40–60 m worsens; CARLA far-tail and false-FREE regression.','No Tesla absolute range claim; establish per-camera calibration and independent range support.','phase2_project_log.md; phase9_scientific_disposition.md'),
(3,'Occupancy and evidence arbitration','Retain tri-state representation; improve occupancy support','Surface representation sharply raises sparse OCC recall but not complete truth; temporal carry raises FREE and false-FREE.','FREE is evidence, not safe traversability; abstain when unsupported.','phase3_project_log.md; 11A/paired_ablation_metrics.csv'),
(4,'Tracking / association','Retain DS-Track-A and narrow DS-X only under archived contracts','Improved IDF1 vs classical_raw on historical cohort; Phase4P fails promotion; GMC toggle no clear win.','Identity duplication, long-gap switching, shared detection failures.','phase4_project_log.md; 11A/paired_ablation_metrics.csv'),
(5,'Persistence','Retain separate observed and hypothesized states; provisional MLP relevance','Phase5H gate point estimates pass (93.09% support retained and 27.68% burden reduction versus TTL2); log intervals cross gates.','Not calibrated existence probability or proof of identity after gaps; never overwrite observed occupancy.','phase5_project_log.md'),
(6,'Velocity','Retain HGB research estimator for valid history','Frozen point estimates pass; expanded confirmation better vector/closing errors vs CV-KF on matched targets.','Return unavailable without genuine measurement history; no unvalidated extrapolation.','phase6_project_log.md; 11A/paired_ablation_metrics.csv'),
(7,'Forecast','Retain CV-HGB provisional research default; no newer promotion','Stronger learned trajectory comparators can win some metrics; original gates not all met. P9 absolute/displacement reversal, P10 robust gate loses LSTM.','Report displacement and absolute errors; avoid anchor cancellation and no metric Tesla claim.','phase7_project_log.md; phase10_final_research_disposition.md'),
(8,'Uncertainty','Retain conditioned ellipse as research candidate only','Coverage-area tradeoff and high-anchor-error stratum; Phase8 transfer previously exposed logs.','No conflict rule or calibrated probability; use correct ellipse membership.','phase8_project_log.md; phase9_scientific_disposition.md'),
(9,'Domain transfer, guard and risk','Keep original/adapted as separate research arms; do not promote adaptation or guard','Fresh adaptation improves some geometry but increases false FREE and tail error; corrected coverage supersedes old values.','Unsupported scenarios, simulated reference restrictions, non-deployable risk flags.','phase9_scientific_disposition.md'),
(10,'Real footage / cadence / forecast','Keep D8 reference, no new forecast or schedule','Common reference audit exposes shared misses; coordinate and cadence candidates fail frozen tests.','No independent Tesla drive split, manual labels, metric calibration or road-readiness.','phase10_final_research_disposition.md'),
]
out('architecture_decision_register.csv',[dict(phase=p,component=c,recommendation=r,evidence=e,remaining_gap=g,source=s) for p,c,r,e,g,s in architecture])
gaps=[
('G1','Independent Tesla labels and verified drive-level split','NEW_REFERENCE_DATA_REQUIRED','Complete blind primary/secondary labels and reconcile; freeze untouched drives before new evaluation.','Cannot infer true recall/identity from dense detector agreement.'),
('G2','Calibrated Tesla metric ego pose/depth/trajectory','NEW_REFERENCE_DATA_REQUIRED','Verified intrinsics/extrinsics, synchronized pose or independent metric range reference.','Pixel forecasts not metric physical motion.'),
('G3','Full upstream cause of occupancy failure','PARTIALLY_RESOLVED','Existing oracle depth and semantic gating interventions establish contributors; exact dense original intermediate arrays absent in Phase3.','Do not claim universal attribution from retrospective joins; future controlled fresh replay if important.'),
('G4','Exact-media review','OPEN_EDITORIAL','38 numerical cases assessed, 24 exact visual panels; 14 exact visual cases unresolved; source hashes do not substitute human review.','No assumed image reconstruction or fabricated example.'),
('G5','Fresh cross-dataset generalization','NEW_INDEPENDENT_COHORT_REQUIRED','Earlier recording logs reused across stages; no currently sealed project-wide fresh cohort established.','Do not tune old holdout, or pool different ground truth types.'),
('G6','End-to-end pipeline reproducibility and timing','PHASE12','Existing frozen evaluators and scoped timing do not cover all raw RGB stages on clean hardware.','Scope benchmark and replay separately, no deployment performance claims.'),
('G7','Geometry evaluator and reference correctness','CORRECTED_WITH_BOUNDARY','Phase9 ellipse membership defect corrected across 53001 method-windows; old archived coverage invalid; Phase8 inspected algebra only.','Retain negative historical results, avoid global proof of all code paths.'),
('G8','Proposal for another algorithm sweep','STOP','No high-value test on consumed cohorts identified from current contrasts. New experiments require frozen hypothesis and independent evidence.','No arbitrary additional threshold tuning.'),
]
out('research_gap_register.csv',[dict(id=i,question=q,status=s,next_action=a,limit=l) for i,q,s,a,l in gaps])
# Individually exported plots from actual tables. Each plot has an exact source path.
plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.18,'figure.facecolor':'white','savefig.facecolor':'white','axes.titleweight':'bold'})
BLUE='#2166ac'; ORANGE='#d97722'; TEAL='#087e80'; RED='#b44448'; GRAY='#6b7280'
figs=[]
def save(fig,name,title,sources,scope):
    fig.tight_layout(rect=[0,.055,1,.96]);fig.text(.05,.012,scope,fontsize=8,color='#445566',wrap=True)
    p=F/(name+'.png');fig.savefig(p,dpi=180,bbox_inches='tight',pad_inches=.15);plt.close(fig)
    figs.append({'figure_id':name,'title':title,'file':str(p.relative_to(S)),'sha256':sha(p),'sources':'; '.join(str(x) for x in sources),'scope':scope})
def two(name,title,labels,x,y,unit,src,scope,legend=('Baseline','Candidate')):
    fig,ax=plt.subplots(figsize=(9,5));u=np.arange(len(labels));ax.bar(u-.19,x,.38,label=legend[0],color=BLUE);ax.bar(u+.19,y,.38,label=legend[1],color=ORANGE);ax.set_xticks(u,labels);ax.set_ylabel(unit);ax.set_title(title);ax.legend();save(fig,name,title,src,scope)
p1=R/'11B_early_phases/phase1_lane_support_strata.csv'; a=read(p1)
# use json for stable field names.
j1=json.loads((R/'11B_early_phases/phase1_summary.json').read_text());d=pd.DataFrame(j1['strata'])
fig,ax=plt.subplots(figsize=(8.5,4.8));ax.bar(d.gt_lane_pixels,d.pixel_iou,color=TEAL);ax.set_ylabel('Pixel IoU');ax.set_xlabel('Annotated lane pixels');ax.set_title('Phase 1 — Lane support sensitivity');ax.set_ylim(0,.5)
for i,r in d.iterrows():ax.text(i,r.pixel_iou+.015,f'n={r.images}',ha='center',fontsize=9)
save(fig,'F01_lane_support','Lane support sensitivity',[R/'11B_early_phases/phase1_summary.json'],'Recovered 1,000-image development checkpoint; zero-support stratum is not physical lane truth.')
p2=R/'11B_early_phases/phase2_summary.json';e=json.loads(p2.read_text());d=pd.DataFrame(e['bin_results'])
two('F02_depth_range','Phase 2 — Holdout depth error by range',[f'{a:g}–{b:g}' for a,b in zip(d.min_depth_m,d.max_depth_m)],d.raw_mae_m,d.adapted_mae_m,'MAE (m)',[p2],'Two historical holdout scenes; projected LiDAR points are correlated.',('Raw','Adapted'))
q=pd.DataFrame(e['parity'])
two('F03_depth_aggregation','Phase 2 — Aggregation changes the apparent benefit',['Raw','Adapted'],q.point_weighted_mae_m,q.equal_bin_mae_m,'MAE (m)',[p2],'Point-weighted and equal-range-bin averages answer different questions.',('Point weighted','Equal bin'))
def oldsel(phase,baseline,candidate,metrics):
    a=M[(M.phase==phase)&(M.baseline==baseline)&(M.candidate==candidate)].set_index('metric')
    return a.loc[metrics]
d=oldsel(3,'point','surface_1',['free_recall','occupied_recall','false_free','false_occupied'])
two('F04_surface_ablation','Phase 3 — Point versus surface evidence',['FREE recall','OCC recall','False FREE','False OCC'],100*d.baseline_value,100*d.candidate_value,'Supported cell rate (%)',[O/'master_ablation_matrix.csv'],'Identical sparse-reference frame support; no dense traversability guarantee.',('Points','Surface'))
d=oldsel(4,'large_full','large_full_gmc',['IDF1','ID_switches_per_gt','MOTA_errors_per_gt'])
two('F05_gmc','Phase 4 — Does GMC improve the frozen tracker?',['IDF1','ID switches / GT','MOTA errors / GT'],100*d.baseline_value,100*d.candidate_value,'Percent / per GT ×100',[O/'master_ablation_matrix.csv'],'Matched scene cohort; metrics have different semantics; no joint scalar score.',('GMC off','GMC on'))
d=oldsel(5,'ttl_10','ttl_20',['supported_coverage','annotation_absent_per_observed','unanchored_per_observed'])
two('F06_persistence','Phase 5 — Memory retention trades off with unsupported emissions',['Support covered','Annotation absent / observed','Unanchored / observed'],100*d.baseline_value,100*d.candidate_value,'Distinct rates (%)',[O/'master_ablation_matrix.csv'],'Support denominator differs from per-observed burden; no physical existence claim.',('TTL 1 s','TTL 2 s'))
d=oldsel(6,'cv_kf','hgb_l1',['vector_error_mps','closing_error_mps'])
two('F07_velocity','Phase 6 — Velocity estimator substitution',['Vector error','Closing error'],d.baseline_value,d.candidate_value,'Mean error (m/s)',[O/'master_ablation_matrix.csv'],'1,951 matched reference-supported expanded velocity rows.',('CV-KF','HGB'))
d=oldsel(7,'cv_kf','cv_hgb',['absolute_ade_m_1.0s','absolute_ade_m_2.0s','absolute_ade_m_3.0s','displacement_ade_m_1.0s','displacement_ade_m_2.0s','displacement_ade_m_3.0s'])
fig,axs=plt.subplots(1,2,figsize=(10,4.7),sharey=True)
for ax,part,title in [(axs[0],d.iloc[:3],'Absolute ADE'),(axs[1],d.iloc[3:],'Displacement ADE')]:
    ax.plot([1,2,3],part.baseline_value,'o-',color=BLUE,label='CV-KF');ax.plot([1,2,3],part.candidate_value,'o-',color=ORANGE,label='CV-HGB');ax.set_title(title);ax.set_xlabel('Horizon (s)');ax.set_xticks([1,2,3])
axs[0].set_ylabel('Mean error (m)');axs[1].legend();fig.suptitle('Phase 7 — Forecast performance separates anchor and motion error',fontweight='bold')
save(fig,'F08_forecast','Forecast performance',[O/'master_ablation_matrix.csv'],'3,370 frozen reference-valid anchors; same cohorts for each comparison.')
d=read(O/'trajectory_error_reconciliation.csv');d=d[d.cohort=='phase7_confirmation'];fig,ax=plt.subplots(figsize=(9,5));x=np.arange(len(d));w=.23
for i,(col,label) in enumerate([('mean_anchor_sq_m2','Anchor²'),('mean_disp_sq_m2','Displacement²'),('mean_cross_m2','Cross term')]):ax.bar(x+(i-1)*w,d[col],w,label=label,color=[BLUE,ORANGE,TEAL][i])
ax.axhline(0,color='black',lw=.7);ax.set_xticks(x,d.method,rotation=15);ax.set_ylabel('Mean squared contribution (m²)');ax.set_title('Phase 7 — Exact squared-error decomposition');ax.legend()
save(fig,'F09_squared_decomposition','Exact squared-error decomposition',[O/'trajectory_error_reconciliation.csv'],'Absolute squared error = anchor² + displacement² + cross term; not additive ADE.')
p8=R/'swarm_propagation/phase8_uncertainty_strata.csv';d=read(p8);d=d[(d.group_kind=='anchor_error_m')]
fig,ax=plt.subplots(figsize=(8.5,5))
for m,z in d.groupby('method'):ax.plot(z.group,100*z.joint_coverage,'o-',label=m.replace('_',' '))
ax.set_ylabel('Joint coverage (%)');ax.set_xlabel('Reference anchor error (m)');ax.set_title('Phase 8 — High anchor error reduces coverage');ax.legend(fontsize=9)
save(fig,'F10_uncertainty_anchor','Uncertainty by anchor error',[p8],'Truth-defined stratum; not available to operational filters. Coverage is conditional on matched windows.')
p9=D/'phase9_review_evidence/uncertainty_coverage_all_cohorts_summary.csv';d=read(p9);d=d[(d.method=='conditioned_propagated_ellipse')&d.cohort.isin(['9F_holdout','9X_original','9X_adapted'])]
two('F11_coverage_correction','Phase 9 — Correct ellipse membership, not model changes',d.cohort,100*d.archived_joint,100*d.ellipse_joint,'Joint coverage (%)',[p9],'Archived double-threshold result superseded. Correct membership is <=1.',('Incorrect archived','Corrected'))
pg=R/'phase9_integration/guard_metric_parity.csv';g=read(pg)
fig,ax=plt.subplots(figsize=(8.5,4.8));ax.bar(g.variant,100*g.false_free,color=ORANGE);ax.axhline(2,color=RED,ls='--',label='Frozen 2% ceiling');ax.set_ylabel('False FREE (%)');ax.set_title('Phase 9 — No visibility guard passes the criterion');ax.legend()
save(fig,'F12_false_free_guard','False FREE guard',[pg],'Same adapted geometry; FREE withdrawal does not establish safe occupancy.')
a=read(O/'measurement_truth_per_log.csv');a=a[a.arm=='D2_age2'];two('F13_proxy_truth','Phase 10 — Proxy optimism across recording logs',[f'Log {i+1}' for i in range(len(a))],a.gt_recall_pct,a.proxy_agreement_pct,'Rate (%)',[O/'measurement_truth_per_log.csv'],'Seven historical nuScenes logs; separate denominators. Not Tesla ground truth.',('Projected reference recall','Dense proxy agreement'))
a=read(O/'metric_forecast_leave_one_log_out.csv');a=a[(a.metric=='disp_FDE')&(a.excluded_log!='ALL')]
fig,ax=plt.subplots(figsize=(9,5))
for i,(method,z) in enumerate(a.groupby('comparator')):
    x=np.full(len(z),i)+np.linspace(-.09,.09,len(z));ax.scatter(x,z.delta,label=method,color=[BLUE,ORANGE,TEAL,GRAY,RED][i])
ax.axhline(0,color='black',lw=.8);ax.set_xticks(range(a.comparator.nunique()),sorted(a.comparator.unique()),rotation=15);ax.set_ylabel('Robust gate minus comparator FDE (m)');ax.set_title('Phase 10 — Forecast leave-one-log-out sensitivity')
save(fig,'F14_metric_loo','Metric forecast sensitivity',[O/'metric_forecast_leave_one_log_out.csv'],'Historical 3 s reference-supported forecast; omission of one log at a time, no new fit.')
a=read(O/'tesla_forecast_per_clip_reconciled.csv').sort_values('delta')
fig,ax=plt.subplots(figsize=(11,5));ax.bar(range(len(a)),a.delta,color=np.where(a.delta>0,ORANGE,BLUE));ax.axhline(0,color='black');ax.set_xlabel('Matched clip, sorted by delta');ax.set_ylabel('Coordinate minus raw robust FDE (px)');ax.set_title('Phase 10 — Coordinate candidate worsens 54 of 63 clips')
save(fig,'F15_tesla_forecast','Tesla forecast sensitivity',[O/'tesla_forecast_per_clip_reconciled.csv'],'Matched detector-proxy 2 s endpoints; clips are not independent drives.')
a=read(O/'cadence_quality_weight_sensitivity.csv');a=a[a.group=='ALL'];fig,ax=plt.subplots(figsize=(8.5,5));x=np.arange(len(a));ax.bar(x-.18,a.pooled_loss_pp,.36,color=BLUE,label='Reference-weighted');ax.bar(x+.18,a.equal_clip_loss_pp,.36,color=ORANGE,label='Equal eligible clip');ax.axhline(2,color=RED,ls='--',label='Frozen pooled gate');ax.set_xticks(x,a.arm);ax.set_ylabel('Agreement loss vs D8 (percentage points)');ax.set_title('Phase 10 — Cadence comparison depends on aggregation');ax.legend()
save(fig,'F16_cadence_quality','Cadence quality sensitivity',[O/'cadence_quality_weight_sensitivity.csv'],'65 processing clips; zero-reference clips excluded from equal-clip rates; pooled gate only.')
a=read(O/'cadence_timing_pair_reconciliation.csv');fig,ax=plt.subplots(figsize=(8,4.8))
for i,(j,z) in enumerate(a.groupby('arm')):ax.scatter(np.full(len(z),i)+np.linspace(-.12,.12,len(z)),z.saving_pct,color=TEAL)
ax.axhline(0,color='black',lw=.8);ax.set_xticks(range(a.arm.nunique()),sorted(a.arm.unique()));ax.set_ylabel('Scoped latency saving (%)');ax.set_title('Phase 10 — Pairwise timing variation')
save(fig,'F17_scoped_timing','Paired scoped timing',[O/'cadence_timing_pair_reconciliation.csv'],'Four clips × two repeats; not full pipeline FPS. Warmup removed.')
# Historical files manifest and exact deduplicated hashes.
out('figure_manifest.csv',figs)
assert len(figs)==17 and len(set(f['sha256'] for f in figs))==17
from PIL import Image
for f in figs:
    p=S/f['file'];assert sha(p)==f['sha256']
    with Image.open(p) as im:im.verify()
meta={'selected_ablation_count':len(reg),'architecture_decisions':len(architecture),'research_gaps':len(gaps),'additional_historical_phase10_contrasts':len(sup),'historical_summary_files':len(hist),'individual_figures':len(figs),'scope':'No new model execution, no PDF. Source-backed retrospective decision register; provisional scientific/editorial review.'}
js('editorial_summary.json',meta)
print(json.dumps(meta,indent=2),flush=True)
