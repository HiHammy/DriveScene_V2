"""SIFT follow-up using exactly the 1752 frozen Phase10 motion pairs and original LK heldout reference."""
from pathlib import Path
import csv,gzip,hashlib,json,time,fcntl,shutil
from collections import defaultdict
from itertools import groupby
import cv2,numpy as np
import phase10_post_campaign_motion_ablation as b
B=b.BASE;OLD=b.OUT;OUT=B/'Phase10_Research_SIFT_v1'
C=b.C;E=b.OLD
def sha(p):return b.sha(p)
def put(p,d):
    t=p.with_suffix('.tmp');t.write_text(json.dumps(d,indent=2,allow_nan=False)+'\n');t.replace(p)
def write(p,rs):
    assert rs
    with p.open('x',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)
def read(p):
    with p.open(newline='',encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def sift(a,bimg,source,target):
    op=cv2.SIFT_create(nfeatures=1000)
    ka,da=op.detectAndCompute(a,source);kb,db=op.detectAndCompute(bimg,target)
    if da is None or db is None or min(len(da),len(db))<2:return b.empt(),b.empt()
    bf=cv2.BFMatcher(cv2.NORM_L2)
    def good(x,y):
        return {m.queryIdx:m.trainIdx for pair in bf.knnMatch(x,y,k=2) if len(pair)==2 for m,n in [pair] if m.distance<.75*n.distance}
    f=good(da,db);r=good(db,da);pairs=[(i,j) for i,j in sorted(f.items()) if r.get(j)==i]
    if not pairs:return b.empt(),b.empt()
    return np.asarray([ka[i].pt for i,j in pairs],np.float32),np.asarray([kb[j].pt for i,j in pairs],np.float32)
def main():
    lock=(OUT/'run.lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    result=b.load(OLD/'result.json');assert result['status']=='COMPLETE' and result['pairs']==1752
    for f in ('motion_pair_metrics.csv','correspondences.csv.gz','protocol.json'):assert sha(OLD/f)==result['hashes'][f]
    assert sha(Path(b.__file__))==b.load(OLD/'protocol.json')['source_sha']
    assert hasattr(cv2,'SIFT_create')
    rng=np.random.default_rng(42);im=rng.integers(0,256,(320,480),dtype=np.uint8)
    mv=cv2.warpAffine(im,np.float32([[1,0,4],[0,1,-3]]),(480,320))
    x,y=sift(im,mv,np.full(im.shape,255,np.uint8),np.full(im.shape,255,np.uint8))
    H,k,r=b.affine(x,y,2.)
    assert r=='accepted' and np.linalg.norm(H[:,2]-[4,-3])<.3
    assert not (OUT/'protocol.json').exists()
    deadline=time.time()+2*3600
    put(OUT/'protocol.json',dict(status='FROZEN',source_sha=sha(Path(__file__)),prior_motion_source_sha=sha(Path(b.__file__)),input_result_sha=sha(OLD/'result.json'),pairs=1752,method='OpenCV SIFT max1000, mutual L2 ratio .75, identical actor exclusion / source 80px checker fit cells',ransac_halfres_px=[1,2,4],evaluation='Exact previously retained spatially disjoint LK holdout correspondences; same pairs and masks, proxy may favor LK; compare all three at common matched support and report acceptance separately',limits='Development clips only; no truth pose, no metric or safety claim, no promotion; no downloads.',deadline_unix=deadline))
    prior=read(OLD/'motion_pair_metrics.csv');by=defaultdict(list)
    for q in prior:by[q['clip']].append(q)
    man=read(C/'A_intake'/'development_manifest_private.csv');assert len(man)==73
    assert sha(C/'A_intake'/'development_manifest_private.csv')==b.load(C/'A_intake'/'result.json')['manifest_sha256']
    expected=[r['candidate_id'] for r in man];done=[];results=[]
    start=time.monotonic()
    with gzip.open(OLD/'correspondences.csv.gz','rt',newline='') as f:
        groups=groupby(csv.DictReader(f),key=lambda r:r['clip'])
        for ci,c in enumerate(man):
            cid=c['candidate_id'];assert shutil.disk_usage(OUT).free>=85*2**30
            g,items=next(groups);assert g==cid
            held=defaultdict(list)
            for q in items:
                if q['partition']=='holdout_LK':held[int(q['anchor_idx']),int(q['gap'])].append([float(q[k]) for k in ('src_x_half','src_y_half','dst_x_half','dst_y_half')])
            q0=by[cid];assert len(q0)==24*6
            keys=sorted({(int(r['anchor_idx']),int(r['gap'])) for r in q0});assert len(keys)==24
            known={(int(r['anchor_idx']),int(r['gap']),r['method'],float(r['threshold_halfres_px'])):r for r in q0}
            p=E/cid;m=b.load(p/'complete.json')
            for n in ('frames.csv','detections.csv'):assert sha(p/n)==m['hashes'][n]
            fr=read(p/'frames.csv');wanted={j for i,gap in keys for j in (i,i-gap)}
            native={int(fr[j]['source_frame']):j for j in wanted}
            boxes=defaultdict(list)
            for r in read(p/'detections.csv'):
                j=int(r['sample_idx'])
                if j in wanted:boxes[j].append([float(r[k]) for k in ('x1','y1','x2','y2')])
            source=B/'Phase10_Intake'/c['relative_path'];assert sha(source)==m['source_sha']
            cap=cv2.VideoCapture(str(source));assert cap.isOpened();gray={};masks={}
            try:
                for n in range(max(native)+1):
                    if time.time()>deadline or (OUT/'STOP').exists():raise TimeoutError('STOP/deadline')
                    assert cap.grab()
                    if n not in native:continue
                    ok,im=cap.retrieve();j=native[n]
                    assert ok and round(cap.get(cv2.CAP_PROP_POS_FRAMES))==n+1 and b.sha_im(im)==fr[j]['decoded_sha256']
                    gray[j]=cv2.cvtColor(cv2.resize(im,None,fx=.5,fy=.5),cv2.COLOR_BGR2GRAY)
                    masks[j]=b.bg_mask(gray[j],boxes[j])
            finally:cap.release()
            assert set(gray)==wanted
            tmp=OUT/(cid+'_partial');tmp.mkdir();rr=[]
            with gzip.open(tmp/'sift_correspondences.csv.gz','xt',newline='') as sf:
                w=csv.writer(sf);w.writerow(['anchor_idx','gap','src_x_half','src_y_half','dst_x_half','dst_y_half'])
                for i,gap in keys:
                    j=i-gap;a,z=gray[j],gray[i];pm,cm=masks[j],masks[i]
                    yy,xx=np.indices(a.shape);tiles=((xx//80+yy//80)%2)==0
                    train=np.where(tiles,pm,0).astype(np.uint8)
                    x,y=sift(a,z,train,cm)
                    w.writerows((i,gap,float(u[0]),float(u[1]),float(v[0]),float(v[1])) for u,v in zip(x,y))
                    ht=np.asarray(held[i,gap],np.float32).reshape(-1,4);xt,yt=ht[:,:2],ht[:,2:]
                    row0=known[i,gap,'LK',2.]
                    assert len(xt)==int(row0['heldout_points'])
                    no,_=b.stats(2*np.linalg.norm(xt-yt,axis=1))
                    if len(xt):assert abs(float(row0['no_warp_median_px'])-no)<1e-6
                    for th in (1.,2.,4.):
                        H,k,reason=b.affine(x,y,th);ev=[] if H is None else 2*np.linalg.norm(xt@H[:,:2].T+H[:,2]-yt,axis=1)
                        md,p90=b.stats(ev)
                        rr.append(dict(clip=cid,group=m['group'],cluster=m['cluster'],anchor_idx=i,gap=gap,actual_dt_s=row0['actual_dt_s'],method='SIFT',threshold_halfres_px=th,accepted=int(reason=='accepted'),reason=reason,fit_points=len(x),inliers=k,heldout_points=len(xt),no_warp_median_px=no,median_px=md,p90_px=p90,**{f'h{u}{v}':'' if H is None else float(H[u,v]) for u in range(2) for v in range(3)}))
            assert len(rr)==72;write(tmp/'sift_pair_metrics.csv',rr)
            put(tmp/'complete.json',dict(clip=cid,pairs=24,rows=len(rr),hashes={p.name:sha(p) for p in tmp.iterdir()}))
            tmp.replace(OUT/cid);done.append(cid);results.extend(rr)
            put(OUT/'progress.json',dict(completed_clips=len(done),total_clips=73,pairs=len(done)*24,elapsed_s=time.monotonic()-start))
            print('completed',len(done),'/73',cid,flush=True)
        assert next(groups,None) is None
    assert len(results)==1752*3
    allr=list(prior)+results
    summary=[];methods=('LK','ORB','SIFT')
    for gap in (1,2,4):
        for th in (1.,2.,4.):
            r=[q for q in allr if int(q['gap'])==gap and float(q['threshold_halfres_px'])==th]
            maps={m:{(q['clip'],int(q['anchor_idx'])):q for q in r if q['method']==m} for m in methods}
            assert all(len(v)==584 for v in maps.values())
            keys=[k for k in maps['LK'] if all(int(maps[m][k]['accepted']) and int(maps[m][k]['heldout_points'])>=15 for m in methods)]
            for m in methods:
                rr=[maps[m][k] for k in keys]
                summary.append(dict(gap=gap,threshold_halfres_px=th,method=m,pairs=584,accepted=sum(int(q['accepted']) for q in maps[m].values()),common_three_pairs=len(keys),common_mean_pair_median_px=float(np.mean([float(q['median_px']) for q in rr])) if rr else '',common_no_warp_median_px=float(np.mean([float(q['no_warp_median_px']) for q in rr])) if rr else ''))
    write(OUT/'summary.csv',summary);write(OUT/'sift_pair_metrics.csv',results)
    put(OUT/'result.json',dict(status='COMPLETE',clips=73,pairs=1752,rows=len(results),hashes={n:sha(OUT/n) for n in ('summary.csv','sift_pair_metrics.csv','protocol.json')}))
    print('COMPLETE',len(results),'SIFT configuration rows',flush=True)
if __name__=='__main__':
    try:main()
    except Exception as e:put(OUT/'blocked.json',dict(status='BLOCKED_REQUIRES_DIAGNOSIS',error=repr(e)));raise
