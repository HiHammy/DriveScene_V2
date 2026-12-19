from pathlib import Path
import csv,json,cv2,numpy as np
root=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase9_Evidence/9B')
out=root/'review';out.mkdir(exist_ok=True)
dirs=[root/'pilot'/'pilot_00_lead_braking',root/'pilot'/'pilot_01_pedestrian_crossing',*sorted((root/'pilot_retry2').glob('pilot_0*')),*sorted((root/'merge_pilot').glob('merge_*'))]
def rows(p):return list(csv.DictReader(p.open(newline='')))
report=json.loads((out/'review_manifest.json').read_text()) if (out/'review_manifest.json').exists() else []
dirs.append(root/'merge_control_retry'/'merge_01')
for ep in dirs:
 if any(item['episode']==ep.name for item in report):continue
 if not (ep/'summary.json').is_file():continue
 dst=out/ep.name;dst.mkdir(exist_ok=True)
 s=rows(ep/'input/sensor_frames.csv');ref=rows(ep/'reference/reference_sensor_index.csv')
 actor=rows(ep/'reference/actor_states.csv');ev=rows(ep/'reference/events.csv')
 K=np.array(json.loads((ep/'input/calibration.json').read_text())['K'])
 states={}
 for a in actor:states.setdefault(a['frame'],[]).append(a)
 events={a['frame']:a for a in ev}
 occ={a['frame']:a['scripted_actor_point_occlusion_proxy']=='1' for a in ref}
 fourcc=cv2.VideoWriter_fourcc(*'mp4v')
 writers=[cv2.VideoWriter(str(dst/f'{name}.mp4'),fourcc,10.,(1600,900)) for name in ('camera_rgb','reference_overlay')]
 assert all(w.isOpened() for w in writers)
 picks=[0,len(s)//2,len(s)-1];thumbs=[]
 for i,r in enumerate(s):
  raw=cv2.imread(str(ep/r['rgb_path']));assert raw.shape==(900,1600,3)
  frame=raw.copy();T=np.array(json.loads(r['camera_world_matrix']));inv=np.linalg.inv(T)
  key=r['frame'];e=events[key];overlap=e['ego_target_footprint_overlap']=='1';t=float(r['step'])*.05
  # Project simulator reference actor cuboids into actual sensor footage; no learned output.
  for a in states[key]:
   role=a['role']
   if role=='ego':continue
   P=np.array(json.loads(a['corners_world']));p=P@inv[:3,:3].T+inv[:3,3];opt=p[:,[1,2,0]]*np.array([1,-1,1])
   ok=opt[:,2]>.05
   if ok.sum()<4:continue
   uv=opt[ok]@K.T;uv=uv[:,:2]/uv[:,2,None];x0,y0=np.floor(uv.min(axis=0)).astype(int);x1,y1=np.ceil(uv.max(axis=0)).astype(int)
   if x1<0 or x0>=1600 or y1<0 or y0>=900:continue
   x0,x1=max(0,x0),min(1599,x1);y0,y1=max(0,y0),min(899,y1)
   color=(230,80,230) if role=='target' else (0,210,255)
   cv2.rectangle(frame,(x0,y0),(x1,y1),color,3)
   cv2.putText(frame,role+(' (center-ray hidden)' if role=='target' and occ[key] else ''),(x0,max(45,y0-8)),cv2.FONT_HERSHEY_SIMPLEX,.8,color,2,cv2.LINE_AA)
  cv2.rectangle(frame,(0,0),(1600,55),(12,12,12),-1)
  cv2.putText(frame,f'{ep.name}  |  {t:.1f}s  |  REFERENCE overlay (not model inference)',(14,36),cv2.FONT_HERSHEY_SIMPLEX,.85,(255,255,255),2,cv2.LINE_AA)
  cv2.rectangle(frame,(0,850),(1600,899),(10,10,10),-1)
  cv2.putText(frame,f'Footprint overlap: {"YES" if overlap else "NO"}   |   Target center distance: {float(e["actor_center_distance_m"]):.1f} m   |   Center-ray proxy: {"hidden" if occ[key] else "clear"}',(14,883),cv2.FONT_HERSHEY_SIMPLEX,.75,(50,170,255) if overlap else (240,240,240),2,cv2.LINE_AA)
  writers[0].write(raw);writers[1].write(frame)
  if i in picks:
   cv2.imwrite(str(dst/f'frame_{i:03d}_reference_overlay.png'),frame)
   thumbs.append(cv2.resize(frame,(800,450)))
 for w in writers:w.release()
 cv2.imwrite(str(dst/'contact_sheet.png'),np.vstack(thumbs))
 chk=[]
 for name in ('camera_rgb','reference_overlay'):
  p=dst/f'{name}.mp4';v=cv2.VideoCapture(str(p));n=int(v.get(cv2.CAP_PROP_FRAME_COUNT));fps=v.get(cv2.CAP_PROP_FPS);v.release();assert n==len(s) and abs(fps-10)<.01;chk.append(dict(path=str(p.relative_to(root)),frames=n,fps=fps,bytes=p.stat().st_size))
 report.append(dict(episode=ep.name,source=str(ep.relative_to(root)),videos=chk))
 print(ep.name,len(s),'raw+overlay verified',flush=True)
(out/'review_manifest.json').write_text(json.dumps(report,indent=2))

