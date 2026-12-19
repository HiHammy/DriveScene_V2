"""Frozen 10J factorial tracking, references absent; no metric ID claims."""
import os
os.environ.update(OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1')
import ast,csv,collections,hashlib,json,math,pathlib,sys,time
import cv2,numpy as np
from drivescene_tracker_iteration2_expanded import Iteration2Tracker
from phase4_diagnostic_metrics import assign,iou
B=pathlib.Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase10_Footage')
R=pathlib.Path('/home/michael/DriveScene-phase10')
RUNS=('Phase10_Research_Run_v1','Phase10_Research_Supplement_v1')
V=[(a,d,m) for a in ('classical','appearance') for d in (2,4,8) for m in (0,2,4,8) if m==0 or m>=d]
def name(v):return '%s_D%d_M%d'%v
def sha(p):
 h=hashlib.sha256()
 with pathlib.Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def read(p):return json.loads(p.read_text())
def rows(p):
 with p.open(newline='') as f:return list(csv.DictReader(f))
def put(p,x):
 t=p.with_suffix('.tmp');t.write_text(json.dumps(x,indent=2,allow_nan=False));t.replace(p)
def table(p,data,fields=None):
 assert data or fields
 t=p.with_suffix(p.suffix+'.tmp')
 with t.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields or list(data[0]));w.writeheader();w.writerows(data)
 t.replace(p)
def getwarp():
 p=R/'src/v2/run_phase4_iteration3_final_holdout.py';tree=ast.parse(p.read_text());node=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=='warp'];assert len(node)==1
 g={'np':np};exec(compile(ast.Module(body=node,type_ignores=[]),str(p),'exec'),g);return g['warp']
def transform(r):return np.array([[float(r[f'h{a}{b}']) for b in range(3)] for a in range(2)])
def chain(m,prev,j,aff):
 if prev is None:return [],'first'
 if m==0:return [],'off'
 step=8//m;rr=[aff[(m,i,i+step)] for i in range(prev,j,step)];assert rr and int(rr[-1]['j'])==j
 return rr,'accepted' if all(int(r['valid']) for r in rr) else 'rejected'
def obsrow(row,e):
 i=int(row['sample_idx']);k=int(row['detection_id'])
 return dict(id=k,class_id=int(row['class_id']),confidence=float(row['confidence']),box=np.array([float(row[n]) for n in ('x1','y1','x2','y2')]),key=(i,k),embedding=e,metric=None,R=None,depth=0.,sigma=0.)
def geometric(dets):
 out=[]
 for j in range(4,197,4):
  a=[x for x in dets[j-4] if x['confidence']>=.4];b=[x for x in dets[j] if x['confidence']>=.4]
  for x,y in assign(a,b,thr=.3):
   q,r=a[x],b[y];out.append(dict(i=j-4,j=j,det_i=q['id'],det_j=r['id'],class_id=q['class_id'],iou=iou(q['box'],r['box'])))
 return out
def link_status(links,em):
 out=[]
 for r in links:
  a=em.get((r['i'],r['det_i']));b=em.get((r['j'],r['det_j']))
  status=('neither' if a is None and b is None else 'one' if a is None or b is None else 'same' if a==b else 'different')
  out.append(dict(**r,track_i=a,track_j=b,status=status))
 return out
def frac(a,b):return a/b if b else None
def med(x):
 a=[float(v) for v in x if v is not None and v!=''];return float(np.median(a)) if a else None
def stats(updates,emitted,links,scope,span,step):
 ix={r['sample_idx'] for r in updates if scope=='all' or r['sample_idx']%4==0};u=[r for r in updates if r['sample_idx'] in ix]; out=[r for r in emitted if r['sample_idx'] in ix]
 counts=collections.Counter(r['status'] for r in links);by=collections.defaultdict(list)
 for r in out:by[r['track_id']].append(r)
 supp=[]
 for k,q in sorted(by.items()):
  q=sorted(q,key=lambda r:r['sample_idx']);dt=np.diff([r['elapsed_s'] for r in q]);diff=np.diff([r['sample_idx'] for r in q])//(step if scope=='all' else 4)-1
  assert np.all(diff>=0)
  supp.append(dict(scope=scope,track_id=k,emissions=len(q),start_idx=q[0]['sample_idx'],end_idx=q[-1]['sample_idx'],span_s=q[-1]['elapsed_s']-q[0]['elapsed_s'],max_interemit_s=float(dt.max()) if len(dt) else None,missing_scheduled=sum(map(int,diff)),nonadjacent_gaps=int((diff>0).sum())))
 nd=sum(r['detections'] for r in u);nh=sum(r['high_detections'] for r in u);ne=len(out);he=sum(r['confidence']>=.4 for r in out);l=len(links);both=counts['same']+counts['different']
 assert ne==sum(r['emitted'] for r in u) and he==sum(r['high_emitted'] for r in u)
 res=dict(scope=scope,updates=len(u),detections=nd,high_detections=nh,emitted=ne,high_emitted=he,emit_fraction=frac(ne,nd),high_coverage=frac(he,nh),local_ids=len(by),local_ids_per_min=frac(len(by)*60,span),median_id_span_s=med([s['span_s'] for s in supp]),median_id_max_interemit_s=med([s['max_interemit_s'] for s in supp]),missing_within_id=sum(s['missing_scheduled'] for s in supp),nonadjacent_gaps=sum(s['nonadjacent_gaps'] for s in supp),proxy_links=l,both=both,one=counts['one'],neither=counts['neither'],same=counts['same'],different=counts['different'],both_proxy_coverage=frac(both,l),same_among_both=frac(counts['same'],both),same_among_all=frac(counts['same'],l),cpu_update_total_s=sum(r['cpu_wall_s'] for r in u),cpu_update_median_s=med([r['cpu_wall_s'] for r in u]),motion_accepted=sum(r['motion_status']=='accepted' for r in u),motion_rejected=sum(r['motion_status']=='rejected' for r in u))
 assert l==both+counts['one']+counts['neither']
 return res,supp
def run_variant(v,dets,ts,frames,aff,links,warp):
 a,d,m=v;step=8//d;tr=Iteration2Tracker(a);u=[];out=[];state=[];em={};prev=None
 for j in range(0,197,step):
  obs=dets[j];rr,status=chain(m,prev,j,aff);t0=time.perf_counter()
  tr.samples=[]
  if status=='accepted':
   for r in rr:
    H=transform(r)
    for t in tr.tracks:warp(t.image,H,float(r['residual_px']))
  q,st,cost=tr.step(obs,ts[j]);wall=time.perf_counter()-t0
  assert len({t.id for t,k,b in q})==len(q)==len({k for t,k,b in q})
  for t,k,b in q:
   z=obs[k];em[(j,z['id'])]=t.id
   out.append(dict(sample_idx=j,source_frame=frames[j],elapsed_s=ts[j],track_id=t.id,detection_id=z['id'],class_id=t.cls,confidence=z['confidence'],**dict(zip(('x1','y1','x2','y2'),map(float,z['box']))),**dict(zip(('filtered_x1','filtered_y1','filtered_x2','filtered_y2'),map(float,b)))))
  for x in st:
   assert x['metric_x'] is None and x['metric_P'] is None
   state.append([j,x['track_id'],int(x['confirmed']),x['hits'],int(x['matched']),*x['image_x'],*np.asarray(x['image_P']).ravel().tolist()])
  u.append(dict(sample_idx=j,source_frame=frames[j],elapsed_s=ts[j],dt_s=None if prev is None else ts[j]-ts[prev],detections=len(obs),high_detections=sum(z['confidence']>=.4 for z in obs),emitted=len(q),high_emitted=sum(obs[k]['confidence']>=.4 for t,k,b in q),active_states=len(st),motion_status=status,substeps=len(rr),accepted_substeps=sum(int(r['valid']) for r in rr),motion_keys=';'.join(f"{r['rate']}:{r['i']}-{r['j']}" for r in rr),motion_reasons=';'.join(r['reason'] for r in rr),cpu_wall_s=wall))
  prev=j
 ll=link_status(links,em)
 summaries=[];supp=[]
 for scope in ('all','common'):
  s,sp=stats(u,out,ll,scope,ts[-1]-ts[0],step);summaries.append(s);supp+=sp
 return u,out,state,ll,summaries,supp
def test():
 assert len(V)==18 and len(set(V))==18
 ts=np.arange(197)*.125;frames=list(range(197));e=np.zeros(512,np.float32);e[0]=1
 det=[[dict(id=0,class_id=2,confidence=.9,box=np.array([10.,20.,40.,60.]),key=(i,0),embedding=e,metric=None,R=None,depth=0.,sigma=0.)] for i in range(197)]
 aff={}
 for m in (2,4,8):
  step=8//m
  for i in range(0,197-step,step):aff[(m,i,i+step)]=dict(rate=m,i=i,j=i+step,valid=1,reason='accepted',residual_px=0.,h00=1,h01=0,h02=0,h10=0,h11=1,h12=0)
 aff[(8,1,2)]['valid']=0;aff[(8,1,2)]['reason']='synthetic'
 links=geometric(det);assert len(links)==49
 for v in V:
  u,o,st,l,sm,sp=run_variant(v,det,ts,frames,aff,links,getwarp())
  assert len(u)==(197-1)//(8//v[1])+1 and sm[1]['updates']==50 and sm[1]['same']==49 and sm[1]['both']==49
  if v[1:]==(2,8):assert u[1]['motion_status']=='rejected' and u[1]['accepted_substeps']==3
 print('18 synthetic paths / exact nested endpoints / chain rejection / geometric links PASS')
def overlay(dest,source,frames,em):
 selected=['classical_D2_M0','appearance_D2_M2','appearance_D2_M8','appearance_D8_M8'];groups=collections.defaultdict(list)
 for r in em:
  if r['variant'] in selected and r['sample_idx']%4==0:groups[(r['variant'],r['sample_idx'])].append(r)
 cap=cv2.VideoCapture(str(source));assert cap.isOpened()
 path=dest/'fixed_tracking_comparison.mp4';vw=cv2.VideoWriter(str(path),cv2.VideoWriter_fourcc(*'mp4v'),2,(960,720));assert vw.isOpened()
 target={frames[i]:i for i in range(0,197,4)};count=0
 try:
  for n in range(frames[-1]+1):
   assert cap.grab()
   if n not in target:continue
   ok,im=cap.retrieve();assert ok and round(cap.get(cv2.CAP_PROP_POS_FRAMES))==n+1
   i=target[n];pan=[]
   for v in selected:
    img=im.copy()
    for r in groups[(v,i)]:
     k=r['track_id'];color=tuple(int(x) for x in (40+(k*71)%215,40+(k*97)%215,40+(k*37)%215))
     x,y,x2,y2=[round(r[z]) for z in ('x1','y1','x2','y2')];cv2.rectangle(img,(x,y),(x2,y2),color,2);cv2.putText(img,f'#{k}',(x,max(25,y)),0,.65,color,2)
    im2=cv2.resize(img,(480,360));cv2.putText(im2,f'{v} | sample {i} | local IDs',(7,18),0,.46,(255,255,255),1);pan.append(im2)
   vw.write(np.vstack([np.hstack(pan[:2]),np.hstack(pan[2:])]));count+=1
 finally:cap.release();vw.release()
 assert count==50
 cv=cv2.VideoCapture(str(path));assert int(cv.get(cv2.CAP_PROP_FRAME_COUNT))==50;cv.release()
def clip(c,run,d,root,make_video):
 marker=d/'complete.json'
 if marker.exists():
  m=read(marker);assert m['source_sha']==c['sha256'] and all(sha(d/f)==v for f,v in m['hashes'].items());return rows(d/'summary.csv')
 cid=c['clip_id'];J=root/'10J_perception_cache'/cid;G=root/'10G_calibration_feasibility_v1'/cid;I=root/'10I_motion_v1_iofix'/cid
 for f in ('detections.csv','appearance.npy'):assert sha(J/f)==read(J/'complete.json')['hashes'][f]
 assert sha(G/'timestamps.csv')==read(G/'complete.json')['timestamp_sha']
 assert sha(I/'frozen_affine_steps.csv')==read(I/'complete.json')['hashes']['frozen_affine_steps.csv']
 tsr=rows(G/'timestamps.csv');frames=[int(r['source_frame']) for r in tsr];ts=[float(r['container_elapsed_s']) for r in tsr];assert len(frames)==197 and np.all(np.diff(ts)>0)
 emb=np.load(J/'appearance.npy');data=rows(J/'detections.csv');assert len(data)==len(emb)
 dets=[[] for _ in frames]
 for r in data:
  i=int(r['sample_idx']);k=int(r['detection_id']);e=int(r['embedding_index']);assert frames[i]==int(r['source_frame']) and k==len(dets[i]) and 0<=e<len(emb)
  dets[i].append(obsrow(r,emb[e]))
 assert sorted(int(x['embedding_index']) for x in data)==list(range(len(emb)))
 aff={(int(r['rate']),int(r['i']),int(r['j'])):r for r in rows(I/'frozen_affine_steps.csv')};assert len(aff)==343
 for r in aff.values():assert math.isclose(float(r['dt_s']),ts[int(r['j'])]-ts[int(r['i'])],abs_tol=1e-8)
 links=geometric(dets);stacks=[];updates=[];em=[];ll=[];ss=[];support=[]
 for vi,v in enumerate(V):
  u,o,x,l,s,sup=run_variant(v,dets,ts,frames,aff,links,getwarp());vv=name(v)
  for target,ls in [(updates,u),(em,o),(ll,l),(ss,s),(support,sup)]:target.extend(dict(variant=vv,**a) for a in ls)
  arr=np.asarray(x,float).reshape(-1,77);stacks.append(np.column_stack([np.full(len(arr),vi),arr]))
  assert len(u)==(196//(8//v[1]))+1
  print(cid,vv,'updates',len(u),'emitted',len(o),flush=True)
 table(d/'updates.csv',updates)
 table(d/'tracks.csv',em,['variant','sample_idx','source_frame','elapsed_s','track_id','detection_id','class_id','confidence','x1','y1','x2','y2','filtered_x1','filtered_y1','filtered_x2','filtered_y2'])
 table(d/'proxy_links.csv',ll,['variant','i','j','det_i','det_j','class_id','iou','track_i','track_j','status'])
 table(d/'id_support.csv',support,['variant','scope','track_id','emissions','start_idx','end_idx','span_s','max_interemit_s','missing_scheduled','nonadjacent_gaps'])
 ss=[dict(clip_id=cid,cohort=run,**r) for r in ss];table(d/'summary.csv',ss)
 tmp=d/'states.tmp.npz';np.savez_compressed(tmp,states=np.concatenate(stacks),variants=np.array([name(v) for v in V]),columns=np.array(['variant_idx','sample_idx','track_id','confirmed','hits','matched']+[f'x{i}' for i in range(8)]+[f'P{i}{j}' for i in range(8) for j in range(8)]));tmp.replace(d/'states.npz')
 if make_video:
  source=B/'Phase10_Intake'/c['relative_path'];assert sha(source)==c['sha256'];overlay(d,source,frames,em)
 assert len(ss)==36
 put(marker,dict(source_sha=c['sha256'],variants=18,updates=len(updates),emitted=len(em),fixed_video=make_video,hashes={p.name:sha(p) for p in d.iterdir() if p.is_file() and p!=marker}))
 return ss
METRICS=('emit_fraction','high_coverage','local_ids_per_min','median_id_span_s','median_id_max_interemit_s','both_proxy_coverage','same_among_both','same_among_all','cpu_update_median_s')
def aggregate(ss,d):
 co=[];pairs=[];detail=[]
 for run in RUNS:
  for v in V:
   for scope in ('all','common'):
    rr=[x for x in ss if x['cohort']==run and x['variant']==name(v) and x['scope']==scope]
    co.append(dict(cohort=run,variant=name(v),scope=scope,clips=len(rr),**{k+'_median':med([x[k] for x in rr]) for k in METRICS},**{k+'_eligible_clips':sum(x[k] not in (None,'') for x in rr) for k in METRICS},**{k:sum(int(x[k]) for x in rr) for k in ('updates','detections','high_detections','emitted','high_emitted','proxy_links','both','same','different','one','neither','motion_accepted','motion_rejected')}))
  lookup={(r['clip_id'],r['variant']):r for r in ss if r['cohort']==run and r['scope']=='common'};clips=sorted({k[0] for k in lookup})
  comparisons=[]
  for a,dd,m in V:
   v=(a,dd,m)
   if a=='appearance':comparisons.append(('association',('classical',dd,m),v))
   if m:comparisons.append(('motion_vs_off',(a,dd,0),v))
   if m>dd:comparisons.append(('finer_vs_same',(a,dd,dd),v))
   if dd>2:comparisons.append(('detection_rate',(a,2,m),v))
  for kind,a,b in comparisons:
   for k in METRICS:
    delta=[]
    for cid in clips:
     x=lookup[(cid,name(a))][k];y=lookup[(cid,name(b))][k];q=None if x in ('',None) or y in ('',None) else float(y)-float(x)
     delta.append(q);detail.append(dict(cohort=run,kind=kind,base=name(a),comparison=name(b),clip_id=cid,metric=k,delta=q))
    pairs.append(dict(cohort=run,kind=kind,base=name(a),comparison=name(b),metric=k,eligible_clips=sum(x is not None for x in delta),median_paired_delta=med(delta)))
 table(d/'cohort_variant_summary.csv',co);table(d/'paired_clip_deltas.csv',detail);table(d/'paired_summary.csv',pairs)
 import matplotlib
 matplotlib.use('Agg')
 import matplotlib.pyplot as plt
 fig,axs=plt.subplots(2,2,figsize=(12,8),constrained_layout=True)
 for ax,run,k in [(axs[0,0],RUNS[0],'high_coverage'),(axs[0,1],RUNS[1],'high_coverage'),(axs[1,0],RUNS[0],'same_among_all'),(axs[1,1],RUNS[1],'same_among_all')]:
  rr=[x for x in co if x['cohort']==run and x['scope']=='common']
  ax.bar(range(18),[x[k+'_median'] if x[k+'_median'] is not None else 0 for x in rr]);ax.set_xticks(range(18),[x['variant'].replace('classical','C').replace('appearance','A') for x in rr],rotation=90,fontsize=7);ax.set_ylim(0,1);ax.set_title(('Primary' if run==RUNS[0] else 'Supplement')+' '+k)
 fig.suptitle('Common endpoints, equal-clip medians; geometric proxy, not ID accuracy');fig.savefig(d/'common_endpoint_proxies.png',dpi=170);plt.close(fig)
 return co
def main():
 cv2.setNumThreads(1)
 if len(sys.argv)==2 and sys.argv[1]=='--selftest':test();return
 d=pathlib.Path(sys.argv[1]);job=sys.argv[2];p=read(d/'protocol.json');assert sha(__file__)==p['script_sha256']
 for f,h in p['frozen_files'].items():assert sha(f)==h,f
 ss=[]
 for run in RUNS:
  cc=rows(B/run/'freeze/clip_manifest_private.csv');select={0,len(cc)//2,len(cc)-1}
  for i,c in enumerate(cc):
   sub=d/c['clip_id'];sub.mkdir(exist_ok=True);ss+=clip(c,run,sub,d.parent,i in select);print('checkpoint',c['clip_id'],len(ss)//36,flush=True)
 assert len(ss)==1080
 table(d/'all_clip_variant_summary.csv',ss);co=aggregate(ss,d)
 put(d/'result.json',dict(status='PASS',job_id=job,clips=30,variants_per_clip=18,variant_scopes=len(ss),fixed_videos=6,cohort_summary=co,disposition='DETECTION_LINK_AND_LOCAL_ID_CONTINUITY_PROXIES_NO_HUMAN_IDENTITY_TRUTH'))
if __name__=='__main__':main()
