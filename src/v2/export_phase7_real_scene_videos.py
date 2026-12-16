from pathlib import Path
import csv,json,hashlib,shutil
import cv2,numpy as np
R=Path(__file__).resolve().parents[2];V=R/'results/v2';S=V/'phase7_chat_review_20261216';W=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase7_Review_Graphics')
D=V/'phase67_scaling_data_test';O=V/'phase67_scaling_confirmation';DS=Path('/home/michael/datasets/nuscenes_trainval')
def read(p):
 with p.open(newline='') as f:return list(csv.DictReader(f))
def write(p,r):
 assert r
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(r[0]));w.writeheader();w.writerows(r)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
for z in read(S/'inventory.csv'):assert sha(S/z['path'])==sha(W/z['path'])==z['sha256'],z['path']
P=S/'real_scene_videos';assert not P.exists();P.mkdir()
a=np.load(D/'trajectory.npz');p=np.load(O/'predictions.npz');idx=read(D/'trajectory_index.csv')
keys={(z['scene'],z['frame'],z['id']):i for i,z in enumerate(idx)};ok=np.isfinite(a['reference']).all((1,2))
assert ok.sum()==3370
models=['old_cv_hgb','cv_hgb','lstm'];colors={'old_cv_hgb':(148,132,120),'cv_hgb':(131,127,8),'lstm':(175,124,71),'Reference':(55,152,217)}
labels={'old_cv_hgb':'Original CV-HGB','cv_hgb':'Expanded CV-HGB','lstm':'LSTM','Reference':'Reference (evaluation only)'}
def trajectories(i):
 anchor=a['anchor'][i];r=a['rotation'][i]
 out={m:(p[m][i]-anchor)@r for m in models}
 if ok[i]:out['Reference']=(a['reference'][i]-a['reference_anchor'][i])@r
 return out
def text(im,t,x,y,c=(240,245,248),scale=.55,th=1):cv2.putText(im,t,(x,y),cv2.FONT_HERSHEY_SIMPLEX,scale,c,th,cv2.LINE_AA)
def writer(path,size):
 v=cv2.VideoWriter(str(path),cv2.VideoWriter_fourcc(*'mp4v'),2.0,size);assert v.isOpened(),path;return v
def inspect(path,expected):
 cap=cv2.VideoCapture(str(path));count=0
 while True:
  ret,im=cap.read()
  if not ret:break
  assert im is not None;count+=1
 fps=cap.get(cv2.CAP_PROP_FPS);cap.release();assert count==expected and abs(fps-2)<.001,(path,count,fps)
 return count
cases=read(S/'plot_sources/camera_cases.csv');manifest=[];fm=[];pts=[];assets=read(S/'review_asset_manifest.csv')
for j,case in enumerate(cases,1):
 sc=case['scene'];tid=case['id'];center=int(case['frame']);folder=P/f'{j:02d}_{sc}_track{tid}';folder.mkdir();(folder/'camera_frames').mkdir();(folder/'annotated_frames').mkdir()
 frames=sorted([z for z in read(V/'phase67_scaling_test_cache'/sc/'frames.csv') if z['camera']=='CAM_FRONT'],key=lambda z:int(z['frame']))
 actor=read(V/'phase67_scaling_actor_test'/sc/'actors_gap0.csv');byframe={}
 for z in actor:
  if z['status']=='observed':byframe.setdefault(z['frame'],[]).append(z)
 sel=[keys[(sc,z['frame'],tid)] for z in frames if (sc,z['frame'],tid) in keys]
 assert sel
 extent=max(5,max(float(np.max(np.abs(x))) for i in sel for x in trajectories(i).values())*1.10);extent=float(np.ceil(extent/5)*5)
 rawpath=folder/'camera_only.mp4';overpath=folder/'camera_and_forecasts.mp4';raw=writer(rawpath,(1600,900));over=writer(overpath,(1280,720))
 supported=available=0
 for z in frames:
  fr=z['frame'];source=DS/z['image'];assert sha(source)==z['sha256'];rawjpg=folder/'camera_frames'/f'{int(fr):03d}.jpg';shutil.copy2(source,rawjpg);assert sha(rawjpg)==z['sha256']
  original=cv2.imread(str(rawjpg));assert original.shape==(900,1600,3);raw.write(original)
  im=original.copy();focus=False
  for ar in byframe.get(fr,[]):
   b=np.round(json.loads(ar['last_box'])).astype(int);isfocus=ar['id']==tid
   c=(230,220,0) if isfocus else (160,160,160);cv2.rectangle(im,tuple(b[:2]),tuple(b[2:]),c,5 if isfocus else 2)
   if isfocus:
    focus=True;text(im,'Track '+tid,int(b[0]),max(24,int(b[1])-8),c,.9,2)
  canvas=np.full((720,1280,3),245,np.uint8);canvas[:70]=[53,38,20];canvas[70:550,:854]=cv2.resize(im,(854,480))
  text(canvas,f'{case["case"]} | {sc} | camera frame {int(fr):02d}/{int(frames[-1]["frame"]):02d} | target track {tid}',15,28,scale=.76,th=2)
  text(canvas,'Real nuScenes camera keyframes | nominal 2 FPS playback | not inference throughput',15,54,scale=.56)
  text(canvas,'Future displacement, common origin (m)',870,95,(30,40,50),.52,1)
  origin=(1065,320);scale=170/extent
  cv2.rectangle(canvas,(880,135),(1250,505),(206,212,216),1)
  for n in [-1,-.5,0,.5,1]:
   x=int(origin[0]+170*n);y=int(origin[1]-170*n)
   cv2.line(canvas,(x,150),(x,490),(220,224,226),1);cv2.line(canvas,(895,y),(1235,y),(220,224,226),1)
   text(canvas,f'{extent*n:g}',x-12,520,(75,85,95),.40)
   text(canvas,f'{extent*n:g}',872,y+4,(75,85,95),.38)
  text(canvas,'Forward displacement (m)',950,541,(30,40,50),.47)
  i=keys.get((sc,fr,tid));available+=int(i is not None);supported+=int(i is not None and ok[i])
  if i is not None:
   tr=trajectories(i)
   for m,x in tr.items():
    xy=np.vstack([np.zeros(2),x]);pix=np.round(np.c_[origin[0]+xy[:,0]*scale,origin[1]-xy[:,1]*scale]).astype(np.int32)
    cv2.polylines(canvas,[pix],False,colors[m],2,cv2.LINE_AA)
    for q in pix:cv2.circle(canvas,tuple(q),3,colors[m],-1,cv2.LINE_AA)
    for k,v in enumerate(x):pts.append(dict(case=j,scene=sc,frame=fr,id=tid,method=m,step=k+1,elapsed_s=float(a['query_times'][i,k]),local_dx_m=float(v[0]),local_dy_m=float(v[1])))
   if ok[i]:
    cv=float(np.linalg.norm(tr['cv_hgb']-tr['Reference'],axis=1).mean());ls=float(np.linalg.norm(tr['lstm']-tr['Reference'],axis=1).mean())
    text(canvas,f'Motion ADE: CV-HGB {cv:.3f} m | LSTM {ls:.3f} m',15,580,(30,40,50),.77,2)
   else:text(canvas,'Forecast available; complete reference unavailable',15,580,(30,40,50),.67)
  else:text(canvas,'No eligible forecast for target ID',885,315,(30,40,50),.53)
  for k,m in enumerate([*models,'Reference']):
   y=561+k*24;cv2.line(canvas,(885,y),(906,y),colors[m],3);text(canvas,labels[m],913,y+4,(30,40,50),.44)
  text(canvas,'Cyan: current target box; gray: other observed tracks. No stale boxes.',15,617,(30,40,50),.53)
  text(canvas,'Axes fixed within each scene. Paths are predicted motion, not camera-plane projections.',15,645,(30,40,50),.49)
  text(canvas,'Reference uses future labels only for evaluation; no future labels enter inference.',15,675,(30,40,50),.49)
  out=folder/'annotated_frames'/f'{int(fr):03d}.png';assert cv2.imwrite(str(out),canvas);over.write(canvas)
  fm.append(dict(case=j,scene=sc,frame=fr,timestamp_us=z['timestamp_us'],track_id=tid,focus_observed=int(focus),forecast_available=int(i is not None),reference_supported=int(i is not None and ok[i]),source_image=z['image'],raw_path=str(rawjpg.relative_to(S)),sha256=sha(rawjpg),annotated_path=str(out.relative_to(S))))
  if int(fr)==center:
   dest=S/'figures'/f'real_scene_case_{j:02d}_panel.png';shutil.copy2(out,dest);assets.append(dict(id=f'REAL{j:02d}',title=f'Actual camera and forecast panel: {case["case"]}',kind='measured_overlay',path=str(dest.relative_to(S)),source='real_scene_videos/frame_manifest.csv + trajectory_points.csv'))
 raw.release();over.release()
 for path,kind in [(rawpath,'raw_camera_keyframe_video'),(overpath,'annotated_comparison_video')]:
  n=inspect(path,len(frames));manifest.append(dict(case=j,case_label=case['case'],scene=sc,track_id=tid,kind=kind,path=str(path.relative_to(S)),frames=n,playback_fps=2,playback_duration_s=n/2,forecast_frames=available,reference_supported_frames=supported,sha256=sha(path)))
 print(sc,'frames',len(frames),'forecast',available,'ref',supported,flush=True)
write(P/'video_manifest.csv',manifest);write(P/'frame_manifest.csv',fm);write(P/'trajectory_points.csv',pts);write(S/'review_asset_manifest.csv',assets)
(P/'README.md').write_text('Six MP4s: three complete original camera-keyframe sequences and three matching annotated clips from the expanded frozen confirmation set. Original JPGs are byte-identical dataset keyframes. MP4s are re-encoded at nominal 2 FPS, not continuous native sensor video and not a runtime benchmark. Actual timestamp_us is saved per frame. Forecasts from frozen saved arrays only; matched track shown only when currently observed. Forecast paths are local displacement aligned to common origin, not projected into the camera. Reference is evaluation-only. Scene selection is descriptive, not random. No training or new inference. Dataset images remain local.\\n')
shutil.copy2(Path(__file__),S/'export_phase7_real_scene_videos.py')
status=json.loads((S/'review_status.json').read_text());status.update(assets=len(assets),real_scene_videos=len(manifest),raw_camera_frames=len(fm),video_scope='Complete saved CAM_FRONT keyframe sequences for three selected scenes, paired raw and annotated; local only. Fixed scales by scene. No new inference.');(S/'review_status.json').write_text(json.dumps(status,indent=2)+'\n')
readme=S/'README.md';t=readme.read_text().replace('Video export not completed in this draft; no claim it exists.','Six full-scene camera/annotated videos saved in real_scene_videos with original frames, per-frame plots and manifests; local only.');readme.write_text(t)
inv=[dict(path=str(f.relative_to(S)),bytes=f.stat().st_size,sha256=sha(f)) for f in sorted(S.rglob('*')) if f.is_file() and f.name!='inventory.csv'];write(S/'inventory.csv',inv)
for z in inv:
 src=S/z['path'];dest=W/z['path'];dest.parent.mkdir(parents=True,exist_ok=True)
 if not dest.exists() or sha(dest)!=z['sha256']:shutil.copy2(src,dest)
 assert sha(dest)==z['sha256']
shutil.copy2(S/'inventory.csv',W/'inventory.csv')
print('VIDEOS',len(manifest),'CAMERA FRAMES',len(fm),'TRAJECTORY POINTS',len(pts),'ASSETS',len(assets),'FILES',len(inv),'BYTES',sum(z['bytes'] for z in inv),flush=True)
print(json.dumps(manifest),flush=True)
