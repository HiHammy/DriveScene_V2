"""Frozen DS-Track-A affine and hypothetical essential geometry diagnostics."""
import ast, collections, csv, hashlib, json, pathlib, sys, math
import cv2,numpy as np
B=pathlib.Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase10_Footage')
R=pathlib.Path('/home/michael/DriveScene-phase10')
RUNS=('Phase10_Research_Run_v1','Phase10_Research_Supplement_v1')
SOURCE=R/'src/v2/run_phase4_iteration3_final_holdout.py'
def sha(p):
 h=hashlib.sha256()
 with pathlib.Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def rd(p):
 with p.open(newline='') as f:return list(csv.DictReader(f))
def read(p):return json.loads(p.read_text())
def put(p,v):
 t=p.with_suffix('.tmp');t.write_text(json.dumps(v,indent=2,allow_nan=False));t.replace(p)
def table(p,data):
 assert data
 t=p.with_suffix(p.suffix+'.tmp')
 with t.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
 t.replace(p)
def primitive():
 tree=ast.parse(SOURCE.read_text());nodes=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name in ('mask','motion')];assert len(nodes)==2
 g={'cv2':cv2,'np':np};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(SOURCE),'exec'),g)
 return g['mask'],g['motion']
def camera(fov):
 f=320/np.tan(np.deg2rad(fov/2));return np.array([[f,0,319.5],[0,f,239.5],[0,0,1]],float)
def rays(p,K):
 a=np.column_stack([p,np.ones(len(p))])@np.linalg.inv(K).T;return a/np.linalg.norm(a,axis=1)[:,None]
def angle(a,b):return np.degrees(np.arccos(np.clip(np.sum(a*b,axis=-1),-1,1)))
def rot_angle(R):return float(np.degrees(np.arccos(np.clip((np.trace(R)-1)/2,-1,1))))
def sampson(E,K,a,b):
 Ki=np.linalg.inv(K);F=Ki.T@E@Ki; x=np.column_stack([a,np.ones(len(a))]);y=np.column_stack([b,np.ones(len(b))]);Fx=x@F.T;Fty=y@F
 den=np.sum(Fx[:,:2]**2,axis=1)+np.sum(Fty[:,:2]**2,axis=1);num=np.sum(y*Fx,axis=1)
 good=den>1e-15
 return float(np.median(abs(num[good])/np.sqrt(den[good]))) if good.any() else None
def essential(a,b,at,bt,K):
 blank=dict(solver=0,inliers=0,inlier_ratio=None,cheirality=0,cheirality_fraction=None,parallax_deg=None,sampson_test_px=None,rotation_deg=None)
 if len(a)<20 or len(at)<15:return blank,None
 cv2.setRNGSeed(42)
 try:E,m=cv2.findEssentialMat(a,b,K,method=cv2.RANSAC,prob=.999,threshold=1.0,maxIters=1000)
 except cv2.error:return blank,None
 if E is None or m is None or not np.isfinite(E).all():return blank,None
 n=int(np.count_nonzero(m));best=None
 for e in np.asarray(E).reshape(-1,3,3):
  try:k,R,t,mm=cv2.recoverPose(e,a,b,K,mask=m.copy())
  except cv2.error:continue
  if best is None or k>best[0]:best=(k,R,t.ravel(),mm.ravel()!=0,e)
 if best is None:return blank,None
 k,rot,t,valid,e=best
 pa=angle(rays(a[valid],K)@rot.T,rays(b[valid],K)) if k else np.array([])
 res=dict(solver=1,inliers=n,inlier_ratio=n/len(a),cheirality=int(k),cheirality_fraction=k/n if n else None,parallax_deg=float(np.median(pa)) if len(pa) else None,sampson_test_px=sampson(e,K,at,bt),rotation_deg=rot_angle(rot))
 return res,(rot,t,e)
def gate(x,hom):
 return int(x['solver'] and x['cheirality']>=15 and x['inlier_ratio']>=.5 and x['cheirality_fraction']>=.5 and x['parallax_deg'] is not None and x['parallax_deg']>=.5 and hom is not None and hom<.8)
def test():
 K=camera(90);assert math.isclose(K[0,0],320)
 rng=np.random.default_rng(42);X=np.column_stack([rng.uniform(-2,2,100),rng.uniform(-1.5,1.5,100),rng.uniform(4,12,100)])
 def project(x):
  u=x@K.T;return (u[:,:2]/u[:,2:]).astype(np.float32)
 a=project(X);b=project(X+np.array([.5,.02,.1]));x,h=essential(a[:70],b[:70],a[70:],b[70:],K)
 assert x['solver'] and x['sampson_test_px']<.01 and x['cheirality']>=50,x
 assert rot_angle(np.eye(3))==0
 # Regression: column slices from a wider NPZ table are strided, not OpenCV-compatible.
 points=np.zeros((100,15),np.float32);points[:,0]=2;points[:,1]=12;points[:,2]=16;points[:,3:5]=a;points[:,5:7]=b;points[70:,12]=1
 assert not points[:,3:5].flags.c_contiguous
 check=alt(points,dict(rate=2,i=12,j=16));assert len(check)==3 and check[1]['solver'] and check[1]['matched_affine_test_endpoint_px'] is not None
 mask,motion=primitive();gray=np.zeros((480,640),np.uint8);H,res=motion(gray,gray,mask(gray,[]),mask(gray,[]));assert not res['valid'] and np.allclose(H,np.eye(2,3))
 print('synthetic epipolar and frozen affine tests PASS')
def alt(points,key):
 p=points[(points[:,0]==key['rate'])&(points[:,1]==key['i'])&(points[:,2]==key['j'])];back=p[p[:,11]==0]
 train=back[back[:,12]==0];test=back[back[:,12]==1]
 a,b,at,bt=[np.ascontiguousarray(z,dtype=np.float32) for z in (train[:,3:5],train[:,5:7],test[:,3:5],test[:,5:7])]
 ar=None;ai=None;hom=None
 if len(a)>=20 and len(at)>=15:
  cv2.setRNGSeed(42);H,im=cv2.estimateAffinePartial2D(a,b,method=cv2.RANSAC,ransacReprojThreshold=2.,maxIters=2000,confidence=.99,refineIters=10)
  if H is not None:
   ar=float(np.median(np.linalg.norm(at@H[:,:2].T+H[:,2]-bt,axis=1)));ai=float(np.mean(im!=0))
  cv2.setRNGSeed(42);HH,hm=cv2.findHomography(a,b,cv2.RANSAC,2.,maxIters=2000,confidence=.99)
  if HH is not None:hom=float(np.mean(hm!=0))
 out=[]
 for fov in (60,90,120):
  K=camera(fov);f,h=essential(a,b,at,bt,K);rev,hr=essential(b,a,bt,at,K)
  rot_close=direction_close=None
  if h is not None and hr is not None and f['cheirality']>0 and rev['cheirality']>0:
   rot_close=rot_angle(hr[0]@h[0]);direction_close=float(angle(hr[1],-h[0].T@h[1]))
  v=dict(**key,hfov_hypothesis=fov,all_points=len(p),background_points=len(back),fit_points=len(a),test_points=len(at),matched_affine_test_endpoint_px=ar,matched_affine_inlier_ratio=ai,homography_inlier_fraction=hom,homography_dominant=int(hom is not None and hom>=.8),**f,reverse_solver=rev['solver'],reverse_cheirality=rev['cheirality'],rotation_closure_deg=rot_close,translation_reverse_direction_disagreement_deg=direction_close,diagnostic_gate=gate(f,hom))
  for i in range(3):
   v[f't{i}']=float(h[1][i]) if h is not None else None
   for j in range(3):v[f'R{i}{j}']=float(h[0][i,j]) if h is not None else None
  out.append(v)
 spread_t=spread_rot=None
 if all(x['solver'] and x['cheirality']>0 for x in out):
  tv=[np.array([x[f't{i}'] for i in range(3)]) for x in out];rr=[np.array([[x[f'R{i}{j}'] for j in range(3)] for i in range(3)]) for x in out]
  spread_t=max(float(angle(tv[i],tv[j])) for i,j in ((0,1),(0,2),(1,2)));spread_rot=max(rot_angle(rr[i]@rr[j].T) for i,j in ((0,1),(0,2),(1,2)))
 for v in out:v.update(fov_direction_spread_deg=spread_t,fov_rotation_spread_deg=spread_rot)
 return out
def clip(c,run,d,root,mask,motion):
 marker=d/'complete.json'
 if marker.exists():
  m=read(marker);assert m['source_sha']==c['sha256'] and all(sha(d/f)==h for f,h in m['hashes'].items())
  return rd(d/'frozen_affine_steps.csv'),rd(d/'geometry_steps.csv'),rd(d/'matched_affine_chains.csv')
 cid=c['clip_id'];J=root/'10J_perception_cache'/cid;G=root/'10G_calibration_feasibility_v1'/cid;H=root/'10H_relative_temporal_v1'/cid
 assert sha(J/'detections.csv')==read(J/'complete.json')['hashes']['detections.csv']
 assert sha(G/'timestamps.csv')==read(G/'complete.json')['timestamp_sha']
 assert sha(H/'correspondences.npz')==read(H/'complete.json')['hashes']['correspondences.npz']
 with np.load(H/'correspondences.npz') as z:points=z['points']
 ts=rd(G/'timestamps.csv');frames=[int(x['source_frame']) for x in ts];tt=[float(x['container_pts_s']) for x in ts];assert len(frames)==197 and np.all(np.diff(tt)>0)
 det=collections.defaultdict(list)
 for x in rd(J/'detections.csv'):
  i=int(x['sample_idx']);assert frames[i]==int(x['source_frame'])
  det[i].append(dict(box=[float(x[k]) for k in ('x1','y1','x2','y2')]))
 path=B/'Phase10_Intake'/c['relative_path'];assert sha(path)==c['sha256'];cap=cv2.VideoCapture(str(path));gray=[]; fs=set(frames)
 try:
  for n in range(frames[-1]+1):
   assert cap.grab()
   if n in fs:
    ok,im=cap.retrieve();assert ok and round(cap.get(cv2.CAP_PROP_POS_FRAMES))==n+1
    gray.append(cv2.cvtColor(cv2.resize(im,None,fx=.5,fy=.5),cv2.COLOR_BGR2GRAY))
 finally:cap.release()
 assert len(gray)==197
 masks=[mask(a,det[i]) for i,a in enumerate(gray)];full=[];geo=[];chains=[]
 matched={rate:set(i for end in range(16,197,16) for i in range(end-4,end,step)) for rate,step in [(2,4),(4,2),(8,1)]}
 for rate,step in [(2,4),(4,2),(8,1)]:
  lookup={}
  for i in range(0,197-step,step):
   j=i+step;key=dict(clip_id=cid,cohort=run,rate=rate,i=i,j=j,source_frame_i=frames[i],source_frame_j=frames[j],dt_s=tt[j]-tt[i])
   cv2.setRNGSeed(42);h,x=motion(gray[i],gray[j],masks[i],masks[j]);v=dict(**key,**x,**{f'h{a}{b}':float(h[a,b]) for a in range(2) for b in range(3)})
   full.append(v);lookup[i]=v
   if i in matched[rate]:geo.extend(alt(points,key))
  for end in range(16,197,16):
   part=[lookup[i] for i in range(end-4,end,step)];hh=np.eye(3)
   for x in part:
    h=np.eye(3);h[:2]=np.array([[x[f'h{a}{b}'] for b in range(3)] for a in range(2)]);hh=h@hh
   chains.append(dict(clip_id=cid,cohort=run,rate=rate,start=end-4,end=end,steps=len(part),accepted_steps=sum(x['valid'] for x in part),chain_valid=int(all(x['valid'] for x in part)),**{f'h{a}{b}':float(hh[a,b]) for a in range(2) for b in range(3)}))
 assert len(full)==343 and len(geo)==252 and len(chains)==36
 p=points[(points[:,0]==2)&(points[:,1]==12)&(points[:,2]==16)&(points[:,11]==0)]
 canvas=cv2.cvtColor(gray[12],cv2.COLOR_GRAY2BGR)
 for x in p:
  a=tuple(np.round(x[3:5]).astype(int));b=tuple(np.round(x[5:7]).astype(int));cv2.line(canvas,a,b,(0,220,100),1);cv2.circle(canvas,a,2,(0,220,100),-1)
 assert cv2.imwrite(str(d/'fixed_pair_012_016.png'),canvas)
 table(d/'frozen_affine_steps.csv',full);table(d/'geometry_steps.csv',geo);table(d/'matched_affine_chains.csv',chains)
 put(marker,dict(source_sha=c['sha256'],full=len(full),geometry=len(geo),chains=len(chains),hashes={p.name:sha(p) for p in d.iterdir() if p.is_file() and p!=marker}))
 print('checkpoint',cid,'affine accept',sum(x['valid'] for x in full),'geometry gate',sum(x['diagnostic_gate'] for x in geo),flush=True)
 return full,geo,chains
def median(v):
 z=[float(x) for x in v if x is not None and x!=''];return float(np.median(z)) if z else None
def summary(F,G,C,d):
 ss=[]
 for run in RUNS:
  for rate in (2,4,8):
   ff=[x for x in F if x['cohort']==run and int(x['rate'])==rate];cc=[x for x in C if x['cohort']==run and int(x['rate'])==rate]
   for fov in (60,90,120):
    gg=[x for x in G if x['cohort']==run and int(x['rate'])==rate and int(x['hfov_hypothesis'])==fov]
    matched={(x['clip_id'],int(x['i']),int(x['j'])) for x in gg};mf=[x for x in ff if (x['clip_id'],int(x['i']),int(x['j'])) in matched];assert len(mf)==len(gg)
    ss.append(dict(cohort=run,rate=rate,hfov_hypothesis=fov,full_affine_steps=len(ff),full_affine_accept=sum(int(x['valid']) for x in ff),matched_affine_steps=len(mf),matched_frozen_affine_accept=sum(int(x['valid']) for x in mf),matched_chains=len(cc),full_chain_accept=sum(int(x['chain_valid']) for x in cc),matched_correspondence_steps=len(gg),essential_solver=sum(int(x['solver']) for x in gg),essential_gate=sum(int(x['diagnostic_gate']) for x in gg),homography_dominant=sum(int(x['homography_dominant']) for x in gg),median_rotation_closure_deg=median([x['rotation_closure_deg'] for x in gg]),median_reverse_direction_disagreement_deg=median([x['translation_reverse_direction_disagreement_deg'] for x in gg]),median_fov_direction_spread_deg=median([x['fov_direction_spread_deg'] for x in gg]),median_fov_rotation_spread_deg=median([x['fov_rotation_spread_deg'] for x in gg]),median_matched_affine_test_endpoint_px=median([x['matched_affine_test_endpoint_px'] for x in gg]),median_essential_sampson_test_px=median([x['sampson_test_px'] for x in gg])))
 table(d/'cohort_motion_summary.csv',ss)
 import matplotlib
 matplotlib.use('Agg')
 import matplotlib.pyplot as plt
 fig,axs=plt.subplots(1,2,figsize=(10,4.8),sharey=True,constrained_layout=True)
 for ax,run in zip(axs,RUNS):
  rr=[s for s in ss if s['cohort']==run and s['hfov_hypothesis']==90]
  ax.plot([s['rate'] for s in rr],[s['matched_frozen_affine_accept']/s['matched_affine_steps'] for s in rr],'-o',label='Frozen affine gate')
  for fov in (60,90,120):
   rr=[s for s in ss if s['cohort']==run and s['hfov_hypothesis']==fov]
   ax.plot([s['rate'] for s in rr],[s['essential_gate']/s['matched_correspondence_steps'] for s in rr],'-o',label=f'Essential gate {fov}deg (hyp.)')
  ax.set_title('Primary' if run==RUNS[0] else 'Supplement');ax.set_xlabel('Nominal cadence Hz');ax.set_xticks([2,4,8]);ax.grid(alpha=.25);ax.set_ylim(0,1)
 axs[0].set_ylabel('Diagnostic gate fraction (not accuracy)');axs[1].legend(fontsize=8);fig.savefig(d/'matched_motion_gates.png',dpi=180);plt.close(fig)
 return ss
def main():
 cv2.setNumThreads(1)
 if len(sys.argv)==2 and sys.argv[1]=='--selftest':test();return
 d=pathlib.Path(sys.argv[1]);jid=sys.argv[2];p=read(d/'protocol.json');assert sha(__file__)==p['script_sha256']
 for f,h in p['frozen_files'].items():assert sha(f)==h,f
 mask,motion=primitive();F=[];G=[];C=[]
 for run in RUNS:
  for c in rd(B/run/'freeze/clip_manifest_private.csv'):
   x=d/c['clip_id'];x.mkdir(exist_ok=True);f,g,k=clip(c,run,x,d.parent,mask,motion);F+=f;G+=g;C+=k
 assert len(F)==10290 and len(G)==7560 and len(C)==1080
 ss=summary(F,G,C,d)
 put(d/'result.json',dict(status='PASS',job_id=jid,clips=30,affine_steps=len(F),geometry_hypothesis_steps=len(G),chains=len(C),cohort_summary=ss,disposition='HYPOTHETICAL_RELATIVE_MOTION_NO_REFERENCE_POSE_OR_SCALE'))
if __name__=='__main__':main()
