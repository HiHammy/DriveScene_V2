"""4N exploratory cross-camera appearance association on the existing two-view pilot."""
from pathlib import Path
import csv,json,collections,hashlib
import numpy as np,cv2,torch
from torchvision.models import resnet18,ResNet18_Weights
from scipy.optimize import linear_sum_assignment
R=Path(__file__).resolve().parents[2];V=R/'results/v2';P=V/'phase4g_front_right_pilot';I=V/'phase4a_smoke';O=V/'phase4_iteration2/cross_camera'
assert not O.exists();O.mkdir()
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,rows):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)),lineterminator='\n');w.writeheader();w.writerows(rows)
# Preserve original conflict-preventing online union class exactly.
source=(R/'src/v2/run_phase4g_front_right_pilot.py').read_text();exec(source[source.index('class Linker:'):source.index('# Analytical conflict test')])
local=read(P/'local_tracks.csv');cam=read(P/'camera_frames.csv');cammap={(r['scene'],r['frame'],r['camera']):r for r in cam}
raw={}
for r in read(I/'detections.csv'):raw[r['scene'],r['frame'],'CAM_FRONT',r['detection_id']]=r
for r in read(P/'right_detections.csv'):raw[r['scene'],r['frame'],'CAM_FRONT_RIGHT',r['detection_id']]=r
by=collections.defaultdict(list)
for r in local:by[r['scene'],r['frame'],r['camera']].append(r)
net=resnet18(weights=ResNet18_Weights.IMAGENET1K_V1);net.fc=torch.nn.Identity();net.cuda().eval()
mean=torch.tensor([.485,.456,.406],device='cuda')[None,:,None,None];std=torch.tensor([.229,.224,.225],device='cuda')[None,:,None,None]
emb={};embrows=[];vectors=[]
for key,rs in by.items():
 im=cv2.imread('/home/michael/datasets/nuscenes/'+cammap[key]['path']);assert im is not None
 crops=[]
 for r in rs:
  d=raw[key+(r['detection_id'],)];x1,y1,x2,y2=map(lambda k:int(float(d[k])),['x1','y1','x2','y2']);q=im[max(0,y1):max(y1+1,y2),max(0,x1):max(x1+1,x2)];assert q.size
  crops.append(cv2.resize(cv2.cvtColor(q,cv2.COLOR_BGR2RGB),(128,128)))
 with torch.inference_mode():
  x=torch.from_numpy(np.stack(crops)).permute(0,3,1,2).cuda().float()/255
  out=torch.nn.functional.normalize(net((x-mean)/std),dim=1).cpu().numpy()
 for r,e in zip(rs,out):
  emb[key+(r['local_id'],)]=e;embrows.append(dict(scene=key[0],frame=key[1],camera=key[2],local_id=r['local_id'],embedding_index=len(vectors)));vectors.append(e)
write(O/'embedding_index.csv',embrows);np.save(O/'embeddings.npy',np.stack(vectors))
candidate=collections.defaultdict(list)
for r in read(P/'candidate_costs.csv'):
 if r['variant']=='metric_only':candidate[r['scene'],r['frame']].append(r)
frames=read(I/'frames.csv');variants=['metric_only','metric_appearance','metric_appearance_projection'];links=[];obs=[];scores=[]
for variant in variants:
 scene=None
 for f in frames:
  s,i=f['scene'],f['frame'];idx=int(i)
  if s!=scene:scene=s;linker=Linker()
  F=by[s,i,'CAM_FRONT'];B=by[s,i,'CAM_FRONT_RIGHT'];fi={r['local_id']:j for j,r in enumerate(F)};bi={r['local_id']:j for j,r in enumerate(B)}
  fl=[linker.key('F',int(r['local_id']),idx) for r in F];bl=[linker.key('R',int(r['local_id']),idx) for r in B]
  m=np.full((len(F),len(B)),1e6);details={}
  for r in candidate[s,i]:
   a,b=r['front_local_id'],r['right_local_id'];j,k=fi[a],bi[b]
   cos=float(emb[s,i,'CAM_FRONT',a]@emb[s,i,'CAM_FRONT_RIGHT',b]);d2=float(r['mahalanobis2']);dist=float(r['distance_m']);proj=int(r['bidirectional_projection'])
   ok=d2<=5.991 and dist<=6.
   cost=d2/5.991 if variant=='metric_only' else .65*d2/5.991+.35*(1-cos)
   if variant!='metric_only':ok=ok and cos>=.55
   if variant.endswith('projection'):ok=ok and bool(proj)
   scores.append(dict(scene=s,frame=i,variant=variant,front_local_id=a,right_local_id=b,d2=d2,distance=dist,cosine=cos,projection=proj,allowed=int(ok),cost=cost))
   if ok:m[j,k]=cost;details[j,k]=(cos,dist,d2)
  if m.size:
   ni,nj=m.shape;cost=np.zeros((ni+nj,ni+nj));cost[:ni,:nj]=np.where(m<1e5,min(ni,nj)+1-m,-1e6)
   ii,jj=linear_sum_assignment(cost,maximize=True)
   for j,k in zip(ii,jj):
    if j>=ni or k>=nj or m[j,k]>=1e5:continue
    a,b=F[j],B[k];cos,dist,d2=details[j,k];ok=linker.link(fl[j],bl[k])
    ra,rb=a['reference_id'],b['reference_id'];truth='unverified' if not ra or not rb else 'same' if ra==rb else 'different'
    links.append(dict(scene=s,frame=i,variant=variant,front_local_id=a['local_id'],right_local_id=b['local_id'],accepted=int(ok),cosine=cos,distance=dist,d2=d2,evaluation=truth,front_reference=ra,right_reference=rb))
  for camera,rr,gg in [('CAM_FRONT',F,fl),('CAM_FRONT_RIGHT',B,bl)]:
   for r,gid in zip(rr,gg):obs.append(dict(scene=s,frame=i,camera=camera,variant=variant,local_id=r['local_id'],global_id=linker.root(gid),reference_id=r['reference_id']))
write(O/'candidate_scores.csv',scores);write(O/'links.csv',links);write(O/'global_ids.csv',obs)
summary={}
for v in variants:
 q=[r for r in links if r['variant']==v];c=collections.Counter(r['evaluation'] for r in q if r['accepted'])
 a=collections.defaultdict(dict)
 for r in obs:
  if r['variant']==v and r['reference_id']:a[r['scene'],r['frame'],r['reference_id']][r['camera']]=r['global_id']
 opportunities=[x for x in a.values() if len(x)==2];shared=sum(len(set(x.values()))==1 for x in opportunities)
 summary[v]=dict(proposals=len(q),accepted=sum(r['accepted'] for r in q),same=c['same'],different=c['different'],unverified=c['unverified'],shared=shared,opportunities=len(opportunities))
assert summary['metric_only']==dict(proposals=72,accepted=22,same=9,different=1,unverified=12,shared=11,opportunities=24),summary
(O/'summary.json').write_text(json.dumps(dict(variants=summary,embeddings=len(vectors),scope='Smoke pilot only, frozen ImageNet embeddings; heuristic cosine term not a trained cross-view association network. No new camera streams or final holdout. Same candidate set and local track outputs. Verified links conditional on projected reference matches.'),indent=2)+'\n');print(summary,flush=True)
