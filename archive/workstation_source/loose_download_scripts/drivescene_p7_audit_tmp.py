from pathlib import Path
import json,csv
import cv2, numpy as np
R=Path('/home/michael/DriveScene-phase7');V=R/'results/v2';A=R/'docs/V2/artifacts/phase7'
print('CV2',cv2.__version__)
for x in ['train','development','test']:
 p=V/f'phase67_scaling_data_{x}/summary.json';z=json.loads(p.read_text());print(x,z['scenes'],z['frames'],z['logs'],z['trajectory_counts'])
r=list(csv.DictReader((A/'final_audit_subgroups.csv').open()))
print('groups',sorted(set(x['group'] for x in r)))
for n in ['initial_inventory.csv','temporal_train_inventory.csv','development_inventory.csv','final_test_inventory.csv']:
 p=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase7_Evidence')/n;print(n,p.open().readline(),p.open().readlines()[1][:230])
p=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase67_Scaling_Evidence/inventory.csv');print(p.exists(),p.open().readline() if p.exists() else '')
