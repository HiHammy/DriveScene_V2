"""Fixed sparse relative signal consistency, not metric depth accuracy."""
import csv, json, pathlib, sys, hashlib, math, collections
import cv2, numpy as np
from scipy.stats import rankdata
B=pathlib.Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase10_Footage')
RUNS=('Phase10_Research_Run_v1','Phase10_Research_Supplement_v1')
COLS=['rate','i','j','x0','y0','x1','y1','d0','d1','fb','gray_residual','group','split','sem0','sem1']
def sha(p):
    h=hashlib.sha256()
    with pathlib.Path(p).open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()
def read(p):return json.loads(p.read_text())
def rows(p):
    with p.open(newline='') as f:return list(csv.DictReader(f))
def put(p,x):
    t=p.with_suffix(p.suffix+'.tmp');t.write_text(json.dumps(x,indent=2,allow_nan=False));t.replace(p)
def table(p,data):
    assert data
    t=p.with_suffix(p.suffix+'.tmp')
    with t.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
    t.replace(p)
def fit(x,y):
    if len(x)<20 or np.ptp(x)<1e-8:return None
    X=np.column_stack([x,np.ones_like(x)]); w=np.ones_like(x)
    for k in range(4):
        beta=np.linalg.lstsq(X*w[:,None]**.5,y*w**.5,rcond=None)[0]
        resid=y-X@beta
        sig=max(1e-8,1.4826*np.median(np.abs(resid-np.median(resid))))
        w=np.minimum(1,1.345*sig/np.maximum(np.abs(resid),1e-8))
    return beta if np.isfinite(beta).all() and beta[0]>0 else None
def samp(im,pts):
    if not len(pts):return np.empty(0)
    return cv2.remap(im.astype(np.float32),pts[:,0].astype(np.float32).reshape(-1,1),pts[:,1].astype(np.float32).reshape(-1,1),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=float('nan')).ravel()
def depth_sample(im,pts):
    return samp(im,(2*pts-1.5)/4)
def in_box(pts,boxes,pad):
    hits=np.zeros(len(pts),bool); xy=2*pts+.5
    for x1,y1,x2,y2 in boxes:
        hits|=(xy[:,0]>=x1-pad)&(xy[:,0]<=x2+pad)&(xy[:,1]>=y1-pad)&(xy[:,1]<=y2+pad)
    return hits
def classify(p,q,b,c):
    outer=in_box(p,b,8)|in_box(q,c,8)
    inner=in_box(p,b,0)&in_box(q,c,0)
    return np.where(inner,1,np.where(~outer,0,2))
def split(p):return ((p[:,0]//64+p[:,1]//64)%2).astype(int)
def track(a,b,p):
    counts=dict(features=len(p),lk_both=0,in_grid=0,fb_survived=0,photometric_survived=0)
    empty=(np.empty((0,2),np.float32),np.empty((0,2),np.float32),np.empty(0),np.empty(0))
    if not len(p):return (*empty,counts)
    pp=p.reshape(-1,1,2).astype(np.float32)
    kw=dict(winSize=(21,21),maxLevel=3,criteria=(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,30,.01))
    q,s,_=cv2.calcOpticalFlowPyrLK(a,b,pp,None,**kw)
    if q is None:return (*empty,counts)
    # Backward only on finite successful forward points.
    p=p[(s.ravel()==1)&np.isfinite(q.reshape(-1,2)).all(axis=1)]
    q=q.reshape(-1,2)[(s.ravel()==1)&np.isfinite(q.reshape(-1,2)).all(axis=1)]
    if not len(p):return (*empty,counts)
    r,s,_=cv2.calcOpticalFlowPyrLK(b,a,q.reshape(-1,1,2),None,**kw)
    if r is None:return (*empty,counts)
    good=(s.ravel()==1)&np.isfinite(r.reshape(-1,2)).all(axis=1);p,q,r=p[good],q[good],r.reshape(-1,2)[good]
    counts['lk_both']=len(p);fb=np.linalg.norm(p-r,axis=1)
    good=np.ones(len(p),bool)
    for x in (p,q):
        good&=(x[:,0]>=1)&(x[:,0]<638)&(x[:,1]>=1)&(x[:,1]<478)
    p,q,fb=p[good],q[good],fb[good];counts['in_grid']=len(p)
    good=fb<=1;p,q,fb=p[good],q[good],fb[good];counts['fb_survived']=len(p)
    gray=np.abs(samp(a,p)-samp(b,q));good=np.isfinite(gray)&(gray<=35)
    p,q,fb,gray=p[good],q[good],fb[good],gray[good];counts['photometric_survived']=len(p)
    return p,q,fb,gray,counts
def metrics(d0,d1,mask, beta,span,min_n):
    x=d0[mask];y=d1[mask]
    res=dict(n=len(x),raw_mae=None,aligned_mae=None,aligned_signed_median=None,rank_corr=None)
    if len(x)<min_n or span<=1e-8:return res
    res['raw_mae']=float(np.mean(abs(x-y))/span)
    if beta is not None:
        e=x-(beta[0]*y+beta[1]);res['aligned_mae']=float(np.mean(abs(e))/span);res['aligned_signed_median']=float(np.median(e)/span)
    if np.ptp(x)>0 and np.ptp(y)>0:res['rank_corr']=float(np.corrcoef(rankdata(x),rankdata(y))[0,1])
    return res
def test():
    x=np.arange(40,dtype=float); beta=fit(x,2*x+7)
    assert np.allclose(beta,[2,7]);assert fit(x,-x) is None
    assert np.isclose(depth_sample(np.arange(12,dtype=np.float32).reshape(3,4),np.array([[2.75,2.75]],np.float32))[0],5)
    p=np.array([[10,10],[100,100],[26,26]],np.float32)
    assert classify(p,p,[(10,10,50,50)],[(10,10,50,50)]).tolist()==[1,0,2]
    a=np.zeros((480,640),np.uint8)
    cv2.rectangle(a,(100,100),(120,120),255,-1); b=np.roll(a,3,axis=1)
    p=np.array([[100,100],[120,120]],np.float32); pp,qq,fb,gray,c=track(a,b,p)
    assert len(pp)==2 and np.allclose(qq-pp,[[3,0],[3,0]],atol=.15)
    m=metrics(x,2*x+7,np.ones(len(x),bool),fit(2*x+7,x),39,20);assert m['aligned_mae']<1e-10 and np.isclose(m['rank_corr'],1)
    print('synthetic fit/mask/stride/LK tests PASS')
def plate(path,a,b,p,q,g,i,j):
    canvas=cv2.cvtColor(a,cv2.COLOR_GRAY2BGR)
    colors=[(30,220,30),(0,180,255),(180,180,180)]
    for x,y,k in zip(p,q,g):
        t=tuple(np.round(x).astype(int));u=tuple(np.round(y).astype(int));color=colors[int(k)]
        cv2.line(canvas,t,u,color,1);cv2.circle(canvas,t,2,color,-1)
    side=cv2.cvtColor(b,cv2.COLOR_GRAY2BGR)
    panel=np.hstack([canvas,side]);cv2.putText(panel,f'Pair {i}->{j}: background green / box orange / mixed gray',(8,20),0,.5,(255,255,255),1)
    assert cv2.imwrite(str(path),panel)
def clip(c,run,d,root):
    cid=c['clip_id']; marker=d/'complete.json'
    if marker.exists():
        m=read(marker)
        assert m['source_sha']==c['sha256'] and all(sha(d/f)==v for f,v in m['hashes'].items())
        return rows(d/'pairs.csv')
    dep=root/'10H_relative_depth_cache'/cid; det=root/'10J_perception_cache'/cid; time=root/'10G_calibration_feasibility_v1'/cid
    for k in ('depth.npz',):assert sha(dep/k)==read(dep/'complete.json')['hashes'][k]
    for k in ('semantic_masks.npz','detections.csv'):assert sha(det/k)==read(det/'complete.json')['hashes'][k]
    assert sha(time/'timestamps.csv')==read(time/'complete.json')['timestamp_sha']
    with np.load(dep/'depth.npz') as z: maps=z['depth_stride4'];frames=z['source_frame']
    with np.load(det/'semantic_masks.npz') as z: masks=z['masks'];assert np.array_equal(z['source_frame'],frames)
    ts=rows(time/'timestamps.csv');assert [int(x['source_frame']) for x in ts]==frames.tolist()
    pts_time=np.array([float(x['container_pts_s']) for x in ts]);assert np.all(np.diff(pts_time)>0)
    boxes=collections.defaultdict(list)
    for row in rows(det/'detections.csv'):
        i=int(row['sample_idx']);assert int(row['source_frame'])==frames[i]
        if float(row['confidence'])>=.35:boxes[i].append(tuple(float(row[k]) for k in ('x1','y1','x2','y2')))
    source=B/'Phase10_Intake'/c['relative_path'];assert sha(source)==c['sha256']
    cap=cv2.VideoCapture(str(source));gray=[]; fs=set(frames.tolist())
    try:
        for n in range(int(frames[-1])+1):
            assert cap.grab()
            if n in fs:
                ok,im=cap.retrieve();assert ok and round(cap.get(cv2.CAP_PROP_POS_FRAMES))==n+1
                gray.append(cv2.cvtColor(cv2.resize(im,(640,480),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY))
    finally:cap.release()
    assert len(gray)==len(maps)==len(masks)==197
    features=[]; intensity=[];spans=[]
    for a,depth in zip(gray,maps):
        p=cv2.goodFeaturesToTrack(a,maxCorners=400,qualityLevel=.01,minDistance=8,blockSize=7)
        features.append(p.reshape(-1,2) if p is not None else np.empty((0,2),np.float32))
        intensity.append((float(a.mean()),float(np.mean(a>=245)),float(np.mean(a<=30))))
        lo,hi=np.percentile(depth,[5,95]);spans.append(float(hi-lo))
    result=[]; raw=[]
    for rate,step in [(2,4),(4,2),(8,1)]:
        for i in range(0,197-step,step):
            j=i+step; a,b=gray[i],gray[j]
            p,q,fb,photo,count=track(a,b,features[i]); d0=depth_sample(maps[i],p);d1=depth_sample(maps[j],q)
            good=np.isfinite(d0)&np.isfinite(d1);p,q,fb,photo,d0,d1=[v[good] for v in (p,q,fb,photo,d0,d1)]
            g=classify(p,q,boxes[i],boxes[j]); sp=split(p)
            train=(g==0)&(sp==0); testmask=(g==0)&(sp==1); actor=(g==1)
            beta=fit(d1[train],d0[train]) if testmask.sum()>=20 and spans[i]>1e-8 else None
            one=dict(clip_id=cid,cohort=run,rate=rate,i=i,j=j,source_frame_i=int(frames[i]),source_frame_j=int(frames[j]),dt_s=float(pts_time[j]-pts_time[i]),gray_mean=intensity[i][0],bright_fraction=intensity[i][1],dark_fraction=intensity[i][2],**count,depth_finite=len(p),background_fit=int(train.sum()),background_test=int(testmask.sum()),actor_proxy=int(actor.sum()),mixed=int((g==2).sum()),source_signal_span=spans[i],affine_a=float(beta[0]) if beta is not None else None,affine_b=float(beta[1]) if beta is not None else None,valid_fit=int(beta is not None))
            for name,mask,minimum in [('background',testmask,20),('actor',actor,5)]:
                one.update({name+'_'+k:v for k,v in metrics(d0,d1,mask,beta,spans[i],minimum).items()})
            result.append(one)
            xy0=np.clip(np.round(2*p+.5).astype(int),[0,0],[1279,959]);xy1=np.clip(np.round(2*q+.5).astype(int),[0,0],[1279,959])
            raw.append(np.column_stack([np.full(len(p),rate),np.full(len(p),i),np.full(len(p),j),p,q,d0,d1,fb,photo,g,sp,masks[i,xy0[:,1],xy0[:,0]],masks[j,xy1[:,1],xy1[:,0]]]).astype(np.float32))
            if rate==2 and i in (0,96,192):plate(d/f'pair_{i:03d}_{j:03d}.png',a,b,p,q,g,i,j)
    assert len(result)==343
    table(d/'pairs.csv',result)
    tmp=d/'correspondences.tmp.npz';np.savez_compressed(tmp,columns=np.array(COLS),points=np.concatenate(raw,axis=0));tmp.replace(d/'correspondences.npz')
    put(marker,dict(source_sha=c['sha256'],pairs=343,hashes={p.name:sha(p) for p in d.iterdir() if p.is_file() and p!=marker}))
    print('checkpoint',cid,len(result),'points',sum(len(x) for x in raw),'fits',sum(x['valid_fit'] for x in result),flush=True)
    return result
def median(v):
    x=[float(a) for a in v if a is not None and a!='']
    return float(np.median(x)) if x else None
def summarise(allrows,d):
    metrics_keys=['background_raw_mae','background_aligned_mae','background_rank_corr','actor_raw_mae','actor_aligned_mae','actor_rank_corr']
    def ss(rr):
        s=dict(pairs=len(rr),valid_fit=sum(int(r['valid_fit']) for r in rr),feature_count=sum(int(r['features']) for r in rr),fb_survived=sum(int(r['fb_survived']) for r in rr),photo_survived=sum(int(r['photometric_survived']) for r in rr),actual_dt_median_s=median([r['dt_s'] for r in rr]))
        # Raw vs aligned summaries restricted to same pair set (paired availability).
        for k in metrics_keys:
            chosen=[r[k] for r in rr if r[k] not in ('',None) and (not k.endswith('raw_mae') or r[k.replace('raw_mae','aligned_mae')] not in ('',None))]
            s[k+'_pairs']=len(chosen);s[k+'_median']=median(chosen)
        return s
    groups=collections.defaultdict(list)
    for r in allrows:groups[(r['cohort'],r['clip_id'],int(r['rate']))].append(r)
    per=[dict(cohort=k[0],clip_id=k[1],rate=k[2],**ss(v)) for k,v in sorted(groups.items())];table(d/'per_clip_cadence.csv',per)
    cs=[];conds=[]
    for run in RUNS:
        for rate in (2,4,8):
            rr=[r for r in allrows if r['cohort']==run and int(r['rate'])==rate]; pp=[r for r in per if r['cohort']==run and r['rate']==rate]
            cs.append(dict(cohort=run,rate=rate,clips=len(pp),pairs=len(rr),valid_fits=sum(int(r['valid_fit']) for r in rr),**{k+'_equal_clip_median':median([p[k+'_median'] for p in pp]) for k in metrics_keys},**{k+'_eligible_clips':sum(p[k+'_median'] is not None for p in pp) for k in metrics_keys}))
            for label,filter_ in [('mean_lt64',lambda r:float(r['gray_mean'])<64),('mean_64_128',lambda r:64<=float(r['gray_mean'])<128),('mean_ge128',lambda r:float(r['gray_mean'])>=128),('bright_fraction_ge2pct',lambda r:float(r['bright_fraction'])>=.02),('bright_fraction_lt2pct',lambda r:float(r['bright_fraction'])<.02)]:
                sub=[r for r in rr if filter_(r)];conds.append(dict(cohort=run,rate=rate,condition_proxy=label,**ss(sub)))
    table(d/'cohort_equal_clip_summary.csv',cs);table(d/'condition_proxy_summary.csv',conds)
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axs=plt.subplots(1,2,figsize=(10,4.8),sharey=True,constrained_layout=True)
    for ax,run in zip(axs,RUNS):
        rr=[r for r in cs if r['cohort']==run]
        for k,l in [('background_raw_mae','Background raw'),('background_aligned_mae','Background aligned'),('actor_raw_mae','Box raw'),('actor_aligned_mae','Box aligned')]:
            ax.plot([r['rate'] for r in rr],[r[k+'_equal_clip_median'] for r in rr],'-o',label=l)
        ax.set_title('Primary (24)' if run==RUNS[0] else 'Supplement (6)');ax.set_xlabel('Nominal cadence (Hz)');ax.set_xticks([2,4,8]);ax.grid(alpha=.25)
    axs[0].set_ylabel('Normalized relative-signal residual');axs[1].legend(fontsize=8);fig.suptitle('Sparse agreement; paired availability, not depth accuracy');fig.savefig(d/'relative_temporal_cadence.png',dpi=180);plt.close(fig)
    return cs
def main():
    if len(sys.argv)==2 and sys.argv[1]=='--selftest':test();return
    cv2.setNumThreads(1);d=pathlib.Path(sys.argv[1]);jid=sys.argv[2];p=read(d/'protocol.json')
    assert sha(__file__)==p['script_sha256']
    for f,h in p['frozen_files'].items():assert sha(f)==h,f
    allrows=[]
    for run in RUNS:
        for c in rows(B/run/'freeze/clip_manifest_private.csv'):
            out=d/c['clip_id'];out.mkdir(exist_ok=True);allrows.extend(clip(c,run,out,d.parent))
    assert len(allrows)==10290
    cs=summarise(allrows,d)
    put(d/'result.json',dict(status='PASS',job_id=jid,clips=30,pairs=len(allrows),cohort_summary=cs,disposition='REFERENCE_FREE_SPARSE_RELATIVE_AGREEMENT_ONLY'))
if __name__=='__main__':main()
