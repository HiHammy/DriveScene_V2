"""10L correction: exact original 10J perception model/cache, four sequential-decoded windows."""
import os,sys,pathlib,csv,json,hashlib,time
O=pathlib.Path(sys.argv[1]);J=sys.argv[2];B=pathlib.Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase10_Footage');R=pathlib.Path('/home/michael/DriveScene-phase10');A=pathlib.Path('/home/michael/DriveScene')
sys.path[:0]=['/home/michael/.cache/drivescene-segformer-py','/home/michael/.cache/drivescene-yolo-py']
os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',YOLO_CONFIG_DIR=str(O/'yolo_config'))
import cv2,numpy as np,torch
from ultralytics import YOLO
from torchvision.models import resnet18,ResNet18_Weights
import evaluate_phase3_semantic_gated_free_space as sem
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def read(p):return json.loads(p.read_text())
def put(p,x):
 t=p.with_suffix('.tmp');t.write_text(json.dumps(x,indent=2));t.replace(p)
def rows(p):
 with p.open(newline='') as f:return list(csv.DictReader(f))
p=read(O/'protocol.json');assert p['script_sha']==sha(__file__)
for f,h in p['hashes'].items():assert sha(f)==h,f
cv2.setNumThreads(1);torch.set_num_threads(2);assert torch.cuda.is_available()
cfg=read(R/'configs/v2/phase4_detector_smoke.json');det=YOLO(cfg['model'])
sgmodel,_=sem.load_segformer(A/'models/v2/segformer_b2_8k_recovered_20261214_best.pt','cuda')
net=resnet18(weights=ResNet18_Weights.IMAGENET1K_V1);net.fc=torch.nn.Identity();net.to('cuda').eval()
mean=torch.tensor([.485,.456,.406],device='cuda')[None,:,None,None];std=torch.tensor([.229,.224,.225],device='cuda')[None,:,None,None]
depthroot=O.parent/'10L_corrected_depth_cache_v1';assert read(depthroot/'result.json')['status']=='PASS'
assert read(depthroot/'receipt.json')['result_sha']==sha(depthroot/'result.json')
count=0;totalboxes=0;start=time.monotonic()
for run in ('Phase10_Research_Run_v1','Phase10_Research_Supplement_v1'):
 for c in rows(B/run/'freeze/clip_manifest_private.csv'):
  cid=c['clip_id']
  if cid not in {'P10_007','P10_019','P10_023','P10_S002'}:continue
  dest=O/cid;dest.mkdir(exist_ok=True);mark=dest/'complete.json'
  audit=O.parent/'10L_decoder_alignment_v1'/cid;am=read(audit/'complete.json');assert sha(audit/'alignment.csv')==am['csv_sha'] and am['summary']['mismatch']==197
  ref={int(x['source_frame']):x for x in rows(audit/'alignment.csv')}
  if mark.exists():
   m=read(mark);assert all(sha(dest/f)==h for f,h in m['hashes'].items());count+=m['frames'];totalboxes+=m['boxes'];continue
  dr=depthroot/cid;assert sha(dr/'depth.npz')==read(dr/'complete.json')['hashes']['depth.npz']
  with np.load(dr/'depth.npz') as z: frames=z['source_frame'].tolist();primary=z['original_2hz'];dep=z['depth_stride4']
  source=B/'Phase10_Intake'/c['relative_path'];assert sha(source)==c['sha256'];cap=cv2.VideoCapture(str(source));assert cap.isOpened()
  vw=cv2.VideoWriter(str(dest/'combined.mp4'),cv2.VideoWriter_fourcc(*'mp4v'),8,(960,360));assert vw.isOpened()
  masks=[];emb=[];records=[];i=0
  with torch.inference_mode():
   for n in range(frames[-1]+1):
    assert cap.grab(),(cid,n)
    if n not in frames:continue
    ok,im=cap.retrieve();assert ok and round(cap.get(cv2.CAP_PROP_POS_FRAMES))==n+1
    assert hashlib.sha256(im.tobytes()).hexdigest()==ref[n]['sequential_sha'],(cid,n)
    h,w=im.shape[:2];b=det.predict(im,**{k:cfg[k] for k in ['conf','iou','imgsz','classes','device','max_det','agnostic_nms','half','augment']},verbose=False)[0].boxes
    boxes=b.xyxy.cpu().numpy();conf=b.conf.cpu().numpy();cls=b.cls.cpu().numpy();crops=[]
    for box in boxes:
     x1,y1,x2,y2=box.astype(int);x1=max(0,min(w-1,x1));y1=max(0,min(h-1,y1));x2=min(w,max(x1+1,x2));y2=min(h,max(y1+1,y2));crops.append(cv2.resize(cv2.cvtColor(im[y1:y2,x1:x2],cv2.COLOR_BGR2RGB),(128,128)))
    vectors=[]
    for k in range(0,len(crops),16):
     x=torch.from_numpy(np.stack(crops[k:k+16])).permute(0,3,1,2).to('cuda').float()/255;vectors.extend(torch.nn.functional.normalize(net((x-mean)/std),dim=1).cpu().numpy())
    for k,(box,co,cl,v) in enumerate(zip(boxes,conf,cls,vectors)):
     records.append([i,n,int(primary[i]),k,int(cl),float(co),*map(float,box),len(emb)]);emb.append(v)
    mask=sem.predict_semantics(sgmodel,im,'cuda');assert mask.shape==(h,w) and mask.max()<=3;masks.append(mask.astype(np.uint8))
    left=im.copy();colors=sem.CLASS_COLORS_BGR[mask];valid=mask!=0;left[valid]=cv2.addWeighted(im,.72,colors,.28,0)[valid]
    lo,hi=np.percentile(dep[i],[5,95]);right=cv2.applyColorMap(np.clip((dep[i]-lo)/max(hi-lo,1e-8)*255,0,255).astype(np.uint8),cv2.COLORMAP_TURBO);right=cv2.resize(right,(w,h))
    for box,co,cl in zip(boxes,conf,cls):
     if co<.35:continue
     x1,y1,x2,y2=box.astype(int);cv2.rectangle(left,(x1,y1),(x2,y2),(0,255,255),2);cv2.putText(left,f'{det.names[int(cl)]} {co:.2f}',(x1,max(20,y1)),cv2.FONT_HERSHEY_SIMPLEX,.6,(0,255,255),2)
    panel=np.hstack([cv2.resize(left,(480,360)),cv2.resize(right,(480,360))]);cv2.putText(panel,'Frozen segmentation + boxes',(8,20),0,.55,(255,255,255),1);cv2.putText(panel,'Relative depth (not metres)',(488,20),0,.55,(255,255,255),1);vw.write(panel);i+=1
    if i%40==0:print(cid,i,len(frames),round(time.monotonic()-start),flush=True)
  cap.release();vw.release();assert i==197
  np.savez_compressed(dest/'semantic_masks.npz',masks=np.stack(masks),source_frame=np.array(frames));np.save(dest/'appearance.npy',np.asarray(emb,dtype=np.float32).reshape(-1,512))
  with (dest/'detections.csv').open('w',newline='') as f:
   wr=csv.writer(f);wr.writerow(['sample_idx','source_frame','original_2hz','detection_id','class_id','confidence','x1','y1','x2','y2','embedding_index']);wr.writerows(records)
  v=cv2.VideoCapture(str(dest/'combined.mp4'));assert int(v.get(cv2.CAP_PROP_FRAME_COUNT))==197;v.release()
  put(mark,dict(frames=i,boxes=len(records),hashes={f.name:sha(f) for f in dest.iterdir() if f.is_file() and f!=mark}));count+=i;totalboxes+=len(records);print('completed',cid,count,totalboxes,flush=True)
assert count==788
put(O/'result.json',dict(status='PASS',job_id=J,frames=count,boxes=totalboxes,videos=4,scope='Corrected sequential detector/segmentation/appearance on four pixel-misaligned clips, exact frozen models; downstream association correction pending.'))
