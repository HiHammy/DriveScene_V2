from pathlib import Path
import csv,json,hashlib,shutil,sys,math,collections
import numpy as np,cv2
R=Path(__file__).resolve().parents[2];V=R/'results/v2';H=R.parent;A=H/'DriveScene';P3=H/'DriveScene-phase3';DS=H/'datasets/nuscenes_trainval'
W=Path('/mnt/c/Users/Michael/Downloads');OUT=V/'phase1_2_A6_media_replay_20261216';OUT.mkdir(exist_ok=True)
def read(p):
 with p.open(newline='') as f:return list(csv.DictReader(f))
def write(p,rows):
 if not rows:return
 with p.open('w',newline='') as f:
  keys=list(dict.fromkeys(k for z in rows for k in z));w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(rows)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def tx(im,t,x,y,c=(245,245,245),scale=.58,th=1):cv2.putText(im,str(t),(x,y),cv2.FONT_HERSHEY_SIMPLEX,scale,c,th,cv2.LINE_AA)
def banner(title,subtitle):
 im=np.full((720,1280,3),24,np.uint8);im[:70]=(51,37,22);tx(im,title,16,29,scale=.82,th=2);tx(im,subtitle,16,54,scale=.53);return im
def makewriter(p,size=(1280,720)):
 v=cv2.VideoWriter(str(p),cv2.VideoWriter_fourcc(*'mp4v'),10,size);assert v.isOpened(),p;return v
def counts(times):
 t=np.asarray(times,dtype=float);edges=np.rint((t-t[0])/1e5).astype(int);last=int(np.median(np.diff(edges)));return np.diff(np.r_[edges,edges[-1]+max(1,last)]).clip(1)
def verify(p,n):
 cap=cv2.VideoCapture(str(p));cnt=0;fps=cap.get(cv2.CAP_PROP_FPS)
 while cap.read()[0]:cnt+=1
 cap.release();assert cnt==n and abs(fps-10)<.01,(p,cnt,n,fps)
 return dict(path=str(p.relative_to(OUT)),frames=cnt,fps=fps,duration_s=cnt/fps,bytes=p.stat().st_size,sha256=sha(p))
def mirror(folder,win):
 inv=[dict(path=str(p.relative_to(folder)),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(folder.rglob('*')) if p.is_file() and p.name!='inventory.csv'];write(folder/'inventory.csv',inv)
 dest=W/win/'real_scene_media_20261216';dest.mkdir(exist_ok=True)
 for z in inv:
  p=folder/z['path'];q=dest/z['path'];q.parent.mkdir(parents=True,exist_ok=True)
  if not q.exists() or sha(q)!=z['sha256']:shutil.copy2(p,q)
  assert sha(q)==z['sha256']
 shutil.copy2(folder/'inventory.csv',dest/'inventory.csv');print('MIRRORED',win,len(inv),sum(z['bytes'] for z in inv),flush=True)
def a6():
 F=OUT/'A6';assert not F.exists();F.mkdir()
 D=V/'phase67_scaling_data_test';O=V/'phase67_scaling_confirmation';idx=read(D/'velocity_index.csv');a=np.load(D/'velocity.npz');p=np.load(O/'predictions.npz')
 truth=np.einsum('nij,nj->ni',a['Q'],a['Y']);old=p['old_velocity'];new=p['new_velocity'];assert len(idx)==len(old)==len(new)
 valid=np.isfinite(truth).all(1);assert valid.sum()==4089
 cases=read(R/'docs/V2/artifacts/phase67_scaling/phase6_review/plot_sources/camera_cases.csv');rows=[];videos=[]
 keys={(z['scene'],z['frame'],z['id']):i for i,z in enumerate(idx)}
 for j,case in enumerate(cases,1):
  sc,tid=case['scene'],case['id'];folder=F/f'{j:02d}_{sc}_track{tid}';folder.mkdir();(folder/'original_keyframes').mkdir()
  frs=sorted([z for z in read(V/'phase67_scaling_test_cache'/sc/'frames.csv') if z['camera']=='CAM_FRONT'],key=lambda z:int(z['frame']));reps=counts([int(z['timestamp_us']) for z in frs])
  tracks=collections.defaultdict(list)
  for z in read(V/'phase67_scaling_actor_test'/sc/'actors_gap0.csv'):
   if z['status']=='observed':tracks[z['frame']].append(z)
  raw=makewriter(folder/'camera_only.mp4');ov=makewriter(folder/'velocity_comparison.mp4');ns=0
  targetidx=[keys[(sc,z['frame'],tid)] for z in frs if (sc,z['frame'],tid) in keys];mx=max(5,max(np.linalg.norm(v[i]) for i in targetidx for v in [old,new,truth] if np.isfinite(v[i]).all()));lim=math.ceil(mx/5)*5
  for z,rep in zip(frs,reps):
   fr=z['frame'];src=DS/z['image'];assert sha(src)==z['sha256'];dest=folder/'original_keyframes'/f'{int(fr):03}.jpg';shutil.copy2(src,dest)
   im=cv2.imread(str(dest));base=cv2.resize(im,(1280,720));focus=False
   for ar in tracks[fr]:
    b=np.round(json.loads(ar['last_box'])).astype(int);active=ar['id']==tid;col=(230,220,0) if active else (130,130,130);cv2.rectangle(im,tuple(b[:2]),tuple(b[2:]),col,5 if active else 2)
    if active:focus=True;tx(im,'Track '+tid,int(b[0]),max(20,int(b[1])-7),col,.85,2)
   can=banner(f'A6 | {sc} | {case["case"]} | frame {fr} | track {tid}','Actual keyframes + frozen original/expanded velocity predictions | 10 FPS timestamp-aware playback')
   can[70:550,:854]=cv2.resize(im,(854,480));tx(can,'Local velocity vectors (m/s)',880,99)
   cx,cy=1060,310;scale=160/lim
   for t in [-1,-.5,0,.5,1]:
    x=int(cx+160*t);y=int(cy-160*t);cv2.line(can,(x,150),(x,470),(65,65,65),1);cv2.line(can,(900,y),(1220,y),(65,65,65),1);tx(can,f'{lim*t:g}',x-8,489,scale=.4);tx(can,f'{lim*t:g}',868,y+4,scale=.4)
   tx(can,'Forward velocity',990,511,scale=.45);tx(can,'Lateral velocity (up = left)',880,127,scale=.45)
   i=keys.get((sc,fr,tid));r=dict(scene=sc,frame=fr,track_id=tid,timestamp_us=z['timestamp_us'],source_image=z['image'],original_sha256=z['sha256'],repeated_frames=int(rep),observed=int(focus),forecast_available=int(i is not None),reference_supported=int(i is not None and valid[i]))
   if i is not None:
    Q=a['Q'][i]
    for label,v,col in [('old',old,(180,180,180)),('new',new,(70,215,175)),('reference',truth,(40,170,245))]:
     local=v[i]@Q;r[label+'_vx_local']=float(local[0]);r[label+'_vy_local']=float(local[1])
     if np.isfinite(local).all():cv2.arrowedLine(can,(cx,cy),(int(cx+local[0]*scale),int(cy-local[1]*scale)),col,3,cv2.LINE_AA,tipLength=.16)
    if valid[i]:
     r['old_error_mps']=float(np.linalg.norm(old[i]-truth[i]));r['new_error_mps']=float(np.linalg.norm(new[i]-truth[i]));tx(can,f'Vector error: old {r["old_error_mps"]:.2f} m/s | expanded {r["new_error_mps"]:.2f} m/s',16,585,scale=.75,th=2)
    else:tx(can,'Reference unavailable for this frame',16,585)
   else:tx(can,'No eligible current velocity estimate for target',16,585)
   for k,(l,c) in enumerate([('Original HGB',(180,180,180)),('Expanded HGB',(70,215,175)),('Reference (evaluation only)',(40,170,245))]):tx(can,l,887,554+k*30,c,.55)
   tx(can,'Cyan box = current target. Arrows are local velocity, not projected camera paths.',16,622,scale=.52);tx(can,'No missing observations fabricated; reference used only for evaluation.',16,656,scale=.52)
   if int(fr)==int(case['frame']):
    cv2.imwrite(str(folder/'selected_case.png'),can);assert abs(r['old_error_mps']-float(case['old_error']))<1e-6 and abs(r['new_error_mps']-float(case['new_error']))<1e-6
   for _ in range(int(rep)):raw.write(base);ov.write(can)
   ns+=int(rep);rows.append(r)
  raw.release();ov.release()
  for nm in ['camera_only.mp4','velocity_comparison.mp4']:videos.append(dict(scene=sc,case=case['case'],**verify(folder/nm,ns)))
  print('A6',sc,ns,'decoded frames per video',flush=True)
 write(F/'frame_velocity_values.csv',rows);write(F/'video_manifest.csv',videos);(F/'README.md').write_text('A6 post-freeze media export only. Three selected real scenes with original JPEGs and old/expanded/reference velocity vectors. Reference only when supported. Selected frame errors checked against published camera_cases.csv. No model inference or fitting. Keyframes held at 10 FPS using actual timestamps; no interpolated footage or runtime claim. See frame_velocity_values.csv.\n')
 mirror(F,'DriveScene_Phase6_Scaling_Review')
if 'a6' in sys.argv:a6()

def p12():
 import torch
 sys.path.insert(0,str(P3/'src/v2'))
 import evaluate_phase3_depth_only_free_space as depthbase
 import evaluate_phase3_semantic_gated_free_space as sem
 from nuscenes.nuscenes import NuScenes
 from nuscenes.utils.geometry_utils import BoxVisibility
 from pyquaternion import Quaternion
 F1=OUT/'Phase1';F2=OUT/'Phase2'
 assert not F1.exists() and not F2.exists()
 F1.mkdir();F2.mkdir()
 provenance=json.loads((P3/'results/v2/phase3_independent_validation/provenance.json').read_text())
 segp=sem.DEFAULT_CHECKPOINT;depp=A/'models/v2/phase2_metric_depth_head_finetune_run2/epoch1_range_balanced.pth'
 for cp in [segp,depp]:assert sha(cp)==provenance['sha256'][str(cp)]
 device='cuda' if torch.cuda.is_available() else 'cpu';print('device',device,flush=True)
 if device!='cuda':raise RuntimeError('CUDA unavailable; do not silently change replay environment')
 seg,metadata=sem.load_segformer(segp,device);dep,_=depthbase.make_depth_model(A,device)
 nusc=NuScenes(version='v1.0-trainval',dataroot=str(DS),verbose=False)
 scene_meta=json.loads((P3/'results/v2/phase3_independent_validation/summary.json').read_text())['scene_metadata']
 selections=[('scene-0107','day_intersection'),('scene-0637','rain_reflections'),('scene-1062','night_lighting')]
 manifests1=[];manifests2=[];frames1=[];frames2=[];objrows=[];lidarrows=[]
 for sc,context in selections:
  scene=next(x for x in nusc.scene if x['name']==sc);samples=sorted([x for x in nusc.sample if x['scene_token']==scene['token']],key=lambda z:z['timestamp'])
  # Assert the scene was in the existing Phase 3 frozen replay population.
  assert len(samples)==scene_meta[sc]['frames']
  folders=[F/f'{sc}_{context}' for F in [F1,F2]]
  for f in folders:
   f.mkdir();(f/'original_keyframes').mkdir();(f/'raw_outputs').mkdir()
  t=[nusc.get('sample_data',z['data']['CAM_FRONT'])['timestamp'] for z in samples];reps=counts(t)
  raw1=makewriter(folders[0]/'camera_only.mp4');vid1=makewriter(folders[0]/'road_lane_overlay.mp4');raw2=makewriter(folders[1]/'camera_only.mp4');vid2=makewriter(folders[1]/'metric_depth_geometry.mp4')
  ns=0
  for j,(s,rep) in enumerate(zip(samples,reps)):
   sd=nusc.get('sample_data',s['data']['CAM_FRONT']);source=DS/sd['filename'];im=cv2.imread(str(source));assert im is not None
   h,w=im.shape[:2];assert (h,w)==(900,1600)
   orig_hash=sha(source)
   for f in folders:
    jpg=f/'original_keyframes'/f'{j:03}.jpg';shutil.copy2(source,jpg);assert sha(jpg)==orig_hash
   mask=sem.predict_semantics(seg,im,device);depth=depthbase.predict_depth(dep,im).astype(np.float32);assert mask.shape==depth.shape==(h,w)
   assert np.isin(mask,[0,1,2,3]).all()
   png=folders[0]/'raw_outputs'/f'{j:03}_class_ids.png';assert cv2.imwrite(str(png),mask)
   depthfile=folders[1]/'raw_outputs'/f'{j:03}_metric_depth.npz';np.savez_compressed(depthfile,depth_m=depth)
   # Fixed colors, unaltered integer class map. No lane topology fitting or smoothing.
   col=np.array([[0,0,0],[40,195,70],[0,145,250],[255,240,40]],np.uint8)[mask]
   blended=cv2.addWeighted(im,.56,col,.44,0);overlay=np.where((mask!=0)[...,None],blended,im)
   can=banner(f'Phase 1 | {sc} | {context.replace("_"," ")} | frame {j:02d}','Recovered SegFormer-B2 checkpoint | cross-dataset nuScenes replay | no dense lane labels here')
   can[83:443,:640]=cv2.resize(im,(640,360));can[83:443,640:]=cv2.resize(overlay,(640,360))
   tx(can,'ORIGINAL CAMERA',16,472);tx(can,'PREDICTED ROAD / LANE OVERLAY',655,472)
   for k,(lab,c) in enumerate([('Main drivable',(40,195,70)),('Alternative',(0,145,250)),('Lane pixels',(255,240,40))]):
    x=24+420*k;cv2.rectangle(can,(x,509),(x+25,533),c,-1);tx(can,lab,x+37,528)
   tx(can,'Background is uncolored. Predictions are semantic classes, not ego-lane topology.',16,582)
   tx(can,'Actual camera keyframes held at timestamp-aware 10 FPS; not a runtime benchmark.',16,620)
   tx(can,'Illustrative weather/lighting selection; not ranked good/medium/bad without dense labels.',16,658,scale=.50)
   # Phase 2: exact central-patch median depth rule, annotation-projected boxes as controlled scaffold.
   # Sparse lidar projection serves as a separate evaluation reference only.
   _,boxes,K=nusc.get_sample_data(sd['token'],box_vis_level=BoxVisibility.ANY);K=np.asarray(K)
   g=im.copy();anno=0
   for box in boxes:
    corners=box.corners()
    if np.any(corners[2]<=1):continue
    q=K@corners;u=q[0]/q[2];vv=q[1]/q[2];x1,x2=np.clip([u.min(),u.max()],0,w-1);y1,y2=np.clip([vv.min(),vv.max()],0,h-1)
    if x2<=x1 or y2<=y1:continue
    cx=(x1+x2)/2;cy=(y1+y2)/2;rad=int(np.clip(.10*min(x2-x1,y2-y1),3,12));ix,iy=int(round(cx)),int(round(cy))
    patch=depth[max(0,iy-rad):min(h,iy+rad+1),max(0,ix-rad):min(w,ix+rad+1)]
    use=patch[np.isfinite(patch)&(patch>0)&(patch<=80)]
    if not len(use):continue
    z=float(np.median(use));X=(cx-K[0,2])*z/K[0,0];Y=(cy-K[1,2])*z/K[1,1]
    xyz=box.center;anno+=1
    objrows.append(dict(scene=sc,frame=j,annotation_token=box.token,category=box.name,u=cx,v=cy,radius_px=rad,pred_x_camera_m=X,pred_y_camera_m=Y,pred_z_camera_m=z,ref_center_x_m=xyz[0],ref_center_y_m=xyz[1],ref_center_z_m=xyz[2],center_distance_error_m=float(np.linalg.norm(np.array([X,Y,z])-xyz))))
    cv2.rectangle(g,(int(x1),int(y1)),(int(x2),int(y2)),(60,220,215),3);tx(g,f'{z:.1f}m Z',int(x1),max(20,int(y1)-6),(60,220,215),.65,2)
   # Absolute shared 0-80 m color scale, independent of image range.
   valid=np.isfinite(depth)&(depth>0);safe=np.where(valid,depth,0)
   heat=cv2.applyColorMap(np.uint8(np.clip(safe/80,0,1)*255),cv2.COLORMAP_TURBO);heat[~valid]=0
   points,dist,_=nusc.explorer.map_pointcloud_to_image(s['data']['LIDAR_TOP'],sd['token'])
   uu=np.rint(points[0]).astype(int).clip(0,w-1);vv=np.rint(points[1]).astype(int).clip(0,h-1);ref=np.asarray(dist,float);pred=depth[vv,uu];ok=np.isfinite(pred)&np.isfinite(ref)&(ref>=1)&(ref<=80)&(pred>0)&(pred<=80)
   err=np.abs(pred[ok]-ref[ok]);lidarfile=folders[1]/'raw_outputs'/f'{j:03}_sparse_lidar.npz';np.savez_compressed(lidarfile,u_px=points[0][ok],v_px=points[1][ok],reference_z_m=ref[ok],pred_z_m=pred[ok])
   lidarrows.append(dict(scene=sc,frame=j,n=int(ok.sum()),mae_m=float(err.mean()) if len(err) else '',median_ae_m=float(np.median(err)) if len(err) else ''))
   can2=banner(f'Phase 2 | {sc} | {context.replace("_"," ")} | frame {j:02d}','Frozen adapted metric Depth Anything V2 | annotation boxes for controlled object geometry')
   can2[83:443,:640]=cv2.resize(g,(640,360));can2[83:443,640:]=cv2.resize(heat,(640,360))
   tx(can2,'CAMERA + ANNOTATION BOX / ESTIMATED Z',12,471,scale=.49);tx(can2,'METRIC CAMERA-FORWARD DEPTH',655,471,scale=.50)
   grad=cv2.applyColorMap(np.tile(np.arange(256,dtype=np.uint8),(14,1)),cv2.COLORMAP_TURBO);can2[494:508,655:1167]=cv2.resize(grad,(512,14))
   for d in [0,20,40,60,80]:tx(can2,str(d)+'m',650+int(d/80*512),530,scale=.4)
   tx(can2,f'Visible reference boxes with valid depth: {anno} | sparse LiDAR support: {int(ok.sum())}',15,565,scale=.53)
   tx(can2,f'Sparse projected camera-Z MAE: {err.mean():.2f} m (illustrative replay, not original holdout)' if len(err) else 'No sparse reference support',15,598,scale=.53)
   tx(can2,'Depth = optical-axis Z, not radial range. Box positions supplied by annotations, not detection.',15,631,scale=.50)
   tx(can2,'Surface-point prediction vs center label is not exact physical object-center truth.',15,665,scale=.50)
   if j in [0,len(samples)//2,len(samples)-1]:
    cv2.imwrite(str(folders[0]/f'still_{j:03}.png'),can);cv2.imwrite(str(folders[1]/f'still_{j:03}.png'),can2)
   img=cv2.resize(im,(1280,720))
   for _ in range(int(rep)):raw1.write(img);vid1.write(can);raw2.write(img);vid2.write(can2)
   ns+=int(rep)
   common=dict(scene=sc,context=context,frame=j,timestamp_us=sd['timestamp'],repeated_frames=int(rep),source_image=sd['filename'],original_sha256=orig_hash)
   frames1.append(dict(**common,mask_path=str(png.relative_to(F1)),mask_sha256=sha(png),**{f'class_{k}_pixels':int((mask==k).sum()) for k in range(4)}))
   frames2.append(dict(**common,depth_path=str(depthfile.relative_to(F2)),depth_sha256=sha(depthfile),lidar_path=str(lidarfile.relative_to(F2)),lidar_sha256=sha(lidarfile)))
   if (j+1)%10==0:print('P1/P2',sc,j+1,'/',len(samples),flush=True)
  for wr in [raw1,vid1,raw2,vid2]:wr.release()
  for folder,F,man,names in [(folders[0],F1,manifests1,['camera_only.mp4','road_lane_overlay.mp4']),(folders[1],F2,manifests2,['camera_only.mp4','metric_depth_geometry.mp4'])]:
   for nm in names:
    result=verify(folder/nm,ns);result['path']=str((folder/nm).relative_to(F));man.append(dict(scene=sc,context=context,**result))
  print('P1/P2 complete',sc,ns,flush=True)
 for F,man,fr,cp in [(F1,manifests1,frames1,segp),(F2,manifests2,frames2,depp)]:
  write(F/'video_manifest.csv',man);write(F/'frame_manifest.csv',fr);(F/'checkpoint_provenance.json').write_text(json.dumps(dict(checkpoint=str(cp),sha256=sha(cp),device=device,selections=selections,selection_basis='scene metadata diversity, no error-based selection',source='existing Phase 3 independent validation cohort',training_or_tuning=False),indent=2))
 write(F2/'object_geometry_samples.csv',objrows);write(F2/'sparse_lidar_frame_metrics.csv',lidarrows)
 (F1/'README.md').write_text('Three real nuScenes CAM_FRONT sequences: daytime intersection, rain/reflections, night/difficult lighting. Recovered SegFormer-B2 checkpoint actually used by frozen Phase 3, verified by SHA256. Historical lost Phase 1 weights are not recovered by this video export. New frozen inference only, not original BDD100K holdout measurements. No dense lane reference, no accuracy ranking. Original images, full-resolution integer class PNGs, overlays and timestamps preserved. 10 FPS timestamp-aware keyframe hold, not native video or throughput.\n')
 (F2/'README.md').write_text('Three real nuScenes sequences, same frames as Phase 1. Frozen adapted metric Depth Anything V2 checkpoint verified against Phase 3 provenance. New inference only, no fit/tuning, not original Phase 2 final holdout. Fixed optical-axis depth scale 0-80 m. Object boxes are projected annotation boxes (controlled Phase 2 geometry scaffolding), not detector results; central patch median depth backprojected using camera calibration. Sparse LiDAR projected with nuScenes official utility; reference only, no dense truth. Full float32 metric depth and sparse reference arrays, geometry CSVs and originals retained. 10 FPS timestamp-aware keyframe hold.\n')
 mirror(F1,'DriveScene_Phase1_Review_Graphics');mirror(F2,'DriveScene_Phase2_Review_Graphics')
if 'p12' in sys.argv:p12()
