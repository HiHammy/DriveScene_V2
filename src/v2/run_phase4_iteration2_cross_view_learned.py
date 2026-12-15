"""Bounded supervised front/right cross-view association pilot, log-disjoint train/dev.
Uses raw RGB observations, frozen detector/depth/appearance, and existing local 2D tracker.
Reference IDs are attached only for supervision/evaluation, never candidate feature computation.
"""
from pathlib import Path
import csv,json,collections,hashlib,time
import numpy as np,cv2,torch
from torch import nn
from torchvision.models import resnet18,ResNet18_Weights
from nuscenes.nuscenes import NuScenes
from pyquaternion import Quaternion
from ultralytics import YOLO
from scipy.optimize import linear_sum_assignment
from scipy.stats import rankdata
from drivescene_tracker import Tracker
from phase4_diagnostic_metrics import assign
from prepare_phase4_smoke_reference import project,CLASSES
import evaluate_phase3_depth_only_free_space as base
import evaluate_phase3_actor_occupied_measurements as actor
R=Path(__file__).resolve().parents[2];V=R/'results/v2';E=V/'phase4_iteration2_expanded';I=E/'combined_inputs';A=Path('/home/michael/DriveScene');D=Path('/home/michael/datasets/nuscenes_trainval');O=V/'phase4_iteration2_cross_view_learned'
assert not O.exists();O.mkdir();(O/'right_depth').mkdir()
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,rows,fields=None):
 if fields is None:fields=list(dict.fromkeys(k for r in rows for k in r))
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader();w.writerows(rows)
def dump(p,j):p.write_text(json.dumps(j,indent=2,default=lambda x:x.tolist() if isinstance(x,np.ndarray) else x.item() if isinstance(x,np.generic) else str(x))+'\n')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def obj(r,k):return dict(id=r[k],class_id=int(r['class_id']),box=[float(r[x]) for x in ['x1','y1','x2','y2']])
def group(rows):
 d=collections.defaultdict(list)
 for r in rows:d[r['scene'],r['frame']].append(r)
 return d
split=json.loads((R/'configs/v2/phase4_iteration2_crossview_split.json').read_text())
names={x['name']:k for k in ['train','development'] for x in split[k]};assert len(names)==12
cfg=json.loads((R/'configs/v2/phase4_detector_smoke.json').read_text());model=Path(cfg['model']);assert sha(model)==cfg['sha256']
depthpath=A/'models/v2/phase2_metric_depth_head_finetune_run2/epoch1_range_balanced.pth';assert sha(depthpath)=='f628a4e5bd5edb033f7ca1c9649b0710015d45c7c4609122b193b058e177de83'
cal=json.loads((V/'phase4cdef_smoke/measurement_uncertainty.json').read_text());covs=[np.array(x['second_moment']) for x in cal['bins']];edges=[x['lo'] for x in cal['bins']]+[1000]
def cov(z,rot):
 i=int(np.clip(np.searchsorted(edges,z,side='right')-1,0,len(covs)-1));return rot[:2]@covs[i]@rot[:2].T+np.eye(2)*.25
n=NuScenes(version='v1.0-trainval',dataroot=str(D),verbose=False);dm,_=base.make_depth_model(A,'cuda');det=YOLO(str(model))
net=resnet18(weights=ResNet18_Weights.IMAGENET1K_V1);net.fc=nn.Identity();net.cuda().eval()
mean=torch.tensor([.485,.456,.406],device='cuda')[None,:,None,None];std=torch.tensor([.229,.224,.225],device='cuda')[None,:,None,None]
fr=group(read(I/'detections.csv'));refs=group(read(I/'references.csv'));fm={(r['scene'],r['frame'],r['detection_id']):r for r in read(I/'measurements.csv')}
emb=np.load(E/'appearance_embeddings.npy');ei={(r['scene'],r['frame'],r['detection_id']):int(r['embedding_index']) for r in read(E/'detection_labels.csv')}
frames=[f for f in read(I/'frames.csv') if f['scene'] in names]
def trans(sd):
 ca=n.get('calibrated_sensor',sd['calibrated_sensor_token']);po=n.get('ego_pose',sd['ego_pose_token']);re=Quaternion(po['rotation']).rotation_matrix;rc=Quaternion(ca['rotation']).rotation_matrix
 return ca,po,re@rc,re@np.array(ca['translation'])+np.array(po['translation'])
def projected(p,rot,t,K,box):
 q=rot.T@(p-t)
 if q[2]<=.1:return False
 u,v=(K@q)[:2]/q[2];x1,y1,x2,y2=box;w=x2-x1;h=y2-y1
 return bool(x1-.25*w<=u<=x2+.25*w and y1-.25*h<=v<=y2+.25*h)
def crop_embeddings(im,boxes):
 if not boxes:return np.empty((0,512),np.float32)
 crops=[]
 for b in boxes:
  x1,y1,x2,y2=np.asarray(b).astype(int);q=im[max(0,y1):max(y1+1,y2),max(0,x1):max(x1+1,x2)];assert q.size
  crops.append(cv2.resize(cv2.cvtColor(q,cv2.COLOR_BGR2RGB),(128,128)))
 with torch.inference_mode():
  x=torch.from_numpy(np.stack(crops)).permute(0,3,1,2).cuda().float()/255
  return torch.nn.functional.normalize(net((x-mean)/std),dim=1).cpu().numpy()
def obs(r,p,z,rot,e):
 return dict(obj(r,'detection_id'),confidence=float(r['confidence']),metric=None,R=None,p=p,z=z,cov=None if p is None else cov(z,rot),emb=e)
def right_refs(sample,sd,ca,po,K):
 rows=[]
 for at in sample['anns']:
  a=n.get('sample_annotation',at);cl=CLASSES.get(a['category_name'])
  if cl is None or int(a['visibility_token'])<2:continue
  b=n.get_box(at);b.translate(-np.array(po['translation']));b.rotate(Quaternion(po['rotation']).inverse);b.translate(-np.array(ca['translation']));b.rotate(Quaternion(ca['rotation']).inverse)
  xy=project(b.corners(),K,sd['width'],sd['height'])
  if xy is None or min(xy[2:]-xy[:2])<12:continue
  rows.append(dict(id=a['instance_token'],class_id=cl,box=xy))
 return rows
local=[];side=[];sidevec=[];sref=[];finfo=[];pairs=[];states=[];costs=[];framepack=[];scene=None;t0=time.monotonic()
features=['cosine','log_distance','log_mahalanobis2','log_height_delta','front_projection','right_projection','front_conf','right_conf','log_front_depth','log_right_depth','log_width_ratio','log_height_ratio','time_delta']
for fi,f in enumerate(frames):
 s=f['scene'];i=int(f['frame']);k=s,f['frame'];sample=n.get('sample',f['sample_token'])
 if s!=scene:scene=s;trackers={c:Tracker('2d',high=.4) for c in ['CAM_FRONT','CAM_FRONT_RIGHT']};ts0=int(f['timestamp_us'])
 packet={};ctx={}
 for c in trackers:
  sd=n.get('sample_data',sample['data'][c]);ca,po,rot,t=trans(sd);K=np.array(ca['camera_intrinsic']);ctx[c]=(rot,t,K,sd['timestamp'])
  obslist=[]
  if c=='CAM_FRONT':
   for r in fr[k]:
    m=fm[k+(r['detection_id'],)];p=np.array([float(m['global_'+a]) for a in 'xyz']) if int(m['valid']) else None
    obslist.append(obs(r,p,float(m['z']) if p is not None else 0.,rot,emb[ei[k+(r['detection_id'],)]]))
   gt=[obj(r,'instance_id') for r in refs[k] if r['status']=='eligible']
  else:
   im=cv2.imread(str(D/sd['filename']));assert im is not None
   dep=base.predict_depth(dm,im);np.savez_compressed(O/'right_depth'/f'{s}_{i:03d}.npz',depth=dep.astype(np.float32))
   b=det.predict(im,**{x:cfg[x] for x in ['conf','iou','imgsz','classes','device','max_det','agnostic_nms','half','augment']},verbose=False)[0].boxes
   boxes=b.xyxy.cpu().numpy();ee=crop_embeddings(im,boxes.tolist())
   for j,(bb,score,cl,e) in enumerate(zip(boxes,b.conf.cpu().numpy(),b.cls.cpu().numpy(),ee)):
    r=dict(detection_id=j,class_id=int(cl),confidence=float(score),**dict(zip(['x1','y1','x2','y2'],map(float,bb))))
    est=actor.robust_object_depth(dep,list(map(float,bb))) if min(bb[2:]-bb[:2])>=12 else None;p=None;z=0.
    if est is not None:
     u,v,z,_=est
     if np.isfinite(z) and 1<=z<80:p=rot@np.array([(u-K[0,2])*z/K[0,0],(v-K[1,2])*z/K[1,1],z])+t
    obslist.append(obs(r,p,z if p is not None else 0.,rot,e))
    side.append(dict(scene=s,frame=i,**r,embedding_index=len(sidevec),z=z if p is not None else '',global_x=p[0] if p is not None else '',global_y=p[1] if p is not None else '',global_z=p[2] if p is not None else ''));sidevec.append(e)
   gt=right_refs(sample,sd,ca,po,K)
   for r in gt:sref.append(dict(scene=s,frame=i,reference_id=r['id'],class_id=r['class_id'],**dict(zip(['x1','y1','x2','y2'],r['box']))))
  finfo.append(dict(scene=s,frame=i,camera=c,timestamp_us=sd['timestamp'],image=sd['filename'],source_sha=sha(D/sd['filename']),calibration=json.dumps(ca),ego_pose=json.dumps(po)))
  out,st,co=trackers[c].step(obslist,(sd['timestamp']-ts0)/1e6);q=[]
  for z in st:states.append(dict(scene=s,frame=i,camera=c,**{a:json.dumps(b) if isinstance(b,list) else b for a,b in z.items()}))
  for z in co:costs.append(dict(scene=s,frame=i,camera=c,**z))
  for tr,j,bb in out:
   d=obslist[j];box=np.clip(bb,[0,0,0,0],[sd['width'],sd['height'],sd['width'],sd['height']])
   if box[2]<=box[0] or box[3]<=box[1]:continue
   q.append(dict(id=tr.id,class_id=tr.cls,box=box,det=d))
  matched={j:gt[a]['id'] for a,j in assign(gt,q)}
  for j,x in enumerate(q):
   x['ref']=matched.get(j,'')
   local.append(dict(scene=s,frame=i,camera=c,local_id=x['id'],class_id=x['class_id'],reference_id=x['ref'],detection_id=x['det']['id'],**dict(zip(['x1','y1','x2','y2'],x['box']))))
  packet[c]=q
 F=packet['CAM_FRONT'];B=packet['CAM_FRONT_RIGHT'];rf,tf,Kf,tsf=ctx['CAM_FRONT'];rb,tb,Kb,tsb=ctx['CAM_FRONT_RIGHT'];rows=[]
 for a in F:
  for b in B:
   x,y=a['det'],b['det']
   if a['class_id']!=b['class_id'] or x['p'] is None or y['p'] is None:continue
   delta=x['p'][:2]-y['p'][:2];dist=float(np.linalg.norm(delta));d2=float(delta@np.linalg.solve(x['cov']+y['cov'],delta))
   pf=projected(y['p'],rf,tf,Kf,a['box']);pb=projected(x['p'],rb,tb,Kb,b['box'])
   if dist>25 and not (pf and pb):continue
   cos=float(x['emb']@y['emb']);aw,ah=a['box'][2:]-a['box'][:2];bw,bh=b['box'][2:]-b['box'][:2]
   v=np.array([cos,np.log1p(dist),np.log1p(d2),np.log1p(abs(x['p'][2]-y['p'][2])),float(pf),float(pb),x['confidence'],y['confidence'],np.log1p(x['z']),np.log1p(y['z']),np.log(aw/bw),np.log(ah/bh),abs(tsf-tsb)/1e6],np.float32)
   label=-1 if not a['ref'] or not b['ref'] else int(a['ref']==b['ref'])
   r=dict(scene=s,frame=i,cohort=names[s],front_local_id=a['id'],right_local_id=b['id'],front_ref=a['ref'],right_ref=b['ref'],label=label,dist=dist,d2=d2,**dict(zip(features,map(float,v))))
   rows.append(r);pairs.append(r)
 framepack.append((s,i,[dict(id=x['id'],ref=x['ref']) for x in F],[dict(id=x['id'],ref=x['ref']) for x in B],rows))
 if (fi+1)%80==0 or fi+1==len(frames):print('Cross-view cache',fi+1,'/',len(frames),'elapsed',round(time.monotonic()-t0,1),flush=True)
write(O/'camera_frames.csv',finfo);write(O/'right_detections.csv',side);np.save(O/'right_embeddings.npy',np.stack(sidevec));write(O/'right_projected_references.csv',sref);write(O/'local_tracks.csv',local);write(O/'local_track_states.csv',states);write(O/'local_track_costs.csv',costs);write(O/'candidate_pairs.csv',pairs)
train=[r for r in pairs if r['cohort']=='train' and r['label']>=0];dev=[r for r in pairs if r['cohort']=='development' and r['label']>=0]
print('Cross-view labels',len(train),sum(r['label'] for r in train),len(dev),sum(r['label'] for r in dev),flush=True)
assert len(train)>=20 and 0<sum(r['label'] for r in train)<len(train) and len(dev)>0
X=np.array([[r[k] for k in features] for r in train],np.float32);Y=np.array([r['label'] for r in train],np.float32)
mu=X.mean(0);std=np.maximum(X.std(0),1e-4);Z=np.clip((X-mu)/std,-8,8)
torch.set_num_threads(1);torch.manual_seed(42);rng=np.random.default_rng(42);net=nn.Sequential(nn.Linear(len(features),32),nn.ReLU(),nn.Linear(32,16),nn.ReLU(),nn.Linear(16,1));opt=torch.optim.AdamW(net.parameters(),lr=.002,weight_decay=.001)
loss=nn.BCEWithLogitsLoss(pos_weight=torch.tensor(float((1-Y).sum()/Y.sum())));xx=torch.from_numpy(Z);yy=torch.from_numpy(Y);hist=[]
for epoch in range(1,31):
 for ids in np.array_split(rng.permutation(len(Y)),max(1,int(np.ceil(len(Y)/64)))):
  opt.zero_grad();l=loss(net(xx[ids]).squeeze(1),yy[ids]);l.backward();opt.step()
 with torch.no_grad():hist.append(dict(epoch=epoch,train_loss=float(loss(net(xx).squeeze(1),yy))))
net.eval();torch.save(dict(state_dict=net.state_dict(),mu=mu,std=std,features=features),O/'cross_view_mlp.pt');write(O/'training_history.csv',hist)
params=[(l.weight.detach().numpy().copy(),l.bias.detach().numpy().copy()) for l in net if isinstance(l,nn.Linear)]
def score(r):
 z=np.clip((np.array([r[k] for k in features],np.float32)-mu)/std,-8,8)
 for i,(w,b) in enumerate(params):
  z=w@z+b
  if i<len(params)-1:z=np.maximum(z,0)
 return 1/(1+np.exp(-np.clip(float(z[0]),-40,40)))
for r in pairs:r['learned_score']=score(r)
write(O/'scored_candidate_pairs.csv',pairs)
p=np.array([r['learned_score'] for r in dev]);y=np.array([r['label'] for r in dev]);npos=y.sum();nneg=len(y)-npos
auc=float((rankdata(p)[y==1].sum()-npos*(npos+1)/2)/(npos*nneg)) if npos and nneg else None
# Online, no reference consulted for links. Fixed thresholds; optional 2 consecutive pair observations.
source=(R/'src/v2/run_phase4g_front_right_pilot.py').read_text();exec(source[source.index('class Linker:'):source.index('# Analytical conflict test')])
linkrows=[];globalrows=[];summary={}
for variant in ['metric_only','metric_appearance','learned_050','learned_070','learned_two_hit']:
 scene=None;lastpair={}
 for s,i,F,B,rr in framepack:
  if names[s]!='development':continue
  if s!=scene:scene=s;linker=Linker();lastpair={}
  fi={r['id']:j for j,r in enumerate(F)};bi={r['id']:j for j,r in enumerate(B)};lf=[linker.key('F',x['id'],i) for x in F];lb=[linker.key('R',x['id'],i) for x in B];m=np.full((len(F),len(B)),1e6);detail={}
  for r in rr:
   a,b=r['front_local_id'],r['right_local_id'];j,k=fi[a],bi[b]
   if variant.startswith('learned'):
    ok=r['learned_score']>=(.7 if variant=='learned_070' else .5);cost=1-r['learned_score']
   else:
    ok=r['d2']<=5.991 and r['dist']<=6.
    cost=r['d2']/5.991
    if variant=='metric_appearance':ok=ok and r['cosine']>=.55;cost=.65*cost+.35*(1-r['cosine'])
   if ok:m[j,k]=cost;detail[j,k]=r
  if m.size:
   ni,nj=m.shape;z=np.zeros((ni+nj,ni+nj));z[:ni,:nj]=np.where(m<1e5,min(ni,nj)+1-m,-1e6)
   aa,bb=linear_sum_assignment(z,maximize=True)
   for j,k in zip(aa,bb):
    if j>=ni or k>=nj or m[j,k]>=1e5:continue
    r=detail[j,k];key=(F[j]['id'],B[k]['id']);confirm=variant!='learned_two_hit' or lastpair.get(key)==i-1 or linker.root(lf[j])==linker.root(lb[k]);lastpair[key]=i
    accept=bool(confirm and linker.link(lf[j],lb[k]))
    linkrows.append(dict(scene=s,frame=i,variant=variant,front_local_id=key[0],right_local_id=key[1],confirmed=int(confirm),accepted=int(accept),label=r['label'],score=r['learned_score']))
  for cam,qs,ids in [('CAM_FRONT',F,lf),('CAM_FRONT_RIGHT',B,lb)]:
   for r,gid in zip(qs,ids):globalrows.append(dict(scene=s,frame=i,camera=cam,variant=variant,local_id=r['id'],global_id=linker.root(gid),reference_id=r['ref']))
 q=[r for r in linkrows if r['variant']==variant];c=collections.Counter(r['label'] for r in q if r['accepted'])
 obs=[r for r in globalrows if r['variant']==variant];g=collections.defaultdict(dict)
 for r in obs:
  if r['reference_id']:g[r['scene'],r['frame'],r['reference_id']][r['camera']]=r['global_id']
 opportunities=[x for x in g.values() if len(x)==2];shared=sum(len(set(x.values()))==1 for x in opportunities)
 hand=[]
 for (s,i,ref),a in g.items():
  b=g.get((s,i+1,ref),{})
  if len(a)==len(b)==1 and set(a).isdisjoint(b):hand.append(int(next(iter(a.values()))==next(iter(b.values()))))
 dup=sum(v-1 for v in collections.Counter((r['scene'],r['frame'],r['camera'],r['global_id']) for r in obs).values() if v>1)
 summary[variant]=dict(proposals=len(q),accepted=sum(r['accepted'] for r in q),same=c[1],different=c[0],unverified=c[-1],verified_precision=c[1]/(c[1]+c[0]) if c[1]+c[0] else None,shared=shared,opportunities=len(opportunities),handoff_correct=sum(hand),handoff_opportunities=len(hand),same_view_duplicates=dup)
 print('CROSS VIEW',variant,summary[variant],flush=True)
write(O/'links.csv',linkrows);write(O/'global_ids.csv',globalrows)
dump(O/'summary.json',dict(frames=len(frames),side_detections=len(side),train_pairs=len(train),train_positives=int(sum(r['label'] for r in train)),dev_pairs=len(dev),dev_positives=int(npos),pair_auc=auc,variants=summary,features=features,elapsed_s=time.monotonic()-t0,scope='12-scene front/front-right learned cross-view pilot; 8 training,4 log-disjoint development. No final holdout. Projection reference incomplete; unverified links not false or correct. Fixed 30 epochs, no dev selection. Same local 2D tracks across variants. Not full surround or official benchmark.'))
