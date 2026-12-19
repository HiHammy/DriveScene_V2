"""Phase 10 post-pilot campaign: private CPU stages. No raw media exported."""
import os,sys,csv,json,hashlib,time,collections,zipfile,math,subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
os.environ.update(OMP_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2',MKL_NUM_THREADS='2')
H=Path('/home/michael'); R=H/'DriveScene-phase10'; A=H/'DriveScene'
B=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase10_Footage'); I=B/'Phase10_Intake'
P=H/'DriveScene-phase7/results/v2'; S=Path(sys.argv[2]); S.mkdir(parents=True,exist_ok=True)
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
 assert rs or fields
 with t.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields or list(rs[0]));w.writeheader();w.writerows(rs)
 t.replace(p)
def result(**kw):put(S/'result.json',dict(status='PASS',stage=sys.argv[1],**kw))
def a():
 import cv2,numpy as np
 cv2.setNumThreads(1)
 old=[]
 for d in ('Phase10_Research_Run_v1','Phase10_Research_Supplement_v1'):
  f=B/d/'freeze';p=read(f/'protocol.json')
  for n,h in p['hashes'].items():assert sha(f/n)==h,(d,n)
  old+=rows(f/'clip_manifest_private.csv')
 seen={r['candidate_id'] for r in old}
 archive=B/'Decrypted_ZIPs';ar=sorted(archive.glob('Tesla_Phase10_Batch_*.zip'))
 assert len(ar)==15
 inventory=[]
 # Stream all videos through SHA-256 and built-in ZIP CRC validation; never extract full archive.
 for zpath in ar:
  checkpoint=S/(zpath.stem+'.csv')
  if checkpoint.exists():
   rr=rows(checkpoint);assert all(x['archive_sha']==sha(zpath) for x in rr[:1]);inventory+=rr;continue
  zh=sha(zpath);rr=[]
  with zipfile.ZipFile(zpath) as z:
   for info in z.infolist():
    if not info.filename.lower().endswith('.mp4'):continue
    h=hashlib.sha256();n=0
    with z.open(info) as f:
     for b in iter(lambda:f.read(2**20),b''):h.update(b);n+=len(b)
    assert n==info.file_size
    rr.append(dict(archive=zpath.name,archive_sha=zh,member_private=info.filename,bytes=n,sha256=h.hexdigest(),crc32=f'{info.CRC:08x}'))
  table(checkpoint,rr);inventory+=rr
  print('A archive verified',zpath.name,len(rr),flush=True)
 assert len(inventory)==420
 ds=collections.Counter(x['sha256'] for x in inventory)
 for x in inventory:x['exact_duplicate_count']=ds[x['sha256']]
 # Hash and decode all front candidates, using sequential grab (not random seek).
 source=rows(I/'front_candidate_review_private.csv');assert len(source)==105
 archive_hashes=set(ds)
 def scan(r):
  p=I/r['relative_path'];h=sha(p);assert h==r['sha256'] and h in archive_hashes
  cap=cv2.VideoCapture(str(p));assert cap.isOpened()
  nf=int(r['frames']);fps=float(r['nominal_fps']);assert nf>0 and fps>0
  wanted=sorted(set(round((nf-1)*i/8) for i in range(1,8)));g=[];ph=[];ts=[]
  try:
   for j in range(wanted[-1]+1):
    if not cap.grab():break
    if j not in wanted:continue
    ok,im=cap.retrieve()
    if not ok:break
    assert round(cap.get(cv2.CAP_PROP_POS_FRAMES))==j+1
    a=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY);a=cv2.resize(a,(160,120))
    g.append(a);ts.append(float(cap.get(cv2.CAP_PROP_POS_MSEC)))
    x=cv2.resize(a,(9,8));bits=(x[:,1:]>x[:,:-1]).flatten();ph.append(int(''.join('1' if t else '0' for t in bits),2))
  finally:cap.release()
  ok=len(g)==len(wanted)
  brightness=float(np.median([x.mean() for x in g])) if g else None
  blur=float(np.median([cv2.Laplacian(x,cv2.CV_64F).var() for x in g])) if g else None
  change=float(np.median([cv2.absdiff(u,v).mean() for u,v in zip(g,g[1:])])) if len(g)>1 else None
  dark=float(np.mean([(x<30).mean() for x in g])) if g else None
  bright=float(np.mean([(x>245).mean() for x in g])) if g else None
  duration=nf/fps;flags=[]
  if not ok:flags.append('decode_incomplete')
  if duration<15:flags.append('short')
  if blur is not None and blur<15:flags.append('low_edge_variance')
  if dark is not None and dark>.65:flags.append('low_light')
  if bright is not None and bright>.65:flags.append('overexposed')
  if change is not None and change<2:flags.append('low_change_proxy')
  return dict(candidate_id=r['candidate_id'],relative_path=r['relative_path'],sha256=h,bytes=int(r['bytes']),group=r['provisional_drive_group'],frames=nf,fps=fps,width=r['width'],height=r['height'],duration_s=duration,decoded=len(g),requested=len(wanted),timestamp_monotonic=int(len(ts)>1 and np.all(np.diff(ts)>0)),brightness=brightness,edge_variance=blur,change_proxy=change,dark_fraction=dark,bright_fraction=bright,flags=';'.join(flags),prior_inspected=int(r['candidate_id'] in seen),phash=';'.join(f'{x:016x}' for x in ph),exact_duplicate_count=ds[h])
 with ThreadPoolExecutor(max_workers=2) as pool:
  q=[]
  for j,x in enumerate(pool.map(scan,source),1):
   q.append(x)
   if j%10==0: print('A front quality',j,len(source),flush=True)
 # Near duplicate visual candidate pairs: median aligned dHash distance <= 8, conservative review flag.
 pairs=[];parent={x['candidate_id']:x['candidate_id'] for x in q}
 def find(k):
  while parent[k]!=k:k=parent[k]
  return k
 for i,x in enumerate(q):
  u=[int(t,16) for t in x['phash'].split(';') if t]
  for y in q[i+1:]:
   v=[int(t,16) for t in y['phash'].split(';') if t]
   if len(u)!=7 or len(v)!=7:continue
   dist=float(np.median([(a^b).bit_count() for a,b in zip(u,v)]))
   if x['sha256']==y['sha256'] or dist<=8:
    parent[find(y['candidate_id'])]=find(x['candidate_id'])
    pairs.append(dict(a=x['candidate_id'],b=y['candidate_id'],median_dhash_hamming=dist,exact=int(x['sha256']==y['sha256']),status='REVIEW_CANDIDATE_NOT_VERIFIED_ROUTE'))
 groups=collections.defaultdict(list)
 for x in q:groups[find(x['candidate_id'])].append(x)
 selected=[]
 for x in q:
  x['near_duplicate_cluster']=find(x['candidate_id'])
  x['cohort']='DEVELOPMENT_ONLY'
  x['eligibility']='EXCLUDED_PRIOR_WINDOW' if x['prior_inspected'] else 'REVIEW_REQUIRED' if x['decoded']!=x['requested'] or x['duration_s']<15 or not x['timestamp_monotonic'] else 'ELIGIBLE_DEVELOPMENT'
  if x['eligibility']=='ELIGIBLE_DEVELOPMENT':selected.append(x)
 # One exact hash per development candidate. Near duplicates retained but clustered, never claimed independent.
 unique={};prior={x['sha256'] for x in q if x['prior_inspected']}
 for x in selected:
  if x['sha256'] not in prior:unique.setdefault(x['sha256'],x)
 selected=sorted(unique.values(),key=lambda x:x['candidate_id']);assert selected
 table(S/'archive_inventory_private.csv',inventory);table(S/'front_quality_private.csv',q)
 table(S/'near_duplicate_review_private.csv',pairs,['a','b','median_dhash_hamming','exact','status'])
 table(S/'development_manifest_private.csv',selected)
 put(S/'split_disposition.json',dict(development=len(selected),train=0,sealed_holdout=0,chronology_groups=dict(collections.Counter(x['group'] for x in q)),reason='Only three provisional chronology groups, prior inspections, no verified route/drive independence. No independent Tesla split or adaptation training authorized by evidence. All available clips remain development only. D: unavailable at preflight.'))
 result(archive_files=len(inventory),archive_bytes=sum(int(x['bytes']) for x in inventory),archive_unique_hashes=len(ds),front_candidates=len(q),front_bytes=sum(x['bytes'] for x in q),prior_inspected=len(seen),development_candidates=len(selected),near_duplicate_pairs=len(pairs),quality_flags=dict(collections.Counter(t for x in q for t in x['flags'].split(';') if t)),manifest_sha256=sha(S/'development_manifest_private.csv'),scope='Available copied footage only; quality flags are automated proxies, not manual road/weather/drive labels.')
def b():
 import collections
 m=A/'data/manifests/v2/bdd100k_lane_split.csv';q=rows(m);cnt=collections.Counter(x['split'] for x in q)
 assert cnt=={'train':8000,'dev':1000,'holdout':1000} and len(set(x['sample_id'] for x in q))==len(q)
 assert sha(m)==sha(R/'data/manifests/v2/bdd100k_lane_split.csv')
 missing=[x['sample_id'] for x in q if not (A/x['image_path']).is_file() or not (A/x['label_path']).is_file()]
 assert not missing
 train_dir=A/'data/bdd100k_source/images/100k/train';available=len(list(train_dir.glob('*.jpg')))
 checks={str(p):sha(p) for p in [m,A/'src/v2/lane_segmentation_dataset.py',A/'src/build_road_masks.py',A/'src/v2/evaluate_segformer_b2.py',A/'models/v2/segformer_b2_8k_recovered_20261214_best.pt',A/'models/v2/segformer_b2_8k_recovered_20261214_best_lane.pt']}
 result(split=dict(cnt),additional_official_train_images=available,hashes=checks,learning_curve='BLOCKED_16K_REQUIRES_ADDITIONAL_LABELED_BDD',scope='No holdout reused for training. GPU queue re-evaluates existing two frozen checkpoints on same dev, not a new training result.')
def c():
 import numpy as np
 from sklearn.ensemble import HistGradientBoostingRegressor
 import joblib
 root=P
 def load(co):
  d=root/('phase67_scaling_data_'+co);m=read(d/'summary.json')
  for n,h in m['sha256'].items():assert sha(d/n)==h,(co,n)
  t=dict(np.load(d/'trajectory.npz'));v=dict(np.load(d/'velocity.npz'));idx=rows(d/'trajectory_index.csv')
  assert len(idx)==len(t['X']) and len(set((r['scene'],r['frame'],r['id']) for r in idx))==len(idx)
  mask=t['mask'].astype(bool);seq=t['sequence'];n=mask.sum(1);assert (n>=2).all()
  vi=t['velocity_index'];vel=v['kf'][vi];assert np.isfinite(vel).all()
  rot=t['rotation'];local=np.einsum('nji,nj->ni',rot,vel)
  cv=t['query_times'][:,:,None]*local[:,None,:]
  # Causal features only: history support, last observed uncertainty/range, speed, history trend/noise.
  sp=np.linalg.norm(local,axis=1);latest=seq[np.arange(len(n)),n-1]
  span=-seq[:,0,2];disp=seq[:,0,:2];fd=-disp/np.maximum(span[:,None],.05)
  x=np.column_stack([n,np.maximum(span,0),np.log1p(np.maximum(latest[:,3],0)),np.log1p(np.maximum(latest[:,4],0)),np.log1p(sp),np.log1p(np.linalg.norm(fd,axis=1)),np.log1p(np.linalg.norm(fd-local,axis=1)),np.log1p(np.maximum(np.abs(seq[:,:,3])*mask,0).sum(1)/n)])
  y=t['target_local_displacement'];known=np.isfinite(y).all((1,2));assert all(bool(int(r['reference_valid']))==k for r,k in zip(idx,known))
  assert np.isfinite(x).all()
  return dict(t=t,idx=idx,x=x,y=y,cv=cv,known=known,scenes=np.array([r['scene'] for r in idx]),logs=np.array([r['log'] for r in idx]),group=np.array([r['motion_group'] for r in idx]),hashes=m['sha256'])
 tr=load('train');dv=load('development')
 assert not set(tr['scenes'])&set(dv['scenes'])
 # Historical confirmation cohort is evaluated only after freezing both predeclared fits.
 # Membership derives from the original frozen scene list, not the subset with trajectory windows.
 splitpath=R/'configs/v2/phase67_scaling_split.json'
 frozen=read(splitpath);ordered=sorted({r['name'] for r in frozen['train']})
 assert len(ordered)==194 and set(tr['scenes'])<=set(ordered)
 assert not set(ordered)&set(dv['scenes'])
 sizes=[32,194];rng=np.random.default_rng(42)
 put(S/'scene_support_audit.json',dict(split_sha256=sha(splitpath),frozen_scene_count=len(ordered),represented_scene_count=len(set(tr['scenes'])),reference_supported_scene_count=len(set(tr['scenes'][tr['known']])),zero_window_scenes=sorted(set(ordered)-set(tr['scenes'])),zero_labeled_scenes=sorted(set(ordered)-set(tr['scenes'][tr['known']])),scope='Use fixed 194-scene roster for seeded cohort assignment; zero-window/labeled scenes cannot contribute eligible rows. No reallocation or fill-in.'))
 order=np.array(ordered)[rng.permutation(len(ordered))]
 models={};fits=[]
 for size in sizes:
  k=tr['known'] & np.isin(tr['scenes'],order[:size]);cv=tr['cv'][k];y=tr['y'][k]
  den=np.sum(cv*cv,axis=(1,2));target=np.clip(np.sum(cv*y,axis=(1,2))/np.maximum(den,1e-6),0,1)
  model=HistGradientBoostingRegressor(loss='squared_error',max_iter=80,max_leaf_nodes=12,min_samples_leaf=30,l2_regularization=5,random_state=42)
  model.fit(tr['x'][k],target,sample_weight=np.clip(den,.01,100));models[size]=model;path=S/f'gate_{size}_scenes.joblib';joblib.dump(model,path)
  fits.append(dict(size=size,rows=int(k.sum()),reference_supported_scenes=len(set(tr['scenes'][k])),represented_scenes=len(set(tr['scenes'][np.isin(tr['scenes'],order[:size])])),model_sha=sha(path),scenes=order[:size].tolist()))
  print('C trained gate',size,int(k.sum()),flush=True)
 put(S/'frozen_fits.json',dict(fits=fits,train_hashes=tr['hashes'],development_hashes=dv['hashes'],features=['history_n','span','sigma','range','kf_speed','history_fd_speed','fd_kf_disagreement','history_sigma_mean'],objective='Learn bounded scalar shrinkage of causal KF displacement toward hold. Target projection optimal on 6 future labeled points; train only. No future data as input. No tuning after historical confirmation.'))
 te=load('test');assert not set(tr['scenes'])&set(te['scenes']) and not set(dv['scenes'])&set(te['scenes'])
 results=[];detail=[]
 for part,d in [('train',tr),('development',dv),('historical_confirmation',te)]:
  pred={'hold':np.zeros_like(d['cv']),'cv_kf':d['cv']}
  for s,m in models.items():pred[f'gated_kf_{s}']=d['cv']*np.clip(m.predict(d['x']),0,1)[:,None,None]
  for method,p in pred.items():
   e=np.linalg.norm(p-d['y'],axis=2)
   global_disp=np.einsum('nij,ntj->nti',d['t']['rotation'],p)
   ae=np.linalg.norm(d['t']['anchor'][:,None,:]+global_disp-d['t']['reference'],axis=2)
   for h in (2,4,6):
    for group in ('all','stationary','slow','moving'):
     k=d['known'] & (True if group=='all' else d['group']==group)
     if k.any():results.append(dict(partition=part,method=method,horizon_s=h/2,group=group,n=int(k.sum()),scenes=len(set(d['scenes'][k])),displacement_ADE_m=float(e[k,:h].mean()),displacement_FDE_m=float(e[k,h-1].mean()),absolute_ADE_m=float(ae[k,:h].mean()),absolute_FDE_m=float(ae[k,h-1].mean())))
   for i in np.flatnonzero(d['known']):
    detail.append(dict(partition=part,scene=d['idx'][i]['scene'],frame=d['idx'][i]['frame'],id=d['idx'][i]['id'],method=method,group=d['group'][i],ADE_3s_m=float(e[i].mean()),FDE_3s_m=float(e[i,-1]),absolute_ADE_3s_m=float(ae[i].mean())))
 table(S/'comparison.csv',results);table(S/'paired_anchor_metrics.csv',detail)
 result(fits=[{k:v for k,v in x.items() if k!='scenes'} for x in fits],historical_confirmation_hashes=te['hashes'],metrics=[r for r in results if r['horizon_s']==3 and r['group']=='all'],scope='New supervised gated-KF ablation on retained nuScenes references; historical confirmation already used by prior research, not new untouched test. Compare against hold and CV-KF; no promotion or world-space transfer to Tesla.')
def d():
 import numpy as np
 base=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase9_Evidence/9X')
 audit=read(base/'collection/audit.json');assert audit['status']=='PASS'
 src=base/'paired_geometry.csv';q=rows(src);bad=set(audit['unsupported_pairs'])
 by=collections.defaultdict(dict)
 for r in q:
  k=(r['pair'],r['family'],r['challenge'])
  by[k][r['variant']]=r
 out=[]
 for (pair,family,ch),v in sorted(by.items()):
  if pair in bad or not {'original','adapted'}<=set(v):continue
  for metric in ('mae','free','occupied','false_free'):
   a,b=v['original'][metric],v['adapted'][metric]
   if a=='' or b=='':continue
   out.append(dict(pair=pair,family=family,challenge=ch,metric=metric,original=float(a),adapted=float(b),delta=float(b)-float(a)))
 assert out
 table(S/'supported_episode_deltas.csv',out);agg=[];rng=np.random.default_rng(42)
 for family in sorted(set(r['family'] for r in out)):
  for metric in ('mae','free','occupied','false_free'):
   p=collections.defaultdict(dict)
   for r in out:
    if r['family']==family and r['metric']==metric:p[r['pair']][r['challenge']]=r['delta']
   vals=[a['True']-a['False'] for a in p.values() if 'True' in a and 'False' in a]
   if not vals:continue
   a=np.array(vals);boot=rng.choice(a,(10000,len(a)),replace=True).mean(1)
   agg.append(dict(family=family,metric=metric,pairs=len(a),adaptation_challenge_minus_control_delta=float(a.mean()),bootstrap_p025=float(np.quantile(boot,.025)),bootstrap_p975=float(np.quantile(boot,.975))))
 table(S/'paired_challenge_effects.csv',agg)
 result(source_sha=sha(src),audit_sha=sha(base/'collection/audit.json'),unsupported_pairs=len(bad),scenarios=len(set(r['pair'] for r in out)),scope='Selective controlled CARLA diagnostic; paired difference-in-differences by scenario with descriptive pair bootstrap. Historical data, no new sim training, no safety performance inference.')
if __name__=='__main__':
 {'A':a,'B':b,'C':c,'D':d}[sys.argv[1]]()
