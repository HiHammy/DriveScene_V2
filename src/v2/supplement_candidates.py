from pathlib import Path
import csv,cv2,numpy as np
base=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase10_Footage')
root=base/'Phase10_Research_Run_v1';intake=base/'Phase10_Intake';out=root/'privacy_reduced_visual_audit'
with (root/'freeze/candidate_features_private.csv').open() as f:candidates=list(csv.DictReader(f))
with (root/'freeze/clip_manifest_private.csv').open() as f:primary=list(csv.DictReader(f))
eligible=[r for r in candidates if all(int(r['chronology_index'])!=int(p['chronology_index']) and (r['group']!=p['drive_group'] or abs(int(r['chronology_index'])-int(p['chronology_index']))>=2) for p in primary)]
with (out/'supplement_eligible_candidates.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(eligible[0]));w.writeheader();w.writerows(eligible)
for k in range((len(eligible)+19)//20):
 sheet=np.full((5*144,4*168,3),20,np.uint8)
 for n,r in enumerate(eligible[k*20:(k+1)*20]):
  cap=cv2.VideoCapture(str(intake/r['relative_path']));cap.set(cv2.CAP_PROP_POS_FRAMES,int(r['frames'])//2);ok,im=cap.read();cap.release();assert ok
  im=cv2.resize(cv2.GaussianBlur(cv2.resize(im,(84,63),interpolation=cv2.INTER_AREA),(3,3),.6),(168,126),interpolation=cv2.INTER_NEAREST)
  y=n//4*144;x=n%4*168;sheet[y:y+126,x:x+168]=im
  cv2.putText(sheet,r['candidate_id'],(x+5,y+140),cv2.FONT_HERSHEY_SIMPLEX,.4,(240,240,240),1)
 cv2.imwrite(str(out/f'supplement_candidates_{k+1}.png'),sheet)
print('eligible',len(eligible))
