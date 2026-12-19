from pathlib import Path
import cv2, numpy as np, csv, json, hashlib
base=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase9_Evidence')
out=base.parent/'DriveScene_Phase9_Report_Review'
W,H=270,152
families=['lead_braking','pedestrian_crossing','occlusion_reappearance','merge_cut_in','weather']
support=json.loads((base/'9X/collection/audit.json').read_text())
unsupported=set(support['unsupported_episodes'])
def frame(path, frac):
    v=cv2.VideoCapture(str(path))
    if not v.isOpened(): raise RuntimeError(path)
    n=int(v.get(cv2.CAP_PROP_FRAME_COUNT)); fps=v.get(cv2.CAP_PROP_FPS)
    k=round((n-1)*frac); v.set(cv2.CAP_PROP_POS_FRAMES,k)
    ret,img=v.read();v.release()
    if not ret: raise RuntimeError((path,k))
    pic=cv2.resize(img,(W,H),interpolation=cv2.INTER_AREA)
    return pic, k/fps
def strip(path, label):
    parts=[]
    for f in (0,.5,1):
        p,t=frame(path,f)
        panel=np.full((H+24,W,3),245,np.uint8);panel[24:]=p
        cv2.putText(panel,f'{label}  {t:.1f}s',(5,17),cv2.FONT_HERSHEY_SIMPLEX,.43,(20,20,20),1,cv2.LINE_AA);parts.append(panel)
    return np.hstack(parts)
def write(name,rows,title):
    a=np.vstack(rows)
    header=np.full((45,a.shape[1],3),235,np.uint8)
    cv2.putText(header,title,(10,28),cv2.FONT_HERSHEY_SIMPLEX,.73,(20,20,20),2,cv2.LINE_AA)
    target=out/name;assert cv2.imwrite(str(target),np.vstack([header,a]));return target
fresh=list((base/'9X/raw_clips').glob('*.mp4'))
cat=list(csv.DictReader((base/'9H/video_catalog.csv').open()))
for family in families:
    rows=[]
    for i in range(8):
        pair=[]
        for cond in ('challenge','control'):
            e=f'fresh_{family}_{i:02d}_{cond}'
            label=f'{i:02d} {cond}'+(' UNSUPPORTED' if e in unsupported else '')
            pair.append(strip(base/'9X/raw_clips'/f'{e}.mp4',label))
        rows.append(np.hstack(pair))
    write(f'9X_{family}_all_pairs.png',rows,f'9X raw RGB review: {family} | all 8 pairs | left challenge, right control')
    rows=[]
    for r in cat:
        if r['family']!=family:continue
        rows.append(np.hstack([strip(Path(r['raw']),r['selection']+' raw'),strip(Path(r['overlay']),'tracking overlay')]))
    write(f'9H_{family}_raw_tracking.png',rows,f'9H original holdout: {family} | illustrative depth extremes')
    print(f'Completed {family} contact sheets',flush=True)
print('Contact sheets complete; originals unchanged',flush=True)
