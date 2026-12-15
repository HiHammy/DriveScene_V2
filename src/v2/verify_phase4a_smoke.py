from pathlib import Path
import csv,json,hashlib,shutil,collections
import numpy as np
from PIL import Image
from prepare_phase4_smoke_reference import project
from phase4_diagnostic_metrics import assign,valid
R=Path(__file__).resolve().parents[2];O=R/'results/v2/phase4a_smoke';D=Path('/home/michael/datasets/nuscenes')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def read(n):
 with (O/n).open() as f:return list(csv.DictReader(f))
def write(p,rows):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
# Analytical projection cases: wholly visible cube, behind camera, clipping at image edge, near-plane crossing.
from itertools import product
K=np.array([[100,0,50],[0,100,50],[0,0,1.]])
c=np.array(list(product([-1,1],[-1,1],[10,12]))).T
assert np.allclose(project(c,K,100,100),[40,40,60,60])
assert project(c-np.array([[0],[0],[20]]),K,100,100) is None
b=project(c+np.array([[4],[0],[0]]),K,100,100);assert b is not None and b[2]==100
q=np.array(list(product([-.2,.2],[-.2,.2],[-.1,1]))).T
assert np.allclose(project(q,K,100,100),[0,0,100,100])
frames=read('frames.csv');refs=read('references.csv');detections=read('detections.csv');counts=read('detection_frame_counts.csv')
fkeys={(x['scene'],x['frame']):x for x in frames};assert len(fkeys)==81
assert len(refs)==713 and len(detections)==983
for r in refs+detections:
 assert r['sample_token']==fkeys[r['scene'],r['frame']]['sample_token']
assert len({(x['scene'],x['frame'],x['detection_id']) for x in detections})==len(detections)
assert len({(x['scene'],x['frame'],x['instance_id']) for x in refs})==len(refs)
def obj(r,idk):return dict(id=r[idk],class_id=int(r['class_id']),box=[float(r[k]) for k in ('x1','y1','x2','y2')])
rg=collections.defaultdict(list);pg=collections.defaultdict(list)
for r in refs:rg[r['scene'],r['frame']].append(r)
for r in detections:pg[r['scene'],r['frame']].append(r)
events=[]
for row in counts:
 k=row['scene'],row['frame'];g=[obj(r,'instance_id') for r in rg[k] if r['status']=='eligible'];ig=[obj(r,'instance_id') for r in rg[k] if r['status']!='eligible'];p=[obj(r,'detection_id') for r in pg[k]]
 matches=assign(g,p);u={i for i,j in matches};v={j for i,j in matches}
 ign={j for j,z in enumerate(p) if j not in v and any(valid(x,z,.5) for x in ig)}
 for name,value in [('matched',len(matches)),('missed',len(g)-len(matches)),('unmatched_nonignored',len(p)-len(matches)-len(ign)),('ignored',len(ign))]:assert int(row[name])==value
 from phase4_diagnostic_metrics import iou
 def add(a,b,kind,ov=''):events.append(dict(scene=k[0],frame=k[1],reference_id=a,detection_id=b,status=kind,iou=ov))
 for i,j in matches:add(g[i]['id'],p[j]['id'],'matched',iou(g[i]['box'],p[j]['box']))
 for i,x in enumerate(g):
  if i not in u:add(x['id'],'','missed')
 for j,x in enumerate(p):
  if j not in v:add('',x['id'],'ignored' if j in ign else 'unmatched')
write(O/'detection_match_events.csv',events)
assert collections.Counter(x['status'] for x in events)=={'matched':346,'missed':116,'unmatched':594,'ignored':43}
write(O/'source_image_hashes.csv',[dict(scene=x['scene'],frame=x['frame'],path=str(D/x['image']),sha256=sha(D/x['image'])) for x in frames])
for p in (O/'reviews').glob('*.jpg'):
 with Image.open(p) as im:im.verify()
W=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase4_Evidence/01_phase4a_smoke')
assert not W.exists()
# Preserve exact inputs and outputs, script provenance and configs.
for name in ['prepare_phase4_split.py','prepare_phase4_smoke_reference.py','phase4_diagnostic_metrics.py','cache_phase4_smoke_detections.py','verify_phase4a_smoke.py']:
 dest=O/'source_scripts'/name;dest.parent.mkdir(exist_ok=True);shutil.copy2(R/'src/v2'/name,dest)
for name in ['phase4_split.json','phase4_detector_smoke.json']:
 dest=O/'configs'/name;dest.parent.mkdir(exist_ok=True);shutil.copy2(R/'configs/v2'/name,dest)
(O/'README.txt').write_text('Phase 4A smoke gate only. Read frames.csv, references.csv, detections.csv, detection_frame_counts.csv and detection_match_events.csv in Excel. references are clipped projected 3D annotation cuboids, not tight manual visible 2D boxes. Missing reference annotation does not prove a detection is false. All detections >=0.10 cached with frozen YOLO. No tracker outputs or final holdout data. Source image hashes identify original RGB files (not duplicated). Diagnostic IDF1/MOTA not yet compared against standard TrackEval; no HOTA implemented. All data paths and source scripts retained.\n')
verify={'projection_analytical_tests':4,'synthetic_cases':8,'decoded_frames':81,'annotation_rows':len(refs),'detection_rows':len(detections),'events':len(events),'all_frame_counts_match':True,'source_image_hashes':81,'review_images':len(list((O/'reviews').glob('*.jpg'))),'scope':'Recomputed matching counts from archived records using same diagnostic matcher; not an independent metric-library cross-check. No holdout read or inference rerun.'}
(O/'verification.json').write_text(json.dumps(verify,indent=2)+'\n')
files=[p for p in O.rglob('*') if p.is_file()]
write(O/'inventory.csv',[dict(path=str(p.relative_to(O)),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files)])
shutil.copytree(O,W)
for p in O.rglob('*'):
 if p.is_file():assert sha(p)==sha(W/p.relative_to(O))
print('VERIFIED',json.dumps(verify),'files',len(files)+1,'bytes',sum(p.stat().st_size for p in O.rglob('*') if p.is_file()),flush=True)
