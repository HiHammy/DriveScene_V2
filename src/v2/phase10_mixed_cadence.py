"""Mixed observation cadence replay using frozen detections and 8 Hz motion transforms."""
import csv,fcntl,json,shutil,time
from pathlib import Path
from collections import defaultdict
import numpy as np
import phase10_kalman_diagnostic as k
from drivescene_tracker import image_box,image_z
from drivescene_tracker_iteration2_expanded import Iteration2Tracker
from phase4_diagnostic_metrics import assign,iou
B=k.BASE;OUT=B/'Phase10_Research_MixedCadence_v1'; E=k.OLD; K=k.OUT
MAN=k.C/'A_intake'/'development_manifest_private.csv'
# Same 8 Hz state prediction for all arms. M8 has cached motion masks derived from dense detections.
ARMS=[(g,m,2.) for g in (1,4,8,16) for m in (0,8)]+[(16,m,2.25) for m in (0,8)]
def name(g,m,age):return f'D{8/g:g}_M{m}_age{age:g}'
def pred_only(tr,ts):
    dt=ts-tr.lasttime;assert 0<dt<=2.;tr.lasttime=ts
    tr.tracks=[t for t in tr.tracks if ts-t.last<=tr.max_age+1e-8]
    for t in tr.tracks:
        t.image.predict(dt)
        if t.metric is not None:t.metric.predict(dt)
    # Intentionally do NOT call step([]) or reset streaks: there was no measurement.
def box(r):return k.box(r)
def stats(rs):
    vals=[float(r['residual_px']) for r in rs if r['residual_px']!='']
    return dict(references=len(rs),matched=len(vals),agreement_pct=100*len(vals)/len(rs) if rs else '',mean_center_px=float(np.mean(vals)) if vals else '',median_center_px=float(np.median(vals)) if vals else '')
def main():
    k.synthetic()
    lock=(OUT/'run.lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    assert not (OUT/'protocol.json').exists()
    rec=k.load(K/'result.json');assert rec['status']=='COMPLETE' and rec['clips']==73 and k.sha(K/'summary.csv')==rec['summary_sha']
    prot=k.load(E/'protocol.json');assert k.sha(MAN)==prot['manifest_sha']
    for n in ('drivescene_tracker.py','drivescene_tracker_iteration2_expanded.py','phase4_diagnostic_metrics.py','run_phase4_iteration3_final_holdout.py'):
        p=k.R/'src/v2'/n;assert k.sha(p)==prot['inputs'][str(p)]
    assert k.sha(Path(k.__file__))==k.load(K/'protocol.json')['source_sha']
    man=k.read(MAN);assert len(man)==73
    deadline=time.time()+3*3600
    k.put(OUT/'protocol.json',dict(status='FROZEN',source_sha=k.sha(Path(__file__)),kalman_result_sha=k.sha(K/'result.json'),manifest_sha=k.sha(MAN),arms=[dict(name=name(*a),detector_hz=8/a[0],motion_hz=a[1],prediction_hz=8,max_age_s=a[2]) for a in ARMS],method='Same 8 Hz timestamps and Kalman prediction in all arms; measurement correction at indices divisible by stride; skip without resetting confirmation streak; genuine empty observations handled by original step. Fixed 2s expiry, separate 2.25s sensitivity at .5 Hz. D8 track associations replay exactly. Reference is same high confidence (>=.4) dense cached detections, class compatible max-cardinality IoU>=.5 assignment to confirmed posterior/coasting boxes. Common unseen detector frames i%4 !=0 for sparse arms, and shared measured endpoints i%16==0. Report coverage separately from common supported center errors; no identity or true accuracy claims.',limits='M8 masks used frozen dense detections: optimistic oracle-mask replay, not proof of compute savings. Full detector streams are proxy targets (not labels). No runtime improvement or deployment claim.',deadline_unix=deadline))
    allrows=[];allpair=[];start=time.monotonic()
    for ci,c in enumerate(man):
        assert time.time()<deadline and not (OUT/'STOP').exists()
        assert shutil.disk_usage(OUT).free>=85*2**30
        cid=c['candidate_id'];p=E/cid;meta=k.load(p/'complete.json');assert meta['source_sha']==c['sha256']
        for n in ('frames.csv','detections.csv','appearance.npy','tracks.csv'):assert k.sha(p/n)==meta['hashes'][n]
        q=K/cid;km=k.load(q/'complete.json');assert k.sha(q/'motion.csv')==km['hashes']['motion.csv']
        fr=k.read(p/'frames.csv');mrows=k.read(q/'motion.csv');N=len(fr)
        tt=np.array([float(r['container_pts_s']) for r in fr]);tt-=tt[0]
        assert N==len(mrows)==meta['frames'] and np.all(np.diff(tt)>0)
        emb=np.load(p/'appearance.npy',allow_pickle=False);dets=[[] for _ in fr]
        for r in k.read(p/'detections.csv'):
            i=int(r['sample_idx']);j=int(r['detection_id']);assert j==len(dets[i])
            dets[i].append(dict(id=j,class_id=int(r['class_id']),confidence=float(r['confidence']),box=box(r),key=(i,j),embedding=emb[int(r['embedding_index'])],metric=None,R=None,depth=0.,sigma=0.))
        assert all(len(dets[i])==int(fr[i]['det_count']) for i in range(N))
        expected=defaultdict(set)
        for r in k.read(p/'tracks.csv'):expected[r['variant'],int(r['sample_idx'])].add((int(r['track_id']),int(r['detection_id'])))
        tracks={name(*a):Iteration2Tracker('appearance') for a in ARMS}
        for g,m,age in ARMS:tracks[name(g,m,age)].max_age=age
        per=[];pairs=[];frame_rows=[];track_rows=[];clockrows=[]
        for i,(r,obs) in enumerate(zip(mrows,dets)):
            assert int(r['sample_idx'])==i and abs(float(r['container_pts_s'])-float(fr[i]['container_pts_s']))<1e-8
            H=np.array([[float(r[f'h{a}{b}']) for b in range(3)] for a in range(2)])
            refs=[d for d in obs if d['confidence']>=.4]
            vals={}
            for g,m,age in ARMS:
                a=name(g,m,age);tr=tracks[a];tr.samples=[]
                if m==8 and int(r['accepted']):
                    for tk in tr.tracks:k.warp(tk.image,H,float(r['residual_px']))
                measured=i%g==0
                before=len(tr.tracks)
                if measured:
                    out,_,_=tr.step(obs,tt[i])
                    if g==1:
                        got={(tk.id,obs[j]['id']) for tk,j,_ in out}
                        assert got==expected[f'D8_M{m}',i],(cid,i,a,'dense replay mismatch')
                else:pred_only(tr,tt[i])
                pp=[dict(id=tk.id,class_id=tk.cls,box=image_box(tk.image.x[:4]),age_s=float(tt[i]-tk.last)) for tk in tr.tracks if tk.confirmed]
                matches=assign(refs,pp,thr=.5);lookup={l:j for l,j in matches}
                frame_rows.append(dict(clip=cid,group=meta['group'],arm=a,sample_idx=i,time_s=tt[i],measurement=int(measured),references=len(refs),predictions=len(pp),matches=len(matches),unmatched_predictions=len(pp)-len(matches)))
                for z in pp:
                    track_rows.append(dict(arm=a,sample_idx=i,track_id=z['id'],class_id=z['class_id'],age_s=z['age_s'],measurement=int(measured),**dict(zip(('x1','y1','x2','y2'),map(float,z['box'])))))
                for l,d in enumerate(refs):
                    z=pp[lookup[l]] if l in lookup else None
                    per.append(dict(clip=cid,group=meta['group'],arm=a,sample_idx=i,reference_det=d['id'],measurement=int(measured),track_id=z['id'] if z else '',track_age_s=z['age_s'] if z else '',iou=iou(d['box'],z['box']) if z else '',residual_px=float(np.linalg.norm(image_z(d['box'])[:2]-image_z(z['box'])[:2])) if z else ''))
        tmp=OUT/(cid+'_partial');tmp.mkdir()
        k.write(tmp/'reference_agreement.csv',per,fieldnames=['clip','group','arm','sample_idx','reference_det','measurement','track_id','track_age_s','iou','residual_px'])
        k.write(tmp/'frame_metrics.csv',frame_rows);k.write(tmp/'tracks.csv',track_rows,fieldnames=['arm','sample_idx','track_id','class_id','age_s','measurement','x1','y1','x2','y2'])
        armnames=[name(*a) for a in ARMS];by=defaultdict(dict)
        for r in per:by[r['arm']][r['sample_idx'],r['reference_det']]=r
        reference_keys=set(by[armnames[0]])
        assert all(set(by[a])==reference_keys for a in armnames)
        summary=[]
        for cohort,ks in [('all_8hz_frames',reference_keys),('common_sparse_unobserved',{q for q in reference_keys if q[0]%4!=0}),('all_arms_measured',{q for q in reference_keys if q[0]%16==0})]:
            common={q for q in ks if all(by[a][q]['residual_px']!='' for a in armnames)}
            for a in armnames:
                rows=[by[a][q] for q in ks];matched=[float(by[a][q]['residual_px']) for q in common]
                summary.append(dict(clip=cid,group=meta['group'],cohort=cohort,arm=a,**stats(rows),common_count=len(common),common_sum_px=sum(matched),common_mean_px=float(np.mean(matched)) if matched else ''))
        k.write(tmp/'summary.csv',summary)
        k.put(tmp/'complete.json',dict(clip=cid,frames=N,rows=len(per),hashes={x.name:k.sha(x) for x in tmp.iterdir()}));tmp.replace(OUT/cid)
        allrows.extend(summary);allpair.extend(frame_rows)
        k.put(OUT/'progress.json',dict(completed_clips=ci+1,total_clips=73,elapsed_s=round(time.monotonic()-start,1)))
        if ci==0 or (ci+1)%5==0 or ci+1==73:print('clips',ci+1,'/73','elapsed',round(time.monotonic()-start,1),flush=True)
    k.write(OUT/'per_clip_summary.csv',allrows)
    agg=[]
    for cohort in sorted({r['cohort'] for r in allrows}):
        for a in [name(*x) for x in ARMS]:
            rr=[r for r in allrows if r['cohort']==cohort and r['arm']==a]
            n=sum(r['references'] for r in rr);m=sum(r['matched'] for r in rr);u=sum(r['common_count'] for r in rr)
            agg.append(dict(cohort=cohort,arm=a,references=n,matched=m,agreement_pct=100*m/n if n else '',mean_center_px=sum(r['matched']*r['mean_center_px'] for r in rr if r['matched'])/m if m else '',common_count=u,common_mean_px=sum(r['common_sum_px'] for r in rr)/u if u else ''))
    k.write(OUT/'summary.csv',agg)
    frs=[]
    for g,m,age in ARMS:
        a=name(g,m,age);r=[r for r in allpair if r['arm']==a]
        frs.append(dict(arm=a,frames=len(r),measurement_frames=sum(q['measurement'] for q in r),references=sum(q['references'] for q in r),predictions=sum(q['predictions'] for q in r),matched=sum(q['matches'] for q in r),unmatched_predictions=sum(q['unmatched_predictions'] for q in r)))
    k.write(OUT/'frame_summary.csv',frs)
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,ax=plt.subplots(1,2,figsize=(11,4.6),constrained_layout=True)
    for m in (0,8):
        rs=[next(r for r in agg if r['cohort']=='common_sparse_unobserved' and r['arm']==name(g,m,2.)) for g in (1,4,8,16)]
        x=[8/g for g in (1,4,8,16)];l='8 Hz cached GMC (dense masks)' if m else 'No GMC'
        ax[0].plot(x,[r['agreement_pct'] for r in rs],'o-',label=l)
        ax[1].plot(x,[r['common_mean_px'] if r['common_mean_px']!='' else np.nan for r in rs],'o-',label=l)
    for a,t,y in zip(ax,['Dense reference agreement','All-arm common matched center error'],['Reference matches (%)','Mean center difference (px)']):
        a.set(xscale='log',xlabel='Detection measurement cadence (Hz)',title=t,ylabel=y);a.set_xticks([.5,1,2,8],labels=['0.5','1','2','8']);a.invert_xaxis();a.grid(alpha=.25);a.legend()
    ax[0].set_ylim(0,100);fig.suptitle('Phase 10 mixed cadence | 8 Hz prediction | common sparse-unobserved frames | detector proxy')
    fig.savefig(OUT/'mixed_cadence.png',dpi=200);plt.close(fig)
    for c in man:
        p=OUT/c['candidate_id'];r=k.load(p/'complete.json')
        for n,h in r['hashes'].items():assert k.sha(p/n)==h
    files=['protocol.json','per_clip_summary.csv','summary.csv','frame_summary.csv','mixed_cadence.png']
    k.put(OUT/'result.json',dict(status='COMPLETE',clips=73,arms=len(ARMS),hashes={n:k.sha(OUT/n) for n in files},limits='Dense detector agreement proxy, no true labels; full-rate mask oracle for M8, no measured compute savings.'))
    log=k.R/'docs/V2/phase10_project_log.md';tag='## Mixed detector and prediction cadence replay'
    assert tag not in log.read_text()
    with log.open('a') as f:
        f.write('\n\n'+tag+'\n\n73 clips; fixed 8 Hz state prediction with 8/2/1/0.5 Hz observations; M0 and cached M8, 2.0s track expiry plus 2.25s sensitivity at 0.5 Hz. Dense baseline assignments exactly verified. Proxy agreement against dense cached detections, no ground truth; M8 uses dense motion masks (optimistic, not compute benchmark). Outputs: '+str(OUT)+'\n')
        for r in agg:
            if r['cohort']=='common_sparse_unobserved':f.write(f"- {r['arm']}: agreement {r['agreement_pct']}%, common-center error {r['common_mean_px']} px, common n={r['common_count']}\n")
    print('COMPLETE',len(man),'clips',flush=True)
    for r in agg:print(json.dumps(r),flush=True)
if __name__=='__main__':
    try:main()
    except Exception as e:k.put(OUT/'blocked.json',dict(status='BLOCKED_REQUIRES_DIAGNOSIS',error=repr(e)));raise
