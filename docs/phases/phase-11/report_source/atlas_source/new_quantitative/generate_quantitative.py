"""Phase 11 expanded quantitative figures. No model inference or training."""
from pathlib import Path
import hashlib,json,collections,re,textwrap,csv
import numpy as np,pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from PIL import Image
HERE=Path(__file__).resolve().parent
R=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase11_Audit/Final_Synthesis_20261218_v4')
M=R/'master_ablation_matrix.csv'; H=R/'editorial_evidence/phase10_historical_matched_contrasts.csv'
REG=R/'cross_phase_failure_evidence_register.csv'; CNT=R/'cross_phase_failure_register_counts.csv'
L=R/'measurement_truth_per_log.csv'; BOOT=R/'measurement_truth_log_bootstrap.csv'
LOO=R/'measurement_truth_leave_one_log_out.csv'; T=R/'trajectory_error_reconciliation.csv'
F=R/'tesla_forecast_per_clip_reconciled.csv'; W=R/'tesla_forecast_weight_sensitivity.csv'
CQ=R/'cadence_paired_clip_quality.csv'; CT=R/'cadence_timing_pair_reconciliation.csv'; CW=R/'cadence_quality_weight_sensitivity.csv'
A=pd.read_csv(M); B=pd.read_csv(H); records=[]
BLUE='#2466A4'; ORANGE='#D57821'; GREEN='#087B78'; RED='#B13E49'; GREY='#606B7B'; PURPLE='#7458A9'; colors=[BLUE,ORANGE,GREEN,PURPLE,GREY,RED]
plt.rcParams.update({'font.size':11,'axes.titlesize':12,'axes.titleweight':'bold','axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'axes.axisbelow':True,'grid.alpha':.2,'figure.facecolor':'white','savefig.facecolor':'white','axes.labelcolor':'#24374B','xtick.color':'#24374B','ytick.color':'#24374B','figure.dpi':180})
def hashfile(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
def human(s):return str(s).replace('_',' ')
def short(s):return human(s).replace('candidate drive ','Group ').replace('conditioned propagated ellipse','Conditioned ellipse').replace('fixed propagated ellipse','Fixed ellipse')
def wrap(s,n=90):return '\n'.join(textwrap.wrap(s,n))
def titlefig(title,size=(9.4,5.2),ncols=1):
 f,ax=plt.subplots(1,ncols,figsize=size,squeeze=False)
 f.suptitle(title,fontsize=15,fontweight='bold',color='#17324D',y=.96)
 return f,ax[0] if ncols>1 else ax[0,0]
def save(f,slug,title,sources,scope,caption):
 n=len(records)+1; fid=f'Q{n:03d}'; p=HERE/f'{fid}_{slug}.png'
 f.tight_layout(rect=[.02,.10,.98,.89])
 f.text(.045,.035,wrap(scope,128),fontsize=9,color='#42576A',va='bottom',ha='left')
 f.savefig(p,dpi=180)
 plt.close(f)
 with Image.open(p) as im: im.verify()
 with Image.open(p) as im: width,height=im.size
 ss=list(dict.fromkeys(map(str,sources)))
 records.append(dict(figure_id=fid,title=title,file=p.name,sha256=hashfile(p),sources=json.dumps(ss),source_sha256=json.dumps([hashfile(Path(x)) for x in ss]),caption=caption,scope=scope,width=width,height=height))
 print(fid,title,flush=True)
def sub(q,**kwargs):
 for k,v in kwargs.items(): q=q[q[k]==v]
 return q.copy()
def one(q):
 assert len(q)==1, q[['cohort','metric','baseline','candidate']].to_dict('records')
 return q.iloc[0]
def pair(q,labels=None,scale=1,unit='',leg=('Baseline','Candidate'),title='',slug='',scope='',caption='',sources=[M]):
 f,ax=titlefig(title,(9.4,5.3))
 x=np.arange(len(q));a=q.baseline_value.to_numpy()*scale;b=q.candidate_value.to_numpy()*scale
 ax.bar(x-.19,a,.38,color=BLUE,label=leg[0]);ax.bar(x+.19,b,.38,color=ORANGE,label=leg[1])
 ax.set_xticks(x,labels if labels is not None else [human(x) for x in q.metric],rotation=0)
 ax.set_ylabel(unit);ax.legend(frameon=False,ncol=2,loc='lower center',bbox_to_anchor=(.5,1.005));ax.set_axisbelow(True)
 if min(np.min(a),np.min(b))>=0: ax.set_ylim(bottom=0)
 save(f,slug,title,sources,scope,caption)
def forest(q,labels,scale,unit,title,slug,scope,caption,sources=[M],lower=False):
 f,ax=titlefig(title,(9.5,max(4.5,len(q)*.46+2)))
 n=len(q);y=np.arange(n);val=q.delta_candidate_minus_baseline.to_numpy()*scale
 if lower is True: cols=[GREEN if x<=0 else RED for x in val]
 elif lower is False:cols=[GREEN if x>=0 else RED for x in val]
 else:cols=[BLUE]*n
 for i,v in enumerate(val):
  lo=q.ci_low.iloc[i];hi=q.ci_high.iloc[i]
  if np.isfinite(lo) and np.isfinite(hi):ax.plot([lo*scale,hi*scale],[i,i],color=GREY,lw=2)
  ax.scatter(v,i,s=48,c=cols[i],zorder=3)
 ax.axvline(0,color='#263447',lw=1);ax.set_yticks(y,labels);ax.invert_yaxis();ax.set_xlabel(unit)
 save(f,slug,title,sources,scope,caption)
# 1-5 audit and review specificity
p=R/'historical_hash_rechecks.csv';d=pd.read_csv(p);assert len(d)==901 and (d.status=='PASS').all()
z=d.groupby(['archive','type']).size().unstack(fill_value=0).sort_values('prior_source_hash',ascending=True)
f,ax=titlefig('Archived hash audit — records by provenance source',(10,7.6))
left=np.zeros(len(z))
for j,k in enumerate(z.columns):
 ax.barh(np.arange(len(z)),z[k],left=left,label=human(k),color=colors[j]);left+=z[k].to_numpy()
ax.set_yticks(np.arange(len(z)),[wrap(human(x),37) for x in z.index]);ax.set_xlabel('Hash-check records');ax.legend(frameon=False)
save(f,'hash_audit_provenance','Archived hash audit — records by provenance source',[p],'901 records passed, including 32 snapshot references; 872 unique paths. Repeated paths are provenance checks, not independent data.','Source-archive breakdown of historical hash rechecks. Snapshot references remain distinct from original checks.')
p=R/'experiment_artifact_inventory.csv';d=pd.read_csv(p);z=d.groupby('artifact_kind').size().sort_values()
f,ax=titlefig('Historical artifact inventory — retained evidence types',(8.7,4.8))
ax.barh([human(x) for x in z.index],z.values,color=BLUE);ax.bar_label(ax.containers[0],padding=4);ax.set_xlabel('Inventory rows');ax.set_xlim(0,max(z)*1.22)
save(f,'inventory_evidence_type','Historical artifact inventory — retained evidence types',[p],'108 selected inventory rows; not a full inventory of every image, dataset or checkpoint.','Selected artifact inventory by type; source and provenance paths retained.')
d=A.groupby(['phase','kind']).size().unstack(fill_value=0).reindex(range(1,11),fill_value=0)
f,ax=titlefig('Master comparison matrix — evidence kind by phase',(10,5.0));left=np.zeros(10)
for j,k in enumerate(d.columns):
 ax.bar(d.index,d[k],bottom=left,label=human(k),color=colors[j]);left+=d[k].to_numpy()
ax.set_xticks(range(1,11));ax.set_ylabel('Rows');ax.set_xlabel('Phase');ax.legend(frameon=False,fontsize=9)
save(f,'comparison_matrix_coverage','Master comparison matrix — evidence kind by phase',[M],'338 rows; repeated methods, metrics and cohorts are not distinct tests. Phase 1 is descriptive, not an ablation.','Coverage includes historical contrasts, evaluator corrections and reference diagnostics; not a performance score.')
d=pd.read_csv(CNT);z=d.groupby('phase').records.sum()
f,ax=titlefig('Cross-phase failure register — diagnostic record counts',(9.3,4.8));ax.bar(z.index,z.values,color=BLUE);ax.set_xticks(range(1,11));ax.set_yscale('log');ax.set_ylabel('Rows in register (log scale)')
for x,y in zip(z.index,z.values):ax.text(x,y*1.13,str(y),ha='center',fontsize=9)
ax.set_ylim(.8,max(z)*2)
save(f,'failure_register_record_coverage','Cross-phase failure register — diagnostic record counts',[CNT],'4,658 heterogeneous records. Counts have different diagnostic support and units, and cannot be compared as event prevalence.','Record-index coverage rather than a severity or frequency ranking.')
p=R/'targeted_case_review_register.csv';d=pd.read_csv(p);z=d.groupby('phase').agg(total=('review_id','size'),exact=('visual',lambda x:x.notna().sum())).reset_index()
f,ax=titlefig('Targeted review — exact visual support versus unresolved media',(9.3,4.8))
ax.bar(z.phase,z.exact,color=GREEN,label='Exact saved context');ax.bar(z.phase,z.total-z.exact,bottom=z.exact,color='#CFD8E1',label='No exact visual')
ax.set_xticks(z.phase);ax.set_ylabel('Targeted case records');ax.set_xlabel('Phase');ax.legend(frameon=False)
save(f,'targeted_visual_support','Targeted review — exact visual support versus unresolved media',[p],'38 deterministic cases; 24 exact saved visual contexts, 14 unresolved. This is selected review coverage, not sampled risk.','Exact media gaps remain in the selected Phase 4 and Phase 5 review records.')
# 6: Phase 1 diagnostic flagged images
d=pd.read_csv(REG);q=d[d.phase==1];f,ax=titlefig('Phase 1 — lane disagreement among flagged images only',(9.5,5))
groups=sorted(q.observation.unique());vals=[q[q.observation==g].metric_value.to_numpy() for g in groups]
for i,v in enumerate(vals):
 ax.scatter(np.full(len(v),i)+np.linspace(-.15,.15,len(v)),v,s=35,alpha=.72,color=colors[i])
 ax.plot([i-.20,i+.20],[np.median(v)]*2,color='black',lw=2)
ax.set_xticks(range(len(vals)),[wrap(human(g),34)+f'\nn={len(v)}' for g,v in zip(groups,vals)]);ax.set_yscale('log');ax.set_ylabel('Disagreement pixels (log scale)')
save(f,'lane_flagged_pixel_counts','Phase 1 — lane disagreement among flagged images only',[REG],'31 flagged cases from recovered 1,000-image development set. Pixel counts are annotation disagreements, not physical lane failures.','Each dot is a selected diagnostic image, black line is group median; no population-frequency inference.')
# 7-8: depth delta1 and development mapping selection
q=A[(A.phase==2)&(A.candidate=='adapted')&(A.metric=='delta1')&(~A.cohort.str.contains('all depth bins'))]
pair(q,[x.replace('frozen holdout ','') for x in q.cohort],100,'Delta-1 accuracy (%)',('Raw','Adapted'),title='Phase 2 — depth threshold accuracy by reference range',slug='depth_delta1_range',scope='Two historical holdout scenes; range bin support is sparse projected LiDAR and correlated. Not a new holdout.',caption='Range-stratified delta-1 comparing raw and adapted calibration. No per-point independent inference.')
q=A[(A.phase==2)&(A.cohort=='internal development calibration')]
f,axs=titlefig('Phase 2 — development calibration options',(12,4.9),3)
for ax,m,label,sc in zip(axs,['mae_m','rmse_m','delta1'],['MAE (m)','RMSE (m)','Delta-1 (%)'],[1,1,100]):
 z=q[q.metric==m];v=np.r_[z.baseline_value.iloc[0],z.candidate_value.to_numpy()]*sc
 ax.barh(np.arange(4),v,color=[GREY,BLUE,ORANGE,GREEN]);ax.set_yticks(range(4),['Raw']+[human(x) for x in z.candidate] if ax==axs[0] else []);ax.set_xlabel(label);ax.invert_yaxis()
save(f,'depth_development_calibrators','Phase 2 — development calibration options',[M],'244,639 projected reference samples per arm; development calibration only, not an independent selection result.','Development MAE, RMSE and delta-1 for scale-only, scale+offset and monotonic maps.')
# 9-10: occupancy temporal
q=A[(A.phase==3)&(A.baseline=='surface_1')]
forest(q,['FREE recall','OCC recall','False FREE','False occupied'],100,'Aligned carry minus surface-only (pp)','Phase 3 — temporal carry changes occupancy evidence','occupancy_temporal_carry','Matched sparse supported cells; scene-cluster intervals exploratory. Metric directions differ (false rates lower is better).','Adding aligned temporal carry changes both recall and false occupancy/free evidence.',lower=None)
q=A[(A.phase==3)&(A.baseline=='unaligned_carry')]
forest(q,['FREE recall','OCC recall','False FREE','False occupied'],100,'Aligned minus unaligned carry (pp)','Phase 3 — compare aligned and unaligned temporal carry','occupancy_carry_alignment','Same evaluated frames; no claim of road traversability, scene-cluster intervals exploratory.','Alignment-only comparison, with separate FREE/OCC and false-rate effects.',lower=None)
# 11 tracking design vs classical
q=A[(A.phase==4)&(A.baseline=='classical_raw')]
forest(q,['IDF1','ID switches / GT','MOTA errors / GT'],100,'DS-Track-A minus classical (×100)','Phase 4 — full tracking design contrast','tracking_design_delta','Identical frozen detector/evaluation cohort; changes design bundle. IDF1 higher is preferable; switch/error rates lower.','Paired scene-level exploratory intervals; counts/metrics have distinct denominators.',lower=None)
# 12 memory observed vs TTL and learned selected
q=A[(A.phase==5)&(A.candidate.isin(['ttl_10','learned_selected']))];f,axs=titlefig('Phase 5 — observed-only and selected learned persistence contrasts',(11,5.0),2)
for ax,(b,c) in zip(axs,[('observed_only','ttl_10'),('ttl_10','learned_selected')]):
 z=q[(q.baseline==b)&(q.candidate==c)];x=np.arange(3)
 ax.bar(x-.19,100*z.baseline_value,.38,label=b.replace('observed_only','Observed only').replace('ttl_10','TTL_10'),color=BLUE);ax.bar(x+.19,100*z.candidate_value,.38,label=c.replace('ttl_10','TTL_10').replace('learned_selected','Learned selected'),color=ORANGE);ax.set_xticks(x,['Supported\ncoverage','Annotation\nabsent','Unanchored'],fontsize=9);ax.legend(frameon=False,fontsize=9);ax.set_ylabel('Distinct rates (%)')
save(f,'persistence_selection_bundle','Phase 5 — observed-only and selected learned persistence contrasts',[M],'Identical selected natural-gap cohort; burden uses observed denominator distinct from supported coverage; no physical ghost rate.','Observed-only vs archived TTL_10 and TTL_10 vs learned-selected; separate from TTL_10 vs TTL_20.')
# 13 velocity zero vs HGB
q=A[(A.phase==6)&(A.baseline=='zero')]
pair(q,['Vector error','Closing error'],1,'Mean error (m/s)',('Zero velocity','HGB-L1'),title='Phase 6 — velocity estimator versus zero-motion baseline',slug='velocity_zero_motion',scope='1,951 matched reference-supported windows; 5 recording logs. Reference targets are pose-derived.',caption='Comparison against zero-motion estimator supplements CV-KF analysis.')
# 14 forecast horizon LSTM vs retained CV-HGB 
q=A[(A.phase==7)&(A.baseline=='lstm')]
f,axs=titlefig('Phase 7 — retained CV-HGB versus LSTM by horizon',(10.5,4.9),2)
for ax,s,lab in zip(axs,['absolute','displacement'],['Absolute ADE (m)','Displacement ADE (m)']):
 z=q[q.metric.str.startswith(s)];h=[float(re.findall(r'(\d+\.\d+)s',m)[0]) for m in z.metric]
 ax.plot(h,z.baseline_value,'o-',label='LSTM',color=PURPLE);ax.plot(h,z.candidate_value,'o-',label='CV-HGB',color=GREEN)
 ax.set_xlabel('Horizon (s)');ax.set_ylabel(lab);ax.set_xticks(h);ax.legend(frameon=False);ax.set_ylim(bottom=0)
save(f,'forecast_lstm_comparison','Phase 7 — retained CV-HGB versus LSTM by horizon',[M],'Same 3,370 reference-valid windows; frozen expanded confirmation cohort. ADE absolute includes position; displacement removes initial offset.','Learned comparator remains competitive; a global model promotion is not justified by comparison to weaker baseline.')
# 15 oracle correction fractions
q=pd.read_csv(T);q=q[q.cohort=='phase7_confirmation'];f,ax=titlefig('Phase 7 — cancellation can make oracle anchor correction worse',(9.5,5))
x=np.arange(len(q));ax.bar(x-.18,100*q.cross_negative_fraction,.36,label='Negative cross-term fraction',color=BLUE);ax.bar(x+.18,100*q.oracle_anchor_worsened_fraction,.36,label='Oracle anchor worsens ADE',color=ORANGE);ax.set_xticks(x,[human(i) for i in q.method]);ax.set_ylabel('Matched windows (%)');ax.set_ylim(0,100);ax.legend(frameon=False)
save(f,'oracle_anchor_cancellation','Phase 7 — cancellation can make oracle anchor correction worse',[T],'3,370 matched method-windows per method; exact squared decomposition, reference-only oracle is not a deployable intervention.','Position and displacement error can cancel; anchor substitution does not isolate an upstream physical cause.')
# 16-18 fresh CARLA family geometry (all_frozen 80 episodes)
z=A[(A.phase==9)&(A.baseline=='original')&A.cohort.str.startswith('fresh CARLA all_frozen ')]
labs=lambda q:[wrap(x.replace('fresh CARLA all_frozen ','').replace('_',' '),17) for x in q.cohort]
q=z[z.metric=='depth_mae_m']
pair(q,labs(q),1,'Depth MAE (m)',('Original','Adapted'),title='Phase 9 — fresh CARLA depth regression by scenario family',slug='carla_depth_scenario_family',scope='All 80 frozen episodes, 16 per family; pooled all uses same projected support. Pixel counts are not independent samples.',caption='Pooled improvement masks merge/cut-in and occlusion/reappearance regression.')
q=z[z.metric=='false_free_visible_surface']
pair(q,labs(q),100,'False FREE / visible surface (%)',('Original','Adapted'),title='Phase 9 — fresh CARLA false FREE by scenario family',slug='carla_false_free_family',scope='80 frozen episodes; within-family original/adapted matched support, sparse labels. False FREE is not collision probability.',caption='Depth adaptation may worsen false-free evidence even where pooled depth error improves.')
f,axs=titlefig('Phase 9 — free and occupied-surface recall by scenario family',(12.6,6.0),2)
for ax,m,lab in zip(axs,['free_recall','occupied_surface_recall'],['Supported FREE recall (%)','Supported occupied surface recall (%)']):
 q=z[z.metric==m];x=np.arange(len(q));ax.bar(x-.19,q.baseline_value*100,.38,color=BLUE,label='Original');ax.bar(x+.19,q.candidate_value*100,.38,color=ORANGE,label='Adapted');ax.set_xticks(x,labs(q),rotation=35,ha='right',fontsize=9);ax.set_ylabel(lab);ax.legend(frameon=False,fontsize=9)
save(f,'carla_recall_family','Phase 9 — free and occupied-surface recall by scenario family',[M],'All frozen 80 episodes; FREE and OCC denominators distinct. No road-readiness claim.','Separate supported-cell recall outcomes under original and adapted geometry.')
# 19 supported pair sensitivity
q=A[(A.phase==9)&(A.baseline=='original')&(A.metric=='depth_mae_m')]
piv=q.assign(family=q.cohort.str.split().str[-1],pair=q.cohort.str.contains('supported_pairs_only')).pivot(index='family',columns='pair',values='delta_candidate_minus_baseline')
f,ax=titlefig('Phase 9 — sensitivity to event-supported pairs',(10,5.4));x=np.arange(len(piv))
ax.bar(x-.18,piv[False],.36,color=BLUE,label='All frozen (80 episodes)');ax.bar(x+.18,piv[True],.36,color=ORANGE,label='Supported only (70 episodes)');ax.axhline(0,color=GREY,lw=1);ax.set_xticks(x,[wrap(human(i),16) for i in piv.index]);ax.set_ylabel('Adapted − original depth MAE (m)');ax.legend(frameon=False)
save(f,'carla_event_support_sensitivity','Phase 9 — sensitivity to event-supported pairs',[M],'Supported-pair subset changes occlusion coverage (6 of 16 episodes); no outcome-based new selection. Pairs overlap with full cohort.', 'Depth improvement and regressions persist under event-support sensitivity; cohorts are not independent.')
# 20–21 stress changes on same matched support, each variant
for variant in ['original','adapted']:
 q=A[(A.phase==9)&(A.metric=='ade')&A.cohort.str.startswith('fresh '+variant+' all ')]
 tab=q.assign(method=q.cohort.str.split().str[-1]).pivot(index='method',columns='candidate',values='delta_candidate_minus_baseline')
 f,ax=titlefig('Phase 9 — '+variant+' geometry: stress-induced forecast ADE change',(9.5,5.1))
 x=np.arange(len(tab))
 for j,k in enumerate(['iid20','burst2s','depth_bias20']):ax.bar(x+(j-1)*.24,tab[k],.24,color=colors[j],label=human(k))
 ax.axhline(0,color=GREY,lw=1);ax.set_xticks(x,[human(i) for i in tab.index]);ax.set_ylabel('Stress − nominal ADE (m)');ax.legend(frameon=False,ncol=3,loc='lower center',bbox_to_anchor=(.5,1.005))
 save(f,'carla_'+variant+'_stress_delta','Phase 9 — '+variant+' geometry: stress-induced forecast ADE change',[M],'Within each stress test nominal and candidate matched windows only; support counts differ across stress types (1,558 / 1,726 / 1,973).','Paired nominal-versus-stress ADE change; differences among stress columns should not be treated as identical cohorts.')
# 22 legacy original CARLA prediction rank
q=A[(A.phase==9)&(A.baseline=='CV-KF')&(A.candidate=='HGB')]
pair(q,['Absolute ADE','Displacement ADE','Absolute FDE','Displacement FDE'],1,'Mean error (m)',('CV-KF','HGB'),title='Phase 9 — original CARLA: absolute/displacement ranking reversal',slug='carla_forecast_rank_reversal',scope='Historical 40-pair holdout; 2,195 reference-supported windows. Absolute and displacement metrics answer different questions.',caption='HGB lowers absolute error while worsening displacement error against CV-KF in this archive.')
# 23 oracle
q=A[(A.phase==9)&(A.baseline=='CV-KF')&A.candidate.str.startswith('oracle_')]
f,ax=titlefig('Phase 9 — oracle-only mechanism diagnostic',(9.2,5.0))
v=np.r_[q.baseline_value.iloc[0],q.candidate_value];labs=['CV-KF']+[human(x) for x in q.candidate];ax.bar(labs,v,color=[GREY,BLUE,ORANGE,GREEN]);ax.bar_label(ax.containers[0],fmt='%.2f',padding=3);ax.set_ylim(0,max(v)*1.18);ax.set_ylabel('Absolute ADE (m)')
save(f,'carla_oracle_diagnostics','Phase 9 — oracle-only mechanism diagnostic',[M],'Original 40-pair CARLA matched cohort, 2,195 windows; oracle reference anchor/velocity not deployable nor a physical intervention.', 'Archive oracle rows show component sensitivities and cancellation; do not certify causation.')
# 24 legacy tracking transfer
q=A[(A.phase==9)&(A.baseline=='classical_raw')&(A.candidate=='DS-Track-A')]
forest(q,['IDF1','MOTA'],100,'DS-Track-A minus classical (pp)','Phase 9 — historical CARLA tracking transfer','carla_tracking_transfer','40 matched scenario pairs; IDF1 prediction denominator differs between arms. Exploratory paired bootstrap; no equivalence or promotion.', 'Historical transfer changes are small and intervals include zero.',lower=False)
# 25-26 risk flags
for key,npos,nneg in [('truth_actual_disk',90,2105),('truth_target_footprint',131,1598)]:
 q=A[(A.phase==9)&A.metric.str.startswith(key+'_')]
 f,axs=titlefig('Phase 9 — historical risk-region flags: '+human(key.replace('truth_','')),(10.5,4.8),2)
 for ax,s,lab in zip(axs,['recall','false_positive_rate'],['Recall (%)','False-positive rate (%)']):
  z=q[q.metric.str.endswith(s)];labels=[human(x.replace(key+'_','').replace('_'+s,'')) for x in z.metric];x=np.arange(3)
  ax.bar(x-.19,100*z.baseline_value,.38,color=BLUE,label='Fixed circle');ax.bar(x+.19,100*z.candidate_value,.38,color=ORANGE,label='Conditioned ellipse');ax.set_xticks(x,[wrap(i,14) for i in labels],fontsize=10);ax.set_ylabel(lab);ax.legend(frameon=False,fontsize=9,loc='lower center',bbox_to_anchor=(.5,1.005),ncol=2);ax.set_ylim(0,110)
 save(f,'carla_risk_'+key,'Phase 9 — historical risk-region flags: '+human(key.replace('truth_','')),[M],f'40 original scenario pairs; {npos} positive and {nneg} negative reference-supported flags. Not collision probabilities or independent safety outcomes.','Nominal/exact-possible/outer-possible tests make recall and false-positive trade-offs visible.')
# 27 corrected membership by cohorts, differences among all methods 
q=A[(A.phase==9)&(A.kind=='measurement_correction')].copy()
q['method']=q.metric.str.replace(' joint coverage','',regex=False);p=q.pivot(index='cohort',columns='method',values='candidate_value')
f,ax=titlefig('Phase 9 — corrected joint membership across retained cohorts',(11,6.4));x=np.arange(len(p))
for j,k in enumerate(p.columns):ax.scatter(x+(j-1)*.12,p[k]*100,s=45,label=short(k),color=colors[j])
ax.set_xticks(x,[wrap(human(x),15) for x in p.index],rotation=30,ha='right',fontsize=9);ax.set_ylabel('Corrected joint coverage (%)');ax.set_ylim(0,105);ax.legend(frameon=False,fontsize=9,ncol=3,loc='lower center',bbox_to_anchor=(.5,1.005))
save(f,'carla_corrected_membership_cohorts','Phase 9 — corrected joint membership across retained cohorts',[M],'Correct unit-ellipse membership replaces archived wrong threshold. Cohorts overlap; no model change. Coverage is not risk probability.','All corrected cohort/method results, not merely the original-vs-corrected example.')
# 28 reference truth pooled across arms
q=pd.read_csv(L);p=q.groupby('arm')[['gt','dense','gt_tp','proxy_tp','gt_direct_dense_tp','both_gt_miss','both_gt_hit','only_track_gt_hit','only_dense_gt_hit']].sum()
p['recall']=100*p.gt_tp/p['gt'];p['agreement']=100*p.proxy_tp/p.dense
f,ax=titlefig('Phase 10 — projected-reference recall and dense-detector agreement',(9.5,5.0));x=np.arange(len(p))
ax.bar(x-.19,p.recall,.38,color=BLUE,label='Projected reference recall');ax.bar(x+.19,p.agreement,.38,color=ORANGE,label='Dense detector agreement');ax.set_xticks(x,p.index);ax.set_ylabel('Rate (%)');ax.set_ylim(0,100);ax.legend(frameon=False)
save(f,'measurement_pooled_arms','Phase 10 — projected-reference recall and dense-detector agreement',[L],'7 historical nuScenes logs, 4,901 projected reference objects vs 4,143 dense detector objects, repeated across arms. Separate denominators.','Dense proxy rates and projected-reference recall should not be interpreted as interchangeable measures.')
# 29 joint hit/miss allocation per projected reference
assert (p[['both_gt_miss','both_gt_hit','only_track_gt_hit','only_dense_gt_hit']].sum(axis=1)==p['gt']).all()
f,ax=titlefig('Phase 10 — shared blind spots on projected-reference objects',(9.3,5.0));bottom=np.zeros(len(p))
for j,k in enumerate(['both_gt_hit','only_track_gt_hit','only_dense_gt_hit','both_gt_miss']):
 a=100*p[k]/p['gt'];ax.bar(p.index,a,bottom=bottom,color=[GREEN,BLUE,ORANGE,RED][j],label=['Both hit','Track only','Dense only','Both miss'][j]);bottom+=a.to_numpy()
ax.set_ylim(0,100);ax.set_ylabel('Projected-reference objects (%)');ax.legend(frameon=False,fontsize=9,ncol=4,loc='lower center',bbox_to_anchor=(.5,1.005))
save(f,'measurement_joint_miss','Phase 10 — shared blind spots on projected-reference objects',[L],'Four arms reuse the same projected reference objects and recording logs; counts are not independent. Projection is not complete Tesla gold truth.','Common projected-reference outcomes partition all supported objects into joint and exclusive hits/misses.')
# 30 leave one log sensitivity across all arm gaps, includes 7 dots per method and bootstrap intervals
d=pd.read_csv(LOO);b=pd.read_csv(BOOT);q=b[b.metric=='proxy_minus_reference_pp'].set_index('arm')
f,ax=titlefig('Phase 10 — proxy/reference gap across log omission checks',(9.6,5.0))
for i,(arm,z) in enumerate(d.groupby('arm')):
 ax.scatter(np.full(len(z),i)+np.linspace(-.10,.10,len(z)),z.proxy_minus_reference_pp,s=35,color=BLUE,label='Leave-one-log-out' if i==0 else None)
 ci=q.loc[arm];ax.plot([i+.22]*2,[ci.p025,ci.p975],color=ORANGE,lw=3,label='7-log bootstrap interval' if i==0 else None)
ax.axhline(0,color=GREY,lw=1);ax.set_xticks(np.arange(d.arm.nunique()),sorted(d.arm.unique()));ax.set_ylabel('Proxy minus reference rate (pp)');ax.legend(frameon=False)
save(f,'measurement_gap_sensitivity','Phase 10 — proxy/reference gap across log omission checks',[LOO,BOOT],'Historical 7 logs, reference and dense denominators differ; leave-one-log-out and bootstrap are dependent sensitivity diagnostics, not new validation.','Each arm retains a proxy gap after removing individual logs; interval method differs from omission range.')
# 31-32 robust comparisons across development & historical confirmation metric support
for m,lab in [('disp_FDE','Displacement FDE'),('absolute_FDE','Absolute FDE')]:
 q=A[(A.phase==10)&(A.candidate=='robust_gate')&(A.metric==m)]
 f,axs=titlefig('Phase 10 — robust-gate comparison: '+lab,(12,6.1),2)
 for ax,coh in zip(axs,['development 3 s metric forecast','historical_confirmation 3 s metric forecast']):
  z=q[q.cohort==coh].sort_values('baseline');y=np.arange(len(z));v=z.delta_candidate_minus_baseline.to_numpy()
  for i,vv in enumerate(v):
   ax.plot([z.ci_low.iloc[i],z.ci_high.iloc[i]],[i,i],c=GREY,lw=2);ax.scatter(vv,i,color=GREEN if vv<0 else RED,s=35,zorder=3)
  ax.axvline(0,color='#223345',lw=1);ax.set_yticks(y,[human(x) for x in z.baseline] if ax==axs[0] else []);ax.invert_yaxis();ax.set_title('Development' if coh.startswith('development') else 'Historical confirmation');ax.set_xlabel('Gate − comparator (m)')
 save(f,'robust_gate_'+m,'Phase 10 — robust-gate comparison: '+lab,[M],'Development: 1,398 anchors / 4 logs; confirmation: 3,370 / 7 logs. Exploratory matched log bootstrap; no new fit or retuning.','Robust-gate advantage against weak baselines does not imply advantage against retained strong comparators.')
# 33 Tesla alternative baseline selection
q=A[(A.phase==10)&(A.cohort=='Tesla coordinate diagnostic same anchors')].sort_values('baseline_value')
f,ax=titlefig('Phase 10 — coordinate forecast against all archived comparators',(10,5.1));y=np.arange(len(q))
ax.barh(y,q.baseline_value,color=BLUE,label='Archived comparator');ax.axvline(q.candidate_value.iloc[0],color=ORANGE,lw=2,label='Coordinate restoration');ax.set_yticks(y,[human(x) for x in q.baseline]);ax.set_xlabel('Mean 2 s detector-proxy FDE (px)');ax.invert_yaxis();ax.legend(frameon=False,fontsize=9)
save(f,'tesla_comparator_rank','Phase 10 — coordinate forecast against all archived comparators',[M],'15,941 same proxy anchors, 63 clips; image-space error, not a true calibrated metric-space Tesla reference.','Coordinate restoration can beat some estimators yet loses to the same-history raw robust baseline.')
# 34 Tesla group weighting sensitivity
q=pd.read_csv(W);z=q[~q.group.str.startswith('exclude')];f,ax=titlefig('Phase 10 — weighting by proxy anchors versus equal clips',(9.5,5.0));x=np.arange(len(z))
ax.bar(x-.19,z.pooled_delta_px,.38,color=BLUE,label='Anchor weighted');ax.bar(x+.19,z.equal_clip_delta_px,.38,color=ORANGE,label='Equal clip')
ax.set_xticks(x,[short(g)+f'\n{c} clips' for g,c in zip(z.group,z.clips)]);ax.set_ylabel('Coordinate minus raw robust FDE (px)');ax.axhline(0,color=GREY,lw=1);ax.legend(frameon=False)
save(f,'tesla_group_weighting','Phase 10 — weighting by proxy anchors versus equal clips',[W],'All groups use shared matched detector-proxy anchors; chronology groups not independent verified drives.','Positive regression persists across each provisional chronology group and both aggregation rules.')
# 35 Tesla clip size and error delta
d=pd.read_csv(F);f,ax=titlefig('Phase 10 — proxy-anchor support and clip-level forecast regression',(9.3,5.1))
for j,(g,z) in enumerate(d.groupby('group')):ax.scatter(z.anchors,z.delta,s=36,color=colors[j],alpha=.78,label=short(g))
ax.axhline(0,color=GREY,lw=1);ax.set_xscale('log');ax.set_xlabel('Matched proxy anchors per clip (log scale)');ax.set_ylabel('Coordinate minus raw-robust FDE (px)');ax.legend(frameon=False)
save(f,'tesla_support_vs_regression','Phase 10 — proxy-anchor support and clip-level forecast regression',[F],'63 clips; same-history paired targets are detector proxies, not independent truth. Anchors within clips are correlated.','A scatter of support versus paired regression makes sparse and dense clips visible without imposing a new fit.')
# 36 cadence group and gate
d=pd.read_csv(CW);z=d[d.group!='ALL'];p=z.pivot(index='arm',columns='group',values='pooled_loss_pp');f,ax=titlefig('Phase 10 — detector agreement loss across evaluation chronology groups',(9.3,5.0));x=np.arange(len(p))
for j,k in enumerate(p.columns):ax.bar(x+(j-.5)*.36,p[k],.36,label=short(k),color=colors[j])
ax.axhline(2,color=RED,ls='--',lw=1.3,label='2 pp pooled evaluation criterion');ax.set_xticks(x,p.index);ax.set_ylabel('Reference-weighted proxy loss (pp)');ax.legend(frameon=False)
save(f,'cadence_group_quality','Phase 10 — detector agreement loss across evaluation chronology groups',[CW],'Chronology group diagnostics only. The 2 pp line is defined on pooled evaluation, not a gate per group.','Neither adaptive nor fixed cadence should be selected using one favorable chronology subset.')
# 37 cadence reference support & clip loss
d=pd.read_csv(CQ);f,axs=titlefig('Phase 10 — per-clip cadence agreement loss and reference support',(13,5.1),3)
for ax,(arm,z) in zip(axs,d.groupby('arm')):
 q=z[z.references>0];ax.scatter(q.references,q.loss_pp,color=BLUE,s=24,alpha=.68);ax.set_xscale('log');ax.axhline(2,color=RED,ls='--',lw=1);ax.set_title(arm);ax.set_xlabel('Eligible references (log)');ax.set_ylabel('Agreement loss (pp)')
for ax in axs:ax.set_ylim(-2,54)
save(f,'cadence_clip_support','Phase 10 — per-clip cadence agreement loss and reference support',[CQ],'64 eligible clips plus one zero-reference processed clip; zero-reference rates excluded. Dashed 2 pp line is pooled gate, not per-clip acceptance.','Sparse clip support can magnify the effect of a few agreement outcomes; denominator-weighted score remains required.')
# 38 cadence tradeoff two DIFFERENT cohorts
d=A[(A.phase==10)&(A.baseline=='D8')&(A.cohort=='Tesla cadence evaluation')&(A.metric=='agreement_pct')].sort_values('candidate')
q=A[(A.phase==10)&(A.cohort=='Tesla scoped measured timing separate cohort')&(A.metric=='mean_latency_ms')].set_index('candidate').loc[d.candidate]
f,ax=titlefig('Phase 10 — scoped timing versus evaluation agreement loss',(9.3,5.2))
gain=100*(q.baseline_value-q.candidate_value)/q.baseline_value;loss=-d.delta_candidate_minus_baseline.to_numpy()
for arm,x,y in zip(d.candidate,gain,loss):ax.scatter(x,y,s=100,color=BLUE);ax.annotate(arm,(x,y),xytext=(7,5),textcoords='offset points')
ax.axhline(2,color=RED,ls='--',label='Frozen pooled quality criterion');ax.set_xlabel('Mean scoped compute reduction (%)');ax.set_ylabel('Pooled evaluation agreement loss (pp)');ax.set_xlim(left=0);ax.set_ylim(bottom=0);ax.legend(frameon=False)
save(f,'cadence_quality_latency_tradeoff','Phase 10 — scoped timing versus evaluation agreement loss',[M],'Quality: 65 evaluation clips, 147,612 cached references. Timing: separate 4 clips x 2 repeats; not an end-to-end same-clip speed/quality curve.','All three candidate schedules reduce scoped runtime but exceed the pooled quality criterion.')
# 39-40 historical motion SIFT vs LK vs ORB, acceptance & common residual distinct metrics
s=B[B.source.str.contains('Phase10_Research_SIFT_v1')].copy()
s[['gap','threshold']]=s.cohort.str.extract(r'gap (\d+); threshold ([\d.]+)').astype(float)
for metric,ylabel,slug in [('accepted','Accepted pair fraction (%)','motion_acceptance'),('common_mean_pair_median_px','Mean pair-median residual (px)','motion_common_residual')]:
 f,axs=titlefig('Phase 10 historical — '+ylabel,(12.2,5.0),3)
 for ax,(thr,z) in zip(axs,s[s.metric==metric].groupby('threshold')):
  for j,m in enumerate(['LK','ORB','SIFT']):
   zz=z[z.candidate==('ORB' if m=='LK' else m)].sort_values('gap')
   v=zz.baseline_value.to_numpy() if m=='LK' else zz.candidate_value.to_numpy()
   if metric=='accepted':v=100*v/zz.matched_denominator.to_numpy()
   ax.plot(zz.gap,v,'o-',color=colors[j],label=m)
  ax.set_xticks([1,2,4]);ax.set_xlabel('Frame gap');ax.set_ylabel(ylabel);ax.set_title(f'{thr:g} half-res px threshold');ax.legend(frameon=False,fontsize=9)
 scope='Historical camera-plane matched/accepted pair diagnostics. Acceptance denominators are evaluated pairs; residuals use exact common accepted support. Not metric pose.'
 save(f,slug,'Phase 10 historical — '+ylabel,[H],scope,'Across matched frame gaps and thresholds; acceptance and residual are intentionally separate figures.')
# 41 historical low cadence common all-rate residual 
s=B[(B.source.str.contains('Phase10_Research_LowCadence_v1'))&(B.metric=='all_rates_common_mean_median_px')&(B.cohort.str.startswith('method '))].copy()
s[['method','threshold']]=s.cohort.str.extract(r'method (\w+); threshold ([\d.]+)');s['rate']=s.candidate.str.replace(' Hz','').astype(float)
f,axs=titlefig('Phase 10 historical — low-rate residual on all-rate common support',(12.5,5),3)
for ax,(thr,z) in zip(axs,s.groupby('threshold')):
 for j,(m,zz) in enumerate(z.groupby('method')):
  zz=zz.sort_values('rate');r=np.r_[zz.rate.to_numpy(),8.];v=np.r_[zz.candidate_value,zz.baseline_value.iloc[0]];ax.plot(r,v,'o-',color=colors[j],label=m)
 ax.set_xscale('log',base=2);ax.set_xticks([.5,1,2,4,8],['0.5','1','2','4','8']);ax.set_xlabel('Nominal Hz');ax.set_ylabel('Mean pair-median residual (px)');ax.set_title(thr+' half-res px');ax.legend(frameon=False)
save(f,'motion_lowrate_common_residual','Phase 10 historical — low-rate residual on all-rate common support',[H],'Historical common accepted pairs at all rates, per method and threshold. Selection-conditioned and image-plane only, not absolute pose.','Rate reduction is evaluated on common support rather than own-method residuals.')
# 42 historical mixed measurement/state rate quality and conditional geometry
s=B[B.source.str.contains('Phase10_Research_MixedCadence_v1')]
f,axs=titlefig('Phase 10 historical — mixed-cadence common sparse unobserved support',(13,6),2)
s=s[s.cohort=='common_sparse_unobserved']
for ax,metric,label in zip(axs,['agreement_pct','common_mean_px'],['Agreement (%)','Conditional center residual (px)']):
 q=s[s.metric==metric];labels=['D8 M0 age2']+[human(x) for x in q.candidate];v=np.r_[q.baseline_value.iloc[0],q.candidate_value]
 ax.barh(range(len(v)),v,color=[GREY]+[BLUE]*(len(v)-1));ax.set_yticks(range(len(v)),[wrap(x,19) for x in labels] if ax==axs[0] else []);ax.invert_yaxis();ax.set_xlabel(label)
save(f,'mixed_cadence_sparse_support','Phase 10 historical — mixed-cadence common sparse unobserved support',[H],'Matched common sparse-unobserved support; center residual conditional on successful common match. Proxy agreement is not ground truth.','Mixed measurement/propagation cadence comparison is separate from later adaptive-cadence acceptance gate.')
# 43 historical forecast horizon comparisons, one matched subset and variant
s=B[(B.source.str.contains('Phase10_Research_Forecast_v1'))&(B.cohort.str.startswith('common_CA;'))&(B.cohort.str.endswith('D8_M8'))].copy()
s['horizon']=s.cohort.str.extract(r'; ([\d.]+)s;').astype(float)
f,axs=titlefig('Phase 10 historical — archived constant-acceleration forecast comparisons',(11,5),2)
for ax,m,lab in zip(axs,['mean_ADE_px','mean_FDE_px'],['ADE (px)','FDE (px)']):
 q=s[s.metric==m]
 for j,method in enumerate(['CV','CP','KF','robust','CA','CA_blend25']):
  z=q[q.candidate==('CP' if method=='CV' else method)].sort_values('horizon');ax.plot(z.horizon,z.baseline_value if method=='CV' else z.candidate_value,'o-',color=colors[j],label=method)
 ax.set_xticks([.5,1,2]);ax.set_xlabel('Prediction horizon (s)');ax.set_ylabel(lab);ax.legend(frameon=False,fontsize=8,ncol=2)
save(f,'forecast_archive_common_ca','Phase 10 historical — archived constant-acceleration forecast comparisons',[H],'Common CA support for D8_M8, each horizon uses its own matched cohort. Camera-plane detector-proxy residual, not metric physical motion.','Historical candidate curves on common CA support; do not promote using a post hoc metric or subset.')
# receipt with files and verification
assert len(records)==43,len(records)
with (HERE/'quantitative_manifest.csv').open('w',encoding='utf-8',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(records[0]));w.writeheader();w.writerows(records)
assert len({r['sha256'] for r in records})==len(records)
checks=[]
for r in records:
 p=HERE/r['file'];assert hashfile(p)==r['sha256']
 with Image.open(p) as im:im.verify()
 for src,sha in zip(json.loads(r['sources']),json.loads(r['source_sha256'])):assert hashfile(Path(src))==sha
 checks.append({'figure_id':r['figure_id'],'width':r['width'],'height':r['height'],'sha256':r['sha256'],'verified':True})
receipt={'status':'PASS','figures':len(records),'unique_hashes':len(checks),'manifest_sha256':hashfile(HERE/'quantitative_manifest.csv'),'generator_sha256':hashfile(Path(__file__).resolve()),'checks':checks,'scope':'Derived plots from existing checkpoint tables only; each primary source table hashed. Source chain is retained in checkpoint manifests; no model inference.'}
(HERE/'quantitative_receipt.json').write_text(json.dumps(receipt,indent=2))
print('PASS',len(records),'figures',flush=True)
