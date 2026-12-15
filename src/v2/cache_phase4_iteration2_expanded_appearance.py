"""Iteration 2 cache: crop embeddings and supervised diagnostic labels from prior development only."""
from pathlib import Path
import csv,json,hashlib,collections,time
import numpy as np,cv2,torch
from torchvision.models import resnet18,ResNet18_Weights
from phase4_diagnostic_metrics import assign,iou
R=Path(__file__).resolve().parents[2];I=R/'results/v2/phase4_iteration2_expanded_cache';O=R/'results/v2/phase4_iteration2_expanded_appearance'
assert not O.exists();O.mkdir()
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,rows):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def group(rows):
 d=collections.defaultdict(list)
 for r in rows:d[r['scene'],r['frame']].append(r)
 return d
def obj(r,k):return dict(id=r[k],class_id=int(r['class_id']),box=[float(r[a]) for a in ['x1','y1','x2','y2']])
split=json.loads((R/'configs/v2/phase4_iteration2_expanded_split.json').read_text())
cohort={x['name']:k for k in ['train','development','fresh_development'] for x in split[k]}
frames=read(I/'frames.csv');refs=group(read(I/'references.csv'));dets=group(read(I/'detections.csv'))
geo={(x['scene'],x['frame'],x['detection_id']):x for x in read(I/'measurements.csv')}
weights=ResNet18_Weights.IMAGENET1K_V1
device='cuda' if torch.cuda.is_available() else 'cpu'
net=resnet18(weights=weights);net.fc=torch.nn.Identity();net.to(device).eval()
mean=torch.tensor([.485,.456,.406],device=device)[None,:,None,None];std=torch.tensor([.229,.224,.225],device=device)[None,:,None,None]
rows=[];vectors=[];t=time.monotonic()
for i,f in enumerate(frames):
 k=f['scene'],f['frame'];assert k[0] in cohort
 g=[obj(r,'instance_id') for r in refs[k] if r['status']=='eligible'];p=[obj(r,'detection_id') for r in dets[k]]
 matched={j:g[a]['id'] for a,j in assign(g,p)}
 gtmap={r['instance_id']:r for r in refs[k] if r['status']=='eligible'}
 if p:
  im=cv2.imread('/home/michael/datasets/nuscenes_trainval/'+f['image']);assert im is not None
  crops=[]
  for d in p:
   x1,y1,x2,y2=np.asarray(d['box']).astype(int);x1=max(0,x1);y1=max(0,y1);x2=min(im.shape[1],max(x1+1,x2));y2=min(im.shape[0],max(y1+1,y2))
   crop=im[y1:y2,x1:x2];assert crop.size
   crops.append(cv2.resize(cv2.cvtColor(crop,cv2.COLOR_BGR2RGB),(128,128),interpolation=cv2.INTER_LINEAR))
  with torch.inference_mode():
   x=torch.from_numpy(np.stack(crops)).permute(0,3,1,2).to(device).float()/255
   y=torch.nn.functional.normalize(net((x-mean)/std),dim=1).cpu().numpy().astype(np.float32)
  for j,(d,r,v) in enumerate(zip(p,dets[k],y)):
   ident=matched.get(j,'');m=geo[k+(r['detection_id'],)];a=gtmap.get(ident)
   rows.append(dict(scene=k[0],frame=k[1],detection_id=r['detection_id'],cohort=cohort[k[0]],reference_id=ident,reference_iou=iou(g[[x['id'] for x in g].index(ident)]['box'],d['box']) if ident else '',class_id=r['class_id'],confidence=r['confidence'],pred_z=m['z'],center_residual_x=float(m['global_x'])-float(a['center_global_x']) if a and int(m['valid']) else '',center_residual_y=float(m['global_y'])-float(a['center_global_y']) if a and int(m['valid']) else '',embedding_index=len(vectors)))
   vectors.append(v)
 if (i+1)%200==0 or i+1==len(frames):print('Frozen appearance embeddings',i+1,'/',len(frames),'elapsed',round(time.monotonic()-t,1),flush=True)
write(O/'detection_labels.csv',rows);np.save(O/'appearance_embeddings.npy',np.stack(vectors))
assert len(rows)==len(read(I/'detections.csv'))
weight=Path.home()/'.cache/torch/hub/checkpoints/resnet18-f37072fd.pth'
j=dict(frames=len(frames),detections=len(rows),matched=sum(bool(r['reference_id']) for r in rows),embedding_dim=512,weights=str(weights),weight_sha=hashlib.sha256(weight.read_bytes()).hexdigest(),device=device,elapsed_s=time.monotonic()-t,scope='Frozen ImageNet ResNet18 pooled embeddings; not trained ReID. Projected 3D box matches provide approximate labels; unmatched detections are unknown, not negatives.')
(O/'appearance_summary.json').write_text(json.dumps(j,indent=2)+'\n');print(j,flush=True)
