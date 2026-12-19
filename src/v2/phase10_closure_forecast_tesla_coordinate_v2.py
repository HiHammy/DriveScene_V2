"""One predeclared coordinate-consistent robust forecast follow-up; Tesla detector proxy only."""
import os
os.environ.update(OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1')
import csv,hashlib,json,time,fcntl,shutil
from pathlib import Path
from collections import defaultdict,Counter
import numpy as np
from phase4_diagnostic_metrics import assign
from drivescene_tracker import image_z
B=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase10_Footage')
OUT=B/'Phase10_Closure_Forecast_TeslaCoordinate_v2'
E=B/'Phase10_Campaign_20261218_1045/E_tesla_repair_v2'
K=B/'Phase10_Research_Kalman_v1'
F=B/'Phase10_Research_Forecast_v1'
METHODS=['M0_robust_2s','M8_robust_2s','M8_KF','M8_anchor_restored_KF_1s','M8_raw_robust_1s','M8_coordinate_robust_1s']
VS=('D8_M0','D8_M8')
def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for q in iter(lambda:f.read(1<<20),b''):h.update(q)
    return h.hexdigest()
def rd(p):
    with p.open(newline='',encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def load(p):return json.loads(p.read_text())
def put(p,x):
    t=p.with_suffix('.tmp');t.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n');t.replace(p)
def write(p,rows):
    assert rows
    with p.open('x',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def box(r):return np.asarray([float(r[k]) for k in ('x1','y1','x2','y2')],dtype=np.float32)
def norm(x):return np.linalg.norm(x,axis=-1)
def robust(z,t):
    # Exact existing robust center estimator: component median slope with noise shrinkage.
    s=np.array([(z[j]-z[i])/(t[j]-t[i]) for j in range(1,len(z)) for i in range(j)])
    v=np.median(s,axis=0);noise=np.median(norm(s-v));speed=norm(v)
    return v*speed/max(speed+noise,1e-8)
def transform(A,z):return (A@np.r_[z,1.])[:2]
def transforms(H,i):
    # Map from every historical image j in [i-8,i] to anchor image i.
    A=np.eye(3);out={i:A}
    for j in range(i,i-8,-1):
        A=A@H[j];out[j-1]=A
    return out
def velocity(z,ts,j,i,A):
    p=z[-1];prev=np.linalg.solve(A[i-8],np.r_[p,1.])
    vbg=(p-prev[:2]/prev[2])/(ts[i]-ts[i-8])
    aligned=np.array([transform(A[a],q) for a,q in zip(j,z)])
    assert np.allclose(aligned[-1],p)
    return robust(aligned,ts[j])+vbg
def err(v,y,p,dt):
    q=p+dt[:,None]*v;e=norm(q-y);return float(e.mean()),float(e[-1])
def main():
    lock=(OUT/'run.lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);assert not (OUT/'protocol.json').exists()
    assert shutil.disk_usage(OUT).free>=85*2**30
    er=load(E/'receipt.json');assert er['status']=='PASS' and er['completed_clips']==73
    assert sha(E/'result.json')==er['result_sha']
    kr=load(K/'result.json');assert kr['status']=='COMPLETE' and kr['clips']==73 and kr['max_residual_diff']==0.0
    assert sha(K/'summary.csv')==kr['summary_sha']
    fr=load(F/'result.json');assert fr['status']=='COMPLETE' and fr['completed_clips']==73
    for n,h in fr['hashes'].items():assert sha(F/n)==h
    t0=np.arange(9)*.125;H=np.tile(np.eye(3),(9,1,1));H[1:,0,2]=3.
    A=transforms(H,8);j=np.arange(9);v=np.array([24.,0.])
    p=np.array([20.,30.]);z=p+t0[:,None]*v
    assert np.allclose(velocity(z,t0,j,8,A),v)
    u=np.array([7.,-3.]);z=p+t0[:,None]*(v+u)
    assert np.allclose(velocity(z,t0,j,8,A),v+u)
    H=np.tile(np.eye(3),(9,1,1));assert np.allclose(velocity(z,t0,j,8,transforms(H,8)),robust(z,t0))
    put(OUT/'protocol.json',dict(status='FROZEN',source_sha=sha(Path(__file__)),prior_E_receipt_sha=sha(E/'receipt.json'),prior_K_result_sha=sha(K/'result.json'),prior_F_result_sha=sha(F/'result.json'),cohort='73 original new-development clips; exact two-second common M0/M8 matched anchor keys from prior Kalman replay. Nominal 1s (eight 8Hz steps) fully valid historical affine chain and >=2 observed M8 history centers within that chain; all controls restricted to same anchors. Report exclusions explicitly.',candidate='Map past M8 observed centers to anchor image using past affine transforms only; component median pairwise slope with existing noise shrinkage in anchor image frame; restore estimated past camera-induced velocity at anchor point using inverse one-second affine chain and actual PTS. Causal anchored raw-image extrapolation, no future transform. One new candidate, frozen; no tuning.',controls=METHODS[:-1],targets='Same future raw detector overlap chain as archived, confidence >=.4, class-compatible IoU>=.3, actual timestamps. Exact CP and robust replay assertions plus exact KF row cross-match. Detector agreement proxy only, no independent truth, no verified calibration or pose. Cached dense actor masks, no measured compute gain.',deadline_s=1800))
    dirs=sorted(p for p in E.iterdir() if p.is_dir() and (p/'complete.json').exists());assert len(dirs)==73
    start=time.monotonic();rows=[];counts=[];totalchecks=0;maxdiff=0.
    for ci,p in enumerate(dirs):
        assert time.monotonic()-start<1800 and not (OUT/'STOP').exists() and shutil.disk_usage(OUT).free>=85*2**30
        cid=p.name;m=load(p/'complete.json');assert cid==m['candidate_id'];kp=K/cid;km=load(kp/'complete.json')
        for n in ('frames.csv','tracks.csv','detections.csv','forecast_proxy.csv'):assert sha(p/n)==m['hashes'][n]
        for n in ('motion.csv','matched_kf_predictions.csv'):assert sha(kp/n)==km['hashes'][n]
        frames=rd(p/'frames.csv');ts=np.array([float(q['container_pts_s']) for q in frames]);N=len(ts)
        motion=rd(kp/'motion.csv');assert len(motion)==N and np.all(np.diff(ts)>0)
        H=np.tile(np.eye(3),(N,1,1));valid=np.array([bool(int(q['accepted'])) for q in motion])
        for i,q in enumerate(motion):
            assert i==int(q['sample_idx']) and abs(ts[i]-float(q['container_pts_s']))<1e-9
            H[i,:2,:]=np.array([[float(q[f'h{a}{b}']) for b in range(3)] for a in range(2)])
        raw={};by=defaultdict(list)
        for r in rd(p/'detections.csv'):
            i=int(r['sample_idx']);j=int(r['detection_id'])
            if i%4==0 and float(r['confidence'])>=.4:
                b=box(r);a=dict(id=j,class_id=int(r['class_id']),box=b);by[i].append(a);raw[i,j]=image_z(b)[:2]
        links={}
        for i in range(4,N,4):
            a=by[i-4];b=by[i]
            for x,y in assign(a,b,thr=.3):links[i-4,a[x]['id']]=(i,b[y]['id'])
        hist=defaultdict(list);look={}
        for r in rd(p/'tracks.csv'):
            v=r['variant'];i=int(r['sample_idx']);j=int(r['detection_id']);tid=int(r['track_id'])
            if v in VS:
                z=image_z(box(r))[:2];hist[v,tid].append((i,z));look[v,i,j]=tid
        cache={k:(np.array([r[0] for r in v]),np.asarray([r[1] for r in v])) for k,v in hist.items()}
        orig={v:{} for v in VS}
        for r in rd(p/'forecast_proxy.csv'):
            if r['joint_eligible']=='1' and float(r['horizon_s'])==2.:orig[r['variant']][int(r['anchor_idx']),int(r['anchor_det'])]=r
        kk={(int(r['anchor_idx']),int(r['anchor_det'])):r for r in rd(kp/'matched_kf_predictions.csv') if float(r['horizon_s'])==2.}
        common=set(orig[VS[0]])&set(orig[VS[1]]);assert common==set(kk)
        goodchain=0;nohist=0;cliprows=[];A_cache={}
        for i,j in sorted(common):
            kr=kk[i,j];prior=bool(kr['M8_anchor_restore_8_FDE_px']!='')
            eligible=i>=8 and all(valid[i-7:i+1]);assert eligible==prior
            if not eligible:continue
            goodchain+=1
            hh,zz=cache[VS[1],look[VS[1],i,j]];w=(hh>=i-8)&(hh<=i)
            if w.sum()<2:nohist+=1;continue
            a=hh[w];z=zz[w];assert a[-1]==i and np.allclose(z[-1],raw[i,j])
            if i not in A_cache:A_cache[i]=transforms(H,i)
            p0=raw[i,j];target=[];cur=(i,j)
            for _ in range(4):cur=links[cur];target.append(raw[cur])
            y=np.array(target);dt=ts[np.arange(i+4,i+17,4)]-ts[i]
            r=dict(clip=cid,group=m['group'],cluster=m['cluster'],anchor_idx=i,anchor_det=j,horizon_s=2.,actual_dt_s=float(dt[-1]),history_count=len(a),history_span_s=float(ts[i]-ts[a[0]]),background_prior_span_s=float(ts[i]-ts[i-8]))
            for v,method in [(VS[0],'M0_robust_2s'),(VS[1],'M8_robust_2s')]:
                prev=orig[v][i,j];hh0,zz0=cache[v,look[v,i,j]];q=(hh0<=i)&(ts[i]-ts[hh0]<=2.+1e-9);assert q.sum()>=2
                ww=hh0[q];pp=zz0[q];assert ww[-1]==i and np.allclose(pp[-1],p0)
                ade,fde=err(robust(pp,ts[ww]),y,p0,dt)
                cpade,cpfde=err(np.zeros(2),y,p0,dt)
                for calc,n in [(ade,'robust_ADE_px'),(fde,'robust_FDE_px'),(cpade,'CP_ADE_px'),(cpfde,'CP_FDE_px')]:
                    diff=abs(calc-float(prev[n]));maxdiff=max(maxdiff,diff);totalchecks+=1;assert diff<=1e-5,(cid,i,j,v,n,diff)
                r[method+'_ADE_px']=ade;r[method+'_FDE_px']=fde
            for name,field in [('M8_KF','M8_KF'),('M8_anchor_restored_KF_1s','M8_anchor_restore_8')]:
                for metric in ('ADE','FDE'):r[name+'_'+metric+'_px']=float(kr[field+'_'+metric+'_px'])
            for metric in ('ADE','FDE'):assert abs(r['M8_KF_'+metric+'_px']-float(orig[VS[1]][i,j]['KF_'+metric+'_px']))<=1e-5
            for method,v in [('M8_raw_robust_1s',robust(z,ts[a])),('M8_coordinate_robust_1s',velocity(z,ts,a,i,A_cache[i]))]:
                r[method+'_ADE_px'],r[method+'_FDE_px']=err(v,y,p0,dt)
            cliprows.append(r)
        rows.extend(cliprows)
        counts.append(dict(clip=cid,group=m['group'],cluster=m['cluster'],common_2s_anchors=len(common),valid_1s_chain=goodchain,m8_history_under2=nohist,matched_candidate=len(cliprows),no_valid_chain=len(common)-goodchain))
        if ci==0 or (ci+1)%10==0 or ci+1==73:
            put(OUT/'progress.json',dict(status='RUNNING',completed_clips=ci+1,total_clips=73,common=sum(x['common_2s_anchors'] for x in counts),matched=len(rows),elapsed_s=time.monotonic()-start))
            print(ci+1,'/73 matched',len(rows),'checked',totalchecks,flush=True)
    assert sum(x['common_2s_anchors'] for x in counts)==21748
    assert sum(x['valid_1s_chain'] for x in counts)==15952
    assert len(rows)==15952-sum(x['m8_history_under2'] for x in counts)
    write(OUT/'matched_anchor_metrics.csv',rows);write(OUT/'coverage.csv',counts)
    out=[];groupout=[];paired=[]
    for group in ['ALL']+sorted({r['group'] for r in rows}):
        rr=[r for r in rows if group=='ALL' or r['group']==group]
        for mm in METHODS:
            v=np.array([r[mm+'_FDE_px'] for r in rr]);av=np.array([r[mm+'_ADE_px'] for r in rr]);ref=np.array([r[METHODS[-1]+'_FDE_px'] for r in rr])
            by=defaultdict(list)
            for r,x in zip(rr,v):by[r['clip']].append(x)
            out.append(dict(group=group,method=mm,anchors=len(rr),clips=len(by),mean_FDE_px=float(v.mean()),median_FDE_px=float(np.median(v)),p90_FDE_px=float(np.percentile(v,90)),mean_ADE_px=float(av.mean()),equal_clip_mean_FDE_px=float(np.mean([np.mean(a) for a in by.values()])),candidate_minus_method_mean_FDE_px=float(np.mean(ref-v)),candidate_worse_pct=float(100*np.mean(ref>v+1e-6))))
    for c in counts:
        rr=[r for r in rows if r['clip']==c['clip']]
        if not rr:continue
        for mm in METHODS:
            groupout.append(dict(clip=c['clip'],group=c['group'],method=mm,anchors=len(rr),mean_FDE_px=float(np.mean([r[mm+'_FDE_px'] for r in rr]))))
    for m in METHODS[:-1]:
        a=np.array([r[METHODS[-1]+'_FDE_px']-r[m+'_FDE_px'] for r in rows])
        by=defaultdict(list)
        for r,v in zip(rows,a):by[r['clip']].append(v)
        paired.append(dict(baseline=m,candidate=METHODS[-1],anchors=len(rows),mean_delta_px=float(a.mean()),median_delta_px=float(np.median(a)),p90_delta_px=float(np.percentile(a,90)),clips=len(by),clips_candidate_worse=int(sum(np.mean(a)>0 for a in by.values())),candidate_worse_pct=float(100*np.mean(a>1e-6)),scope='Descriptive only; correlated development footage, no independent GT or inferential interval.'))
    write(OUT/'summary.csv',out);write(OUT/'per_clip_summary.csv',groupout);write(OUT/'paired_deltas.csv',paired)
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,ax=plt.subplots(1,2,figsize=(13,5),constrained_layout=True)
    ss=[r for r in out if r['group']=='ALL'];labels=['M0 robust 2s','M8 robust 2s','M8 KF','M8 restored KF','M8 raw robust 1s','Coordinate robust 1s'];x=np.arange(len(ss))
    for a,key,l in [(ax[0],'mean_FDE_px','Mean two-second final error proxy (px)'),(ax[1],'equal_clip_mean_FDE_px','Equal-clip mean error proxy (px)')]:
        a.bar(x,[r[key] for r in ss],color=['#94a3b8']*5+['#2563eb']);a.set_xticks(x,labels,rotation=30,ha='right');a.set_ylabel(l);a.grid(axis='y',alpha=.2)
    fig.suptitle(f'Tesla causal coordinate-robust diagnostic | {len(rows):,} common anchors | detector agreement, not ground truth')
    fig.savefig(OUT/'coordinate_robust_comparison.png',dpi=180);plt.close(fig)
    files=[p.name for p in OUT.iterdir() if p.is_file() and p.name not in ('run.lock','run.log','result.json','blocked.json')]
    rec=dict(status='COMPLETE',clips=len(dirs),common=21748,valid_past_chain=15952,matched=len(rows),matched_clips=len({r['clip'] for r in rows}),no_history=sum(x['m8_history_under2'] for x in counts),replay_values_checked=totalchecks,max_replay_diff_px=maxdiff,summary=ss,paired=paired,source_sha=sha(Path(__file__)),runtime_s=time.monotonic()-start,hashes={n:sha(OUT/n) for n in files},limits='Causal cached image-plane detector proxy only; no independent identity, pose, geometry, true forecasting accuracy or promotion. No parameter search, candidate fixed before results.')
    put(OUT/'result.json',rec);print('COMPLETE',json.dumps({k:v for k,v in rec.items() if k!='hashes'}),flush=True)
if __name__=='__main__':
    try:main()
    except Exception as e:put(OUT/'blocked.json',dict(status='BLOCKED_REQUIRES_DIAGNOSIS',error=repr(e)));raise
