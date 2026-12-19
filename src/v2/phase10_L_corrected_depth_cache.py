"""10L correction: exact original 10H depth model, sequential decode of four misaligned windows."""
import csv,json,sys,pathlib,hashlib,time
import cv2,numpy as np,torch
O=pathlib.Path(sys.argv[1]);J=sys.argv[2];B=pathlib.Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase10_Footage')
D=pathlib.Path('/home/michael/DriveScene/third_party/Depth-Anything-V2')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for block in iter(lambda:f.read(1048576),b''):h.update(block)
 return h.hexdigest()
def rd(p):
 with p.open(newline='') as f:return list(csv.DictReader(f))
def put(p,x):
 tmp=p.with_suffix('.tmp');tmp.write_text(json.dumps(x,indent=2));tmp.replace(p)
pr=json.loads((O/'protocol.json').read_text());assert pr['script_sha256']==sha(pathlib.Path(__file__))
for p,h in pr['frozen_files'].items():assert sha(pathlib.Path(p))==h,p
sys.path.insert(0,str(D))
from depth_anything_v2.dpt import DepthAnythingV2
assert torch.cuda.is_available()
model=DepthAnythingV2(encoder='vits',features=64,out_channels=[48,96,192,384])
model.load_state_dict(torch.load(D/'checkpoints/depth_anything_v2_vits.pth',map_location='cpu',weights_only=True));model=model.to('cuda').eval()
count=0;start=time.monotonic();clips=0
for run in ('Phase10_Research_Run_v1','Phase10_Research_Supplement_v1'):
 src=B/run/'freeze';sched=rd(src/'frame_schedule.csv')
 for c in rd(src/'clip_manifest_private.csv'):
  cid=c['clip_id']
  if cid not in {'P10_007','P10_019','P10_023','P10_S002'}:continue
  dest=O/cid;dest.mkdir(exist_ok=True)
  audit=O.parent/'10L_decoder_alignment_v1'/cid;am=json.loads((audit/'complete.json').read_text());assert sha(audit/'alignment.csv')==am['csv_sha'] and am['summary']['mismatch']==197
  ref={int(x['source_frame']):x for x in rd(audit/'alignment.csv')}
  source=B/'Phase10_Intake'/c['relative_path'];assert sha(source)==c['sha256']
  original=[int(r['source_frame']) for r in sched if r['clip_id']==cid];assert len(original)==50
  frames=sorted({a+round((b-a)*k/4) for a,b in zip(original[:-1],original[1:]) for k in range(4)}|{original[-1]})
  assert len(frames)==197 and set(original)<=set(frames)
  marker=dest/'complete.json'
  if marker.exists():
   m=json.loads(marker.read_text());assert m['count']==len(frames) and all(sha(dest/f)==h for f,h in m['hashes'].items())
   count+=len(frames);clips+=1;continue
  cap=cv2.VideoCapture(str(source));assert cap.isOpened();fps=float(cap.get(cv2.CAP_PROP_FPS))
  maps=[]; rows=[]
  with torch.inference_mode():
   for n in range(frames[-1]+1):
    assert cap.grab(),(cid,n)
    if n not in frames:continue
    ok,im=cap.retrieve();assert ok and int(round(cap.get(cv2.CAP_PROP_POS_FRAMES)))==n+1,(cid,n)
    pixel_sha=hashlib.sha256(im.tobytes()).hexdigest();assert pixel_sha==ref[n]['sequential_sha'],(cid,n)
    dep=model.infer_image(im,518).astype(np.float32);assert dep.shape==im.shape[:2] and np.isfinite(dep).all()
    raw=dep[2::4,2::4].copy();maps.append(raw);lo,mid,hi=np.percentile(raw,[5,50,95])
    rows.append(dict(source_frame=n,source_s=n/fps,container_pts_s=float(ref[n]['sequential_pts_s']),decoded_sha256=pixel_sha,original_2hz=int(n in original),p05=float(lo),median=float(mid),p95=float(hi)))
    if n in (frames[0],frames[len(frames)//2],frames[-1]):
     v=np.clip((raw-lo)/max(hi-lo,1e-8)*255,0,255).astype(np.uint8);vis=cv2.applyColorMap(v,cv2.COLORMAP_TURBO);assert cv2.imwrite(str(dest/f'depth_{n}.png'),vis)
    if len(maps)%40==0:print(cid,len(maps),len(frames),'elapsed_s',round(time.monotonic()-start),flush=True)
  cap.release();assert len(maps)==len(frames)
  tmp=dest/'depth.tmp.npz';np.savez_compressed(tmp,depth_stride4=np.stack(maps),source_frame=np.array(frames),original_2hz=np.array([x in original for x in frames]));tmp.replace(dest/'depth.npz')
  with (dest/'frames.csv').open('w',newline='') as f:
   w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
  hashes={p.name:sha(p) for p in dest.iterdir() if p.is_file() and p.name!='complete.json'}
  put(marker,dict(count=len(frames),source_sha=c['sha256'],hashes=hashes));count+=len(frames);clips+=1;print('completed',clips,4,count,flush=True)
assert clips==4 and count==788
put(O/'result.json',dict(status='PASS',job_id=J,clips=clips,frames=count,primary_2hz=200,elapsed_s=time.monotonic()-start,scope='Corrected sequential relative depth on four pixel-misaligned clips; same frozen model; no metric claim. Downstream rerun pending.'))
