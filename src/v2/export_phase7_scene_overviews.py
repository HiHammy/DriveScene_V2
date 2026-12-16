from pathlib import Path
import csv,json,hashlib,shutil,math
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parents[2];V=R/'results/v2';S=V/'phase7_chat_review_20261216';W=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase7_Review_Graphics');O=S/'videos';D=Path('/home/michael/datasets/nuscenes_trainval')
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
idx=read(V/'phase67_scaling_data_test/trajectory_index.csv');d=np.load(V/'phase67_scaling_data_test/trajectory.npz');pred=np.load(V/'phase67_scaling_confirmation/predictions.npz')
byframe={}
for i,r in enumerate(idx):byframe.setdefault((r['scene'],int(r['frame'])),[]).append(i)
timing={(r['scene'],int(r['frame'])):r for r in read(V/'phase67_scaling_motion_test/frame_timing.csv')}
cases=read(S/'plot_sources/camera_cases.csv')
navy=(16,25,39);panel=(24,37,54);muted=(158,178,200);white=(238,245,250);gray=(149,167,180)
pal=[(28,210,178),(107,169,252),(242,179,66),(222,120,207),(164,217,107),(110,209,232),(247,139,105),(196,170,249)]
def color(t):return pal[int(t)%len(pal)]
fd=Path('/usr/share/fonts/truetype/dejavu')
fonts={(n,b):ImageFont.truetype(str(fd/('DejaVuSans-Bold.ttf' if b else 'DejaVuSans.ttf')),n) for n in [12,14,16,18,20,22,24,26,30] for b in [False,True]}
def txt(dr,xy,s,n=18,c=white,b=False):dr.text(xy,str(s),font=fonts[n,b],fill=c)
P=O/'scene_overview';P.mkdir(exist_ok=False)
fps=10;sz=(1920,1080);allpoints=[];allframes=[];manifest=read(O/'video_manifest.csv');stills=[]
for case in cases:
 sc=case['scene'];frames=sorted([r for r in read(V/'phase67_scaling_test_cache'/sc/'frames.csv') if r['camera']=='CAM_FRONT'],key=lambda r:int(r['frame']))
 actors={}
 for a in read(V/'phase67_scaling_actor_test'/sc/'actors_gap0.csv'):
  if a['status']=='observed':actors.setdefault(int(a['frame']),{})[a['id']]=a
 ts=[int(r['timestamp_us']) for r in frames];base=ts[0];ends=[round((t-base)/1e6*fps) for t in ts]+[round((ts[-1]-base+np.median(np.diff(ts)))/1e6*fps)]
 path=P/f'{sc}_all_actor_CV_HGB.mp4';wr=cv2.VideoWriter(str(path),cv2.VideoWriter_fourcc(*'mp4v'),fps,sz);assert wr.isOpened()
 n=0;active_frames=0;count=0;max_count=-1;best=None
 for j,fr in enumerate(frames):
  f=int(fr['frame']);source=D/fr['image'];assert sha(source)==fr['sha256']
  photo=Image.open(source).convert('RGB');cam=photo.resize((1192,670),Image.Resampling.LANCZOS);cd=ImageDraw.Draw(cam)
  obs=actors.get(f,{});ii=[i for i in byframe.get((sc,f),[]) if idx[i]['id'] in obs]
  nobs=len(obs);nfore=len(ii);active_frames+=int(nfore>0);count+=nfore
  tids={idx[i]['id'] for i in ii}
  for tid,a in obs.items():
   try:q=json.loads(a['last_box']);bb=tuple(q[k]*(1192/1600 if k%2==0 else 670/900) for k in range(4))
   except (ValueError,TypeError,KeyError):continue
   if not all(math.isfinite(v) for v in bb):continue
   c=color(tid) if tid in tids else gray
   cd.rectangle(bb,outline=c,width=3 if tid in tids else 1)
   if tid in tids:
    xx=max(0,min(1132,int(bb[0])));yy=max(0,int(bb[1])-22)
    cd.rectangle((xx,yy,xx+57,yy+22),fill=navy);txt(cd,(xx+4,yy+2),'#'+tid,14,c,True)
  im=Image.new('RGB',sz,navy);dr=ImageDraw.Draw(im)
  txt(dr,(38,22),'DRIVESCENE V2  /  PHASE 7',30,b=True);txt(dr,(38,61),'REAL CAMERA  +  SCENE-WIDE ACTOR FORECASTS',16,muted)
  txt(dr,(1260,28),f'{sc}  /  ALL ACTORS',24,b=True);txt(dr,(1260,61),f'Frame {f:02d}  |  {(ts[j]-base)/1e6:05.2f} s',18,muted)
  im.paste(cam,(38,110));dr=ImageDraw.Draw(im);dr.rectangle((38,110,1230,780),outline=(60,80,101),width=2)
  txt(dr,(38,798),'CAM_FRONT  |  Actual nuScenes keyframe',20,b=True)
  txt(dr,(38,829),'Colored IDs link camera boxes to measured anchors and predicted paths.',16,muted)
  dr.rounded_rectangle((38,871,1230,1002),radius=14,fill=panel)
  txt(dr,(58,892),f'{nobs} currently observed tracks   /   {nfore} eligible frozen forecasts',24,b=True)
  txt(dr,(58,933),'Gray boxes: observed actors without a forecast in the saved Phase 7 cohort.',18,muted)
  txt(dr,(58,964),'Paths are the expanded CV-HGB baseline, not ego planning or safety decisions.',16,muted)
  dr.rounded_rectangle((1253,110,1880,1002),radius=16,fill=panel)
  txt(dr,(1277,133),'EGO-CENTRIC GROUND PLANE',24,b=True)
  txt(dr,(1277,167),'Current measured surface anchors + 3 s forecasts',16,muted)
  # Fixed axes in current ego coordinates, equal scale. Plot within clipped tile.
  tile=Image.new('RGB',(520,650),(12,23,35));td=ImageDraw.Draw(tile)
  scale=5;cx=260;cy=500
  def proj(p):return (round(cx-float(p[1])*scale),round(cy-float(p[0])*scale))
  for x in range(-50,51,10):
   u,_=proj((0,x));td.line((u,0,u,649),fill=(44,63,82),width=1);txt(td,(max(2,u-14),624),f'{x}',12,muted)
  for y in range(-20,101,20):
   _,v=proj((y,0));td.line((0,v,519,v),fill=(44,63,82),width=1);txt(td,(5,max(2,v+2)),f'{y}',12,muted)
  td.line((cx,0,cx,649),fill=(96,116,134),width=2);td.line((0,cy,519,cy),fill=(96,116,134),width=2)
  td.polygon([(cx,cy-10),(cx-8,cy+9),(cx+8,cy+9)],fill=white);txt(td,(cx+12,cy+5),'EGO',14,white,True)
  # Current camera-time ego translation; actor rotation from saved feature cache.
  t=timing[sc,f];ego=np.array([float(t['ego_x']),float(t['ego_y'])])
  off=0
  for i in ii:
   r=idx[i];tid=r['id'];Q=d['rotation'][i];a=d['anchor'][i];arr=np.vstack([a,pred['cv_hgb'][i]]);local=(arr-ego)@Q;c=color(tid);pp=[proj(q) for q in local]
   for u,v in zip(pp[:-1],pp[1:]):td.line((u,v),fill=c,width=3)
   for u,v in pp[1:]:td.ellipse((u-3,v-3,u+3,v+3),fill=c)
   u,v=pp[0]
   if 0<=u<520 and 0<=v<650:
    td.ellipse((u-6,v-6,u+6,v+6),fill=c,outline=white,width=1);txt(td,(u+7,v-13),'#'+tid,14,c,True)
   else:off+=1
   for k,(glob,loc) in enumerate(zip(arr,local)):
    allpoints.append(dict(scene=sc,frame=f,track_id=tid,step=k,query_time_s=0.0 if k==0 else float(d['query_times'][i,k-1]),global_x_m=float(glob[0]),global_y_m=float(glob[1]),ego_forward_m=float(loc[0]),ego_left_m=float(loc[1]),ego_x_m=float(ego[0]),ego_y_m=float(ego[1]),reference_valid=r['reference_valid']))
  im.paste(tile,(1305,222));dr=ImageDraw.Draw(im)
  txt(dr,(1305,195),'↑ Forward (m)',14,muted);txt(dr,(1430,884),'← Left lateral (m)',14,muted)
  txt(dr,(1280,920),'● Current surface anchor  •  Future query points',16,muted)
  txt(dr,(1280,950),f'{off} current anchors outside this fixed plot extent',14,muted)
  txt(dr,(38,1030),'Actual ~2 Hz camera keyframes; time-preserving 10 fps playback. No new inference.',16,muted)
  txt(dr,(1330,1030),'No reference labels used for paths.',16,muted)
  arr=cv2.cvtColor(np.asarray(im),cv2.COLOR_RGB2BGR);rep=ends[j+1]-ends[j];assert rep>=1
  for k in range(rep):wr.write(arr)
  n+=rep
  allframes.append(dict(scene=sc,frame=f,timestamp_us=ts[j],source_image=fr['image'],source_sha256=fr['sha256'],repeat_count=rep,observed_tracks=nobs,forecast_tracks=nfore,anchors_outside_plot=off))
  if nfore>max_count:max_count=nfore;best=im.copy();bestframe=f
 wr.release();cap=cv2.VideoCapture(str(path));nn=0
 while True:
  ok,im=cap.read()
  if not ok:break
  assert im.shape[:2]==(1080,1920);nn+=1
 assert nn==n and abs(cap.get(cv2.CAP_PROP_FPS)-fps)<.01;cap.release()
 p=O/'stills'/f'{sc}_all_actor_CV_HGB.png';best.save(p);stills.append(p)
 manifest.append(dict(case=case['case'],scene=sc,track_id='all',kind='scene_wide_frozen_forecasts',path=str(path.relative_to(S)),codec='mp4v',width=1920,height=1080,fps=fps,frames=n,duration_s=n/fps,source_keyframes=len(frames),forecast_keyframes=active_frames,reference_supported_keyframes='',bytes=path.stat().st_size,sha256=sha(path)))
 print(sc,'scene-wide',active_frames,'forecast frames;',count,'actor-window forecasts; peak',max_count,'at frame',bestframe,flush=True)
write(O/'sources/scene_wide_frame_counts.csv',allframes);write(O/'sources/scene_wide_forecast_points.csv',allpoints);write(O/'video_manifest.csv',manifest)
with (O/'README.md').open('a') as f:f.write('\nThree additional scene-wide clips use the actual measured surface anchors and expanded CV-HGB forecasts for eligible currently observed actors. Each frame uses the saved camera-time ego translation and yaw-aligned rotation. Colored IDs associate the same actor in camera and ground-plane views. No future labels are drawn in these scene-wide clips. Plot extent is fixed; actors or forecasts can extend beyond it. The scene-wide frames are not a reconstructed dense world model, and no path is a planned ego trajectory.\n')
inv=[dict(path=str(p.relative_to(S)),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(O.rglob('*')) if p.is_file() and p.name!='inventory.csv'];write(O/'inventory.csv',inv)
shutil.copytree(O,W/'videos',dirs_exist_ok=True)
for z in inv:assert sha(W/z['path'])==sha(S/z['path'])==z['sha256']
print('COMPLETE',len(manifest),'videos',sum(int(r['bytes']) for r in manifest),'bytes',len(inv),'video inventory files',flush=True)
