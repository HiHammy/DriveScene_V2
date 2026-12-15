from pathlib import Path
import csv,json,collections,time,resource,hashlib
import cv2,numpy as np,torch
from ultralytics import YOLO
from torchvision.models import resnet18,ResNet18_Weights
from drivescene_tracker_iteration2_expanded import Iteration2Tracker
R=Path('/home/michael/DriveScene-phase4');V=R/'results/v2';I=V/'phase4_iteration3_final_holdout_cache';O=V/'phase4_iteration3_runtime';D=Path('/home/michael/datasets/nuscenes_trainval')
O.mkdir(exist_ok=False)
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,rows):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
cfg=json.loads((R/'configs/v2/phase4_detector_smoke.json').read_text());sel=json.loads((R/'configs/v2/phase4_iteration3_final_selection.json').read_text())
assert sha(Path(cfg['model']))==cfg['sha256']
assert sha(Path('/home/michael/.cache/torch/hub/checkpoints/resnet18-f37072fd.pth'))==sel['appearance_weight_sha']
# Reuse exact frozen implementation of motion estimator and state warp.
src=(R/'src/v2/run_phase4_iteration3_final_holdout.py').read_text()
exec(src[src.index('def mask('):src.index('from drivescene_tracker import CV')])
exec(src[src.index('import drivescene_tracker_iteration2_expanded as module'):src.index("metric=HOTA(")])
cv2.setNumThreads(1);torch.set_num_threads(1)
det=YOLO(cfg['model']);net=resnet18(weights=ResNet18_Weights.IMAGENET1K_V1);net.fc=torch.nn.Identity();net.cuda().eval()
mean=torch.tensor([.485,.456,.406],device='cuda')[None,:,None,None];std=torch.tensor([.229,.224,.225],device='cuda')[None,:,None,None]
frames=read(I/'frames.csv');names=list(dict.fromkeys(f['scene'] for f in frames))[:3];frames=[f for f in frames if f['scene'] in names]
def now():
 torch.cuda.synchronize();return time.perf_counter()
def infer(im):
 b=det.predict(im,**{k:cfg[k] for k in ['conf','iou','imgsz','classes','device','max_det','agnostic_nms','half','augment']},verbose=False)[0].boxes
 return b.xyxy.cpu().numpy(),b.conf.cpu().numpy(),b.cls.cpu().numpy()
def embed(im,bb):
 crops=[]
 for box in bb:
  x1,y1,x2,y2=np.asarray(box).astype(int);x1=max(0,x1);y1=max(0,y1);x2=min(im.shape[1],max(x1+1,x2));y2=min(im.shape[0],max(y1+1,y2))
  crops.append(cv2.resize(cv2.cvtColor(im[y1:y2,x1:x2],cv2.COLOR_BGR2RGB),(128,128)))
 if not crops:return np.empty((0,512),np.float32)
 with torch.inference_mode():
  x=torch.from_numpy(np.stack(crops)).permute(0,3,1,2).cuda().float()/255
  return torch.nn.functional.normalize(net((x-mean)/std),dim=1).cpu().numpy().astype(np.float32)
im=cv2.imread(str(D/frames[0]['image']))
for _ in range(10):bb,_,_=infer(im);embed(im,bb)
torch.cuda.synchronize();torch.cuda.reset_peak_memory_stats()
rows=[]
for rep in range(3):
 prev=pm=None;scene=None
 for f in frames:
  if scene!=f['scene']:scene=f['scene'];tracker=GMCTracker('gmc_appearance_raw');prev=pm=None;ts0=int(f['timestamp_us'])
  t0=now();im=cv2.imread(str(D/f['image']));assert im is not None;t1=now()
  bb,cc,cl=infer(im);t2=now();vec=embed(im,bb);t3=now()
  obs=[dict(id=str(j),class_id=int(k),box=list(map(float,b)),confidence=float(c),key=(scene,f['frame'],str(j)),embedding=vec[j],metric=None,R=None,depth=0.,sigma=0.) for j,(b,c,k) in enumerate(zip(bb,cc,cl))]
  cur=cv2.cvtColor(cv2.resize(im,None,fx=.5,fy=.5),cv2.COLOR_BGR2GRAY);cm=mask(cur,obs)
  H,info=motion(prev,cur,pm,cm) if prev is not None else (np.eye(2,3),dict(valid=0,residual_px=0.))
  t4=now();tracker.samples=[];out,_,_=tracker.step_gmc(obs,(int(f['timestamp_us'])-ts0)/1e6,H,info);t5=now()
  prev,pm=cur,cm
  rows.append(dict(repetition=rep+1,scene=scene,frame=f['frame'],detections=len(bb),tracks=len(out),decode_ms=1000*(t1-t0),detector_ms=1000*(t2-t1),appearance_ms=1000*(t3-t2),gmc_ms=1000*(t4-t3),tracking_ms=1000*(t5-t4),total_ms=1000*(t5-t0)))
 print('Runtime repetition',rep+1,'/',3,'frames',len(frames),flush=True)
write(O/'per_frame_runtime.csv',rows)
metrics={}
for k in ['decode_ms','detector_ms','appearance_ms','gmc_ms','tracking_ms','total_ms']:
 a=np.array([r[k] for r in rows]);metrics[k]=dict(mean=float(a.mean()),p50=float(np.median(a)),p95=float(np.quantile(a,.95)),p99=float(np.quantile(a,.99)))
j=dict(frames_per_repeat=len(frames),repetitions=3,measurements=len(rows),scenes=names,gpu=torch.cuda.get_device_name(0),torch_version=torch.__version__,peak_torch_allocated_bytes=torch.cuda.max_memory_allocated(),peak_torch_reserved_bytes=torch.cuda.max_memory_reserved(),peak_process_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024,metrics=metrics,serial_fps=1000/metrics['total_ms']['mean'],scope='First three reserved scenes by frozen order, 10 GPU warmups, three serial repetitions, CUDA synchronized per stage, one OpenCV/torch/BLAS CPU thread. RGB decode + frozen detector + crop embedding + GMC + tracker including diagnostic state/cost construction. Excludes display, disk logging, evaluation, depth and segmentation. No parameter changes, no accuracy re-evaluation. PyTorch allocator only, RSS includes process and models. Not whole vehicle real-time guarantee.')
(O/'summary.json').write_text(json.dumps(j,indent=2)+'\n');print(json.dumps(j),flush=True)
