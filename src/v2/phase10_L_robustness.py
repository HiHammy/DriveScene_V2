"""Paired detector sensitivity and observational condition proxies, no accuracy truth."""
import os,sys,csv,collections,hashlib,json,pathlib,time,math
os.environ.update(OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1')
import cv2,numpy as np
from phase4_diagnostic_metrics import assign,iou
B=pathlib.Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase10_Footage')
R=pathlib.Path('/home/michael/DriveScene-phase10')
RUNS=('Phase10_Research_Run_v1','Phase10_Research_Supplement_v1')
TYPES=('clean','dim','blur')
def sha(p):
 h=hashlib.sha256()
 with pathlib.Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def read(p):return json.loads(p.read_text())
def rd(p):
 with p.open(newline='') as f:return list(csv.DictReader(f))
def put(p,x):
 t=p.with_suffix('.tmp');t.write_text(json.dumps(x,indent=2,allow_nan=False));t.replace(p)
def table(p,data,fields=None):
 assert data or fields
 t=p.with_suffix('.tmp')
 with t.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields or list(data[0]));w.writeheader();w.writerows(data)
 t.replace(p)
def med(a):
 x=[float(v) for v in a if v not in (None,'')];return float(np.median(x)) if x else None
def ratio(a,b):return a/b if b else None
def perturb(im):return dict(clean=im,dim=im//2,blur=cv2.GaussianBlur(im,(9,9),sigmaX=2,sigmaY=2,borderType=cv2.BORDER_REFLECT_101))
def obj(k,cl,conf,b):return dict(id=int(k),class_id=int(cl),confidence=float(conf),box=list(map(float,b)))
def compare(a,b,thr):
 matches=assign(a,b,thr=thr);useda={i for i,j in matches};usedb={j for i,j in matches}
 links=[]
 for i,j in matches:
  x,y=a[i],b[j];links.append(dict(status='matched',reference_id=x['id'],comparison_id=y['id'],reference_class=x['class_id'],comparison_class=y['class_id'],reference_conf=x['confidence'],comparison_conf=y['confidence'],iou=iou(x['box'],y['box']),confidence_delta=y['confidence']-x['confidence'],max_coord_delta_px=max(abs(u-v) for u,v in zip(x['box'],y['box']))))
 for i,x in enumerate(a):
  if i not in useda:links.append(dict(status='reference_only',reference_id=x['id'],comparison_id=None,reference_class=x['class_id'],comparison_class=None,reference_conf=x['confidence'],comparison_conf=None,iou=None,confidence_delta=None,max_coord_delta_px=None))
 for j,y in enumerate(b):
  if j not in usedb:links.append(dict(status='comparison_only',reference_id=None,comparison_id=y['id'],reference_class=None,comparison_class=y['class_id'],reference_conf=None,comparison_conf=y['confidence'],iou=None,confidence_delta=None,max_coord_delta_px=None))
 hi=sum(x['confidence']>=.4 for x in a);hij=sum(y['confidence']>=.4 for y in b)
 s=dict(reference_count=len(a),comparison_count=len(b),reference_high=hi,comparison_high=hij,matched=len(matches),reference_only=len(a)-len(matches),comparison_only=len(b)-len(matches),reference_high_matched_any=sum(a[i]['confidence']>=.4 for i,j in matches),reference_high_matched_high=sum(a[i]['confidence']>=.4 and b[j]['confidence']>=.4 for i,j in matches),comparison_only_high=sum(y['confidence']>=.4 for j,y in enumerate(b) if j not in usedb),matched_iou_median=med([l['iou'] for l in links]),matched_conf_delta_median=med([l['confidence_delta'] for l in links]),max_matched_coord_delta_px=max([l['max_coord_delta_px'] for l in links if l['status']=='matched'],default=None),max_matched_abs_conf_delta=max([abs(l['confidence_delta']) for l in links if l['status']=='matched'],default=None))
 assert len(matches)+s['reference_only']==len(a) and len(matches)+s['comparison_only']==len(b)
 return s,links
def test():
 im=np.full((12,12,3),129,np.uint8);p=perturb(im);assert p['dim'].max()==64 and p['blur'].min()==129
 a=[obj(0,2,.9,[0,0,20,20]),obj(1,2,.5,[100,100,120,120])];b=[obj(0,2,.3,[0,0,20,20]),obj(1,1,.8,[100,100,120,120])]
 s,l=compare(a,b,.5);assert s['matched']==1 and s['reference_high_matched_any']==1 and s['reference_high_matched_high']==0 and s['comparison_only_high']==1
 assert compare([],[],.5)[0]['matched']==0
 print('synthetic perturbation, assignment/threshold crossing PASS')
def predict(model,cfg,im):
 t=time.perf_counter();b=model.predict(im,**{k:cfg[k] for k in ['conf','iou','imgsz','classes','device','max_det','agnostic_nms','half','augment']},verbose=False)[0].boxes
 boxes=b.xyxy.cpu().numpy();conf=b.conf.cpu().numpy();cls=b.cls.cpu().numpy();out=[obj(i,c,s,bb) for i,(bb,s,c) in enumerate(zip(boxes,conf,cls))]
 return out,time.perf_counter()-t
def plate(d,i,ims,outputs):
 pan=[]
 for k in TYPES:
  im=ims[k].copy()
  for r in outputs[k]:
   if r['confidence']<.4:continue
   x,y,X,Y=map(round,r['box']);cv2.rectangle(im,(x,y),(X,Y),(0,255,255),2);cv2.putText(im,f"{r['class_id']} {r['confidence']:.2f}",(x,max(20,y)),0,.5,(0,255,255),1)
  v=cv2.resize(im,(384,288));cv2.putText(v,f'{k} | idx {i} | predictions',(5,18),0,.46,(255,255,255),1);pan.append(v)
 assert cv2.imwrite(str(d/f'fixed_{i:03d}.png'),np.hstack(pan))
def observe(c,run,root,condition,frames):
 cid=c['clip_id'];H=root/'10H_relative_temporal_v1'/cid;I=root/'10I_motion_v1_iofix'/cid;J=root/'10J_tracking_v1'/cid;K=root/'10K_causal_forecast_v1'/cid
 for folder,f in [(H,'pairs.csv'),(I,'frozen_affine_steps.csv'),(J,'summary.csv'),(J,'updates.csv'),(K,'summary.csv')]:assert sha(folder/f)==read(folder/'complete.json')['hashes'][f]
 r=dict(clip_id=cid,cohort=run,drive_group=c['drive_group'],**{k:condition[k] for k in ('illumination','context_stratum','visual_challenge','traffic_visibility','source','verification')},glare_mention='mentioned' if 'glare' in condition['visual_challenge'].lower() else 'not_mentioned',occlusion_mention='mentioned' if 'occlusion' in condition['traffic_visibility'].lower() else 'not_mentioned')
 raw=[x for x in frames if x['comparison']=='cache_vs_clean'];r.update(median_frame_gray_mean=med([x['gray_mean'] for x in raw]),bright_fraction_median=med([x['bright_fraction'] for x in raw]),dark_fraction_median=med([x['dark_fraction'] for x in raw]),detector_mean_count=float(np.mean([x['reference_count'] for x in raw])),detector_mean_high=float(np.mean([x['reference_high'] for x in raw])))
 hp=rd(H/'pairs.csv');ip=rd(I/'frozen_affine_steps.csv')
 for hz in ('2','8'):
  h=[x for x in hp if x['rate']==hz];ii=[x for x in ip if x['rate']==hz]
  r.update({f'H_{hz}_fit_rate':sum(int(x['valid_fit']) for x in h)/len(h),f'H_{hz}_background_aligned_median':med([x['background_aligned_mae'] for x in h]),f'H_{hz}_actor_aligned_median':med([x['actor_aligned_mae'] for x in h]),f'I_{hz}_affine_acceptance':sum(int(x['valid']) for x in ii)/len(ii)})
 jj=rd(J/'summary.csv');kk=rd(K/'summary.csv')
 for v in ('classical_D2_M0','appearance_D2_M2','appearance_D8_M8'):
  q=next(x for x in jj if x['scope']=='common' and x['variant']==v);z=next(x for x in kk if x['hops']=='4' and x['variant']==v)
  for k in ('high_coverage','same_among_all'):r[v+'_J_'+k]=float(q[k]) if q[k]!='' else None
  r[v+'_K_joint_fraction']=ratio(int(z['joint_eligible']),int(z['anchors']))
  for m in ('CP','CV','KF'):r[v+'_K_2s_'+m+'_abs_error_px']=float(z[m+'_abs_error_px_median']) if z[m+'_abs_error_px_median']!='' else None
 return r
def clip(c,run,d,root,cond,select,model,cfg):
 mark=d/'complete.json'
 if mark.exists():
  m=read(mark);assert m['source_sha']==c['sha256'] and all(sha(d/f)==v for f,v in m['hashes'].items());return rd(d/'perturb_summary.csv'),rd(d/'observational.csv')[0]
 cid=c['clip_id'];J=root/'10J_perception_cache'/cid;G=root/'10G_calibration_feasibility_v1'/cid
 assert sha(J/'detections.csv')==read(J/'complete.json')['hashes']['detections.csv'];assert sha(G/'timestamps.csv')==read(G/'complete.json')['timestamp_sha']
 tt=rd(G/'timestamps.csv');idx={int(x['source_frame']):int(x['sample_idx']) for x in tt if int(x['sample_idx'])%4==0};assert len(idx)==50
 cache=collections.defaultdict(list)
 for r in rd(J/'detections.csv'):
  i=int(r['sample_idx'])
  if i%4==0:cache[i].append(obj(r['detection_id'],r['class_id'],r['confidence'],[r[k] for k in ('x1','y1','x2','y2')]))
 source=B/'Phase10_Intake'/c['relative_path'];assert sha(source)==c['sha256'];cap=cv2.VideoCapture(str(source));assert cap.isOpened()
 detections=[];pairs=[];frames=[];count=0
 try:
  for n in range(max(idx)+1):
   assert cap.grab()
   if n not in idx:continue
   ok,im=cap.retrieve();assert ok and round(cap.get(cv2.CAP_PROP_POS_FRAMES))==n+1;i=idx[n];ims=perturb(im);out={};times={}
   for k in TYPES:
    out[k],times[k]=predict(model,cfg,ims[k])
    for x in out[k]:detections.append(dict(sample_idx=i,source_frame=n,variant=k,detection_id=x['id'],class_id=x['class_id'],confidence=x['confidence'],**dict(zip(('x1','y1','x2','y2'),x['box']))))
   gray=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY);meta=dict(sample_idx=i,source_frame=n,raw_frame_sha256=hashlib.sha256(im.tobytes()).hexdigest(),gray_mean=float(gray.mean()),bright_fraction=float(np.mean(gray>=245)),dark_fraction=float(np.mean(gray<=30)))
   for tag,a,b,thr,w in [('cache_vs_clean',cache[i],out['clean'],.99,times['clean']),('dim',out['clean'],out['dim'],.5,times['dim']),('blur',out['clean'],out['blur'],.5,times['blur'])]:
    s,l=compare(a,b,thr);frames.append(dict(**meta,comparison=tag,comparison_wall_s=w,**s));pairs.extend(dict(sample_idx=i,comparison=tag,**x) for x in l)
   if select and i in (0,96,196):plate(d,i,ims,out)
   count+=1
 finally:cap.release()
 assert count==50 and len(frames)==150
 table(d/'raw_detections.csv',detections,['sample_idx','source_frame','variant','detection_id','class_id','confidence','x1','y1','x2','y2'])
 table(d/'frame_comparisons.csv',frames);table(d/'match_ledger.csv',pairs,['sample_idx','comparison','status','reference_id','comparison_id','reference_class','comparison_class','reference_conf','comparison_conf','iou','confidence_delta','max_coord_delta_px'])
 ss=[]
 for tag in ('cache_vs_clean','dim','blur'):
  rr=[x for x in frames if x['comparison']==tag]
  keys=('reference_count','comparison_count','reference_high','comparison_high','matched','reference_only','comparison_only','reference_high_matched_any','reference_high_matched_high','comparison_only_high')
  r=dict(clip_id=cid,cohort=run,comparison=tag,frames=len(rr),**{k:sum(x[k] for x in rr) for k in keys},matched_iou_median=med([x['matched_iou_median'] for x in rr]),matched_conf_delta_median=med([x['matched_conf_delta_median'] for x in rr]),max_matched_coord_delta_px=max([x['max_matched_coord_delta_px'] for x in rr if x['max_matched_coord_delta_px'] is not None],default=None),max_matched_abs_conf_delta=max([x['max_matched_abs_conf_delta'] for x in rr if x['max_matched_abs_conf_delta'] is not None],default=None),median_comparison_wall_s=med([x['comparison_wall_s'] for x in rr]))
  r.update(candidate_retention=ratio(r['matched'],r['reference_count']),high_matched_any_fraction=ratio(r['reference_high_matched_any'],r['reference_high']),high_retention=ratio(r['reference_high_matched_high'],r['reference_high']))
  ss.append(r)
 table(d/'perturb_summary.csv',ss);o=observe(c,run,root,cond,frames);table(d/'observational.csv',[o])
 put(mark,dict(source_sha=c['sha256'],frames=50,inference_calls=150,detector_rows=len(detections),match_rows=len(pairs),fixed_plates=3 if select else 0,hashes={p.name:sha(p) for p in d.iterdir() if p.is_file() and p!=mark}))
 print('checkpoint',cid,'detector rows',len(detections),'dim high retention',ss[1]['high_retention'],'blur',ss[2]['high_retention'],flush=True)
 return ss,o
def aggregate(ss,obs,d):
 table(d/'all_clip_perturb.csv',ss);table(d/'all_clip_observational.csv',obs)
 dims=('illumination','context_stratum','glare_mention','occlusion_mention')
 meta={'clip_id','cohort','drive_group','illumination','context_stratum','visual_challenge','traffic_visibility','source','verification','glare_mention','occlusion_mention'}
 metrics=[k for k in obs[0] if k not in meta];o=[];p=[]
 for run in RUNS:
  for dim in ('all',*dims):
   vv=sorted({x[dim] for x in obs if x['cohort']==run}) if dim!='all' else ['all']
   for value in vv:
    rr=[x for x in obs if x['cohort']==run and (dim=='all' or x[dim]==value)];ids={x['clip_id'] for x in rr}
    for m in metrics:o.append(dict(cohort=run,stratum=dim,value=value,clips=len(rr),metric=m,eligible_clips=sum(x[m] not in ('',None) for x in rr),equal_clip_median=med([x[m] for x in rr])))
    for tag in ('cache_vs_clean','dim','blur'):
     aa=[x for x in ss if x['cohort']==run and x['clip_id'] in ids and x['comparison']==tag]
     p.append(dict(cohort=run,stratum=dim,value=value,comparison=tag,clips=len(aa),**{k:sum(int(x[k]) for x in aa) for k in ('frames','reference_count','comparison_count','reference_high','comparison_high','matched','reference_only','comparison_only','reference_high_matched_any','reference_high_matched_high','comparison_only_high')},**{k+'_equal_clip_median':med([x[k] for x in aa]) for k in ('candidate_retention','high_matched_any_fraction','high_retention','matched_iou_median','matched_conf_delta_median')},high_eligible_clips=sum(x['high_retention'] not in ('',None) for x in aa)))
 table(d/'observational_strata.csv',o);table(d/'perturbation_strata.csv',p)
 delta=[];ds=[]
 for run in RUNS:
  for cid in sorted({x['clip_id'] for x in ss if x['cohort']==run}):
   a=next(x for x in ss if x['clip_id']==cid and x['comparison']=='dim');b=next(x for x in ss if x['clip_id']==cid and x['comparison']=='blur')
   for m in ('candidate_retention','high_matched_any_fraction','high_retention','matched_conf_delta_median'):
    v=None if a[m] in ('',None) or b[m] in ('',None) else float(a[m])-float(b[m])
    delta.append(dict(cohort=run,clip_id=cid,metric=m,dim_minus_blur=v))
  for m in sorted({x['metric'] for x in delta if x['cohort']==run}):
   v=[x['dim_minus_blur'] for x in delta if x['cohort']==run and x['metric']==m];ds.append(dict(cohort=run,metric=m,eligible_clips=sum(x is not None for x in v),median_paired_dim_minus_blur=med(v)))
 table(d/'paired_perturbation_deltas.csv',delta);table(d/'paired_perturbation_summary.csv',ds)
 import matplotlib
 matplotlib.use('Agg')
 import matplotlib.pyplot as plt
 fig,axs=plt.subplots(1,2,figsize=(10,4),sharey=True,constrained_layout=True)
 for ax,run in zip(axs,RUNS):
  rr=[x for x in p if x['cohort']==run and x['stratum']=='all'];ax.bar([x['comparison'] for x in rr],[x['high_retention_equal_clip_median'] for x in rr]);ax.set_ylim(0,1);ax.set_title('Primary' if run==RUNS[0] else 'Supplement');ax.grid(axis='y',alpha=.2)
 axs[0].set_ylabel('Equal-clip clean high-conf retention');fig.suptitle('Detector agreement under controlled pixel perturbations, not accuracy');fig.savefig(d/'detector_retention.png',dpi=170);plt.close(fig)
 return p
def main():
 cv2.setNumThreads(1)
 if len(sys.argv)==2 and sys.argv[1]=='--selftest':test();return
 d=pathlib.Path(sys.argv[1]);job=sys.argv[2];p=read(d/'protocol.json');assert sha(__file__)==p['script_sha256']
 for f,h in p['frozen_files'].items():assert sha(f)==h,f
 os.environ['YOLO_CONFIG_DIR']=str(d/'yolo_config')
 sys.path[:0]=['/home/michael/.cache/drivescene-segformer-py','/home/michael/.cache/drivescene-yolo-py']
 import torch
 from ultralytics import YOLO
 assert torch.cuda.is_available();torch.set_num_threads(1)
 cfg=read(R/'configs/v2/phase4_detector_smoke.json');assert sha(cfg['model'])==cfg['sha256']
 model=YOLO(cfg['model']);put(d/'runtime.json',dict(torch=torch.__version__,opencv=cv2.__version__,device=torch.cuda.get_device_name(0),config=cfg))
 ss=[];oo=[]
 for run in RUNS:
  cc=rd(B/run/'freeze/clip_manifest_private.csv');conds={x['clip_id']:x for x in rd(B/run/'privacy_reduced_visual_audit/blinded_clip_conditions_ai.csv')};assert len(conds)==len(cc)
  select={0,len(cc)//2,len(cc)-1}
  for i,c in enumerate(cc):
   sub=d/c['clip_id'];sub.mkdir(exist_ok=True);a,b=clip(c,run,sub,d.parent,conds[c['clip_id']],i in select,model,cfg);ss+=a;oo.append(b)
 assert len(ss)==90 and len(oo)==30
 p=aggregate(ss,oo,d);put(d/'result.json',dict(status='PASS',job_id=job,clips=30,frames=1500,inference_calls=4500,fixed_plates=18,cohort_summary=[x for x in p if x['stratum']=='all'],disposition='CONDITION_AND_CONTROLLED_DETECTOR_AGREEMENT_PROXIES_ONLY'))
if __name__=='__main__':main()
