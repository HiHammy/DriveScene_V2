"""Phase10 lower observation cadence: fixed endpoints and frozen prior result comparisons."""
from pathlib import Path
from collections import defaultdict
import csv,gzip,fcntl,json,shutil,time
import cv2,numpy as np
import phase10_post_campaign_motion_ablation as b
import phase10_sift_followup as s
B=b.BASE; OUT=B/'Phase10_Research_LowCadence_v1'
M=b.OUT; S=s.OUT; E=b.OLD; MAN=b.C/'A_intake'/'development_manifest_private.csv'
GAPS=(1,2,4,8,16); NEW=(8,16); METHODS=('LK','ORB','SIFT'); THRS=(1.,2.,4.)
FIELDS=['clip','anchor_idx','gap','partition','corr_id','src_x_half','src_y_half','dst_x_half','dst_y_half']
def put(p,d):
    t=p.with_suffix('.tmp');t.write_text(json.dumps(d,indent=2,allow_nan=False)+'\n');t.replace(p)
def write(p,rs):
    assert rs
    with p.open('x',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)
def read(p):return b.read(p)
def main():
    lock=(OUT/'run.lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    assert not (OUT/'protocol.json').exists()
    for root in (M,S):
        rec=b.load(root/'result.json');assert rec['status']=='COMPLETE' and rec['pairs']==1752
        for n,h in rec['hashes'].items():assert b.sha(root/n)==h,(root,n)
    assert b.sha(Path(b.__file__))==b.load(M/'protocol.json')['source_sha']
    assert b.sha(Path(s.__file__))==b.load(S/'protocol.json')['source_sha']
    assert b.sha(MAN)==b.load(b.C/'A_intake'/'result.json')['manifest_sha256']
    man=read(MAN);assert len(man)==73
    prior=read(M/'motion_pair_metrics.csv')+read(S/'sift_pair_metrics.csv')
    cohort=sorted({(r['clip'],int(r['anchor_idx'])) for r in prior if int(r['anchor_idx'])>=16})
    assert len(cohort)==511,len(cohort)
    keys=set(cohort);prior=[r for r in prior if (r['clip'],int(r['anchor_idx'])) in keys]
    assert len(prior)==len(cohort)*3*3*3
    deadline=time.time()+4*3600
    put(OUT/'protocol.json',dict(status='FROZEN',source_sha=b.sha(Path(__file__)),motion_source_sha=b.sha(Path(b.__file__)),sift_source_sha=b.sha(Path(s.__file__)),prior_motion_result_sha=b.sha(M/'result.json'),prior_sift_result_sha=b.sha(S/'result.json'),manifest_sha=b.sha(MAN),clips=73,endpoint_count=len(cohort),new_pairs=2*len(cohort),gaps_at_8hz=GAPS,nominal_hz=[8,4,2,1,.5],thresholds_halfres_px=THRS,anchor_selection='All original fixed motion endpoints with index >=16; no outcome filtering; exclude first anchor for every rate.',methods=METHODS,validation='Exact decoded pixel hashes and source hashes, same actor masks and spatially disjoint LK holdout; prior results reused on identical endpoint set. Heldout support and method gate acceptance reported separately. Proxy is NOT ground-truth ego motion; long-gap LK references may be wrong or selectively sparse.',deadline_unix=deadline))
    write(OUT/'anchor_cohort.csv',[dict(clip=c,anchor_idx=i) for c,i in cohort])
    by=defaultdict(list)
    for cid,i in cohort:by[cid].append(i)
    allnew=[];start=time.monotonic()
    for ci,c in enumerate(man):
        if time.time()>deadline or (OUT/'STOP').exists():raise TimeoutError('STOP/deadline')
        assert shutil.disk_usage(OUT).free>=85*2**30
        cid=c['candidate_id'];p=E/cid;m=b.load(p/'complete.json')
        assert m['source_sha']==c['sha256']
        for n in ('frames.csv','detections.csv'):assert b.sha(p/n)==m['hashes'][n]
        source=b.INTAKE/c['relative_path'];assert b.sha(source)==m['source_sha']
        fr=read(p/'frames.csv');assert len(fr)==m['frames']
        anchors=by[cid];assert len(anchors)==7
        wanted={j for i in anchors for j in (i,i-8,i-16)}
        native={int(fr[j]['source_frame']):j for j in wanted};assert len(native)==len(wanted)
        boxes=defaultdict(list)
        for r in read(p/'detections.csv'):
            j=int(r['sample_idx'])
            if j in wanted:boxes[j].append([float(r[k]) for k in ('x1','y1','x2','y2')])
        cap=cv2.VideoCapture(str(source));assert cap.isOpened();gray={};masks={}
        try:
            for n in range(max(native)+1):
                if time.time()>deadline or (OUT/'STOP').exists():raise TimeoutError('STOP/deadline')
                assert cap.grab(),(cid,n)
                if n not in native:continue
                ok,im=cap.retrieve();j=native[n]
                assert ok and round(cap.get(cv2.CAP_PROP_POS_FRAMES))==n+1 and b.sha_im(im)==fr[j]['decoded_sha256'],(cid,j,'pixel mismatch')
                gray[j]=cv2.cvtColor(cv2.resize(im,None,fx=.5,fy=.5),cv2.COLOR_BGR2GRAY)
                masks[j]=b.bg_mask(gray[j],boxes[j])
        finally:cap.release()
        assert set(gray)==wanted
        temp=OUT/(cid+'_partial');temp.mkdir()
        rr=[]
        with gzip.open(temp/'correspondences.csv.gz','xt',newline='') as f:
            pw=csv.writer(f);pw.writerow(FIELDS)
            for i in anchors:
                for gap in NEW:
                    j=i-gap;a,z=gray[j],gray[i];pm,cm=masks[j],masks[i]
                    yy,xx=np.indices(a.shape);tiles=((xx//80+yy//80)%2)==0
                    train=np.where(tiles,pm,0).astype(np.uint8);test=np.where(~tiles,pm,0).astype(np.uint8)
                    xt,yt=b.lk(a,z,test,cm)
                    no,no90=b.stats(2*np.linalg.norm(xt-yt,axis=1))
                    def record(part,x,y):
                        pw.writerows((cid,i,gap,part,k,float(u[0]),float(u[1]),float(v[0]),float(v[1])) for k,(u,v) in enumerate(zip(x,y)))
                    record('holdout_LK',xt,yt)
                    for method,func in [('LK',b.lk),('ORB',b.orb),('SIFT',s.sift)]:
                        t=time.perf_counter();x,y=func(a,z,train,cm);match_ms=1000*(time.perf_counter()-t)
                        record('fit_'+method,x,y)
                        for th in THRS:
                            H,k,reason=b.affine(x,y,th)
                            ev=[] if H is None else 2*np.linalg.norm(xt@H[:,:2].T+H[:,2]-yt,axis=1)
                            med,p90=b.stats(ev)
                            rr.append(dict(clip=cid,group=m['group'],cluster=m['cluster'],anchor_idx=i,gap=gap,actual_dt_s=float(fr[i]['container_pts_s'])-float(fr[j]['container_pts_s']),method=method,threshold_halfres_px=th,accepted=int(reason=='accepted'),reason=reason,fit_points=len(x),inliers=k,heldout_points=len(xt),no_warp_median_px=no,median_px=med,p90_px=p90,**{f'h{u}{v}':'' if H is None else float(H[u,v]) for u in range(2) for v in range(3)},no_warp_p90_px=no90,match_ms=match_ms))
        assert len(rr)==7*2*9
        write(temp/'pair_metrics.csv',rr)
        put(temp/'complete.json',dict(clip=cid,source_sha=m['source_sha'],anchors=anchors,pairs=14,rows=len(rr),hashes={x.name:b.sha(x) for x in temp.iterdir()}))
        temp.replace(OUT/cid);allnew.extend(rr)
        put(OUT/'progress.json',dict(completed_clips=ci+1,total_clips=73,new_pairs=(ci+1)*14,elapsed_s=round(time.monotonic()-start,1)))
        if ci==0 or (ci+1)%5==0 or ci+1==73:print('clips',ci+1,'/73','new pairs',(ci+1)*14,'elapsed',round(time.monotonic()-start,1),flush=True)
    assert len(allnew)==len(cohort)*2*9
    write(OUT/'new_pair_metrics.csv',allnew)
    # Use one canonical schema for prior and new rows: SIFT prior has no no-warp p90.
    fields=list(allnew[0])
    combined=[{k:r.get(k,'') for k in fields} for r in prior+allnew]
    write(OUT/'all_matched_endpoint_metrics.csv',combined)
    lookup={(r['clip'],int(r['anchor_idx']),int(r['gap']),r['method'],float(r['threshold_halfres_px'])):r for r in combined}
    assert len(lookup)==len(cohort)*5*3*3
    summaries=[];perclip=[];group_rows=[];commonrows=[]
    def good(r):return int(r['accepted'])==1 and int(r['heldout_points'])>=15
    def mean(rs,k):return float(np.mean([float(r[k]) for r in rs])) if rs else ''
    def pct(n,d):return 100*n/d if d else ''
    for th in THRS:
        common=[(c,i) for c,i in cohort if all(good(lookup[c,i,g,m,th]) for g in GAPS for m in METHODS)]
        commonrows.extend(dict(threshold_halfres_px=th,clip=c,anchor_idx=i) for c,i in common)
        for g in GAPS:
            within=[(c,i) for c,i in cohort if all(good(lookup[c,i,g,m,th]) for m in METHODS)]
            for m in METHODS:
                rs=[lookup[c,i,g,m,th] for c,i in cohort]
                gs=[r for r in rs if good(r)]
                ws=[lookup[c,i,g,m,th] for c,i in within]
                cs=[lookup[c,i,g,m,th] for c,i in common]
                def aggregate(rlist):
                    valid=[r for r in rlist if good(r)]
                    return dict(pairs=len(rlist),accepted=sum(int(r['accepted']) for r in rlist),accepted_pct=pct(sum(int(r['accepted']) for r in rlist),len(rlist)),holdout_ge15=sum(int(r['heldout_points'])>=15 for r in rlist),accepted_with_holdout=len(valid),accepted_with_holdout_pct=pct(len(valid),len(rlist)),mean_heldout_points=mean(rlist,'heldout_points'),mean_actual_dt_s=mean(rlist,'actual_dt_s'),own_valid_mean_median_px=mean(valid,'median_px'))
                summaries.append(dict(gap=g,nominal_hz=8/g,threshold_halfres_px=th,method=m,**aggregate(rs),within_gap_common=len(ws),within_gap_common_mean_median_px=mean(ws,'median_px'),within_gap_common_no_warp_px=mean(ws,'no_warp_median_px'),all_rates_common=len(cs),all_rates_common_clips=len({r['clip'] for r in cs}),all_rates_common_mean_median_px=mean(cs,'median_px'),all_rates_common_mean_p90_px=mean(cs,'p90_px'),all_rates_common_no_warp_px=mean(cs,'no_warp_median_px')))
                for c in by:
                    cr=[r for r in rs if r['clip']==c]
                    perclip.append(dict(clip=c,group=cr[0]['group'],cluster=cr[0]['cluster'],gap=g,nominal_hz=8/g,threshold_halfres_px=th,method=m,**aggregate(cr)))
                for group in sorted({r['group'] for r in rs}):
                    gr=[r for r in rs if r['group']==group]
                    group_rows.append(dict(group=group,gap=g,nominal_hz=8/g,threshold_halfres_px=th,method=m,**aggregate(gr)))
    write(OUT/'summary.csv',summaries);write(OUT/'per_clip_summary.csv',perclip);write(OUT/'per_group_summary.csv',group_rows)
    if commonrows:write(OUT/'all_rates_common_anchors.csv',commonrows)
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    sel=[r for r in summaries if r['threshold_halfres_px']==2.]
    fig,ax=plt.subplots(1,3,figsize=(15,4.7),constrained_layout=True)
    for m in METHODS:
        rs=[r for r in sel if r['method']==m];x=[r['nominal_hz'] for r in rs]
        ax[0].plot(x,[r['accepted_pct'] for r in rs],'o-',label=m)
        ax[1].plot(x,[r['accepted_with_holdout_pct'] for r in rs],'o-',label=m)
        ax[2].plot(x,[float(r['all_rates_common_mean_median_px']) if r['all_rates_common_mean_median_px']!='' else np.nan for r in rs],'o-',label=m)
    for a,t,y in zip(ax,['Gate acceptance','Gate + >=15 held-out matches','Same accepted anchors at every rate'],['Accepted (%)','Evaluable (%)','Mean pair median residual (full-res px)']):
        a.set(xscale='log',title=t,xlabel='Nominal motion measurement rate (Hz)',ylabel=y);a.set_xticks([.5,1,2,4,8],labels=['0.5','1','2','4','8']);a.invert_xaxis();a.grid(alpha=.25);a.legend()
    ax[0].set_ylim(0,100);ax[1].set_ylim(0,100)
    fig.suptitle(f'Phase 10 low-cadence stress test | 511 endpoints | common all-rate subset n={sel[0]["all_rates_common"]} | LK proxy, not metric pose')
    fig.savefig(OUT/'cadence_acceptance_residual.png',dpi=200);plt.close(fig)
    for c in by:
        q=OUT/c;rec=b.load(q/'complete.json')
        for n,h in rec['hashes'].items():assert b.sha(q/n)==h
    files=['protocol.json','anchor_cohort.csv','new_pair_metrics.csv','all_matched_endpoint_metrics.csv','summary.csv','per_clip_summary.csv','per_group_summary.csv','cadence_acceptance_residual.png']
    if commonrows:files.append('all_rates_common_anchors.csv')
    rec=dict(status='COMPLETE',clips=73,endpoints=511,new_pairs=1022,new_rows=len(allnew),combined_rows=len(combined),hashes={n:b.sha(OUT/n) for n in files},limitations='73 development clips; long-gap LK proxy may fail or be misassociated; acceptance is not accuracy; no ground truth or safety claim.')
    put(OUT/'result.json',rec)
    log=Path('/home/michael/DriveScene-phase10/docs/V2/phase10_project_log.md')
    tag='## Post-campaign 1 Hz / 0.5 Hz motion stress test'
    assert tag not in log.read_text()
    lines=[tag,'','Completed frozen 73-clip, 511 matched endpoint comparison (1022 new direct pairs; LK, ORB, SIFT, RANSAC thresholds 1/2/4 half-res pixels). Existing 8/4/2 Hz rows reused for identical anchors. Results, raw correspondences per clip, hashes, and PNG: '+str(OUT)+'.','','2-pixel threshold (rate, method, accepted %, evaluable %, all-rate matched residual px):','']
    lines.extend(f"- {r['nominal_hz']:g} Hz {r['method']}: {r['accepted_pct']:.1f}%, {r['accepted_with_holdout_pct']:.1f}%, {r['all_rates_common_mean_median_px']} px (common n={r['all_rates_common']})" for r in sel)
    lines+=['','Interpretation limited to image-space LK correspondence proxy, not ground-truth camera motion. Long-gap reference support and survivor bias must be reported; no promotion or safety claim.','']
    with log.open('a') as f:f.write('\n\n'+'\n'.join(lines)+'\n')
    print('COMPLETE',json.dumps({k:v for k,v in rec.items() if k!='hashes'}),flush=True)
    for r in sel:print(json.dumps(r),flush=True)
if __name__=='__main__':
    try:main()
    except Exception as e:put(OUT/'blocked.json',dict(status='BLOCKED_REQUIRES_DIAGNOSIS',error=repr(e)));raise
