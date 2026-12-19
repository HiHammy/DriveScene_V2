from pathlib import Path
import csv,json
R=Path('/home/michael/DriveScene-phase7'); A=R/'docs/V2/artifacts/phase7'; B=R/'docs/V2/artifacts/phase67_scaling'
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
for n in ['train_comparison.csv','temporal_train_metrics.csv','kinematic_development_comparison.csv','refinement_development_metrics.csv','temporal_development_metrics.csv','final_audit_verified_metrics.csv','final_audit_subgroups.csv']:
 r=read(A/n);print(n, list(r[0]))
 print(*[x for x in r if str(x.get('horizon_s',x.get('horizon',''))) in ('3','3.0') and x.get('group','all')=='all'][:14],sep='\n')
for n in ['learning_curve_trajectory.csv','confirmation_paired_log_bootstrap.csv']:
 r=read(B/n);print(n,list(r[0]))
 if n.startswith('learning'):
  print(*[x for x in r if str(x.get('horizon_s','')) in ('3','3.0') and x.get('group')=='all' and x.get('partition')=='development'][:35],sep='\n')
for n in ['train_summary.json','final_audit_summary.json','temporal_train_summary.json']:
 x=json.loads((A/n).read_text()); print(n, {k:v for k,v in x.items() if k in ['counts','anchor_mae_m','parameters','model_parameters','scope','verified_source_files','max_replay_difference_m']})
print('environments')
for p in Path('/home/michael').glob('**/bin/python'):
 if 'site-packages' not in str(p):print(p)
