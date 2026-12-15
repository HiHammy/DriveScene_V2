from pathlib import Path
import hashlib, time, json,csv,collections,sys,os,importlib.metadata as md
import cv2,numpy as np,torch
from ultralytics import YOLO
from phase4_diagnostic_metrics import assign
R=Path(__file__).resolve().parents[2];O=R/'results/v2/phase4a_smoke';D=Path('/home/michael/datasets/nuscenes')
M=Path('/home/michael/DriveScene/models/v1/yolov8m.pt')
assert torch.cuda.is_available()
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
assert sha(M)=='5d4a90cdc7a21786cc59cd19778e9eafff836df9e2da32524737c7ee6efe4fe5'
# Freeze detector inputs for all subsequent tracker variants in this smoke cohort.
cfg={'model':str(M),'sha256':sha(M),'conf':0.1,'iou':0.7,'imgsz':640,'classes':[0,1,2,3,5,7],'device':0,'max_det':300,'agnostic_nms':False,'half':False,'augment':False,'dataset':'nuScenes mini CAM_FRONT','split_sha256':sha(R/'configs/v2/phase4_split.json'),'reason':'Retain low confidence candidates for ByteTrack; 0.1 cache threshold. All tracker variants must read same detections. No tuning on this cohort.'}
assert not (O/'detections.csv').exists()
(R/'configs/v2/phase4_detector_smoke.json').write_text(json.dumps(cfg,indent=2)+'\n')
def load(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,rows,fields=None):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields or list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
frames=load(O/'frames.csv');refs=load(O/'references.csv');refby=collections.defaultdict(list)
for r in refs:refby[r['scene'],r['frame']].append(r)
def obj(r,id_key):
 return dict(id=r[id_key],class_id=int(r['class_id']),box=[float(r[k]) for k in ('x1','y1','x2','y2')])
det=YOLO(str(M));allrows=[];summ=[];t=time.perf_counter();out=O/'reviews';out.mkdir(exist_ok=True)
for i,f in enumerate(frames):
 im=cv2.imread(str(D/f['image']));assert im is not None
 start=time.perf_counter()
 result=det.predict(im,**{k:cfg[k] for k in ['conf','iou','imgsz','classes','device','max_det','agnostic_nms','half','augment']},verbose=False)[0]
 elapsed=time.perf_counter()-start
 boxes=result.boxes;rows=[]
 for j,(b,c,cls) in enumerate(zip(boxes.xyxy.cpu().numpy(),boxes.conf.cpu().numpy(),boxes.cls.cpu().numpy())):
  x1,y1,x2,y2=map(float,b);assert 0<=x1<x2<=int(f['width']) and 0<=y1<y2<=int(f['height'])
  rows.append(dict(scene=f['scene'],frame=f['frame'],sample_token=f['sample_token'],camera_token=f['camera_token'],timestamp_us=f['timestamp_us'],detection_id=j,class_id=int(cls),confidence=float(c),x1=x1,y1=y1,x2=x2,y2=y2))
 allrows.extend(rows)
 g=[obj(r,'instance_id') for r in refby[f['scene'],f['frame']] if r['status']=='eligible'];ignore=[obj(r,'instance_id') for r in refby[f['scene'],f['frame']] if r['status']!='eligible']
 from phase4_diagnostic_metrics import valid
 p=[obj(r,'detection_id') for r in rows]
 m=assign(g,p);used={j for _,j in m}
 ignored={j for j,z in enumerate(p) if j not in used and any(valid(q,z,.5) for q in ignore)}
 summ.append(dict(scene=f['scene'],frame=f['frame'],sample_token=f['sample_token'],reference_count=len(g),detection_count=len(rows),matched=len(m),missed=len(g)-len(m),unmatched_nonignored=len(p)-len(m)-len(ignored),ignored=len(ignored),inference_wall_s=elapsed))
 if int(f['frame']) in (0,20,39):
  for r in g:
   x1,y1,x2,y2=map(int,r['box']);cv2.rectangle(im,(x1,y1),(x2,y2),(255,160,20),2)
  for r in p:
   x1,y1,x2,y2=map(int,r['box']);cv2.rectangle(im,(x1,y1),(x2,y2),(40,220,40),2)
  cv2.rectangle(im,(0,0),(900,40),(20,20,20),-1);cv2.putText(im,'Blue: projected ref | Green: YOLO (conf >= .10)',(12,27),cv2.FONT_HERSHEY_SIMPLEX,.75,(255,255,255),2)
  assert cv2.imwrite(str(out/f"{f['scene']}_{int(f['frame']):03d}.jpg"),im)
 if (i+1)%20==0 or i+1==len(frames):print('Detector smoke',i+1,'/',len(frames),'elapsed',round(time.perf_counter()-t,2),flush=True)
write(O/'detections.csv',allrows);write(O/'detection_frame_counts.csv',summ)
counts={k:sum(x[k] for x in summ) for k in ['reference_count','detection_count','matched','missed','unmatched_nonignored','ignored']}
info=dict(frames=len(frames),**counts,reference_recall=counts['matched']/counts['reference_count'],precision_after_ignore=counts['matched']/(counts['matched']+counts['unmatched_nonignored']),confidence_below_025=sum(x['confidence']<.25 for x in allrows),elapsed_seconds=time.perf_counter()-t,scope='Detector only at cache floor .10; projected cuboid reference, no tracker metrics. Not directly comparable to BDD V1.',python=sys.version,torch=torch.__version__,ultralytics=md.version('ultralytics'),gpu=torch.cuda.get_device_name(0))
(O/'detection_summary.json').write_text(json.dumps(info,indent=2)+'\n');print(json.dumps(info,indent=2),flush=True)
