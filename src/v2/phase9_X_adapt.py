"""Phase 9X development-only supervised metric adaptation + RGB-only fresh prediction."""
import sys,os,json,math,time,hashlib,csv,collections,copy
from pathlib import Path
import numpy as np,cv2,torch
from torch import nn
from phase9_CB_diagnose import DATA,P,S,U,V,read,rows,dump,source,load,cohort,masks,grids,metrics,score_depth
ROOT=Path(__file__).resolve().parents[2]
BASE=DATA.parent.parent.parent
X=BASE/'9X'; M=X/'fit'; COLLECTION=X/'collection'; FRESH=COLLECTION/'holdout'
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def ratio(n,d):return float(n/d) if d else None
def save_csv(p,rr):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rr[0]));w.writeheader();w.writerows(rr)
def features(d,R,T,sem,box,core):
 dep=np.clip(np.nan_to_num(d,nan=1,posinf=80,neginf=1),.1,150)
 z=(R@T[:3,:3].T)[:,:,2]
 with np.errstate(divide='ignore',invalid='ignore'):plane=-T[2,3]/z
 valid=(plane>=1)&(plane<80)
 plane=np.log(np.where(valid,plane,1))
 return np.stack([np.log(dep),R[:,:,0],R[:,:,1],plane,valid,box,core,*[sem==i for i in range(5)]],axis=-1).astype(np.float32)
def model(n):
 return nn.Sequential(nn.Linear(n,64),nn.SiLU(),nn.Linear(64,64),nn.SiLU(),nn.Linear(64,32),nn.SiLU(),nn.Linear(32,1))
def infer(net,feat,n):
 with torch.inference_mode():
  z=torch.from_numpy(feat.reshape(-1,feat.shape[-1])[:,:n].copy()).cuda()
  r=net(z).squeeze(1).clamp(-2,2)
  return (z[:,0]+r).exp().clamp(.1,150).cpu().numpy().reshape(feat.shape[:2])
def aggregate(rr):
 keys=[k for k in rr[0] if k not in ('episode','frame','variant')]
 t={k:sum(r[k] for r in rr) for k in keys}
 t.update(frames=len(rr),episodes=len({r['episode'] for r in rr}),depth_mae=ratio(t['abs_sum'],t['depth_n']),depth_absrel=ratio(t['absrel_sum'],t['depth_n']),free_recall=ratio(t['free_tp'],t['free_ref']),occ_recall=ratio(t['occ_tp'],t['occ_ref']),false_free=ratio(t['free_false'],t['occ_ref']),free_known_precision=ratio(t['free_tp'],t['free_tp']+t['free_false']),occ_known_precision=ratio(t['occ_tp'],t['occ_tp']+t['occ_false']))
 return t
def train():
 M.mkdir(parents=True,exist_ok=True);assert not (M/'protocol.json').exists()
 assert torch.cuda.is_available()
 torch.manual_seed(9261700);np.random.seed(9261700);torch.set_num_threads(2)
 subsets={'fit':([],[]),'validation':([],[])}
 eps=sorted(DATA.iterdir());assert len(eps)==40
 rng=np.random.default_rng(9261700)
 for e in eps:
  R,rr,refs=source(e)
  for r in rr[::4]:
   T,d,sg,st,t,det,rf,ro=load(e,r,refs);b,c=masks(det)
   f=features(d,R,T,sg,b,c);ok=(t>=1)&(t<80)&np.isfinite(d)&(d>0)
   # Balanced per-frame random sampling, plus actor-box support oversampling (no reference at inference).
   ix=np.flatnonzero(ok);sel=rng.choice(ix,min(len(ix),3000),replace=False)
   act=np.flatnonzero(ok&c);sel=np.concatenate([sel,rng.choice(act,min(len(act),1000),replace=False)]) if len(act) else sel
   xx,yy=subsets[cohort(e)];xx.append(f.reshape(-1,f.shape[-1])[sel]);yy.append(np.log(t.flat[sel]).astype(np.float32))
  print('FIT CACHE',e.name,flush=True)
 data={k:(torch.from_numpy(np.concatenate(a)).cuda(),torch.from_numpy(np.concatenate(b)).cuda()) for k,(a,b) in subsets.items()}
 history=[];nets={}
 for name,n in [('depth_xy',3),('semantic_geometry',12)]:
  net=model(n).cuda();opt=torch.optim.AdamW(net.parameters(),lr=.002,weight_decay=.001)
  x,y=data['fit'];vx,vy=data['validation'];best=float('inf');best_state=None
  for epoch in range(1,26):
   net.train()
   for ix in torch.randperm(len(x),device='cuda').split(4096):
    i=x[ix,:n];target=y[ix];pred=i[:,0]+net(i).squeeze(1)
    loss=nn.functional.smooth_l1_loss(pred,target,beta=.15)
    opt.zero_grad();loss.backward();opt.step()
   net.eval()
   with torch.inference_mode():
    pred=torch.cat([(q[:,0]+net(q).squeeze(1).clamp(-2,2)).exp().clamp(.1,150) for q in vx[:,:n].split(65536)])
    mae=float((pred-vy.exp()).abs().mean())
   history.append(dict(variant=name,epoch=epoch,validation_sample_mae=mae))
   if mae<best:best=mae;best_state=copy.deepcopy(net.state_dict())
   print('FIT',name,epoch,mae,flush=True)
  net.load_state_dict(best_state);torch.save({'n':n,'state':{k:v.cpu() for k,v in net.state_dict().items()}},M/(name+'.pt'));nets[name]=(net,n)
 save_csv(M/'training_history.csv',history)
 del data
 rr=[]
 for e in eps:
  if cohort(e)!='validation':continue
  R,fr,refs=source(e)
  for r in fr:
   T,d,sg,st,t,det,rf,ro=load(e,r,refs);b,c=masks(det);f=features(d,R,T,sg,b,c)
   variants={'lattice_original':d,**{name:infer(net,f,n) for name,(net,n) in nets.items()}}
   for name,dep in variants.items():
    pf,po=grids(dep,R,T,sg,b,c)
    rr.append(dict(episode=e.name,frame=r['frame'],variant=name,**metrics(pf,po,rf,ro),**score_depth(dep,t)))
  print('VALIDATION',e.name,flush=True)
 save_csv(M/'validation_per_frame.csv',rr)
 results={name:aggregate([r for r in rr if r['variant']==name]) for name in ['lattice_original',*nets]}
 old=results['lattice_original']
 # Predeclared selection objective: prioritize depth MAE, then geometry; no performance promotion here.
 # Candidate must improve MAE by 10%, both recalls by 5 percentage points AND keep false-free <= 2%.
 gate={n:(r['depth_mae']<=.9*old['depth_mae'] and r['free_recall']>=old['free_recall']+.05 and r['occ_recall']>=old['occ_recall']+.05 and r['false_free']<=.02) for n,r in results.items() if n in nets}
 eligible=[n for n in nets if gate[n]]
 selected=min(eligible or list(nets),key=lambda n:results[n]['depth_mae'])
 dump(M/'summary.json',dict(status='PASS_EXECUTION',fit_episodes=20,validation_episodes=20,fit_frames_sampled=200,validation_frames=800,selected=selected,development_gate=gate,results=results,promotion='NONE; fresh confirmation required even if development gate passes'))
 names=['depth_xy.pt','semantic_geometry.pt','validation_per_frame.csv','training_history.csv','summary.json']
 dump(M/'protocol.json',dict(status='FROZEN_BEFORE_FRESH_PREDICTION',selected=selected,files={n:sha(M/n) for n in names},source_sha256=sha(Path(__file__)),fresh_plan_sha256=sha(COLLECTION/'fresh_plan.json'),selection='Development paired 00/01 fit, 02/03 validation; best sampled validation checkpoint each of 2 MLPs; gate above, then lowest validation MAE. No fresh labels used.'))
def check():
 p=read(M/'protocol.json');assert p['source_sha256']==sha(Path(__file__)) and p['fresh_plan_sha256']==sha(COLLECTION/'fresh_plan.json')
 for n,h in p['files'].items():assert sha(M/n)==h,n
 return p
def predict():
 p=check();assert read(COLLECTION/'summary.json')['status']=='PASS'
 sys.path.insert(0,'/home/michael/.cache/drivescene-yolo-py')
 import phase9_C_predict as c
 modelinfo=torch.load(M/(p['selected']+'.pt'),weights_only=True,map_location='cpu');n=modelinfo['n'];net=model(n).cuda().eval();net.load_state_dict(modelinfo['state'])
 for f,h in c.WEIGHTS.items():assert sha(f)==h,f
 spec=c.base.make_grid_spec(c.base.load_config());dm,_=c.base.make_depth_model(c.ASSET,'cuda');sm,_=c.sem.load_segformer(c.sem.DEFAULT_CHECKPOINT,'cuda');detector=c.YOLO(str(c.yolo.MODEL_PATH))
 dest={k:X/k/'9C'/'holdout'/'predictions' for k in ('original','adapted')}
 for d in dest.values():d.mkdir(parents=True,exist_ok=True)
 eps=sorted(FRESH.iterdir());assert len(eps)==80
 for i,e in enumerate(eps):
  fr=[r for r in rows(e/'input/sensor_frames.csv') if r['primary_2hz']=='1'];assert len(fr)==40
  ds={k:d/e.name for k,d in dest.items()}
  if all((d/'complete.json').exists() for d in ds.values()):
   for d in ds.values():
    for n,h in read(d/'complete.json').items():assert sha(d/n)==h
   continue
  for d in ds.values():
   if d.exists():
    arc=X/'failed_prediction_shards';arc.mkdir(exist_ok=True);d.rename(arc/(d.parents[2].name+'_'+d.name+'_'+str(time.time_ns())))
   d.mkdir()
  K=np.array(read(e/'input/calibration.json')['K']);R=np.stack([(U-K[0,2])/K[0,0],(V-K[1,2])/K[1,1],np.ones_like(U)],axis=-1)
  for j,r in enumerate(fr):
   im=cv2.imread(str(e/r['rgb_path']));assert im is not None and im.shape[:2]==(900,1600)
   cal=c.calibration(r);T=c.ds_ego_from_optical(json.loads(r['ego_world_matrix']),json.loads(r['camera_world_matrix']))
   depth=c.base.predict_depth(dm,im);sg=c.sem.predict_semantics(sm,im,'cuda');assert np.isfinite(depth).all() and depth.shape==sg.shape
   det=c.ex.detect(detector,im,depth,K,cal,spec);b,core=masks(det);d=depth[2::4,2::4]
   corrected=infer(net,features(d,R,T,sg[2::4,2::4],b,core),modelinfo['n'])
   ratio_map=corrected/np.maximum(d,.1);full=depth*cv2.resize(ratio_map,(1600,900),interpolation=cv2.INTER_LINEAR)
   newdet=copy.deepcopy(det)
   for q in newdet:
    for key in ['pred_forward_m','pred_left_m']:q.pop(key,None)
    q.update(measurement_valid='False',grid_valid='False')
    box=tuple(q[k] for k in ('x1','y1','x2','y2'))
    if min(box[2]-box[0],box[3]-box[1])>=12:
     est=c.ex.actor.robust_object_depth(full,box)
     if est is not None:
      u,v,z,_=est;xy=c.ex.actor.camera_measurement_to_ego(u,v,z,K,cal);_,_,ok=spec.ego_xy_to_grid(xy[0],xy[1])
      q.update(measurement_valid='True',grid_valid=str(bool(ok)),pred_forward_m=float(xy[0]),pred_left_m=float(xy[1]))
   for variant,dep,dt in [('original',depth,det),('adapted',full,newdet)]:
    mask,points=c.integ.detection_evidence(dt,dep.shape,spec);masked=dep.copy();masked[mask]=np.nan
    free,_=c.sem.predict_free_variant(masked,sg,(1,2,3),K,cal,spec);free&=~points
    occ,_=c.ex.surface(dt,dep,sg,K,cal,spec);state,conflict=c.state_for(free,occ)
    f=ds[variant]/r['frame'];np.savez_compressed(f.with_suffix('.npz'),depth_stride4=dep[2::4,2::4].astype(np.float32),semantic=sg.astype(np.uint8),state=state,conflict=conflict,free=free,occupied_surface=occ)
    dump(f.with_suffix('.json'),dict(frame=int(r['frame']),timestamp=float(r['rgb_timestamp']),detections=dt,source=r['rgb_path']))
    if j in (0,10,20,30,39):
     panel=np.hstack([cv2.resize(im,(725,408)),c.bev(state,conflict,variant+' evidence')]);assert cv2.imwrite(str(f.with_suffix('.png')),panel)
  for d in ds.values():dump(d/'complete.json',{f.name:sha(f) for f in d.iterdir() if f.is_file()})
  print('FRESH RGB',i+1,'/80',e.name,flush=True)
  for d in dest.values():dump(d/'progress.json',dict(status='RUNNING',episodes=i+1,frames=(i+1)*40))
 for k,d in dest.items():dump(d/'progress.json',dict(status='PASS',episodes=80,frames=3200,variant=k,adapter_protocol_sha256=sha(M/'protocol.json'),plan_sha256=sha(COLLECTION/'fresh_plan.json'),scope='RGB only; no reference reads; corrected full depth from bilinearly upsampled sample-lattice ratio; same detector boxes, same metric projection and occupancy gates'))
if __name__=='__main__':
 {'train':train,'predict':predict}[sys.argv[1]]()
