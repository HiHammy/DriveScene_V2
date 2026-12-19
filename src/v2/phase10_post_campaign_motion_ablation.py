"""Phase10 expanded motion and blind frame inventory. Private local source only."""
import csv,gzip,hashlib,json,sys,time
from pathlib import Path
from collections import defaultdict
import cv2,numpy as np
BASE=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase10_Footage')
C=BASE/'Phase10_Campaign_20261218_1045'
OLD=C/'E_tesla_repair_v2'
OUT=BASE/'Phase10_Research_Motion_v1'
INTAKE=BASE/'Phase10_Intake'
METHODS=('LK','ORB')
THRS=(1.,2.,4.)
GAPS=(1,2,4)
cv2.setNumThreads(1)
cv2.setRNGSeed(42)
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    return h.hexdigest()
def sha_im(im):return hashlib.sha256(im.tobytes()).hexdigest()
def load(p):return json.loads(p.read_text())
def put(n,d):
    p=OUT/n;t=p.with_suffix('.tmp');t.write_text(json.dumps(d,indent=2,allow_nan=False)+'\n');t.replace(p)
def read(p):
    with p.open(newline='',encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def write(n,rs):
    if not rs:return
    with (OUT/n).open('x',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)
def empt():return np.empty((0,2),np.float32)
def bg_mask(gray,boxes):
    m=np.full(gray.shape,255,np.uint8)
    for b in boxes:
        x1,y1,x2,y2=np.asarray(b)*.5
        cv2.rectangle(m,(int(x1)-5,int(y1)-5),(int(x2)+5,int(y2)+5),0,-1)
    return m
def lk(a,b,source,target):
    p=cv2.goodFeaturesToTrack(a,maxCorners=600,qualityLevel=.015,minDistance=6,mask=source)
    if p is None:return empt(),empt()
    q,ok,_=cv2.calcOpticalFlowPyrLK(a,b,p,None)
    if q is None:return empt(),empt()
    back,ok2,_=cv2.calcOpticalFlowPyrLK(b,a,q,None)
    if back is None:return empt(),empt()
    x=p.reshape(-1,2);y=q.reshape(-1,2);h,w=b.shape
    inside=(y[:,0]>=0)&(y[:,0]<w)&(y[:,1]>=0)&(y[:,1]<h)
    j=np.where(inside)[0];safe=np.zeros(len(y),bool);safe[j]=target[y[j,1].astype(int),y[j,0].astype(int)]>0
    keep=(ok.ravel()>0)&(ok2.ravel()>0)&inside&safe&(np.linalg.norm(x-back.reshape(-1,2),axis=1)<=1.5)
    return np.ascontiguousarray(x[keep]),np.ascontiguousarray(y[keep])
def orb(a,b,source,target):
    op=cv2.ORB_create(nfeatures=1000)
    ka,da=op.detectAndCompute(a,source);kb,db=op.detectAndCompute(b,target)
    if da is None or db is None or min(len(da),len(db))<2:return empt(),empt()
    bf=cv2.BFMatcher(cv2.NORM_HAMMING)
    def good(x,y):
        return {m.queryIdx:m.trainIdx for pair in bf.knnMatch(x,y,k=2) if len(pair)==2 for m,n in [pair] if m.distance<.75*n.distance}
    f=good(da,db);r=good(db,da);pairs=[(i,j) for i,j in sorted(f.items()) if r.get(j)==i]
    if not pairs:return empt(),empt()
    return np.asarray([ka[i].pt for i,j in pairs],np.float32),np.asarray([kb[j].pt for i,j in pairs],np.float32)
def affine(a,b,thr):
    n=len(a)
    if n<15:return None,0,'few_correspondences'
    cv2.setRNGSeed(42)
    H,ii=cv2.estimateAffinePartial2D(np.ascontiguousarray(a),np.ascontiguousarray(b),method=cv2.RANSAC,ransacReprojThreshold=thr,maxIters=2000,confidence=.99,refineIters=10)
    if H is None or ii is None:return None,0,'ransac_failed'
    k=int(ii.sum());scale=np.linalg.norm(H[:,0]);ang=np.degrees(np.arctan2(H[1,0],H[0,0]))
    if k<15 or k/n<.5 or not .8<=scale<=1.25 or abs(ang)>15:return H,k,'quality_gate'
    return H,k,'accepted'
def stats(e):
    return (float(np.median(e)),float(np.percentile(e,90))) if len(e) else ('','')
def main():
    receipt=load(OLD/'receipt.json');assert receipt['completed_clips']==73 and sha(OLD/'result.json')==receipt['result_sha']
    man=C/'A_intake'/'development_manifest_private.csv';assert sha(man)==load(C/'A_intake'/'result.json')['manifest_sha256']
    manifest=read(man);assert len(manifest)==73
    rng=np.random.default_rng(42);a=rng.uniform(10,160,(100,2)).astype(np.float32);b=a+np.array([4,-3],np.float32)
    H,k,r=affine(a,b,1.);assert r=='accepted' and np.max(np.abs(H-np.array([[1,0,4],[0,1,-3]])))<1e-4
    protocol=dict(status='FROZEN',source_sha=sha(Path(__file__)),manifest_sha=sha(man),episode_receipt_sha=sha(OLD/'receipt.json'),methods=list(METHODS),thresholds_halfres_px=THRS,gaps_at_8hz=GAPS,anchors='8 equally spaced rounded 2Hz endpoint positions per clip, excluding first 4 samples; fixed prior to motion results',annotations='5 evenly stratified cached raw frames per clip (10/30/50/70/90% of sampled index span), pixel SHA verified, blank annotation files only',spatial_fit='source 80px checkerboard fit cells, actor-box exclusion with frozen 5px half-res padding; ORB 1000 features reciprocal ratio .75; LK GFTT and forward/back 1.5px',evaluation='disjoint checkerboard source cells; held-out bidirectional LK correspondences common across methods; same masks and endpoint; biased image-correspondence proxy, not calibrated pose or ground truth',gate='same scale rotation min15 inliers and >=.5 inlier ratio; compare RANSAC thresholds 1/2/4 half-res px; no-warp proxy baseline',limits='development clips, correlated provisional chronology groups; no model promotion, metric pose, true motion or supervised accuracy claim. Local private raw images only.')
    assert not (OUT/'protocol.json').exists()
    put('protocol.json',protocol)
    blind=OUT/'annotation_blind'/'frames';blind.mkdir(parents=True,exist_ok=False)
    rows=[];keys=[];blindrows=[];pair_count=0;start=time.monotonic()
    fields=['clip','anchor_idx','gap','partition','corr_id','src_x_half','src_y_half','dst_x_half','dst_y_half']
    with gzip.open(OUT/'correspondences.csv.gz','xt',newline='') as pf:
        pw=csv.writer(pf);pw.writerow(fields)
        for ix,c in enumerate(manifest):
            p=OLD/c['candidate_id'];m=load(p/'complete.json');cid=p.name;assert m['source_sha']==c['sha256']
            for n in ('frames.csv','detections.csv'):assert sha(p/n)==m['hashes'][n]
            source=INTAKE/c['relative_path'];assert sha(source)==m['source_sha']
            fr=read(p/'frames.csv');N=len(fr);assert N==m['frames']
            ends=np.arange(4,N,4);assert len(ends)>=8
            anchors=sorted(set(int(ends[round(x)]) for x in np.linspace(0,len(ends)-1,8)))
            annotated=sorted(set(round((N-1)*u) for u in (.1,.3,.5,.7,.9)));assert len(annotated)==5
            wanted=set(annotated)|{j for i in anchors for j in [i]+[i-g for g in GAPS]}
            native={int(fr[j]['source_frame']):j for j in wanted};assert len(native)==len(wanted)
            boxes=defaultdict(list)
            for r in read(p/'detections.csv'):
                j=int(r['sample_idx'])
                if j in wanted:boxes[j].append([float(r[k]) for k in ('x1','y1','x2','y2')])
            cap=cv2.VideoCapture(str(source));assert cap.isOpened();gray={};masks={}
            try:
                for n in range(max(native)+1):
                    assert cap.grab(),(cid,n,'decode failed')
                    if n not in native:continue
                    ok,im=cap.retrieve();j=native[n]
                    assert ok and round(cap.get(cv2.CAP_PROP_POS_FRAMES))==n+1
                    assert sha_im(im)==fr[j]['decoded_sha256'],(cid,j,'pixel mismatch')
                    gray[j]=cv2.cvtColor(cv2.resize(im,None,fx=.5,fy=.5),cv2.COLOR_BGR2GRAY)
                    masks[j]=bg_mask(gray[j],boxes[j])
                    if j in annotated:
                        aid=hashlib.sha256(('phase10-blind-v1:'+cid+':'+str(j)).encode()).hexdigest()[:16]
                        name=aid+'.png';dest=blind/name
                        assert not dest.exists() and cv2.imwrite(str(dest),im,[cv2.IMWRITE_PNG_COMPRESSION,1])
                        assert sha_im(cv2.imread(str(dest)))==fr[j]['decoded_sha256']
                        keys.append(dict(image_id=aid,clip=cid,group=m['group'],cluster=m['cluster'],sample_idx=j,source_frame=n,container_pts_s=fr[j]['container_pts_s'],pixel_sha=fr[j]['decoded_sha256'],png_sha=sha(dest)))
                        blindrows.append(dict(image_id=aid,file='frames/'+name,annotation_status='UNLABELED'))
            finally:cap.release()
            assert set(gray)==wanted
            for i in anchors:
                for gap in GAPS:
                    j=i-gap;a,b=gray[j],gray[i];pm,cm=masks[j],masks[i]
                    yy,xx=np.indices(a.shape);tiles=((xx//80+yy//80)%2)==0
                    train=np.where(tiles,pm,0).astype(np.uint8);test=np.where(~tiles,pm,0).astype(np.uint8)
                    xt,yt=lk(a,b,test,cm);xk,yk=lk(a,b,train,cm);xo,yo=orb(a,b,train,cm)
                    pair_count+=1
                    for part,x,y in [('holdout_LK',xt,yt),('fit_LK',xk,yk),('fit_ORB',xo,yo)]:
                        pw.writerows((cid,i,gap,part,z,float(u[0]),float(u[1]),float(v[0]),float(v[1])) for z,(u,v) in enumerate(zip(x,y)))
                    no,noop90=stats(2*np.linalg.norm(xt-yt,axis=1))
                    for method,x,y in [('LK',xk,yk),('ORB',xo,yo)]:
                        for thr in THRS:
                            H,k,reason=affine(x,y,thr)
                            ev=[] if H is None else 2*np.linalg.norm(xt@H[:,:2].T+H[:,2]-yt,axis=1)
                            med,p90=stats(ev)
                            rows.append(dict(clip=cid,group=m['group'],cluster=m['cluster'],anchor_idx=i,gap=gap,actual_dt_s=float(fr[i]['container_pts_s'])-float(fr[j]['container_pts_s']),method=method,threshold_halfres_px=thr,accepted=int(reason=='accepted'),reason=reason,fit_points=len(x),inliers=k,heldout_points=len(xt),no_warp_median_px=no,no_warp_p90_px=noop90,median_px=med,p90_px=p90,**{f'h{u}{v}':'' if H is None else float(H[u,v]) for u in range(2) for v in range(3)}))
            put('progress.json',dict(completed_clips=ix+1,total_clips=73,pairs=pair_count,blind_frames=len(keys),elapsed_s=round(time.monotonic()-start,1)))
            if ix==0 or (ix+1)%5==0 or ix+1==73:print('clips',ix+1,'/73','pairs',pair_count,'blind_frames',len(keys),flush=True)
    assert len(keys)==365 and len(rows)==pair_count*6
    write('motion_pair_metrics.csv',rows);write('annotation_private_key.csv',keys)
    write('annotation_blind/manifest.csv',sorted(blindrows,key=lambda q:q['image_id']))
    summary=[]
    for gap in GAPS:
        for thr in THRS:
            a=[r for r in rows if r['gap']==gap and r['threshold_halfres_px']==thr]
            maps={method:{(r['clip'],r['anchor_idx']):r for r in a if r['method']==method} for method in METHODS}
            paired=[k for k in maps['LK'] if all(maps[method][k]['accepted'] and maps[method][k]['heldout_points']>=15 for method in METHODS)]
            for method in METHODS:
                rr=list(maps[method].values());selected=[maps[method][k] for k in paired]
                summary.append(dict(gap=gap,threshold_halfres_px=thr,method=method,pairs=len(rr),accepted=sum(r['accepted'] for r in rr),common_accepted_heldout_pairs=len(paired),common_clips=len({r['clip'] for r in selected}),common_mean_pair_median_px=float(np.mean([r['median_px'] for r in selected])) if selected else '',common_mean_pair_no_warp_median_px=float(np.mean([r['no_warp_median_px'] for r in selected])) if selected else ''))
    write('summary.csv',summary)
    (OUT/'annotation_blind'/'README.txt').write_text('Raw frames for independent human annotation only. Label visible road-user boxes/classes and lane markings as a separate task. Do not inspect model overlays or the private source key. Unlabeled frames are not ground truth. Retain ambiguous and occluded cases.\n')
    files=['protocol.json','motion_pair_metrics.csv','correspondences.csv.gz','annotation_private_key.csv','annotation_blind/manifest.csv','summary.csv']
    put('result.json',dict(status='COMPLETE',clips=73,pairs=pair_count,variant_rows=len(rows),unlabeled_blind_frames=len(keys),hashes={n:sha(OUT/n) for n in files},limits=protocol['limits']))
    print('COMPLETE',pair_count,'pairs',len(keys),'blind unlabeled frames',flush=True)
if __name__=='__main__':main()
