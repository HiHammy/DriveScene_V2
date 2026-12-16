from pathlib import Path
import csv, json, hashlib, shutil, math, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
R=Path(__file__).resolve().parents[2]; V=R/'results/v2'
S=V/'phase7_chat_review_20261216'; W=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase7_Review_Graphics')
D=Path('/home/michael/datasets/nuscenes_trainval'); O=S/'videos'
assert S.is_dir() and W.is_dir()
O.mkdir(exist_ok=False)
for sub in ['raw_camera','annotated','stills','sources']:(O/sub).mkdir()
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,rows):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
idx=read(V/'phase67_scaling_data_test/trajectory_index.csv')
lookup={(r['scene'],int(r['frame']),r['id']):i for i,r in enumerate(idx)}
data=np.load(V/'phase67_scaling_data_test/trajectory.npz')
pred=np.load(V/'phase67_scaling_confirmation/predictions.npz')
cases=read(S/'plot_sources/camera_cases.csv')
assert len(idx)==data['anchor'].shape[0] and len(cases)==3
methods=['Reference','Original CV-HGB','Expanded CV-HGB','LSTM']
colors=[(236,180,66),(159,172,189),(28,210,178),(107,169,252)]
navy=(16,25,39);panel=(24,37,54); muted=(158,178,200); white=(238,245,250)
fontdir=Path('/usr/share/fonts/truetype/dejavu')
def font(n,b=False):return ImageFont.truetype(str(fontdir/('DejaVuSans-Bold.ttf' if b else 'DejaVuSans.ttf')),n)
fonts={n:font(n) for n in [12,14,15,16,18,20,22,24,26,30]}
bold={n:font(n,True) for n in [14,16,18,20,22,24,26,30]}
FPS=10; CW,CH=1600,900; VW,VH=1920,1080
def text(draw,xy,s,n=18,fill=white,b=False):draw.text(xy,str(s),font=(bold if b else fonts)[n],fill=fill)
def lines(i):
 a=data['anchor'][i]; Q=data['rotation'][i]; ref=data['reference'][i]-data['reference_anchor'][i]
 return [ref@Q,(pred['old_cv_hgb'][i]-a)@Q,(pred['cv_hgb'][i]-a)@Q,(pred['lstm'][i]-a)@Q]
def video_writer(path,sz):
 w=cv2.VideoWriter(str(path),cv2.VideoWriter_fourcc(*'mp4v'),FPS,sz)
 assert w.isOpened(),path
 return w
def write_frames(w,im,n):
 x=cv2.cvtColor(np.asarray(im),cv2.COLOR_RGB2BGR)
 for _ in range(n):w.write(x)
def qa_video(p,n,sz):
 cap=cv2.VideoCapture(str(p));assert cap.isOpened()
 cnt=0
 while True:
  ok,fr=cap.read()
  if not ok:break
  assert (fr.shape[1],fr.shape[0])==sz
  cnt+=1
 fps=cap.get(cv2.CAP_PROP_FPS);cap.release()
 assert cnt==n and abs(fps-FPS)<.01,(p,cnt,n,fps)
 return cnt
def dashed(draw,pts,color,width=3):
 for a,b in zip(pts[:-1],pts[1:]):
  dx=b[0]-a[0];dy=b[1]-a[1];l=math.hypot(dx,dy)
  if l==0:continue
  for t in np.arange(0,l,11):
   u=min(t+6,l);draw.line((a[0]+dx*t/l,a[1]+dy*t/l,a[0]+dx*u/l,a[1]+dy*u/l),fill=color,width=width)
assets=[]; frame_rows=[]; point_rows=[]; previews=[]
for z in cases:
 sc=z['scene']; tid=z['id']; target=int(z['frame']); case=z['case']; stem=case.lower().replace(' ','_')+'_'+sc
 ff=sorted([r for r in read(V/'phase67_scaling_test_cache'/sc/'frames.csv') if r['camera']=='CAM_FRONT'],key=lambda r:int(r['frame']))
 aa=read(V/'phase67_scaling_actor_test'/sc/'actors_gap0.csv')
 byframe={}
 for a in aa:byframe.setdefault(int(a['frame']),[]).append(a)
 # Copy the precise existing frame and actor manifests, not a reconstructed approximation.
 shutil.copy2(V/'phase67_scaling_test_cache'/sc/'frames.csv',O/'sources'/f'{sc}_frame_manifest.csv')
 shutil.copy2(V/'phase67_scaling_actor_test'/sc/'actors_gap0.csv',O/'sources'/f'{sc}_actors_gap0.csv')
 # Fixed per-scene motion-only coordinate scale, including all saved target forecasts.
 vals=[np.zeros((1,2))]
 for f in ff:
  i=lookup.get((sc,int(f['frame']),tid))
  if i is not None:
   vals += [v[np.isfinite(v).all(axis=1)] for v in lines(i)]
 allv=np.concatenate(vals); bound=max(6,math.ceil(float(np.abs(allv).max())/5)*5)
 # Forward is vertical, lateral horizontal. Equal metric scale and a fixed symmetric axis.
 cx,cy=1579,518; half=234; scale=half/bound
 def project(p):return (int(round(cx-p[1]*scale)),int(round(cy-p[0]*scale)))
 raw=O/'raw_camera'/f'{stem}_CAM_FRONT.mp4'; anno=O/'annotated'/f'{stem}_forecast_review.mp4'
 wr=video_writer(raw,(CW,CH)); wa=video_writer(anno,(VW,VH))
 t0=int(ff[0]['timestamp_us']); times=[int(f['timestamp_us']) for f in ff]
 dt=np.median(np.diff(times))/1e6
 # 10 fps playback with held keyframes; actual time span rounded to nearest 0.1 s.
 boundaries=[round((t-t0)/1e6*FPS) for t in times]+[round((times[-1]-t0)/1e6*FPS+dt*FPS)]
 nframes=0; shown=0; supported=0
 for j,f in enumerate(ff):
  frame=int(f['frame']); ts=int(f['timestamp_us']); elapsed=(ts-t0)/1e6; rep=boundaries[j+1]-boundaries[j]; assert rep>=1
  source=D/f['image']; assert sha(source)==f['sha256'],source
  photo=Image.open(source).convert('RGB'); assert photo.size==(CW,CH)
  write_frames(wr,photo,rep)
  im=Image.new('RGB',(VW,VH),navy); dr=ImageDraw.Draw(im)
  text(dr,(38,22),'DRIVESCENE V2  /  PHASE 7',30,b=True); text(dr,(38,61),'REAL CAMERA  +  FROZEN TRAJECTORY FORECASTS',16,muted)
  text(dr,(1260,28),f'{case.upper()}   /   {sc}',24,b=True);text(dr,(1260,61),f'Frame {frame:02d}  |  {elapsed:05.2f} s  |  target #{tid}',18,muted)
  # Camera image only; never project motion-only curves into image space.
  x0,y0=38,110; iw,ih=1192,670
  cam=photo.resize((iw,ih),Image.Resampling.LANCZOS); cd=ImageDraw.Draw(cam)
  observed={a['id']:a for a in byframe.get(frame,[]) if a['status']=='observed'}
  # Other current observations: muted boxes; only measured target highlighted.
  for oid,a in observed.items():
   if oid==tid:continue
   try:
    q=json.loads(a['last_box']); bb=(q[0]*iw/CW,q[1]*ih/CH,q[2]*iw/CW,q[3]*ih/CH)
    if all(math.isfinite(v) for v in bb):cd.rectangle(bb,outline=(149,167,180),width=1)
   except (ValueError,TypeError,KeyError):pass
  a=observed.get(tid)
  if a:
   q=json.loads(a['last_box']); bb=tuple(q[k]*(iw/CW if k%2==0 else ih/CH) for k in range(4))
   cd.rectangle(bb,outline=colors[2],width=5); xx=max(0,min(iw-160,int(bb[0])));yy=max(0,int(bb[1])-27)
   cd.rectangle((xx,yy,xx+155,yy+27),fill=(12,53,55));text(cd,(xx+6,yy+3),f'TARGET #{tid}',16,colors[2],True)
  im.paste(cam,(x0,y0));dr=ImageDraw.Draw(im)
  dr.rectangle((x0,y0,x0+iw,y0+ih),outline=(60,80,101),width=2)
  text(dr,(x0,798),'CAM_FRONT  |  Actual nuScenes keyframe',20,b=True)
  text(dr,(x0,828),'Teal: selected current observed track  •  Gray: other current observed tracks',16,muted)
  i=lookup.get((sc,frame,tid)); valid=i is not None and idx[i]['reference_valid']=='1'
  if i is not None:shown+=1
  if valid:supported+=1
  dr.rounded_rectangle((1253,110,1880,1002),radius=16,fill=panel)
  text(dr,(1276,133),'EGO-ALIGNED MOTION',24,b=True);text(dr,(1276,166),'Common origin at current actor; not a map',16,muted)
  # Equal scale chart, forward up and left left.
  xL,yT,xR,yB=cx-half,cy-half,cx+half,cy+half
  dr.rectangle((xL,yT,xR,yB),fill=(12,23,35),outline=(64,83,103))
  step=bound/2
  for k in range(-2,3):
   t=k*step; u,v=project((t,t))
   dr.line((xL,v,xR,v),fill=(44,63,82),width=1); dr.line((u,yT,u,yB),fill=(44,63,82),width=1)
   text(dr,(xL-48,v-8),f'{t:g}',12,muted);text(dr,(u-12,yB+8),f'{t:g}',12,muted)
  dr.line((cx,yT,cx,yB),fill=(96,116,134),width=2);dr.line((xL,cy,xR,cy),fill=(96,116,134),width=2)
  text(dr,(xL,230),'↑ Forward displacement (m)',16,muted);text(dr,(cx-93,yB+31),'← Left displacement (m)',14,muted)
  dr.ellipse((cx-5,cy-5,cx+5,cy+5),fill=white)
  errs={}
  if i is not None:
   for m,vv,c in zip(methods,lines(i),colors):
    if m=='Reference' and not valid:continue
    if not np.isfinite(vv).all():continue
    coords=[project(p) for p in np.vstack([np.zeros((1,2)),vv])]
    if m=='Reference':dashed(dr,coords,c,4)
    else:dr.line(coords,fill=c,width=3)
    for u,v in coords[1:]:dr.ellipse((u-3,v-3,u+3,v+3),fill=c)
    u,v=coords[-1];dr.ellipse((u-6,v-6,u+6,v+6),outline=c,width=2)
    for k,pt in enumerate(vv):
     point_rows.append(dict(scene=sc,frame=frame,track_id=tid,method=m,step=k+1,query_time_s=float(data['query_times'][i,k]),forward_m=float(pt[0]),left_m=float(pt[1]),reference_valid=int(valid)))
   if valid:
    ref=lines(i)[0]
    for m,vv in zip(methods[1:],lines(i)[1:]):errs[m]=float(np.linalg.norm(vv-ref,axis=1).mean())
  for j2,(m,c) in enumerate(zip(methods,colors)):
   yy=812+j2*37;dr.line((1283,yy+10,1319,yy+10),fill=c,width=4)
   text(dr,(1331,yy),m+(' (offline)' if m=='Reference' else ''),16,c)
   if m in errs:text(dr,(1734,yy),f'{errs[m]:.2f} m',16,white,True)
  if i is None:
   dr.rounded_rectangle((1370,458,1790,574),radius=10,fill=(24,37,54),outline=(77,98,120))
   text(dr,(1415,480),'NO SAVED TARGET FORECAST',18,muted,True)
   text(dr,(1407,514),'No path fabricated for this frame',16,muted)
  text(dr,(1281,967),'Motion ADE shown only when reference is supported.',14,muted)
  # Bottom information strip.
  dr.rounded_rectangle((38,871,1230,1002),radius=14,fill=panel)
  status='CURRENT OBSERVATION' if a else 'TARGET NOT CURRENTLY OBSERVED'
  text(dr,(58,892),status,20,colors[2] if a else muted,True)
  if i is not None:
   text(dr,(58,924),f"Saved forecast  |  {idx[i]['history_count']} history observations  |  range {float(idx[i]['range_m']):.1f} m",18)
   text(dr,(58,955),'Reference support: '+('complete six-step chain (evaluation only)' if valid else 'unavailable; predictions only'),16,muted)
  else:text(dr,(58,934),'No eligible saved forecast for this target at the current frame.',18,muted)
  text(dr,(38,1031),'Actual camera keyframes at ~2 Hz; 10 fps playback holds frames. No interpolation or model retraining.',16,muted)
  text(dr,(1350,1031),'Forecast horizon: ~3 seconds',16,muted)
  write_frames(wa,im,rep);nframes+=rep
  frame_rows.append(dict(case=case,scene=sc,frame=frame,track_id=tid,timestamp_us=ts,elapsed_s=elapsed,repeat_count=rep,source_image=f['image'],source_sha256=f['sha256'],observed=int(a is not None),forecast_available=int(i is not None),reference_valid=int(valid),original_cv_ade_m=errs.get(methods[1],''),expanded_cv_ade_m=errs.get(methods[2],''),lstm_ade_m=errs.get(methods[3],'')))
  if frame==target:
   pp=O/'stills'/f'{stem}_forecast.png';im.save(pp);previews.append(pp)
   assert i is not None and valid
 wr.release();wa.release()
 assert nframes==boundaries[-1]
 for p,sz,kind in [(raw,(CW,CH),'raw_camera_keyframes'),(anno,(VW,VH),'annotated_frozen_forecast')]:
  qa_video(p,nframes,sz)
  assets.append(dict(case=case,scene=sc,track_id=tid,kind=kind,path=str(p.relative_to(S)),codec='mp4v',width=sz[0],height=sz[1],fps=FPS,frames=nframes,duration_s=nframes/FPS,source_keyframes=len(ff),forecast_keyframes=shown,reference_supported_keyframes=supported,bytes=p.stat().st_size,sha256=sha(p)))
 print(sc,case,'keyframes',len(ff),'video frames',nframes,'duration',nframes/FPS,'forecast',shown,'supported',supported,flush=True)
write(O/'sources/frame_timeline_and_errors.csv',frame_rows)
write(O/'sources/forecast_points_local.csv',point_rows)
write(O/'video_manifest.csv',assets)
# Contact sheet of exactly the generated full-resolution annotation stills.
sheet=Image.new('RGB',(1280,3*720),navy)
for j,p in enumerate(previews):sheet.paste(Image.open(p).resize((1280,720),Image.Resampling.LANCZOS),(0,j*720))
sheet.save(O/'stills/real_scene_contact_sheet.jpg',quality=92)
(O/'README.md').write_text('''# Phase 7 real-scene video evidence

Three distinct real nuScenes CAM_FRONT scenes; raw camera-keyframe clips and annotated frozen-prediction clips. Full scenes retained, not just successful frames. Source recordings are keyframes (~2 Hz); no sweeps are locally available. 10 fps MP4 repeats frames using recorded timestamps rounded to the nearest 0.1 s. No optical-flow interpolation. No new model inference or training.

The right panel plots actor-relative ground-plane displacement in current ego axes, not pixel-projected trajectories or an ego-planning path. Reference (gold dashed) is annotation-derived future motion and available only during offline evaluation. For comparison all paths share a displacement origin. If there is no frozen forecast for the chosen actor, the panel explicitly indicates that fact. Hypothesis-only boxes are not drawn as current observations. Gray boxes show other currently observed tracks, not forecasts. Three cases were selected after evaluation to illustrate improvement, near parity, and regression. They are descriptive examples, not an estimate of overall prevalence.

Source frame hashes, timestamps, repeat counts, reference eligibility, per-window errors and all displayed path points are in sources/. The original camera frames remain in the local nuScenes dataset. No dataset imagery or video is pushed to GitHub. Video format MPEG-4 Part 2 (mp4v) in MP4 because H.264 encoder not installed. All output frames decoded and verified.
''')
# Record SHA256 for all new files, then mirror and validate.
inv=[dict(path=str(p.relative_to(S)),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(O.rglob('*')) if p.is_file()]
write(O/'inventory.csv',inv)
shutil.copytree(O,W/'videos')
for r in inv:assert sha(W/r['path'])==r['sha256']==sha(S/r['path'])
print('VIDEO EXPORT COMPLETE',len(assets),'videos',sum(x['bytes'] for x in assets),'video bytes',len(inv),'files',flush=True)
