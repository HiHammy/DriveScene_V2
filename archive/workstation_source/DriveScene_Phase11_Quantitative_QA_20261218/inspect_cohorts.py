import pandas as pd
from pathlib import Path
R=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase11_Audit/Final_Synthesis_20261218_v4')
a=pd.read_csv(R/'master_ablation_matrix.csv')
for phase in [2,3,4,5,6,7,8,9,10]:
 d=a[a.phase==phase]; print('phase',phase); print(d.groupby(['cohort','kind']).size().to_string())
 if phase in [2,9,10]:
  for (b,c,m),q in d.groupby(['baseline','candidate','metric']):
   if (phase==2 and b=='raw' and c!='adapted') or (phase==9 and c in ['adapted','burst2s','depth_bias20','iid20'] and m in ['depth_mae_m','ade']) or (phase==10 and (c=='robust_gate' and m=='disp_FDE' or b.startswith('D8') and m=='agreement_pct')):
    print(b,c,m,':',q[['cohort','baseline_value','candidate_value','baseline_denominator','candidate_denominator','clusters','ci_low','ci_high']].to_string(index=False))
d=pd.read_csv(R/'editorial_evidence/phase10_historical_matched_contrasts.csv')
for src,q in d.groupby('source'):print(src.split('/')[-2],q.groupby('cohort').size().to_string(),sep='\n')
print(pd.read_csv(R/'historical_hash_rechecks.csv').groupby(['archive','type']).size())
print(pd.read_csv(R/'targeted_case_review_register.csv').groupby(['phase','visual_status']).size())
