"""Post-pilot GPU: frozen BDD dev evaluation and sequential Tesla RGB development cache."""
import os,sys,csv,json,hashlib,time,collections,math,shutil,subprocess,ast
from pathlib import Path
H=Path('/home/michael');R=H/'DriveScene-phase10';A=H/'DriveScene'
B=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase10_Footage'); I=B/'Phase10_Intake'
S=Path(sys.argv[2]);S.mkdir(parents=True,exist_ok=True);ROOT=S.parent
os.environ.update(OMP_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2',MKL_NUM_THREADS='2',HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',MPLBACKEND='Agg',YOLO_CONFIG_DIR=str(S/'yolo_config'))
sys.path[:0]=[str(R/'src/v2'),str(H/'.cache/drivescene-segformer-py'),str(H/'.cache/drivescene-yolo-py')]
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(2**20),b''):h.update(b)
 return h.hexdigest()
def read(p):return json.loads(Path(p).read_text())
def put(p,x):
 p=Path(p);t=p.with_suffix(p.suffix+'.tmp');t.write_text(json.dumps(x,indent=2,allow_nan=False,default=str)+'\n');t.replace(p)
def rows(p):
 with Path(p).open(newline='',encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def table(p,rs,fields=None):
 p=Path(p);t=p.with_suffix(p.suffix+'.tmp')
 with t.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields or list(rs[0]));w.writeheader();w.writerows(rs)
 t.replace(p)
def result(**kw):put(S/'result.json',dict(status='PASS',stage=sys.argv[1],**kw))
def b():
 import torch
 assert torch.cuda.is_available()
 audit=read(ROOT/'B_audit/result.json')
 for f,h in audit['hashes'].items():assert sha(f)==h
 e=A/'src/v2/evaluate_segformer_b2.py';m=A/'data/manifests/v2/bdd100k_lane_split.csv'
 outputs=[]
 env=os.environ.copy();env['PYTHONPATH']=os.pathsep.join(sys.path[:3])
 for ck in ('segformer_b2_8k_recovered_20261214_best.pt','segformer_b2_8k_recovered_20261214_best_lane.pt'):
  p=A/'models/v2'/ck;dest=S/p.stem;marker=dest/'complete.json'
  if marker.exists():
   r=read(marker);assert all(sha(dest/f)==h for f,h in r['hashes'].items())
  else:
   dest.mkdir(exist_ok=True)
   log=dest/f'eval_{int(time.time())}.log'
   with log.open('w') as f:
    subprocess.run([sys.executable,'-u',str(e),'--checkpoint',str(p),'--manifest',str(m),'--output-dir',str(dest),'--batch-size','2','--num-visualizations-per-group','2'],cwd=A,env=env,stdout=f,stderr=subprocess.STDOUT,check=True)
   assert len(rows(dest/'per_image_lane_iou.csv'))==1000
   put(marker,dict(hashes={f:sha(dest/f) for f in ('summary.csv','per_image_lane_iou.csv')}))
  outputs.append(dict(checkpoint=ck,metrics=rows(dest/'summary.csv'),hashes=read(marker)['hashes']))
  print('BDD frozen dev complete',ck,flush=True)
 result(checkpoints=outputs,scope='Exact old development set and target rasterizer; two old frozen checkpoints. 16k expansion impossible with available local labeled data; no holdout or new training.')
def e():
 import cv2,numpy as np,torch
 from ultralytics import YOLO
 from torchvision.models import resnet18,ResNet18_Weights
 import evaluate_phase3_semantic_gated_free_space as sem
 from drivescene_tracker_iteration2_expanded import Iteration2Tracker
 from drivescene_tracker import image_z
 from phase4_diagnostic_metrics import assign,iou
 cv2.setNumThreads(1);torch.set_num_threads(2)
 assert torch.cuda.is_available()
 cfg=read(R/'configs/v2/phase4_detector_smoke.json')
 ck=A/'models/v2/segformer_b2_8k_recovered_20261214_best.pt'
 droot=A/'third_party/Depth-Anything-V2';dck=droot/'checkpoints/depth_anything_v2_vits.pth';appearance=H/'.cache/torch/hub/checkpoints/resnet18-f37072fd.pth'
 inputs=[Path(cfg['model']),ck,dck,appearance,R/'configs/v2/phase4_detector_smoke.json',R/'src/v2/drivescene_tracker.py',R/'src/v2/drivescene_tracker_iteration2_expanded.py',R/'src/v2/phase4_diagnostic_metrics.py',R/'src/v2/evaluate_phase3_semantic_gated_free_space.py',R/'src/v2/run_phase4_iteration3_final_holdout.py',droot/'depth_anything_v2/dpt.py']
 hashes={str(p):sha(p) for p in inputs};assert hashes[str(Path(cfg['model']))]==cfg['sha256'];assert hashes[str(ck)]=='6d83858a79d58052ee045165d0308faa69cf6c50517fa4579a1ebdbdc99f9f79'
 ar=read(ROOT/'A_intake/result.json');manifest=ROOT/'A_intake/development_manifest_private.csv';assert sha(manifest)==ar['manifest_sha256'];clips=rows(manifest)
 protocol=dict(manifest_sha=sha(manifest),inputs=hashes,source_sha=sha(__file__),sampling='Whole accessible candidate up to 60 s; nested 8Hz rounded native-frame indices, 2Hz every fourth sample; sequential zero-to-end grab and exact retrieve. Actual container PTS.',models='Existing frozen YOLOv8m, SegFormer-B2, relative DepthAnythingV2-ViTS, ResNet18 appearance; frozen appearance tracker D8 with M0 and M8; no Tesla fitting.',forecast='At 2Hz anchors causal 2s history; high-confidence geometric detector links at 2Hz independent of tracker IDs (same class, IoU >=.3); CP, anchored least-squares CV, KF, robust median pairwise slope shrinkage, identical support; 0.5/1/2s. Proxy only.',budget='Maximum 60 seconds per candidate, 24GiB campaign E output ceiling, C: at least 80GiB free; global controller deadline.')
 pp=S/'protocol.json'
 if pp.exists():assert read(pp)==protocol
 else:put(pp,protocol)
 sys.path.insert(0,str(droot))
 from depth_anything_v2.dpt import DepthAnythingV2
 det=YOLO(cfg['model']);sg,_=sem.load_segformer(ck,'cuda')
 depth=DepthAnythingV2(encoder='vits',features=64,out_channels=[48,96,192,384]);depth.load_state_dict(torch.load(dck,map_location='cpu',weights_only=True));depth=depth.cuda().eval()
 net=resnet18(weights=ResNet18_Weights.IMAGENET1K_V1);net.fc=torch.nn.Identity();net=net.cuda().eval()
 mean=torch.tensor([.485,.456,.406],device='cuda')[None,:,None,None];std=torch.tensor([.229,.224,.225],device='cuda')[None,:,None,None]
 src=R/'src/v2/run_phase4_iteration3_final_holdout.py';tree=ast.parse(src.read_text());defs=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('mask','motion','warp')];assert len(defs)==3
 namespace={'np':np,'cv2':cv2};exec(compile(ast.Module(body=defs,type_ignores=[]),str(src),'exec'),namespace);mask,motion,warp=[namespace[n] for n in ('mask','motion','warp')]
 # Unit checks: constant velocity, noise, CP baseline, robust median slope.
 def robust(z,t):
  slopes=np.array([(z[j]-z[i])/(t[j]-t[i]) for j in range(1,len(z)) for i in range(j)])
  v=np.median(slopes,axis=0)
  noise=np.median(np.linalg.norm(slopes[:,:2]-v[:2],axis=1));speed=np.linalg.norm(v[:2])
  return v*speed/max(speed+noise,1e-8)
 tt=np.array([0.,.5,1.]);zz=np.array([[0.,0.,3.,3.],[1.,2.,3.,3.],[2.,4.,3.,3.]])
 assert np.allclose(robust(zz,tt),[2,4,0,0])
 def forecast(dets,tracks,states,times):
  raw={};links={};prev=None
  for idx,rr in enumerate(dets):
   if idx%4:continue
   a=[d for d in rr if d['confidence']>=.4]
   for r in a:raw[(idx,r['id'])]=r['box']
   if prev is not None:
    for x,y in assign(prev,a,thr=.3):
     u,v=prev[x],a[y];links[(idx-4,u['id'])]=(idx,v['id'])
   prev=a
  out=[]
  for variant in tracks:
   hist=collections.defaultdict(list);look={}
   for r in tracks[variant]:
    j,k,tid,box=r
    hist[tid].append((j,box));look[j,k]=tid
   for key,b in raw.items():
    i,k=key;tid=look.get(key)
    # Score every eligible anchor with complete reference chain. Denominators retained.
    h=[] if tid is None else [(j,b) for j,b in hist[tid] if j<=i and times[i]-times[j]<=2.+1e-9]
    eligible=len(h)>=2 and (i,tid) in states[variant]
    if eligible:
     z=np.array([image_z(b) for j,b in h]);t=np.array([times[j] for j,b in h]);rel=t-t[-1];v=(rel[:,None]*(z-z[-1])).sum(0)/(rel@rel)
     state=states[variant][i,tid];assert np.allclose(z[-1],image_z(b))
     rv=robust(z,t)
    chain=[];nxt=key
    for _ in range(4):
     if nxt not in links:break
     nxt=links[nxt];chain.append(nxt)
    for hops in (1,2,4):
     if i+hops*4>=len(times):continue
     dt=np.array([times[i+4*a]-times[i] for a in range(1,hops+1)])
     row=dict(variant=variant,anchor_idx=i,anchor_det=k,horizon_s=hops*.5,actual_dt_s=float(dt[-1]),history_eligible=int(eligible),chain_survived=int(len(chain)>=hops),joint_eligible=int(eligible and len(chain)>=hops))
     if eligible and len(chain)>=hops:
      ref=np.array([image_z(raw[q])[:2] for q in chain[:hops]])
      row['proxy_movement_px']=float(np.linalg.norm(ref[-1]-image_z(b)[:2]))
      for name,org,vel in [('CP',z[-1,:2],np.zeros(2)),('CV',z[-1,:2],v[:2]),('KF',state[:2],state[4:6]),('robust',z[-1,:2],rv[:2])]:
       err=np.linalg.norm(org[None,:]+dt[:,None]*vel[None,:]-ref,axis=1)
       row[name+'_ADE_px']=float(err.mean());row[name+'_FDE_px']=float(err[-1])
     out.append(row)
  return out
 completed=[];blocked=[];start=time.monotonic();total_frames=0
 for ci,c in enumerate(clips):
  cid=c['candidate_id'];dest=S/cid;marker=dest/'complete.json'
  if marker.exists():
   q=read(marker);assert q['source_sha']==c['sha256'] and all(sha(dest/f)==h for f,h in q['hashes'].items())
   completed.append(q);total_frames+=q['frames'];continue
  if shutil.disk_usage(B).free<80*2**30:raise RuntimeError('STOP_DISK_RESERVE')
  if sum(f.stat().st_size for f in S.rglob('*') if f.is_file())>24*2**30:raise RuntimeError('STOP_OUTPUT_CEILING')
  source=I/c['relative_path'];assert sha(source)==c['sha256'];fps=float(c['fps']);nf=int(c['frames'])
  frames=sorted(set(round(k*fps/8) for k in range(int(min(60,nf/fps)*8)) if round(k*fps/8)<nf));assert len(frames)>=2 and fps>=8
  tmp=S/(cid+'_partial')
  if tmp.exists():shutil.rmtree(tmp)
  tmp.mkdir();cap=cv2.VideoCapture(str(source));assert cap.isOpened()
  vw=cv2.VideoWriter(str(tmp/'overlay_2hz.mp4'),cv2.VideoWriter_fourcc(*'mp4v'),2,(960,360));assert vw.isOpened()
  dets=[];dr=[];trrows=[];fr=[];emb=[];masks=[];deps=[];ts=[];prev=pm=None
  tr={v:Iteration2Tracker('appearance') for v in ('D8_M0','D8_M8')}
  tracks=collections.defaultdict(list);state=collections.defaultdict(dict);wanted=set(frames)
  try:
   with torch.inference_mode():
    for n in range(frames[-1]+1):
     if not cap.grab():raise ValueError('source_decode_incomplete')
     if n not in wanted:continue
     ok,im=cap.retrieve()
     if not ok or round(cap.get(cv2.CAP_PROP_POS_FRAMES))!=n+1:raise ValueError('source_decode_alignment')
     tm=float(cap.get(cv2.CAP_PROP_POS_MSEC))/1000
     if not np.isfinite(tm) or (ts and tm<=ts[-1]):raise ValueError('nonmonotone_container_pts')
     h,w=im.shape[:2];j=len(ts);ts.append(tm)
     box=det.predict(im,**{k:cfg[k] for k in ['conf','iou','imgsz','classes','device','max_det','agnostic_nms','half','augment']},verbose=False)[0].boxes
     bb=box.xyxy.cpu().numpy();co=box.conf.cpu().numpy();cl=box.cls.cpu().numpy();crops=[]
     for z in bb:
      x1,y1,x2,y2=z.astype(int);x1=max(0,min(w-1,x1));y1=max(0,min(h-1,y1));x2=min(w,max(x1+1,x2));y2=min(h,max(y1+1,y2))
      crops.append(cv2.resize(cv2.cvtColor(im[y1:y2,x1:x2],cv2.COLOR_BGR2RGB),(128,128)))
     vec=[]
     for k in range(0,len(crops),16):
      x=torch.from_numpy(np.stack(crops[k:k+16])).permute(0,3,1,2).cuda().float()/255
      vec.extend(torch.nn.functional.normalize(net((x-mean)/std),dim=1).cpu().numpy())
     obs=[]
     for k,(bo,cf,cls,v) in enumerate(zip(bb,co,cl,vec)):
      dr.append(dict(sample_idx=j,source_frame=n,detection_id=k,class_id=int(cls),confidence=float(cf),x1=float(bo[0]),y1=float(bo[1]),x2=float(bo[2]),y2=float(bo[3]),embedding_index=len(emb)))
      emb.append(v);obs.append(dict(id=k,class_id=int(cls),confidence=float(cf),box=bo,key=(j,k),embedding=v,metric=None,R=None,depth=0.,sigma=0.))
     dets.append([{k:o[k] for k in ('id','class_id','confidence','box')} for o in obs])
     sm=sem.predict_semantics(sg,im,'cuda');assert sm.shape==(h,w) and sm.min()>=0 and sm.max()<=3
     dep=depth.infer_image(im,518).astype(np.float32);assert dep.shape==(h,w) and np.isfinite(dep).all()
     masks.append(sm[2::4,2::4].astype(np.uint8));deps.append(dep[2::4,2::4].copy())
     gray=cv2.cvtColor(cv2.resize(im,None,fx=.5,fy=.5),cv2.COLOR_BGR2GRAY);cm=mask(gray,obs)
     homography,mi=motion(prev,gray,pm,cm) if prev is not None else (np.eye(2,3),dict(valid=0,reason='first',residual_px=0.))
     prev,pm=gray,cm
     for variant,t in tr.items():
      t.samples=[]
      if variant=='D8_M8' and mi['valid']:
       for tk in t.tracks:warp(tk.image,homography,mi['residual_px'])
      q,st,_=t.step(obs,tm-ts[0])
      assert len({tk.id for tk,k,_ in q})==len(q)
      for tk,k,bx in q:
       d=obs[k];tracks[variant].append((j,d['id'],tk.id,d['box']))
       trrows.append(dict(variant=variant,sample_idx=j,source_frame=n,track_id=tk.id,detection_id=d['id'],class_id=tk.cls,confidence=d['confidence'],x1=float(d['box'][0]),y1=float(d['box'][1]),x2=float(d['box'][2]),y2=float(d['box'][3])))
      for x in st:
       if x['matched'] and x['confirmed']:state[variant][j,x['track_id']]=np.array(x['image_x'])
     lo,mid,hi=np.percentile(deps[-1],[5,50,95])
     fr.append(dict(sample_idx=j,source_frame=n,container_pts_s=tm,elapsed_s=tm-ts[0],decoded_sha256=hashlib.sha256(im.tobytes()).hexdigest(),det_count=len(obs),gmc_valid=int(mi['valid']),gmc_reason=mi['reason'],depth_p05=float(lo),depth_median=float(mid),depth_p95=float(hi),**{f'class{k}_fraction':float((sm==k).mean()) for k in range(4)}))
     if j%4==0:
      left=im.copy();colors=sem.CLASS_COLORS_BGR[sm];valid=sm!=0;left[valid]=cv2.addWeighted(im,.72,colors,.28,0)[valid]
      for bo,cf,cls in zip(bb,co,cl):
       if cf<.35:continue
       x1,y1,x2,y2=bo.astype(int);cv2.rectangle(left,(x1,y1),(x2,y2),(0,255,255),2)
      right=cv2.applyColorMap(np.clip((deps[-1]-lo)/max(hi-lo,1e-8)*255,0,255).astype(np.uint8),cv2.COLORMAP_TURBO)
      panel=np.hstack([cv2.resize(left,(480,360)),cv2.resize(right,(480,360))]);cv2.putText(panel,'Frozen lanes + boxes',(8,20),0,.55,(255,255,255),1);cv2.putText(panel,'Relative depth (not metres)',(488,20),0,.55,(255,255,255),1);vw.write(panel)
     if (j+1)%80==0:print('E',cid,ci+1,len(clips),j+1,len(frames),'elapsed_s',round(time.monotonic()-start),flush=True)
  except ValueError as err:
   if str(err) not in ('source_decode_incomplete','source_decode_alignment','nonmonotone_container_pts'):raise
   blocked.append(dict(candidate_id=cid,reason=str(err)));print('E source excluded',cid,str(err),flush=True);continue
  finally:cap.release();vw.release()
  assert len(ts)==len(frames)
  predictions=forecast(dets,tracks,state,np.array(ts))
  fields=['variant','anchor_idx','anchor_det','horizon_s','actual_dt_s','history_eligible','chain_survived','joint_eligible','proxy_movement_px']+[m+'_'+metric+'_px' for m in ('CP','CV','KF','robust') for metric in ('ADE','FDE')]
  table(tmp/'forecast_proxy.csv',predictions,fields)
  table(tmp/'frames.csv',fr);table(tmp/'detections.csv',dr,['sample_idx','source_frame','detection_id','class_id','confidence','x1','y1','x2','y2','embedding_index'])
  table(tmp/'tracks.csv',trrows,['variant','sample_idx','source_frame','track_id','detection_id','class_id','confidence','x1','y1','x2','y2'])
  np.savez_compressed(tmp/'perception_stride4.npz',source_frame=np.array(frames),semantic=np.stack(masks),relative_depth=np.stack(deps));np.save(tmp/'appearance.npy',np.asarray(emb,dtype=np.float32).reshape(-1,512))
  q=dict(candidate_id=cid,group=c['group'],cluster=c['near_duplicate_cluster'],source_sha=c['sha256'],frames=len(ts),duration_s=ts[-1]-ts[0],detections=len(dr),forecast_anchors=len(predictions),hashes={p.name:sha(p) for p in tmp.iterdir() if p.is_file()})
  put(tmp/'complete.json',q);tmp.replace(dest);completed.append(q);total_frames+=len(ts)
  put(S/'progress.json',dict(completed=len(completed),total=len(clips),frames=total_frames,blocked=blocked,elapsed_s=time.monotonic()-start,remaining_candidates=len(clips)-ci-1))
  print('E complete',cid,len(completed),len(clips),'frames',total_frames,flush=True)
 # Aggregate per matched support, plus scene/cluster/drive denominators.
 summary=[];allrows=[]
 for q in completed:
  for r in rows(S/q['candidate_id']/'forecast_proxy.csv'):
   r.update(candidate_id=q['candidate_id'],group=q['group'],cluster=q['cluster']);allrows.append(r)
 for v in ('D8_M0','D8_M8'):
  for h in (.5,1,2):
   r=[x for x in allrows if x['variant']==v and float(x['horizon_s'])==h];ok=[x for x in r if x['joint_eligible']=='1']
   for method in ('CP','CV','KF','robust'):
    if ok:
     summary.append(dict(variant=v,horizon_s=h,method=method,eligible_anchors=len(ok),possible_anchors=len(r),clips=len({x['candidate_id'] for x in ok}),drive_groups=len({x['group'] for x in ok}),mean_ADE_px=float(np.mean([float(x[method+'_ADE_px']) for x in ok])),mean_FDE_px=float(np.mean([float(x[method+'_FDE_px']) for x in ok])),median_FDE_px=float(np.median([float(x[method+'_FDE_px']) for x in ok]))))
 if summary:table(S/'forecast_comparison.csv',summary)
 result(completed_clips=len(completed),planned_clips=len(clips),blocked=blocked,frames=total_frames,summary=summary,scope='Development-only frozen RGB inference and new deterministic robust image-space forecasting candidate. Detector links are proxy references, not identity ground truth. No metric calibration, future lane-class or safety validation. No Tesla neural fine tuning because independent splits/labels unavailable.')
if __name__=='__main__':{'B':b,'E':e}[sys.argv[1]]()
