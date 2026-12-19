from pathlib import Path
import csv,json
R=Path('/home/michael/DriveScene-phase7'); V=R/'results/v2'; S=V/'phase7_chat_review_20261216'; A=R/'docs/V2/artifacts/phase7'
for z in csv.DictReader((S/'plot_sources/F19.csv').open()):
 if int(z['epoch']) in [1,5,10,15,20,25,30]:print(z['model'],z['epoch'],round(float(z['fit_loss']),4))
print('expanded counts')
for x in ['train','development','test']:
 q=json.loads((V/f'phase67_scaling_data_{x}/summary.json').read_text())
 print(x,q['scenes'],q['frames'],q['logs'],q['trajectory_counts'])
print('original final subgroup header')
r=list(csv.DictReader((A/'final_audit_subgroups.csv').open()));print(sorted(set(z['group'] for z in r)))
print('expanded gates')
q=json.loads((V/'phase67_scaling_confirmation/summary.json').read_text());print(q['trajectory_gates'])
