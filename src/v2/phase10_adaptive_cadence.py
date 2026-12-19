"""Phase 10 closure: fixed 4/6/8 Hz vs causal 4–8 Hz image-motion schedule.
Local private footage; no true labels, no camera-mask oracle. Frozen threshold from
one calibration chronology group (raw image cue only), remaining development groups
evaluated without tuning. Synchronized GPU timings for a scoped compute pipeline.
"""
import os
os.environ.update(OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',MPLBACKEND='Agg')
import csv,fcntl,hashlib,json,sys,time,shutil,math,traceback,subprocess
from pathlib import Path
from collections import defaultdict
import cv2,numpy as np
from scipy.optimize import linear_sum_assignment
from drivescene_tracker import image_box,image_z
from drivescene_tracker_iteration2_expanded import Iteration2Tracker
from phase4_diagnostic_metrics import assign,iou
H=Path('/home/michael');R=H/'DriveScene-phase10';A=H/'DriveScene'
B=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase10_Footage')
I=B/'Phase10_Intake';C=B/'Phase10_Campaign_20261218_1045';E=C/'E_tesla_repair_v2';MAN=C/'A_intake/development_manifest_private.csv'
O=B/'Phase10_Closure_AdaptiveCadence_v1'
ARMS=('D8','D6','D4','A4to8');CAL='candidate_drive_01'
cv2.setNumThreads(1)
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
def load(p):return json.loads(Path(p).read_text())
def put(p,d):
 p=Path(p);t=p.with_suffix(p.suffix+'.tmp');t.write_text(json.dumps(d,indent=2,allow_nan=False)+'\n');t.replace(p)
def read(p):
 with Path(p).open(newline='',encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def write(p,rs,fields=None):
 p=Path(p);tmp=p.with_suffix(p.suffix+'.tmp')
 assert not p.exists(),(p,'refuse overwrite')
 assert rs or fields
 with tmp.open('x',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields or list(rs[0]));w.writeheader();w.writerows(rs)
 tmp.rename(p)
def guard(deadline):
 assert time.time()<deadline and not (O/'STOP').exists(),'deadline/stop'
 assert shutil.disk_usage(O).free>=85*2**30,'disk reserve'
def cue(im,prev):
 g=cv2.cvtColor(cv2.resize(im,(160,120),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY)
 return (0. if prev is None else float(cv2.absdiff(g,prev).mean())),g
def measurement(arm,i,motion,th):
 # 8 Hz refers to frozen nominal indexed source samples; exact timestamp used by filter.
 # Fixed 6 Hz is repeating 3/4, fixed 4 Hz = 1/2, all arms observe sample zero.
 if arm=='D8':return True
 if arm=='D6':return i%4!=1
 if arm=='D4':return i%2==0
 if arm=='A4to8':return i%2==0 or motion>th
 raise ValueError(arm)
def pred_only(tr,ts):
 dt=ts-tr.lasttime;assert 0<dt<=2.;tr.lasttime=ts
 tr.tracks=[t for t in tr.tracks if ts-t.last<=tr.max_age+1e-8]
 for t in tr.tracks:
  t.image.predict(dt)
  if t.metric is not None:t.metric.predict(dt)
def box(r):return np.asarray([float(r[k]) for k in ('x1','y1','x2','y2')],dtype=np.float32)
def matched(ref,pred):
 # Exact class-compatible max-cardinality IoU≥.5 objective, vectorized same costs as assign(prev=None).
 if not ref or not pred:return [],np.empty((len(ref),len(pred)))
 a=np.asarray([q['box'] for q in ref],float);b=np.asarray([q['box'] for q in pred],float)
 w=np.maximum(0,np.minimum(a[:,None,2:],b[None,:,2:])-np.maximum(a[:,None,:2],b[None,:,:2]))
 inter=np.prod(w,axis=2);den=np.prod(a[:,2:]-a[:,:2],axis=1)[:,None]+np.prod(b[:,2:]-b[:,:2],axis=1)[None,:]-inter
 ov=np.divide(inter,den,out=np.zeros_like(inter),where=den>0)
 cls=np.asarray([x['class_id'] for x in ref])[:,None]==np.asarray([q['class_id'] for q in pred])[None,:]
 cost=np.where(cls&(ov>=.5),min(len(a),len(b))+1+ov,0)
 ii,jj=linear_sum_assignment(cost,maximize=True)
 return [(int(i),int(j)) for i,j in zip(ii,jj) if cost[i,j]>0],ov
def tests():
 assert all(measurement(a,0,0,5) for a in ARMS)
 assert [sum(measurement(a,i,0,5) for i in range(8)) for a in ARMS]==[8,6,4,4]
 assert sum(measurement('A4to8',i,10,5) for i in range(8))==8
 z=np.zeros((80,120,3),np.uint8);v,g=cue(z,None);assert v==0
 v,g=cue(np.full_like(z,10),g);assert v==10
 # All skipped samples leave confirmation streak untouched while propagating actual dt.
 tr=Iteration2Tracker('appearance');obs=[dict(id=0,class_id=2,confidence=.9,box=np.array([0,0,30,20]),key=(0,0),embedding=np.ones(512)/np.sqrt(512),metric=None,R=None,depth=0.,sigma=0.)]
 tr.step(obs,0.);pred_only(tr,.125);assert tr.tracks[0].matched_prev and tr.frame==1
 tr.step(obs,.25);assert tr.tracks[0].hits==2
 # Verify vector matching against original implementation on deterministic randomized boxes with ties.
 rng=np.random.default_rng(1729)
 for _ in range(20):
  ref=[];pred=[]
  for q in (ref,pred):
   for i in range(8):
    x=rng.uniform(0,100,2);wh=rng.uniform(5,50,2);q.append(dict(id=i,class_id=int(rng.integers(2)),box=np.r_[x,x+wh]))
  a,_=matched(ref,pred)
  assert set(a)==set(assign(ref,pred,thr=.5))
 for _ in range(3):
  ref=[dict(id=i,class_id=1,box=np.array([0,0,20,20])) for i in range(3)]
  assert set(matched(ref,ref)[0])==set(assign(ref,ref,thr=.5))
def verify_inputs():
 prot=load(E/'protocol.json');assert sha(MAN)==prot['manifest_sha']
 for p,h in prot['inputs'].items():assert sha(p)==h,p
 rec=load(E/'receipt.json');assert rec['status']=='PASS' and rec['completed_clips']==73 and sha(E/'result.json')==rec['result_sha']
 assert sha(E/'protocol.json')==rec['e_protocol_sha'];return prot,rec
def decode_cues(c,deadline):
 cid=c['candidate_id'];p=E/cid;meta=load(p/'complete.json');assert meta['source_sha']==c['sha256']
 assert sha(p/'frames.csv')==meta['hashes']['frames.csv'];fr=read(p/'frames.csv');assert len(fr)==meta['frames']
 path=I/c['relative_path'];assert sha(path)==c['sha256'];cap=cv2.VideoCapture(str(path));assert cap.isOpened()
 by={int(r['source_frame']):r for r in fr};prev=None;out=[];t0=time.perf_counter()
 try:
  for n in range(max(by)+1):
   if n%512==0:guard(deadline)
   assert cap.grab(),(cid,n)
   if n not in by:continue
   ok,im=cap.retrieve();r=by[n]
   assert ok and round(cap.get(cv2.CAP_PROP_POS_FRAMES))==n+1
   assert abs(cap.get(cv2.CAP_PROP_POS_MSEC)/1000-float(r['container_pts_s']))<1e-8
   assert hashlib.sha256(im.tobytes()).hexdigest()==r['decoded_sha256']
   cue0=time.perf_counter();v,prev=cue(im,prev);out.append(dict(clip=cid,group=c['group'],sample_idx=int(r['sample_idx']),source_frame=n,container_pts_s=r['container_pts_s'],mad_gray=v,cue_ms=(time.perf_counter()-cue0)*1000))
 finally:cap.release()
 assert len(out)==len(fr)
 return out,time.perf_counter()-t0
def replay(c,cr,th,deadline):
 cid=c['candidate_id'];p=E/cid;meta=load(p/'complete.json')
 for n in ('frames.csv','detections.csv','appearance.npy','tracks.csv'):assert sha(p/n)==meta['hashes'][n]
 fr=read(p/'frames.csv');tt=np.array([float(r['container_pts_s']) for r in fr]);tt-=tt[0]
 assert len(fr)==len(cr)==meta['frames'] and np.all(np.diff(tt)>0)
 emb=np.load(p/'appearance.npy',allow_pickle=False);dets=[[] for _ in fr]
 for r in read(p/'detections.csv'):
  i=int(r['sample_idx']);j=int(r['detection_id']);assert j==len(dets[i])
  dets[i].append(dict(id=j,class_id=int(r['class_id']),confidence=float(r['confidence']),box=box(r),key=(i,j),embedding=emb[int(r['embedding_index'])],metric=None,R=None,depth=0.,sigma=0.))
 assert all(len(dets[i])==int(fr[i]['det_count']) for i in range(len(fr)))
 expected=defaultdict(set)
 for r in read(p/'tracks.csv'):
  if r['variant']=='D8_M0':expected[int(r['sample_idx'])].add((int(r['track_id']),int(r['detection_id'])))
 tracks={a:Iteration2Tracker('appearance') for a in ARMS}
 per=[];frame_rows=[];clockrows=[]
 for i,t in enumerate(tt):
  if i%80==0:guard(deadline)
  m=float(cr[i]['mad_gray']); assert int(cr[i]['sample_idx'])==i
  # Schedules decided exclusively from frame index and current pixel cue before reading observations.
  take={a:measurement(a,i,m,th) for a in ARMS}
  obs=dets[i];refs=[d for d in obs if d['confidence']>=.4]
  for a in ARMS:
   tr=tracks[a];tr.samples=[];start=time.perf_counter()
   if take[a]:
    out,_,_=tr.step(obs,t)
    if a=='D8':assert {(tk.id,obs[j]['id']) for tk,j,_ in out}==expected[i],(cid,i,'baseline replay')
   else:pred_only(tr,t)
   ms=(time.perf_counter()-start)*1000
   pp=[dict(id=tk.id,class_id=tk.cls,box=image_box(tk.image.x[:4]),age_s=float(t-tk.last)) for tk in tr.tracks if tk.confirmed]
   matches,ovs=matched(refs,pp);lookup={l:j for l,j in matches}
   frame_rows.append(dict(clip=cid,group=c['group'],arm=a,sample_idx=i,source_frame=cr[i]['source_frame'],time_s=t,measurement=int(take[a]),mad_gray=m,references=len(refs),predictions=len(pp),matches=len(matches),unmatched_predictions=len(pp)-len(matches),tracker_ms=ms))
   for l,d in enumerate(refs):
    j=lookup.get(l);z=pp[j] if j is not None else None
    per.append(dict(clip=cid,group=c['group'],arm=a,sample_idx=i,reference_det=d['id'],measurement=int(take[a]),track_id=z['id'] if z else '',track_age_s=z['age_s'] if z else '',iou=float(ovs[l,j]) if z else '',residual_px=float(np.linalg.norm(image_z(d['box'])[:2]-image_z(z['box'])[:2])) if z else ''))
 dest=O/'replay'/cid;tmp=dest.with_name(cid+'_partial');tmp.mkdir()
 write(tmp/'frame_metrics.csv',frame_rows)
 write(tmp/'reference_agreement.csv',per,fields=['clip','group','arm','sample_idx','reference_det','measurement','track_id','track_age_s','iou','residual_px'])
 put(tmp/'complete.json',dict(clip=cid,frames=len(tt),reference_rows=len(per),hashes={x.name:sha(x) for x in tmp.iterdir()}));tmp.rename(dest)
 return per,frame_rows
def pcts(a):
 return dict(mean=float(np.mean(a)),median=float(np.median(a)),p95=float(np.percentile(a,95))) if len(a) else dict(mean='',median='',p95='')
def summarize(chunks):
 agg=[];pc=[]
 # Common-key matched center errors and all denominator reference coverage; no survivor-only agreement claims.
 for scope in ('calibration','evaluation','ALL','candidate_drive_01','candidate_drive_02','candidate_drive_03'):
  filt=[z for z in chunks if scope=='ALL' or (scope=='calibration' and z[0]==CAL) or (scope=='evaluation' and z[0]!=CAL) or z[0]==scope]
  refs={a:0 for a in ARMS};mat={a:0 for a in ARMS};pred={a:0 for a in ARMS};frames={a:0 for a in ARMS};ms={a:0 for a in ARMS}
  vals={a:[] for a in ARMS};common={a:[] for a in ARMS};delta={a:[] for a in ARMS};pairvals={a:[] for a in ARMS};pairbase={a:[] for a in ARMS}
  for group,cid,per,fr in filt:
   by={a:{} for a in ARMS}
   for r in per:by[r['arm']][(int(r['sample_idx']),int(r['reference_det']))]=r
   keys=set(by['D8']);assert all(set(by[a])==keys for a in ARMS)
   common_keys={q for q in keys if all(by[a][q]['residual_px']!='' for a in ARMS)}
   for a in ARMS:
    ff=[r for r in fr if r['arm']==a]
    keys2={q for q in keys if by[a][q]['residual_px']!='' and by['D8'][q]['residual_px']!=''}
    p=[float(by[a][q]['residual_px']) for q in keys2];base=[float(by['D8'][q]['residual_px']) for q in keys2]
    pairvals[a].extend(p);pairbase[a].extend(base);delta[a].extend([x-y for x,y in zip(p,base)])
    vv=[float(r['residual_px']) for r in by[a].values() if r['residual_px']!='']
    vals[a].extend(vv);common[a].extend([float(by[a][q]['residual_px']) for q in common_keys])
    refs[a]+=len(keys);mat[a]+=len(vv);pred[a]+=sum(int(r['predictions']) for r in ff);frames[a]+=len(ff);ms[a]+=sum(int(r['measurement']) for r in ff)
    if scope=='ALL':
     pc.append(dict(clip=cid,group=group,arm=a,frames=len(ff),measurement_frames=sum(int(r['measurement']) for r in ff),references=len(keys),matched=len(vv),reference_agreement_pct=100*len(vv)/len(keys) if keys else '',unmatched_predictions=sum(int(r['predictions']) for r in ff)-len(vv),center_mean_px=pcts(vv)['mean'],center_p95_px=pcts(vv)['p95'],pair_common=len(p),pair_mean_d8_px=pcts(base)['mean'],pair_mean_candidate_px=pcts(p)['mean']))
  for a in ARMS:
   vv=pcts(vals[a]);cv=pcts(common[a]);dv=pcts(delta[a]);pv=pcts(pairvals[a]);pb=pcts(pairbase[a])
   agg.append(dict(scope=scope,arm=a,clips=len(filt),frames=frames[a],measurement_frames=ms[a],measurement_reduction_pct=100*(1-ms[a]/frames[a]) if frames[a] else '',achieved_nominal_hz=8*ms[a]/frames[a] if frames[a] else '',references=refs[a],matched=mat[a],agreement_pct=100*mat[a]/refs[a] if refs[a] else '',loss_vs_D8_pp=100*(mat['D8']-mat[a])/refs[a] if refs[a] else '',predictions=pred[a],unmatched_predictions=pred[a]-mat[a],matched_center_mean_px=vv['mean'],matched_center_p95_px=vv['p95'],all_arm_common_count=len(common[a]),all_arm_common_mean_px=cv['mean'],all_arm_common_p95_px=cv['p95'],pair_d8_matched_count=len(pairvals[a]),pair_d8_center_mean_px=pb['mean'],pair_candidate_center_mean_px=pv['mean'],pair_candidate_minus_d8_mean_px=dv['mean'],pair_candidate_minus_d8_p95_px=dv['p95']))
 return agg,pc
def timing_plan(cues,man):
 # Two clips per evaluation group, extremes of mean motion in each first 80 samples; no proxy metric used.
 # A repeat per selected extreme in each group provides 8 blocks and rotated arm order (32 runs).
 # Timed 48 samples per run, preceded by 8 model/tracker warmup samples => 1792 processed samples total.
 out=[]
 for group in sorted({c['group'] for c in man}-{CAL}):
  eligible=[c for c in man if c['group']==group and len(cues[c['candidate_id']])>=56]
  assert len(eligible)>=2
  ranked=sorted(eligible,key=lambda c:(float(np.mean([float(r['mad_gray']) for r in cues[c['candidate_id']][1:56]])),c['candidate_id']))
  for label,c in [('low',ranked[0]),('high',ranked[-1])]:
   out.append(dict(clip=c['candidate_id'],group=group,stratum=label,score=float(np.mean([float(r['mad_gray']) for r in cues[c['candidate_id']][1:56]])),warmup=8,timed=48,repeats=2))
 return out
def run_timing(man,cues,th,plan,prot,deadline):
 # Only this worker takes GPU lane; other closure workstreams CPU-only. Actual detector and feature forward calls.
 os.environ['YOLO_CONFIG_DIR']=str(O/'yolo_config')
 sys.path[:0]=[str(R/'src/v2'),str(H/'.cache/drivescene-segformer-py'),str(H/'.cache/drivescene-yolo-py')]
 import torch
 from ultralytics import YOLO
 from torchvision.models import resnet18,ResNet18_Weights
 import evaluate_phase3_semantic_gated_free_space as sem
 torch.set_num_threads(1);assert torch.cuda.is_available()
 cfg=load(R/'configs/v2/phase4_detector_smoke.json')
 ck=A/'models/v2/segformer_b2_8k_recovered_20261214_best.pt';droot=A/'third_party/Depth-Anything-V2';dck=droot/'checkpoints/depth_anything_v2_vits.pth'
 sys.path.insert(0,str(droot));from depth_anything_v2.dpt import DepthAnythingV2
 t0=time.perf_counter();det=YOLO(cfg['model']);sg,_=sem.load_segformer(ck,'cuda')
 depth=DepthAnythingV2(encoder='vits',features=64,out_channels=[48,96,192,384]);depth.load_state_dict(torch.load(dck,map_location='cpu',weights_only=True));depth=depth.cuda().eval()
 net=resnet18(weights=ResNet18_Weights.IMAGENET1K_V1);net.fc=torch.nn.Identity();net=net.cuda().eval()
 mean=torch.tensor([.485,.456,.406],device='cuda')[None,:,None,None];std=torch.tensor([.229,.224,.225],device='cuda')[None,:,None,None]
 torch.cuda.synchronize();startup=time.perf_counter()-t0
 smi=subprocess.run(['nvidia-smi','--query-gpu=name,driver_version,memory.total,memory.used,utilization.gpu','--format=csv,noheader'],capture_output=True,text=True,check=True).stdout.strip()
 put(O/'timing_environment.json',dict(gpu=smi,torch=torch.__version__,cuda=torch.version.cuda,cv2=cv2.__version__,cpu_threads=1,model_startup_s=startup,device='cuda:0',scope='Synchronized raw-video decode + policy cue + live YOLOv8m and ReSNet18 on selected samples + SegFormer and relative depth every sample + tracker state update/prediction. Excludes validation match, pixel hashing/audit, forecast, camera compensation, storage/export, graphics; no all-pipeline or deployment latency claim. Sequential, no concurrent GPU workers; CPU closure workers may share CPU.',nested_schedule='8-Hz nominal indexed native samples; actual media PTS. 48 timed samples after 8 warmup, 2 repeats per clip, cyclic arm rotation. Model load excluded separately. stage wall times CUDA synchronized.'))
 by={c['candidate_id']:c for c in man};rr=[];sums=[];live_counts=[]
 oldhash=prot['inputs'];assert sha(ck)==oldhash[str(ck)] and sha(dck)==oldhash[str(dck)]
 def live_detect(im,i,t):
  h,w=im.shape[:2];box0=det.predict(im,**{k:cfg[k] for k in ['conf','iou','imgsz','classes','device','max_det','agnostic_nms','half','augment']},verbose=False)[0].boxes
  bb=box0.xyxy.cpu().numpy();co=box0.conf.cpu().numpy();cl=box0.cls.cpu().numpy()
  return bb,co,cl
 def appearance(im,bb,co,cl,i):
  h,w=im.shape[:2];crops=[]
  for z in bb:
   x1,y1,x2,y2=z.astype(int);x1=max(0,min(w-1,x1));y1=max(0,min(h-1,y1));x2=min(w,max(x1+1,x2));y2=min(h,max(y1+1,y2))
   crops.append(cv2.resize(cv2.cvtColor(im[y1:y2,x1:x2],cv2.COLOR_BGR2RGB),(128,128)))
  vec=[]
  for k in range(0,len(crops),16):
   x=torch.from_numpy(np.stack(crops[k:k+16])).permute(0,3,1,2).cuda().float()/255
   vec.extend(torch.nn.functional.normalize(net((x-mean)/std),dim=1).cpu().numpy())
  return [dict(id=k,class_id=int(cls),confidence=float(cf),box=b,key=(i,k),embedding=v,metric=None,R=None,depth=0.,sigma=0.) for k,(b,cf,cls,v) in enumerate(zip(bb,co,cl,vec))]
 def timed(fn):
  torch.cuda.synchronize();a=time.perf_counter();x=fn();torch.cuda.synchronize();return x,(time.perf_counter()-a)*1000
 run_i=0
 for j,p in enumerate(plan):
  cid=p['clip'];c=by[cid];fr=read(E/cid/'frames.csv')[:56];cr=cues[cid][:56];source=I/c['relative_path']
  assert sha(source)==c['sha256'];wanted={int(r['source_frame']):i for i,r in enumerate(fr)}
  tt=np.array([float(r['container_pts_s']) for r in fr]);tt-=tt[0]
  for repeat in range(2):
   rotate=(j+repeat*2)%4;arms=ARMS[rotate:]+ARMS[:rotate]
   for arm in arms:
    guard(deadline);run_i+=1;starttime=time.perf_counter()
    cap=cv2.VideoCapture(str(source));assert cap.isOpened();prev=None;tr=Iteration2Tracker('appearance');run=[];start_decode=time.perf_counter()
    try:
     with torch.inference_mode():
      for n in range(max(wanted)+1):
       assert cap.grab()
       if n not in wanted:continue
       ok,im=cap.retrieve();assert ok and round(cap.get(cv2.CAP_PROP_POS_FRAMES))==n+1
       decode_ms=(time.perf_counter()-start_decode)*1000
       i=wanted[n]
       # Input verification is separately timed, not included as production compute.
       audit0=time.perf_counter()
       assert hashlib.sha256(im.tobytes()).hexdigest()==fr[i]['decoded_sha256'] and abs(cap.get(cv2.CAP_PROP_POS_MSEC)/1000-float(fr[i]['container_pts_s']))<1e-8
       audit_ms=(time.perf_counter()-audit0)*1000
       start=time.perf_counter()
       cue0=time.perf_counter();v,prev=cue(im,prev);take=measurement(arm,i,v,th);cue_ms=(time.perf_counter()-cue0)*1000
       assert abs(v-float(cr[i]['mad_gray']))<1e-9
       assert take==measurement(arm,i,float(cr[i]['mad_gray']),th)
       d_ms=a_ms=0.;obs=[]
       if take:
        (bb,co,cl),d_ms=timed(lambda:live_detect(im,i,tt[i]))
        obs,a_ms=timed(lambda:appearance(im,bb,co,cl,i))
       sm,s_ms=timed(lambda:sem.predict_semantics(sg,im,'cuda'));dep,z_ms=timed(lambda:depth.infer_image(im,518))
       assert sm.shape==im.shape[:2] and dep.shape==im.shape[:2] and np.isfinite(dep).all()
       a=time.perf_counter();tr.samples=[]
       if take:tr.step(obs,tt[i])
       else:pred_only(tr,tt[i])
       track_ms=(time.perf_counter()-a)*1000
       compute_ms=(time.perf_counter()-start)*1000+decode_ms
       run.append(dict(clip=cid,group=c['group'],stratum=p['stratum'],repeat=repeat,run_id=run_i,arm=arm,sample_idx=i,source_frame=n,time_s=float(tt[i]),warmup=int(i<8),measurement=int(take),detections=len(obs),decode_ms=decode_ms,cue_ms=cue_ms,detector_ms=d_ms,appearance_ms=a_ms,segmentation_ms=s_ms,depth_ms=z_ms,tracker_ms=track_ms,compute_ms=compute_ms,audit_ms=audit_ms))
       start_decode=time.perf_counter()
    finally:cap.release()
    assert len(run)==56
    timedrows=[r for r in run if not r['warmup']]
    ms=sum(r['compute_ms'] for r in timedrows);lat=pcts([r['compute_ms'] for r in timedrows]);updates=sum(r['measurement'] for r in timedrows)
    su=dict(clip=cid,group=c['group'],stratum=p['stratum'],repeat=repeat,run_id=run_i,arm=arm,timed_samples=len(timedrows),measurement_frames=updates,mean_latency_ms=lat['mean'],median_latency_ms=lat['median'],p95_latency_ms=lat['p95'],total_compute_ms=ms,throughput_sample_fps=1000*len(timedrows)/ms,actual_run_wall_s=time.perf_counter()-starttime)
    for f in ('decode_ms','cue_ms','detector_ms','appearance_ms','segmentation_ms','depth_ms','tracker_ms'):su['mean_'+f]=float(np.mean([r[f] for r in timedrows]))
    rr.extend(run);sums.append(su)
    # Durable per-run receipt before next run.
    pth=O/'timing_blocks'/f'run_{run_i:03d}.csv';write(pth,run)
    put(O/'timing_progress.json',dict(completed_runs=run_i,total_runs=len(plan)*2*len(ARMS),latest=su))
    print('TIMING RUN',run_i,'/',len(plan)*2*len(ARMS),cid,arm,'ms',round(lat['mean'],2),flush=True)
 write(O/'timing_frames.csv',rr);write(O/'timing_runs.csv',sums)
 agg=[]
 for arm in ARMS:
  v=[r for r in rr if r['arm']==arm and not r['warmup']];su=[r for r in sums if r['arm']==arm]
  base=[r for r in rr if r['arm']=='D8' and not r['warmup']]
  lat=pcts([r['compute_ms'] for r in v]);total=sum(r['compute_ms'] for r in v)
  d=dict(arm=arm,runs=len(su),timed_samples=len(v),measurement_frames=sum(r['measurement'] for r in v),measurement_reduction_pct=100*(1-sum(r['measurement'] for r in v)/len(v)),mean_latency_ms=lat['mean'],median_latency_ms=lat['median'],p95_latency_ms=lat['p95'],total_compute_ms=total,throughput_sample_fps=1000*len(v)/total,measured_mean_saving_pct=100*(1-lat['mean']/np.mean([r['compute_ms'] for r in base])))
  for f in ('decode_ms','cue_ms','detector_ms','appearance_ms','segmentation_ms','depth_ms','tracker_ms'):d['mean_'+f]=float(np.mean([r[f] for r in v]))
  agg.append(d)
 write(O/'timing_summary.csv',agg);return agg
def main():
 O.mkdir(exist_ok=True);lock=(O/'run.lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 assert not (O/'protocol.json').exists()
 deadline=time.time()+2*3600;tests();prot,rec=verify_inputs()
 man=read(MAN);assert len(man)==73 and len({c['candidate_id'] for c in man})==73
 put(O/'protocol.json',dict(status='FROZEN',source_sha=sha(__file__),input_protocol_sha=sha(E/'protocol.json'),input_result_sha=sha(E/'result.json'),manifest_sha=sha(MAN),arms=list(ARMS),calibration_group=CAL,eval_groups=sorted({c['group'] for c in man}-{CAL}),freeze='No outputs consulted to choose motion cue: one threshold, median unmasked 160×120 inter-sample grayscale mean absolute difference on odd nominal samples in calibration group only. Candidate base 4 Hz plus additional 8 Hz updates when current cue exceeds threshold. Fixed 4/6 use 2/4 and 3/4 cadence respectively on existing nominal 8Hz indexed sample grid (actual media timestamps for tracker). All predict at 8 Hz, M0 no GMC, unchanged expiry 2s. D8 original association exact replay assertion.',comparison='Class-compatible max-cardinality IoU>=.5 against dense cached detector confidence >=.4. ALL sampled frames identical support; report reference agreement, unmatched predictions and all-arm and pairwise common matched center residual mean/p95. Compare calibration vs evaluation separately; no threshold selection on evaluation, no identity truth. Dense D8 itself observes reference detector; proxy not independent.',success_gate='Evaluation group pooled absolute proxy agreement loss ≤2 pp versus D8 with detector call reduction and actual measured scoped compute saving >0%; report unmatched prediction and tail errors; candidate is not promoted even if met. Compare nearest fixed rate D6 and D4 to quantify scheduling benefit at similar counts.',timing='Deterministic low/high motion first-56-sample window by cue within each of two evaluation groups, 2 repeats per clip, cyclic arm order, 8 warmup and 48 timed samples. Decode + cue + live frozen YOLO and appearance only measured + dense segmentation/depth + tracking; exclude verification/image hash, evaluation, forecast, export and writing; scoped sync CPU+GPU time not original end-to-end or closed-loop. Actual invocation counts. CPU workloads concurrent. No full-rate masks.',limits='73 previously used development clips, no independent labeling/holdout, no safety/deployment/identity claims. No user footage leaves PC.',deadline_unix=deadline))
 (O/'cues').mkdir();(O/'replay').mkdir();(O/'timing_blocks').mkdir()
 start=time.monotonic();cues={}
 # Freeze calibration cue threshold before any evaluation outcomes or proxy replay.
 for ci,c in enumerate(man):
  guard(deadline);cid=c['candidate_id'];rr,elapsed=decode_cues(c,deadline);cues[cid]=rr
  write(O/'cues'/f'{cid}.csv',rr)
  put(O/'progress.json',dict(stage='cue_scan',completed_clips=ci+1,total_clips=len(man),elapsed_s=time.monotonic()-start))
  if ci==0 or (ci+1)%5==0:print('CUES',ci+1,'/',len(man),cid,round(elapsed,2),flush=True)
 calibration=[float(r['mad_gray']) for c in man if c['group']==CAL for r in cues[c['candidate_id']] if int(r['sample_idx'])%2==1]
 assert calibration;th=float(np.median(calibration))
 plan=timing_plan(cues,man);put(O/'schedule_frozen.json',dict(threshold=th,calibration_odd_samples=len(calibration),calibration_clips=sum(c['group']==CAL for c in man),cue_file_hashes={p.name:sha(p) for p in (O/'cues').glob('*.csv')},timing_plan=plan,policy='Fixed once, no proxy metric involved'))
 print('SCHEDULE FROZEN',th,plan,flush=True)
 chunks=[]
 # Exact dense M0 replay; lightweight vectorized evaluation validated against intended metric.
 for ci,c in enumerate(man):
  guard(deadline);p,fr=replay(c,cues[c['candidate_id']],th,deadline);chunks.append((c['group'],c['candidate_id'],p,fr))
  put(O/'progress.json',dict(stage='proxy_replay',completed_clips=ci+1,total_clips=len(man),elapsed_s=time.monotonic()-start))
  if ci==0 or (ci+1)%5==0:print('REPLAY',ci+1,'/',len(man),c['candidate_id'],flush=True)
 agg,pc=summarize(chunks);write(O/'proxy_summary.csv',agg);write(O/'proxy_per_clip.csv',pc)
 put(O/'replay_result.json',dict(status='COMPLETE',clips=len(chunks),total_frames=sum(len(cues[c['candidate_id']]) for c in man),source_sha=sha(__file__),protocol_sha=sha(O/'protocol.json'),schedule_sha=sha(O/'schedule_frozen.json'),proxy_summary_sha=sha(O/'proxy_summary.csv'),proxy_per_clip_sha=sha(O/'proxy_per_clip.csv'),verified_dense_associations=True,clip_marker_sha={c['candidate_id']:sha(O/'replay'/c['candidate_id']/'complete.json') for c in man},limits='Proxy only. No camera-motion or identity labels. No runtime from replay.'))
 print('REPLAY COMPLETE',json.dumps([r for r in agg if r['scope']=='evaluation']),flush=True)
 del chunks
 # Timed inference independent of outcome of replay; all four arms on exact same raw frames.
 put(O/'progress.json',dict(stage='timing',completed_clips=len(man),total_clips=len(man),elapsed_s=time.monotonic()-start))
 timed=run_timing(man,cues,th,plan,prot,deadline)
 import matplotlib.pyplot as plt
 evalr=[r for r in agg if r['scope']=='evaluation'];timedmap={r['arm']:r for r in timed}
 fig,ax=plt.subplots(1,3,figsize=(13,4.4),constrained_layout=True)
 names=[r['arm'] for r in evalr]
 ax[0].bar(names,[r['agreement_pct'] for r in evalr]);ax[0].set_ylim(0,100);ax[0].set_ylabel('Reference matches (%)');ax[0].set_title('Identical development frames')
 ax[1].bar(names,[r['measurement_reduction_pct'] for r in evalr]);ax[1].set_ylabel('Skipped detector calls (%)');ax[1].set_title('Cached schedule only')
 ax[2].bar(names,[timedmap[a]['mean_latency_ms'] for a in names]);ax[2].set_ylabel('ms/sample');ax[2].set_title('Live scoped compute')
 for a in ax:a.grid(axis='y',alpha=.25)
 fig.suptitle('Phase 10 closure | causal scheduling, M0 | 8 Hz prediction')
 fig.savefig(O/'adaptive_cadence.png',dpi=180);plt.close(fig)
 for _,cid,p,fr in []:pass
 for c in man:
  p=O/'replay'/c['candidate_id'];m=load(p/'complete.json')
  assert all(sha(p/n)==h for n,h in m['hashes'].items())
 # Timed per-run blocks vs consolidated ledger exact row counts.
 assert sum(len(read(p)) for p in (O/'timing_blocks').glob('*.csv'))==len(read(O/'timing_frames.csv'))
 gate={}
 for r in evalr:
  a=r['arm'];v=timedmap[a]
  gate[a]=dict(pass_development_proxy_and_scoped_timing=bool(a!='D8' and r['loss_vs_D8_pp']<=2 and r['measurement_reduction_pct']>0 and v['measured_mean_saving_pct']>0),loss_vs_D8_pp=r['loss_vs_D8_pp'],measurement_reduction_pct=r['measurement_reduction_pct'],measured_scoped_saving_pct=v['measured_mean_saving_pct'])
 fs=['protocol.json','schedule_frozen.json','proxy_summary.csv','proxy_per_clip.csv','replay_result.json','timing_environment.json','timing_runs.csv','timing_frames.csv','timing_summary.csv','adaptive_cadence.png']
 put(O/'result.json',dict(status='COMPLETE',clips=73,eval_clips=sum(c['group']!=CAL for c in man),timing_plan=plan,threshold=th,gate=gate,hashes={n:sha(O/n) for n in fs},limits='Dense detector proxy from previously used development drives; not independent. Actual timing of scoped compute only; not full original end-to-end pipeline. No model promotion or physical safety accuracy.'))
 put(O/'progress.json',dict(stage='COMPLETE',completed_clips=len(man),total_clips=len(man),elapsed_s=time.monotonic()-start))
 print('COMPLETE',json.dumps(gate),flush=True)
if __name__=='__main__':
 try:main()
 except Exception as ex:
  if O.exists():put(O/'blocked.json',dict(status='BLOCKED_REQUIRES_DIAGNOSIS',error=repr(ex),traceback=traceback.format_exc()))
  raise
