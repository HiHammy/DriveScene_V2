from pathlib import Path
import csv
R=Path('/home/michael/DriveScene-phase7');V=R/'results/v2';S=V/'phase7_chat_review_20261216'
print((S/'videos/video_manifest.csv').read_text())
p=R/'docs/V2/artifacts/phase67_scaling/confirmation_paired_log_bootstrap.csv'
for r in csv.DictReader(p.open()):
 if r.get('domain')=='trajectory' and r.get('candidate') in ['cv_hgb','lstm']:print(r)
print('draft status', (S/'review_status.json').read_text())
