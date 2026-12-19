"""Private, resumable Tesla image-space generalization. No training or GT claims."""
import os,sys,subprocess,signal,time,hashlib,csv,json,shutil,collections,math,traceback,fcntl,ast
from pathlib import Path
BASE=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase10_Footage')
INTAKE=BASE/'Phase10_Intake'; OUT=BASE/'Phase10_Research_Run_v1'
REPO=Path('/home/michael/DriveScene-phase10'); SRC=REPO/'src/v2'; ASSET=Path('/home/michael/DriveScene')
PY=ASSET/'.venv-phase2/bin/python'
OUT.mkdir(exist_ok=True)
os.environ.update(PYTHONPATH=':'.join([str(SRC),'/home/michael/.cache/drivescene-segformer-py','/home/michael/.cache/drivescene-yolo-py',os.environ.get('PYTHONPATH','')]),HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',OMP_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2',MKL_NUM_THREADS='2',MPLBACKEND='Agg',YOLO_CONFIG_DIR=str(OUT/'yolo_config'))
sys.path[:0]=[str(SRC),'/home/michael/.cache/drivescene-segformer-py','/home/michael/.cache/drivescene-yolo-py']
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for chunk in iter(lambda:f.read(1048576),b''):h.update(chunk)
 return h.hexdigest()
def jwrite(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 t=p.with_name(p.name+'.tmp');t.write_text(json.dumps(x,indent=2,allow_nan=False,default=str)+'\n');t.replace(p)
def jread(p):return json.loads(Path(p).read_text())
def rows(p):
 with Path(p).open(newline='',encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def csvwrite(p,rs,fields=None):
 p=Path(p);p.parent.mkdir(exist_ok=True,parents=True)
 if fields is None:fields=list(dict.fromkeys(k for r in rs for k in r))
 with p.open('w',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rs)
def beat(stage,**kw):jwrite(OUT/'heartbeat.json',dict(stage=stage,unix=time.time(),**kw))
def log(*x):print(*x,flush=True)
def frame(cap,i):
 import cv2
 cap.set(cv2.CAP_PROP_POS_FRAMES,int(i));ok,im=cap.read()
 if not ok or im is None:raise RuntimeError(f'decode failed {i}')
 pos=int(round(cap.get(cv2.CAP_PROP_POS_FRAMES)))
 if pos and pos!=i+1:raise RuntimeError(f'seek mismatch {i} {pos}')
 return im
def verify_freeze():
 p=OUT/'freeze';r=jread(p/'protocol.json')
 for n,v in r['hashes'].items():
  assert sha(p/n)==v,('freeze hash mismatch',n)
 return r
def select():
 import cv2,numpy as np
 cv2.setNumThreads(1)
 final=OUT/'freeze'
 if final.exists():verify_freeze();return
 tmp=OUT/'freeze_build';tmp.mkdir(exist_ok=True)
 allr=rows(INTAKE/'front_candidate_review_private.csv')
 assert len(allr)==105 and len({x['sha256'] for x in allr})==105
 rr=[]; features=[]
 for i,r in enumerate(allr):
  beat('10B',candidate=i+1,total=len(allr));nf=int(r['frames']);fps=float(r['nominal_fps']);dur=nf/fps
  if dur<15:continue
  cap=cv2.VideoCapture(str(INTAKE/r['relative_path']));assert cap.isOpened()
  try:
   ims=[cv2.resize(frame(cap,int((nf-1)*x)),(160,120),interpolation=cv2.INTER_AREA) for x in [.12,.32,.52,.72,.92]]
  finally:cap.release()
  gs=[cv2.cvtColor(im,cv2.COLOR_BGR2GRAY) for im in ims]
  means=[float(g.mean()) for g in gs]
  brightness=float(np.median(means));contrast=float(np.median([g.std() for g in gs]))
  edge=float(np.mean([(cv2.Canny(g,60,120)>0).mean() for g in gs]))
  change=float(np.mean([cv2.absdiff(a,b).mean() for a,b in zip(gs[:-1],gs[1:])]))
  dark=float(np.mean([(g<45).mean() for g in gs]));bright=float(np.mean([(g>225).mean() for g in gs]))
  col=np.mean([im.mean((0,1))/255 for im in ims],axis=0)
  hist=np.mean([cv2.calcHist([g],[0],None,[8],[0,256]).ravel()/g.size for g in gs],axis=0)
  provisional='low_luminance' if brightness<75 else ('high_luminance' if brightness>145 else 'mid_luminance')
  a=dict(candidate_id=r['candidate_id'],relative_path=r['relative_path'],group=r['provisional_drive_group'],chronology_index=i,sha256=r['sha256'],frames=nf,fps=fps,width=int(r['width']),height=int(r['height']),duration=dur,brightness=brightness,contrast=contrast,edge_fraction=edge,change_proxy=change,dark_fraction=dark,bright_fraction=bright,luminance_bin=provisional)
  rr.append(a);features.append([brightness,contrast,edge,change,dark,bright,*col,*hist])
  if (i+1)%15==0:log('10B raw-only candidate scan',i+1,len(allr))
 X=np.asarray(features,float);X=(X-X.mean(0))/(X.std(0)+1e-6)
 N=24; chosen=[];group_count=collections.Counter()
 groups=collections.Counter(r['group'] for r in rr)
 # Maximin diversity plus chronological separation; seed each group with central example.
 def eligible(k):
  return k not in chosen and all(rr[k]['group']!=rr[j]['group'] or abs(rr[k]['chronology_index']-rr[j]['chronology_index'])>=2 for j in chosen)
 for g in sorted(groups):
  opts=[k for k,r in enumerate(rr) if r['group']==g]
  k=min(opts,key=lambda n:(float(np.linalg.norm(X[n]-X[opts].mean(0))),n))
  chosen.append(k);group_count[g]+=1
 while len(chosen)<N:
  opts=[k for k in range(len(rr)) if eligible(k)]
  assert opts,'Insufficient separated candidate windows'
  def score(k):
   distance=min(float(np.linalg.norm(X[k]-X[j])) for j in chosen)
   g=rr[k]['group'];share=(group_count[g]+1)/groups[g]
   return distance/(1+3*share)
  k=max(opts,key=lambda n:(score(n),-n));chosen.append(k);group_count[rr[k]['group']]+=1
 chosen.sort(key=lambda k:rr[k]['chronology_index'])
 csvwrite(tmp/'candidate_features_private.csv',rr)
 clips=[];review=[];schedule=[];rawdir=tmp/'blinded_raw_frames';rawdir.mkdir(exist_ok=True)
 for j,k in enumerate(chosen,1):
  a=rr[k];p=INTAKE/a['relative_path'];assert sha(p)==a['sha256']
  cid=f'P10_{j:03d}';fps=a['fps'];nf=a['frames'];length=min(25.,a['duration']-1.)
  start=max(0,int((nf-length*fps)/2));end=min(nf-1,int(start+length*fps))
  idx=sorted(set(int(round(start+t*fps/2)) for t in range(int((end-start)/fps*2)+1)))
  assert len(idx)>=25 and idx[-1]<=end
  q=[idx[round((len(idx)-1)*x)] for x in [.1,.3,.5,.7,.9]];assert len(set(q))==5
  clips.append(dict(clip_id=cid,candidate_id=a['candidate_id'],relative_path=a['relative_path'],sha256=a['sha256'],drive_group=a['group'],chronology_index=a['chronology_index'],source_frames=nf,source_fps=fps,width=a['width'],height=a['height'],start_frame=idx[0],end_frame=idx[-1],sample_count=len(idx),sample_hz=2,luminance_bin=a['luminance_bin'],brightness=a['brightness'],change_proxy=a['change_proxy'],event_status='temporally_separated_window_not_verified_independent_event',conditions_status='raw_proxy_only_human_label_pending'))
  cap=cv2.VideoCapture(str(p));assert cap.isOpened()
  try:
   for n,f in enumerate(idx):
    rid=f'{cid}_R{q.index(f)+1}' if f in q else ''
    schedule.append(dict(clip_id=cid,sample_idx=n,source_frame=f,nominal_source_s=f/fps,elapsed_s=(f-idx[0])/fps,review_id=rid))
    if rid:
     im=frame(cap,f);fn=rawdir/(rid+'.png');assert cv2.imwrite(str(fn),im)
     review.append(dict(review_id=rid,clip_id=cid,source_frame=f,nominal_source_s=f/fps,raw_frame='blinded_raw_frames/'+fn.name,ground_truth_status='NOT_ANNOTATED',scene_condition='UNVERIFIED'))
  finally:cap.release()
  beat('10B',freeze_clip=j,total=N)
 csvwrite(tmp/'clip_manifest_private.csv',clips);csvwrite(tmp/'frame_schedule.csv',schedule);csvwrite(tmp/'review_frames.csv',review)
 names=['candidate_features_private.csv','clip_manifest_private.csv','frame_schedule.csv','review_frames.csv']
 jwrite(tmp/'protocol.json',dict(status='FROZEN_BEFORE_INFERENCE',clips=len(clips),review_frames=len(review),sampled_frames=len(schedule),provisional_groups=dict(group_count),candidate_count=len(rr),selection='Deterministic raw-only maximin diversity using luma/contrast/edges/change/color/histogram; >=2 chronology indices apart within each provisional group. Central 15-25s windows. No learned predictions consulted. Not independent drives or verified events.',conditions='Luminance proxy only; weather, traffic, road class require blinded human review.',scope='2D RGB frozen transfer; NO metric depth, TTC, BEV, world pose, safety, or GT claim.',hashes={n:sha(tmp/n) for n in names}))
 tmp.replace(final);log('10B FROZEN',len(clips),len(review),len(schedule),dict(group_count))
def weights():
 paths={ASSET/'models/v1/yolov8m.pt':'5d4a90cdc7a21786cc59cd19778e9eafff836df9e2da32524737c7ee6efe4fe5',ASSET/'models/v2/segformer_b2_8k_recovered_20261214_best.pt':'6d83858a79d58052ee045165d0308faa69cf6c50517fa4579a1ebdbdc99f9f79',Path('/home/michael/.cache/torch/hub/checkpoints/resnet18-f37072fd.pth'):'f37072fd47e89c5e827621c5baffa7500819f7896bbacec160b1a16c560e07ec'}
 for p,h in paths.items():assert sha(p)==h,('weight hash mismatch',str(p))
 return {str(p):h for p,h in paths.items()}
def infer():
 import cv2,numpy as np,torch
 from ultralytics import YOLO
 from torchvision.models import resnet18,ResNet18_Weights
 import evaluate_phase3_semantic_gated_free_space as sem
 from drivescene_tracker_iteration2_expanded import Iteration2Tracker
 verify_freeze();cv2.setNumThreads(1);torch.set_num_threads(2)
 hashes=weights()
 froot=OUT/'freeze';dest=OUT/'inference';dest.mkdir(exist_ok=True)
 clips=rows(froot/'clip_manifest_private.csv');sched=collections.defaultdict(list)
 for f in rows(froot/'frame_schedule.csv'):sched[f['clip_id']].append(f)
 cfg=jread(REPO/'configs/v2/phase4_detector_smoke.json');sel=jread(REPO/'configs/v2/phase4_iteration3_final_selection.json')
 assert sha(REPO/'configs/v2/phase4_detector_smoke.json')==sel['detector_config_sha']
 # Import only the frozen pure GMC routines; never execute historical runner top-level code.
 original=SRC/'run_phase4_iteration3_final_holdout.py'
 tree=ast.parse(original.read_text());defs=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('mask','motion','warp')]
 assert len(defs)==3
 g={'cv2':cv2,'np':np};exec(compile(ast.Module(body=defs,type_ignores=[]),str(original),'exec'),g)
 mask,motion,warp=[g[n] for n in ('mask','motion','warp')]
 device='cuda' if torch.cuda.is_available() else 'cpu'
 assert device=='cuda','GPU unavailable; do not silently switch computation'
 beat('10C',status='loading_models')
 det=YOLO(cfg['model']);net=resnet18(weights=ResNet18_Weights.IMAGENET1K_V1);net.fc=torch.nn.Identity();net.to(device).eval()
 sm,md=sem.load_segformer(sem.DEFAULT_CHECKPOINT,device)
 mean=torch.tensor([.485,.456,.406],device=device)[None,:,None,None];std=torch.tensor([.229,.224,.225],device=device)[None,:,None,None]
 info=dict(weights=hashes,device=torch.cuda.get_device_name(0),torch=torch.__version__,cv2=cv2.__version__,inputs='Frozen front camera RGB',detector_config=cfg,segformer_checkpoint=md,tracker_sources={n:sha(SRC/n) for n in ['drivescene_tracker.py','drivescene_tracker_iteration2_expanded.py','run_phase4_iteration3_final_holdout.py']},gmc='Exact mask,motion,warp routines extracted from frozen source; appearance variant and classical raw comparator; reset per clip, nominal 2Hz.',scope='No reference labels or calibration; no fine tuning. All outputs observational diagnostics.')
 p=dest/'model_provenance.json'
 if p.exists():assert jread(p)==info,'provenance drift'
 else:jwrite(p,info)
 for ci,c in enumerate(clips):
  cid=c['clip_id'];final=dest/cid;fs=sched[cid]
  if final.exists():
   m=jread(final/'complete.json');assert m['frames']==len(fs);continue
  tmp=dest/(cid+'_partial')
  if tmp.exists():shutil.rmtree(tmp)
  tmp.mkdir();(tmp/'review_overlays').mkdir();(tmp/'review_masks').mkdir()
  cap=cv2.VideoCapture(str(INTAKE/c['relative_path']));assert cap.isOpened()
  tr={'DS_Track_A':Iteration2Tracker('appearance'),'classical_raw':Iteration2Tracker('classical')}
  prev=pm=prevseg=None;fr=[];dr=[];trs=[];motionrows=[];states=[];embeddings=[];embedrows=[];masks=[]
  w,h=int(c['width']),int(c['height'])
  fps=2.;vw=cv2.VideoWriter(str(tmp/'overlay.mp4'),cv2.VideoWriter_fourcc(*'mp4v'),fps,(960,480));assert vw.isOpened()
  try:
   for j,f in enumerate(fs):
    beat('10C',clip=ci+1,total=len(clips),clip_id=cid,frame=j+1,clip_frames=len(fs))
    im=frame(cap,int(f['source_frame']));assert im.shape[:2]==(h,w)
    t0=time.monotonic()
    b=det.predict(im,**{k:cfg[k] for k in ['conf','iou','imgsz','classes','device','max_det','agnostic_nms','half','augment']},verbose=False)[0].boxes
    bb=b.xyxy.cpu().numpy();cc=b.conf.cpu().numpy();cl=b.cls.cpu().numpy()
    crops=[]
    for box in bb:
     x1,y1,x2,y2=np.asarray(box).astype(int);x1=max(0,x1);y1=max(0,y1);x2=min(w,max(x1+1,x2));y2=min(h,max(y1+1,y2))
     crops.append(cv2.resize(cv2.cvtColor(im[y1:y2,x1:x2],cv2.COLOR_BGR2RGB),(128,128)))
    vec=[]
    if crops:
     with torch.inference_mode():
      for offset in range(0,len(crops),16):
       x=torch.from_numpy(np.stack(crops[offset:offset+16])).permute(0,3,1,2).to(device).float()/255
       vec.extend(torch.nn.functional.normalize(net((x-mean)/std),dim=1).cpu().numpy().astype(np.float32))
    obs=[]
    for k,(box,conf,cls,e) in enumerate(zip(bb,cc,cl,vec)):
     dr.append(dict(sample_idx=j,source_frame=f['source_frame'],detection_id=k,class_id=int(cls),confidence=float(conf),**dict(zip(['x1','y1','x2','y2'],map(float,box)))))
     embedrows.append(dict(sample_idx=j,detection_id=k,index=len(embeddings)));embeddings.append(e)
     obs.append(dict(id=k,class_id=int(cls),confidence=float(conf),box=box,key=(cid,j,k),embedding=e,metric=None,R=None,depth=0.,sigma=0.))
    sg=sem.predict_semantics(sm,im,device);assert sg.shape==(h,w) and sg.min()>=0 and sg.max()<=3
    # Preserve full-resolution categorical predictions without claiming accuracy.
    masks.append(sg)
    cur=cv2.cvtColor(cv2.resize(im,None,fx=.5,fy=.5),cv2.COLOR_BGR2GRAY);cm=mask(cur,obs)
    H,mi=motion(prev,cur,pm,cm) if prev is not None else (np.eye(2,3),dict(valid=0,reason='first',points=0,inliers=0,residual_px=0.))
    motionrows.append(dict(sample_idx=j,**mi,**{f'h{a}{b}':float(H[a,b]) for a in range(2) for b in range(3)}))
    consistency={}
    if prevseg is not None and mi['valid']:
     warpsg=cv2.warpAffine(prevseg,H,(w,h),flags=cv2.INTER_NEAREST,borderValue=255)
     valid=warpsg!=255
     for k in [1,2,3]:
      a=(warpsg==k)&valid;b=(sg==k)&valid;u=(a|b).sum();consistency[f'compensated_iou_class{k}']=float((a&b).sum()/u) if u else ''
    out={}
    for name,tracker in tr.items():
     tracker.samples=[]
     if name=='DS_Track_A' and mi['valid']:
      for t in tracker.tracks:warp(t.image,H,mi['residual_px'])
     q,st,cost=tracker.step(obs,float(f['elapsed_s']));out[name]=q
     for t,k,_ in q:
      d=obs[k];trs.append(dict(sample_idx=j,source_frame=f['source_frame'],variant=name,track_id=t.id,detection_id=k,class_id=t.cls,confidence=d['confidence'],**dict(zip(['x1','y1','x2','y2'],map(float,d['box'])))))
     states.extend(dict(sample_idx=j,variant=name,**{k:json.dumps(v) if isinstance(v,list) else v for k,v in s.items()}) for s in st)
    line=dict(sample_idx=j,source_frame=f['source_frame'],nominal_source_s=f['nominal_source_s'],review_id=f['review_id'],det_count=len(obs),high_conf_count=sum(d['confidence']>=.4 for d in obs),DS_Track_A_count=len(out['DS_Track_A']),classical_raw_count=len(out['classical_raw']),gmc_valid=mi['valid'],gmc_reason=mi['reason'],inference_s=time.monotonic()-t0,**{f'class{k}_fraction':float((sg==k).mean()) for k in range(4)},**consistency)
    fr.append(line)
    overlay=im.copy();color=sem.CLASS_COLORS_BGR[sg];valid=sg!=0
    overlay[valid]=cv2.addWeighted(im,.68,color,.32,0)[valid]
    for t,k,_ in out['DS_Track_A']:
     x1,y1,x2,y2=map(int,obs[k]['box']);cv2.rectangle(overlay,(x1,y1),(x2,y2),(0,255,255),2);cv2.putText(overlay,f'#{t.id} {int(t.cls)} {obs[k]["confidence"]:.2f}',(x1,max(16,y1)),cv2.FONT_HERSHEY_SIMPLEX,.5,(0,255,255),2)
    panel=np.hstack([cv2.resize(im,(480,360)),cv2.resize(overlay,(480,360))]);panel=cv2.copyMakeBorder(panel,55,65,0,0,cv2.BORDER_CONSTANT,value=(20,20,20))
    cv2.putText(panel,f'{cid}  Frame {f["source_frame"]}   RAW | FROZEN V2 RGB PREDICTIONS',(12,35),cv2.FONT_HERSHEY_SIMPLEX,.57,(230,230,230),1)
    cv2.putText(panel,'Green: main drivable  orange: alternate  white: lane  yellow: tracked actor',(12,452),cv2.FONT_HERSHEY_SIMPLEX,.48,(230,230,230),1)
    vw.write(panel)
    if f['review_id']:
     assert cv2.imwrite(str(tmp/'review_overlays'/(f['review_id']+'.png')),panel)
     assert cv2.imwrite(str(tmp/'review_masks'/(f['review_id']+'.png')),sg)
    prev,pm,prevseg=cur,cm,sg
  finally:cap.release();vw.release()
  csvwrite(tmp/'frames.csv',fr);csvwrite(tmp/'detections.csv',dr,['sample_idx','source_frame','detection_id','class_id','confidence','x1','y1','x2','y2']);csvwrite(tmp/'tracks.csv',trs,['sample_idx','source_frame','variant','track_id','detection_id','class_id','confidence','x1','y1','x2','y2']);csvwrite(tmp/'gmc.csv',motionrows);csvwrite(tmp/'tracker_states.csv',states);csvwrite(tmp/'embedding_index.csv',embedrows,['sample_idx','detection_id','index'])
  np.save(tmp/'appearance_embeddings.npy',np.asarray(embeddings,dtype=np.float32).reshape(-1,512));np.savez_compressed(tmp/'semantic_masks.npz',masks=np.asarray(masks,dtype=np.uint8))
  assert len(fr)==len(fs) and len(list((tmp/'review_overlays').glob('*.png')))==5
  cap=cv2.VideoCapture(str(tmp/'overlay.mp4'));assert cap.isOpened();assert round(cap.get(cv2.CAP_PROP_FRAME_COUNT))==len(fs);cap.release()
  jwrite(tmp/'complete.json',dict(clip=cid,frames=len(fr),detections=len(dr),tracks=len(trs),review_frames=5,sha256={n:sha(tmp/n) for n in ['frames.csv','tracks.csv','detections.csv','semantic_masks.npz','overlay.mp4']}))
  tmp.replace(final);log('10C clip complete',ci+1,len(clips),cid,len(fr))
 jwrite(dest/'complete.json',dict(status='COMPLETE',clips=len(clips),frames=sum(len(x) for x in sched.values())))
def analyze():
 import numpy as np
 import matplotlib.pyplot as plt
 verify_freeze();froot=OUT/'freeze';inf=OUT/'inference';out=OUT/'analysis';out.mkdir(exist_ok=True)
 clips=rows(froot/'clip_manifest_private.csv');allframes=[];alltracks=[];clipstats=[];diagnostics=[]
 def mean(xs):return float(np.mean(xs)) if xs else None
 for ci,c in enumerate(clips):
  cid=c['clip_id'];beat('10D',clip=ci+1,total=len(clips));d=inf/cid;m=jread(d/'complete.json')
  for n,h in m['sha256'].items():assert sha(d/n)==h,(cid,n)
  fr=rows(d/'frames.csv');ts=rows(d/'tracks.csv');allframes.extend(dict(clip_id=cid,group=c['drive_group'],luminance=c['luminance_bin'],**r) for r in fr)
  alltracks.extend(dict(clip_id=cid,**r) for r in ts)
  s=dict(clip_id=cid,group=c['drive_group'],luminance=c['luminance_bin'],frames=len(fr),mean_detections=mean([float(r['det_count']) for r in fr]),gmc_valid_rate=mean([int(r['gmc_valid']) for r in fr[1:]]))
  for k in [1,2,3]:
   s[f'class{k}_mean_fraction']=mean([float(r[f'class{k}_fraction']) for r in fr])
   s[f'class{k}_mean_warp_iou']=mean([float(r[f'compensated_iou_class{k}']) for r in fr if r.get(f'compensated_iou_class{k}') not in ('',None)])
  for name in ['DS_Track_A','classical_raw']:
   g=collections.defaultdict(list)
   for r in ts:
    if r['variant']==name:g[r['track_id']].append(int(r['sample_idx']))
   gaps=[b-a-1 for inds in g.values() for a,b in zip(inds,inds[1:]) if b>a+1]
   s[name+'_unique_ids']=len(g);s[name+'_observed_frames_per_id']=mean([len(v) for v in g.values()]);s[name+'_short_tracks']=sum(len(v)<=2 for v in g.values());s[name+'_reappearance_gaps']=len(gaps)
  for r,p in zip(fr[1:],fr[:-1]):
   flags=[]
   if int(r['gmc_valid'])==0:flags.append('GMC_rejected_'+r['gmc_reason'])
   if abs(float(r['class3_fraction'])-float(p['class3_fraction']))>.015:flags.append('lane_area_change_gt_1.5pct_image')
   if int(p['high_conf_count'])>=3 and int(r['high_conf_count'])<=int(p['high_conf_count'])/2:flags.append('high_conf_count_drop_ge_half')
   if r.get('compensated_iou_class3') and float(r['compensated_iou_class3'])<.20:flags.append('low_compensated_lane_overlap')
   if flags:diagnostics.append(dict(clip_id=cid,sample_idx=r['sample_idx'],source_frame=r['source_frame'],flags=';'.join(flags),status='UNVERIFIED_DIAGNOSTIC_NOT_FAILURE'))
  clipstats.append(s)
 csvwrite(out/'frame_diagnostics.csv',allframes);csvwrite(out/'track_rows.csv',alltracks);csvwrite(out/'clip_summary.csv',clipstats);csvwrite(out/'diagnostic_flags.csv',diagnostics,['clip_id','sample_idx','source_frame','flags','status'])
 buckets=[]
 for k in sorted(set(r['luminance'] for r in clipstats)):
  a=[r for r in clipstats if r['luminance']==k]
  buckets.append(dict(luminance_proxy=k,clips=len(a),frames=sum(r['frames'] for r in a),mean_gmc_valid=mean([r['gmc_valid_rate'] for r in a]),mean_detections=mean([r['mean_detections'] for r in a]),mean_lane_fraction=mean([r['class3_mean_fraction'] for r in a])))
 csvwrite(out/'luminance_coverage_and_diagnostics.csv',buckets)
 plt.figure(figsize=(12,5));x=np.arange(len(clipstats));plt.bar(x-.2,[r['DS_Track_A_unique_ids'] for r in clipstats],.4,label='DS-Track-A');plt.bar(x+.2,[r['classical_raw_unique_ids'] for r in clipstats],.4,label='Classical raw');plt.xticks(x,[r['clip_id'] for r in clipstats],rotation=60);plt.ylabel('Distinct emitted IDs (not ID switches)');plt.legend();plt.tight_layout();plt.savefig(out/'track_id_counts.png',dpi=180);plt.close()
 plt.figure(figsize=(12,5));plt.bar(x,[r['gmc_valid_rate'] for r in clipstats]);plt.xticks(x,[r['clip_id'] for r in clipstats],rotation=60);plt.ylabel('GMC accepted fraction');plt.ylim(0,1);plt.tight_layout();plt.savefig(out/'gmc_acceptance.png',dpi=180);plt.close()
 plt.figure(figsize=(12,5));plt.bar(x,[r['class3_mean_fraction'] for r in clipstats]);plt.xticks(x,[r['clip_id'] for r in clipstats],rotation=60);plt.ylabel('Predicted lane pixels / image pixels');plt.tight_layout();plt.savefig(out/'lane_fraction.png',dpi=180);plt.close()
 jwrite(out/'summary.json',dict(status='COMPLETE',clips=len(clips),frames=len(allframes),tracks=len(alltracks),diagnostic_flag_rows=len(diagnostics),scope='Unlabeled image-space temporal diagnostics. Warp consistency is not GT IoU; count/lifetime are not HOTA, IDF1 or true failure rates. Luminance proxies are not validated weather/time-of-day categories.'))
 log('10D complete',len(allframes),len(diagnostics))
def review():
 import html
 verify_freeze();froot=OUT/'freeze';reviewroot=OUT/'review';reviewroot.mkdir(exist_ok=True)
 rs=rows(froot/'review_frames.csv');fr=rows(OUT/'analysis/frame_diagnostics.csv');frmap={(r['clip_id'],r['source_frame']):r for r in fr}
 queue=[];htmlrows=[]
 for r in rs:
  cid=r['clip_id'];rid=r['review_id'];f=frmap[(cid,r['source_frame'])]
  raw='../freeze/'+r['raw_frame'];overlay=f'../inference/{cid}/review_overlays/{rid}.png'
  assert (reviewroot/raw).is_file() and (reviewroot/overlay).is_file()
  queue.append(dict(review_id=rid,clip_id=cid,source_frame=r['source_frame'],raw_frame=raw,prediction_overlay=overlay,condition='UNVERIFIED',module='',observed_problem='',severity='',evidence='',candidate_explanation='',uncertainty='',reviewer='',review_status='PENDING_MANUAL_REVIEW'))
  htmlrows.append(f'<section><h2>{rid}</h2><details open><summary>Raw image — label before inspecting overlay</summary><img src="{raw}"></details><details><summary>Frozen prediction (open after raw review)</summary><img src="{overlay}"><p>Detected actors: {html.escape(f["det_count"])} · GMC: {html.escape(f["gmc_reason"])}</p></details></section>')
 csvwrite(reviewroot/'manual_review_queue.csv',queue)
 (reviewroot/'review_local.html').write_text('<!doctype html><meta charset="utf-8"><title>Private Phase 10 Review</title><style>body{font:15px system-ui;background:#101820;color:#eee;max-width:1100px;margin:auto}section{border-top:1px solid #555;padding:12px}img{max-width:100%;height:auto}summary{cursor:pointer}</style><h1>Phase 10 — private blinded reviewer packet</h1><p>Review raw images before expanding predictions. This is an unlabeled packet, not ground truth. Complete manual_review_queue.csv; do not share footage without privacy review.</p>'+''.join(htmlrows))
 jwrite(reviewroot/'status.json',dict(status='MANUAL_REVIEW_PENDING',frozen_primary_frames=len(queue),manual_annotations_verified=0,automated_packet_complete=True,scope='No reference labels generated by inference. Manual conditions/failure/ground-truth annotation and reviewer verification remain required. Diagnostic flags are not confirmed failures.'))
 log('10E reviewer packet complete; manual verification PENDING',len(queue))
def supervisor():
 import datetime
 # Lock prevents duplicate GPU work, including after a service restart.
 lk=open(OUT/'supervisor.lock','a');fcntl.flock(lk,fcntl.LOCK_EX|fcntl.LOCK_NB)
 status=OUT/'supervisor_status.json';hist=[]
 if status.exists():hist=jread(status).get('history',[])
 def state(s,**kw):jwrite(status,dict(status=s,when=datetime.datetime.now().isoformat(),history=hist,**kw))
 sequence=[('10B','select',OUT/'freeze/protocol.json',600),('10C','infer',OUT/'inference/complete.json',360),('10D','analyze',OUT/'analysis/summary.json',600),('10E_packet','review',OUT/'review/status.json',300)]
 for label,stage,marker,limit in sequence:
  if marker.exists():
   log('verified checkpoint exists',label);continue
  passed=False
  for attempt in range(1,4):
   beat(label,status='launch',attempt=attempt);state('RUNNING',stage=label,attempt=attempt)
   logfile=OUT/f'{stage}_attempt_{int(time.time())}.log'
   with logfile.open('w') as f:
    proc=subprocess.Popen([str(PY),'-u',str(Path(__file__).resolve()),stage],stdout=f,stderr=subprocess.STDOUT,env=os.environ.copy(),start_new_session=True)
    started=time.monotonic();reason=''
    while proc.poll() is None:
     time.sleep(8)
     age=time.time()-jread(OUT/'heartbeat.json')['unix']
     if age>limit:
      reason=f'heartbeat timeout {age:.0f}s';os.killpg(proc.pid,signal.SIGTERM)
      try:proc.wait(timeout=20)
      except subprocess.TimeoutExpired:os.killpg(proc.pid,signal.SIGKILL);proc.wait()
      break
     if time.monotonic()-started>21600:
      reason='six hour hard stage timeout';os.killpg(proc.pid,signal.SIGKILL);proc.wait();break
   tail=logfile.read_text(errors='replace')[-3000:];ok=proc.returncode==0 and marker.exists()
   hist.append(dict(stage=label,attempt=attempt,returncode=proc.returncode,reason=reason,log=logfile.name,success=ok))
   if ok:passed=True;state('CHECKPOINTED',stage=label);break
   log('WATCHDOG recovery',label,attempt,reason,tail)
   # Each attempt resumes completed per-clip checkpoints; no change to scientific protocol.
   state('RECOVERING',stage=label,attempt=attempt,last_error=tail)
   if any(x in tail for x in ['weight hash mismatch','freeze hash mismatch','provenance drift','Insufficient separated candidate windows']):
    break # scientific invariants cannot be repaired by silently changing the trial
   time.sleep(20*attempt)
  if not passed:
   state('BLOCKED_REQUIRES_DIAGNOSIS',stage=label);return 2
 state('AUTOMATED_STAGES_COMPLETE_MANUAL_REVIEW_PENDING',stage='10E',review_frames=jread(OUT/'review/status.json')['frozen_primary_frames'])
 return 0
if __name__=='__main__':
 cmd=sys.argv[1] if len(sys.argv)>1 else 'supervisor'
 if cmd=='supervisor':sys.exit(supervisor())
 {'select':select,'infer':infer,'analyze':analyze,'review':review}[cmd]()
