"""Phase6G measured camera review candidates. No training/tuning, no PDF.
Scene selection is descriptive by held-out pooled HGB error, not a new evaluation.
"""
from pathlib import Path
import csv,json,hashlib,collections,shutil,math
import numpy as np
import cv2
from pyquaternion import Quaternion
R=Path(__file__).resolve().parents[2];V=R/'results/v2';D=Path('/home/michael/datasets/nuscenes_trainval')
O=V/'phase6_review_draft_v2';O.mkdir(exist_ok=False)
for n in ['raw_camera','measured_overlays','videos','plot_sources']:(O/n).mkdir()
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,a):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(a[0]),lineterminator='\n');w.writeheader();w.writerows(a)
preds=collections.defaultdict(list)
for r in read(V/'phase6_geometry_test/predictions.csv'):
 if r['method']=='hgb_l1':preds[r['scene'],int(r['frame'])].append(r)
raw={(r['scene'],int(r['frame']),r['id']):r for r in read(V/'phase6_motion_test/measurement_rows.csv')}
err=collections.defaultdict(list)
for r in read(V/'phase6_final_audit/verified_rows.csv'):
 if r['method']=='hgb_l1':err[r['scene']].append(float(r['vector_error_mps']))
rank=sorted([(n,len(v),float(np.mean(v))) for n,v in err.items() if len(v)>=20],key=lambda x:x[2])
assert len(rank)>=3
selected=[('lower_error',rank[0]),('middle_error',rank[len(rank)//2]),('higher_error',rank[-1])]
write(O/'plot_sources/scene_rank.csv',[dict(scene=n,n=k,vector_mae_mps=e) for n,k,e in rank])
write(O/'plot_sources/selected_scenes.csv',[dict(cohort=label,scene=n,n=k,vector_mae_mps=e) for label,(n,k,e) in selected])
manifest=[];cv2.setNumThreads(1)
def txt(im,t,x,y,scale=.52,c=(230,235,240),th=1):
 cv2.putText(im,t,(int(x),int(y)),cv2.FONT_HERSHEY_SIMPLEX,scale,c,th,cv2.LINE_AA)
def arrow(im,a,b,c):
 ok,p1,p2=cv2.clipLine((997,105,406,636),tuple(map(int,a)),tuple(map(int,b)));
 if ok:cv2.arrowedLine(im,p1,p2,c,2,cv2.LINE_AA,tipLength=.25)
for label,(n,num,mae) in selected:
 cache=V/'phase6_test_cache'/n;actor=V/'phase6_actor_test'/n
 for base in [cache,actor]:
  for k,h in json.loads((base/'summary.json').read_text())['sha256'].items():assert sha(base/k)==h
 frames=read(cache/'frames.csv');geo={int(x['frame']):x for x in json.loads((cache/'frame_geometry.json').read_text())}
 act=collections.defaultdict(dict)
 for a in read(actor/'actors_gap0.csv'):
  if a['status']=='observed':act[int(a['frame'])][a['id']]=a
 eligible=[int(f['frame']) for f in frames if any(p['reference_valid']=='1' for p in preds[n,int(f['frame'])])]
 assert len(eligible)>=3
 chosen={eligible[0],eligible[len(eligible)//2],eligible[-1]}
 video=O/'videos'/f'{label}_{n}.mp4';vw=cv2.VideoWriter(str(video),cv2.VideoWriter_fourcc(*'mp4v'),2.,(1440,810));assert vw.isOpened()
 for f in frames:
  i=int(f['frame']);src=D/f['image'];assert sha(src)==f['sha256'];im=cv2.imread(str(src));assert im is not None
  panel=np.full((810,1440,3),(26,36,46),np.uint8)
  image=cv2.resize(im,(960,540));panel[65:605,:960]=image
  txt(panel,f'DriveScene V2 | Phase 6 measured velocity | {n} | frame {i:02d}',18,30,.75,th=2)
  txt(panel,f'{label.replace("_"," ")} scene | {num} labeled comparisons | HGB mean vector error {mae:.2f} m/s',18,53,.55)
  # Local BEV scatter, not occupancy or footprints. Axis +x up +y left.
  x0,y0=1200,740;sc=7.9
  def pt(v):return (x0-v[1]*sc,y0-v[0]*sc)
  for xx in range(0,81,10):
   cv2.line(panel,tuple(map(int,pt([xx,25]))),tuple(map(int,pt([xx,-25]))),(60,74,84),1)
   txt(panel,str(xx)+'m',985,int(y0-xx*sc)-2,.4)
  for yy in range(-25,26,5):cv2.line(panel,tuple(map(int,pt([0,yy]))),tuple(map(int,pt([80,yy]))),(55,65,75),1)
  cv2.circle(panel,(x0,y0),6,(210,160,90),-1);txt(panel,'EGO',x0+10,y0+6,.45)
  g=geo[i];pose=g['ego_pose'];ep=np.array(pose['translation']);rot=Quaternion(pose['rotation']).rotation_matrix
  yaw=math.atan2(rot[1,0],rot[0,0]);Q=np.array([[math.cos(yaw),-math.sin(yaw)],[math.sin(yaw),math.cos(yaw)]])
  txt(panel,'World velocity in yaw-aligned axes',980,69,.54);txt(panel,'Cyan = HGB; amber = reference',980,87,.46)
  focus=[]
  for p in preds[n,i]:
   a=act[i][p['id']];r=raw[n,i,p['id']];box=np.array(json.loads(a['last_box']))*.6
   x1,y1,x2,y2=map(int,box);v=np.array([float(p['vx']),float(p['vy'])]);local=Q.T@v
   c=(230,212,75);cv2.rectangle(panel,(x1,y1+65),(x2,y2+65),c,2)
   txt(panel,f'#{p["id"]}',max(0,x1),max(78,y1+60),.45,c,1)
   q=Q.T@(np.array([float(a['raw_surface_x']),float(a['raw_surface_y'])])-ep[:2])
   if 0<=q[0]<80 and abs(q[1])<25:
    base=pt(q[:2]);cv2.circle(panel,tuple(map(int,base)),3,c,-1);arrow(panel,base,pt(q[:2]+local),c)
    if p['reference_valid']=='1':
     rv=Q.T@np.array([float(r['ref_vx']),float(r['ref_vy'])]);arrow(panel,base,pt(q[:2]+rv),(60,165,250))
   if p['reference_valid']=='1':focus.append(p)
  focus=sorted(focus,key=lambda p:float(p['vector_error_mps']),reverse=True)[:4]
  txt(panel,'Largest labeled errors in this frame (world XY, m/s):',18,632,.58)
  for j,p in enumerate(focus):
   r=raw[n,i,p['id']];txt(panel,f'ID {p["id"]} | HGB ({float(p["vx"]):+.2f}, {float(p["vy"]):+.2f}) | ref ({float(r["ref_vx"]):+.2f}, {float(r["ref_vy"]):+.2f}) | vector error {float(p["vector_error_mps"]):.2f}',18,658+j*24,.51)
  txt(panel,'Arrows show 1-second velocity vectors from measured surface point, not future predictions.',18,787,.50)
  vw.write(panel)
  if i in chosen:
   stem=f'{label}_{n}_frame{i:02d}';rawfile=O/'raw_camera'/f'{stem}.jpg';shutil.copy2(src,rawfile);assert sha(rawfile)==sha(src)
   out=O/'measured_overlays'/f'{stem}.jpg';assert cv2.imwrite(str(out),panel,[cv2.IMWRITE_JPEG_QUALITY,92])
   manifest.append(dict(cohort=label,scene=n,frame=i,source=str(src),source_sha256=sha(src),raw=str(rawfile.relative_to(O)),overlay=str(out.relative_to(O)),overlay_sha256=sha(out),frame_labeled=len([p for p in preds[n,i] if p['reference_valid']=='1'])))
 vw.release();cap=cv2.VideoCapture(str(video));assert int(cap.get(cv2.CAP_PROP_FRAME_COUNT))==len(frames);cap.release()
 print('REAL CAMERA REVIEW',label,n,num,mae,'frames',sorted(chosen),flush=True)
write(O/'camera_manifest.csv',manifest)
for path in [V/'phase6_motion_pilot/comparison.csv',V/'phase6_motion_train/comparison.csv',V/'phase6_adaptive_train/metrics.csv',V/'phase6_adaptive_development/metrics.csv',V/'phase6_geometry_train/metrics.csv',V/'phase6_geometry_development/metrics.csv',V/'phase6_final_audit/verified_comparison.csv',V/'phase6_final_audit/verified_gap_comparison.csv',V/'phase6_gap_development/comparison.csv',V/'phase6_final_audit/log_paired_counts.csv',V/'phase6_final_audit/summary.json']:
 shutil.copy2(path,O/'plot_sources'/(path.parent.name+'_'+path.name))
print('DRAFT',len(manifest),'raw/overlay pairs; 3 measured videos. No PDF.',flush=True)
