import pandas as pd
from pathlib import Path
R=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase11_Audit/Final_Synthesis_20261218_v4')
a=pd.read_csv(R/'master_ablation_matrix.csv')
for phase,d in a.groupby('phase'):
 print('\nPHASE',phase)
 for (b,c),q in d.groupby(['baseline','candidate']): print(b,c,':',list(q.metric.unique()), '; cohorts',len(q.cohort.unique()))
print('prior figs')
print(pd.read_csv(R/'editorial_evidence/figure_manifest.csv')[['figure_id','title']].to_string(index=False))
print('HIST PHASE10:')
d=pd.read_csv(R/'editorial_evidence/phase10_historical_matched_contrasts.csv')
for src,q in d.groupby('source'):print(src.split('/')[-2],len(q),list(q.metric.unique()),len(q.cohort.unique()),list(q.baseline.unique()),list(q.candidate.unique()))
print('other sources')
for n in ['measurement_truth_per_log.csv','measurement_truth_log_bootstrap.csv','metric_forecast_leave_one_log_out.csv','targeted_case_review_register.csv','phase10_reference_frame_diagnostics.csv','experiment_artifact_inventory.csv','historical_hash_rechecks.csv','final_reconciliation_checks.csv']:
 d=pd.read_csv(R/n); print(n,len(d),d.columns.tolist());print(d.select_dtypes('object').nunique().to_dict())
