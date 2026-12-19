"""Phase10 KF investigation: exact frozen tracker replay, coordinate and fixed-association noise ablations."""
import ast,csv,hashlib,json,math,os,sys,time,fcntl,shutil
from pathlib import Path
from collections import defaultdict
import cv2
import numpy as np
from drivescene_tracker import CV,image_z,image_R
from drivescene_tracker_iteration2_expanded import Iteration2Tracker
from phase4_diagnostic_metrics import assign

BASE=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase10_Footage')
C=BASE/'Phase10_Campaign_20261218_1045'
OLD=C/'E_tesla_repair_v2'
OUT=BASE/'Phase10_Research_Kalman_v1'
R=Path('/home/michael/DriveScene-phase10')
SRC=R/'src/v2/run_phase4_iteration3_final_holdout.py'
# Unchanged estimator and warp, extracted in exactly the frozen E pipeline manner.
tree=ast.parse(SRC.read_text());defs=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('mask','motion','warp')];assert len(defs)==3
ns={'np':np,'cv2':cv2};exec(compile(ast.Module(body=defs,type_ignores=[]),str(SRC),'exec'),ns)
mask,motion,warp=[ns[n] for n in ('mask','motion','warp')]
cv2.setNumThreads(1)
VS=('D8_M0','D8_M8');HS=(.5,1.,2.)
# Fixed-association sensitivity, covariance multipliers, one parameter at a time.
CFG={'replay':(1.,1.,1.),'Q025':(.25,1.,1.),'Q4':(4.,1.,1.),'R05':(1.,.5,1.),'R2':(1.,2.,1.),'GMC0':(1.,1.,0.),'GMC4':(1.,1.,4.)}
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    return h.hexdigest()
def read(p):
    with p.open(newline='',encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def load(p):return json.loads(p.read_text())
def put(p,d):
    t=p.with_suffix('.tmp');t.write_text(json.dumps(d,indent=2,allow_nan=False)+'\n');t.replace(p)
def write(p,rows,fieldnames=None):
    with p.open('x',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fieldnames or list(rows[0]));w.writeheader();w.writerows(rows)
def box(r):return np.asarray([float(r[k]) for k in ('x1','y1','x2','y2')],dtype=np.float32)
def hom(H):return np.vstack((H,[0,0,1]))
def compose(Hs,valid,start,end):
    if end<=start or not all(valid[k] for k in range(start+1,end+1)):return None
    A=np.eye(3)
    for k in range(start+1,end+1):A=hom(Hs[k])@A
    return A
def past_camera_velocity(Hs,valid,ts,i,steps,p):
    if i<steps:return None
    A=compose(Hs,valid,i-steps,i)
    if A is None:return None
    q=np.linalg.solve(A,np.r_[p,1.]);return (p-q[:2]/q[2])/(ts[i]-ts[i-steps])
def err(pred,y):
    e=np.linalg.norm(pred-y,axis=1);return float(e.mean()),float(e[-1])
def new_filter(z,Rm,q):
    Q,Rm_mult,_=q
    return CV(z,Rm*Rm_mult,[80,80,.5,.5],np.array([40,40,.3,.3])*np.sqrt(Q))
def synthetic():
    # A stationary background point undergoing +10 px/image-step translation.
    H=np.array([[1.,0.,10.],[0.,1.,0.]])
    ts=np.arange(9)*.125;Hs=[np.eye(2,3)]+[H]*8;good=[False]+[True]*8
    assert np.allclose(past_camera_velocity(Hs,good,ts,8,4,np.array([100.,50.])),[80.,0.])
    assert np.allclose(compose(Hs,good,4,8)@np.array([60.,50.,1.]),[100.,50.,1.])
    f=CV([10,20,3,3],np.eye(4),[80,80,.5,.5],[40,40,.3,.3]);warp(f,H,2);assert np.allclose(f.x[:2],[20,20])
    f.predict(.125);assert np.all(np.linalg.eigvalsh(f.P)>0)
def run_clip(c,p,root,deadline):
    cid=c['candidate_id'];m=load(p/'complete.json');assert m['source_sha']==c['sha256']
    for n in ('frames.csv','detections.csv','tracks.csv','forecast_proxy.csv','appearance.npy'):
        assert sha(p/n)==m['hashes'][n],(cid,n)
    fr=read(p/'frames.csv');t=np.array([float(q['container_pts_s']) for q in fr]);N=len(t)
    assert N==m['frames'] and np.all(np.diff(t)>0)
    emb=np.load(p/'appearance.npy',allow_pickle=False);dets=[[] for _ in range(N)]
    for r in read(p/'detections.csv'):
        i=int(r['sample_idx']);k=int(r['detection_id'])
        assert k==len(dets[i])
        dets[i].append(dict(id=k,class_id=int(r['class_id']),confidence=float(r['confidence']),box=box(r),key=(i,k),embedding=emb[int(r['embedding_index'])],metric=None,R=None,depth=0.,sigma=0.))
    del emb
    assert all(len(dets[i])==int(fr[i]['det_count']) for i in range(N))
    expect=defaultdict(set)
    for r in read(p/'tracks.csv'):
        expect[r['variant'],int(r['sample_idx'])].add((int(r['track_id']),int(r['detection_id'])))
    tr={v:Iteration2Tracker('appearance') for v in VS}
    fixed={k:{} for k in CFG}
    # per-anchor states independent of future observations
    cache={v:{} for v in VS};filt={k:{} for k in CFG}
    Hs=[];valid=[];rs=[];prev=pm=None;state_replay_max=0.
    source=BASE/'Phase10_Intake'/c['relative_path'];assert sha(source)==c['sha256']
    want={int(q['source_frame']):i for i,q in enumerate(fr)};assert len(want)==N
    cap=cv2.VideoCapture(str(source));assert cap.isOpened()
    trackrows=0;state_replay_count=0
    try:
        for n in range(max(want)+1):
            if (root/'STOP').exists() or time.time()>deadline:raise TimeoutError('deadline/stop')
            assert cap.grab(),(cid,n,'decode')
            if n not in want:continue
            ok,im=cap.retrieve();i=want[n]
            assert ok and round(cap.get(cv2.CAP_PROP_POS_FRAMES))==n+1
            assert hashlib.sha256(im.tobytes()).hexdigest()==fr[i]['decoded_sha256'],(cid,i,'pixels')
            assert abs(float(cap.get(cv2.CAP_PROP_POS_MSEC))/1000-t[i])<1e-8,(cid,i,'PTS')
            obs=dets[i]
            gray=cv2.cvtColor(cv2.resize(im,None,fx=.5,fy=.5),cv2.COLOR_BGR2GRAY);cm=mask(gray,obs)
            H,mi=motion(prev,gray,pm,cm) if prev is not None else (np.eye(2,3),dict(valid=0,reason='first',residual_px=0.))
            prev,pm=gray,cm;Hs.append(H.copy());valid.append(bool(mi['valid']));rs.append(float(mi['residual_px']))
            assert int(mi['valid'])==int(fr[i]['gmc_valid']) and mi['reason']==fr[i]['gmc_reason'],(cid,i,'GMC gate mismatch',mi['reason'],fr[i]['gmc_reason'])
            dt=None if i==0 else (t[i]-t[0])-(t[i-1]-t[0])
            # Alternate filters see exactly the original M8 association stream. Their own estimates never influence association.
            for name,fs in fixed.items():
                for F in fs.values():
                    if mi['valid']:warp(F,H,mi['residual_px']*math.sqrt(CFG[name][2]))
                    if dt is not None:F.predict(dt)
            for v,vtr in tr.items():
                vtr.samples=[]
                if v=='D8_M8' and mi['valid']:
                    for track in vtr.tracks:warp(track.image,H,mi['residual_px'])
                output,states,_=vtr.step(obs,t[i]-t[0])
                got={(tk.id,obs[k]['id']) for tk,k,_ in output}
                assert got==expect[v,i],(cid,v,i,'track assignment replay',len(got),len(expect[v,i]))
                trackrows+=len(got)
                if i%4==0:
                    state_by={q['track_id']:q for q in states if q['confirmed'] and q['matched']}
                    for tk,k,_ in output:
                        if tk.id in state_by:cache[v][i,obs[k]['id']]=np.array(state_by[tk.id]['image_x'])
                if v=='D8_M8':
                    for name,fs in fixed.items():
                        active={tk.id for tk in vtr.tracks}
                        for tid in list(fs):
                            if tid not in active:del fs[tid]
                        for tk in vtr.tracks:
                            q=CFG[name];d=vtr.memory[tk.id]
                            matched=tk.matched_prev and d['key'][0]==i
                            if tk.id not in fs:
                                assert matched
                                fs[tk.id]=new_filter(image_z(d['box']),image_R(d['box']),q)
                            elif matched:fs[tk.id].update(image_z(d['box']),image_R(d['box'])*q[1])
                            F=fs[tk.id]
                            if name=='replay':
                                dif=max(float(np.max(np.abs(F.x-tk.image.x))),float(np.max(np.abs(F.P-tk.image.P))))
                                state_replay_max=max(state_replay_max,dif);state_replay_count+=1
                                assert dif<1e-7,(cid,i,tk.id,'fixed filter mismatch',dif)
                            if i%4==0 and matched and tk.confirmed:
                                filt[name][i,d['id']]=F.x.copy()
    finally:cap.release()
    # Reconstruct frozen future raw detector center proxy independently of tested tracker.
    raw={};links={};last=None
    for i,rr in enumerate(dets):
        if i%4:continue
        aa=[d for d in rr if d['confidence']>=.4]
        for d in aa:raw[i,d['id']]=image_z(d['box'])[:2]
        if last is not None:
            for x,y in assign(last,aa,thr=.3):links[i-4,last[x]['id']]=(i,aa[y]['id'])
        last=aa
    orig={v:{} for v in VS}
    for row in read(p/'forecast_proxy.csv'):
        if row['joint_eligible']=='1':
            k=(int(row['anchor_idx']),int(row['anchor_det']),float(row['horizon_s']))
            orig[row['variant']][k]=row
    common=sorted(set(orig[VS[0]])&set(orig[VS[1]]));out=[];checkmax=0.;nchecked=0
    for i,k,h in common:
        hops=round(h*2);steps=[i+4*j for j in range(1,hops+1)]
        cur=(i,k);y=[]
        for _ in steps:cur=links[cur];y.append(raw[cur])
        y=np.asarray(y);dt=t[steps]-t[i];p0=raw[i,k]
        st0=cache[VS[0]][i,k];st8=cache[VS[1]][i,k]
        forecasts={'M0_KF':st0[:2]+dt[:,None]*st0[4:6],'M8_KF':st8[:2]+dt[:,None]*st8[4:6],
                   'M0_anchor':p0+dt[:,None]*st0[4:6],'M8_anchor':p0+dt[:,None]*st8[4:6]}
        for v,meth in [('D8_M0','M0_KF'),('D8_M8','M8_KF')]:
            ade,fde=err(forecasts[meth],y)
            for metric,val in [('ADE',ade),('FDE',fde)]:
                z=float(orig[v][i,k,h]['KF_'+metric+'_px']);diff=abs(z-val);checkmax=max(checkmax,diff);nchecked+=1
                assert diff<=1e-5,(cid,v,i,k,h,'KF residual mismatch',diff)
        for name,states in filt.items():
            if name=='replay':continue
            st=states[i,k];forecasts['M8_'+name]=st[:2]+dt[:,None]*st[4:6]
        for win in (4,8):
            vc=past_camera_velocity(Hs,valid,t,i,win,p0)
            if vc is not None:
                forecasts['M8_restore_'+str(win)]=st8[:2]+dt[:,None]*(st8[4:6]+vc)
                forecasts['M8_anchor_restore_'+str(win)]=p0+dt[:,None]*(st8[4:6]+vc)
        # Noncausal oracle: uses future camera transforms. For diagnostic only.
        As=[compose(Hs,valid,i,j) for j in steps]
        if all(A is not None for A in As):
            raw_pred=forecasts['M8_KF']
            forecasts['M8_ORACLE_future_transform']=np.array([(A@np.r_[q,1])[:2] for A,q in zip(As,raw_pred)])
        r=dict(clip=cid,group=m['group'],cluster=m['cluster'],anchor_idx=i,anchor_det=k,horizon_s=h,background_gate_fraction=float(np.mean(valid[max(1,i-8):i+1])) if i else 0.,raw_motion_px=float(np.linalg.norm(y[-1]-p0)),M8_vel_px_s=float(np.linalg.norm(st8[4:6])),M0_vel_px_s=float(np.linalg.norm(st0[4:6])))
        for method in METHODS:
            if method not in forecasts:r[method+'_ADE_px']='';r[method+'_FDE_px']=''
            else:r[method+'_ADE_px'],r[method+'_FDE_px']=err(forecasts[method],y)
        out.append(r)
    assert len(out)==len(common)
    dest=root/cid;tmp=root/(cid+'_partial');assert not dest.exists() and not tmp.exists();tmp.mkdir()
    write(tmp/'matched_kf_predictions.csv',out,fieldnames=FIELDS)
    write(tmp/'motion.csv',[dict(sample_idx=i,container_pts_s=float(t[i]),accepted=int(valid[i]),residual_px=rs[i],**{f'h{u}{v}':float(Hs[i][u,v]) for u in range(2) for v in range(3)}) for i in range(N)])
    result=dict(clip=cid,frames=N,track_rows=trackrows,matched_anchor_horizons=len(out),replayed_residual_values=nchecked,max_residual_diff_px=checkmax,fixed_state_checks=state_replay_count,max_fixed_state_diff=state_replay_max,hashes={x.name:sha(x) for x in tmp.iterdir()})
    put(tmp/'complete.json',result);tmp.replace(dest);return result

METHODS=['M0_KF','M8_KF','M0_anchor','M8_anchor']+['M8_'+k for k in CFG if k!='replay']+['M8_restore_4','M8_anchor_restore_4','M8_restore_8','M8_anchor_restore_8','M8_ORACLE_future_transform']
FIELDS=['clip','group','cluster','anchor_idx','anchor_det','horizon_s','background_gate_fraction','raw_motion_px','M8_vel_px_s','M0_vel_px_s']+[m+'_'+q+'_px' for m in METHODS for q in ('ADE','FDE')]
def summarize(root,completed):
    rs=[]
    for z in completed:rs.extend(read(root/z['clip']/'matched_kf_predictions.csv'))
    result=[]
    # Each diagnostic method is compared against exactly matched M8 and M0 on its own support.
    for group in ['ALL']+sorted({r['group'] for r in rs}):
        for h in HS:
            aa=[r for r in rs if (group=='ALL' or r['group']==group) and float(r['horizon_s'])==h]
            for method in METHODS:
                rr=[r for r in aa if r[method+'_FDE_px']!='']
                if not rr:continue
                for comparator in ('M0_KF','M8_KF',method):
                    values=[float(r[comparator+'_FDE_px']) for r in rr]
                    clips=defaultdict(list)
                    for r,v in zip(rr,values):clips[r['clip']].append(v)
                    result.append(dict(group=group,horizon_s=h,cohort=method,method=comparator,anchors=len(rr),all_matched=len(aa),clips=len(clips),clusters=len({r['cluster'] for r in rr}),mean_FDE_px=float(np.mean(values)),median_FDE_px=float(np.median(values)),equal_clip_mean_FDE_px=float(np.mean([np.mean(x) for x in clips.values()]))))
    write(root/'summary.csv',result)
def main():
    synthetic()
    lock=(OUT/'run.lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    receipt=load(OLD/'receipt.json');assert receipt['completed_clips']==73 and sha(OLD/'result.json')==receipt['result_sha']
    prot=load(OLD/'protocol.json');assert sha(SRC)==prot['inputs'][str(SRC)]
    for n in ('drivescene_tracker.py','drivescene_tracker_iteration2_expanded.py','phase4_diagnostic_metrics.py'):
        p=R/'src/v2'/n;assert sha(p)==prot['inputs'][str(p)]
    man=C/'A_intake/development_manifest_private.csv';assert sha(man)==prot['manifest_sha'];roster=read(man);assert len(roster)==73
    # First three deterministic smoke clips, one per provisional chronology group, then remaining 70.
    first=[]
    for g in sorted({r['group'] for r in roster}):first.append(next(r for r in roster if r['group']==g))
    order=first+[r for r in roster if r not in first]
    assert len(order)==73
    deadline=time.time()+3*3600
    assert not (OUT/'protocol.json').exists()
    put(OUT/'protocol.json',dict(status='FROZEN',source_sha=sha(Path(__file__)),input_receipt_sha=sha(OLD/'receipt.json'),source_manifest_sha=sha(man),source_hashes={str(p):sha(p) for p in (SRC,R/'src/v2/drivescene_tracker.py',R/'src/v2/drivescene_tracker_iteration2_expanded.py',R/'src/v2/phase4_diagnostic_metrics.py')},methods=METHODS,covariance_multipliers=CFG,roster=[r['candidate_id'] for r in order],deadline_unix=deadline,coordinate_hypothesis='M8 KF velocity can be relative to motion-compensated image; restore background image velocity estimated causally from accepted past affine chain; future affine oracle noncausal diagnostic only.',controls='Exact replay of frozen GFTT-LK affine/GMC gates, track assignments and stored residual values before matched comparison, Q/R/GMC-residual covariance multipliers fixed association only, no tuning on same outcomes.',limits='Pixel detector-link proxies, correlated development groups, not metric pose/identity/true forecast or safety accuracy. No model promotion.'))
    done=[];start=time.monotonic()
    for ix,c in enumerate(order):
        assert shutil.disk_usage(OUT).free>=85*2**30
        z=run_clip(c,OLD/c['candidate_id'],OUT,deadline);done.append(z)
        put(OUT/'progress.json',dict(status='RUNNING',completed_clips=len(done),total_clips=73,frames=sum(x['frames'] for x in done),residual_checks=sum(x['replayed_residual_values'] for x in done),elapsed_s=time.monotonic()-start,latest=z['clip']))
        print('completed',len(done),'/73',z['clip'],'frames',z['frames'],'replay',z['replayed_residual_values'],'max diff',z['max_residual_diff_px'],flush=True)
    summarize(OUT,done)
    put(OUT/'result.json',dict(status='COMPLETE',clips=len(done),frames=sum(x['frames'] for x in done),residual_values=sum(x['replayed_residual_values'] for x in done),max_residual_diff=max(x['max_residual_diff_px'] for x in done),fixed_state_checks=sum(x['fixed_state_checks'] for x in done),max_fixed_state_diff=max(x['max_fixed_state_diff'] for x in done),summary_sha=sha(OUT/'summary.csv')))
    print('COMPLETE',len(done),'clips',flush=True)
if __name__=='__main__':
    try:main()
    except Exception as exc:
        put(OUT/'blocked.json',dict(status='BLOCKED_REQUIRES_DIAGNOSIS',error=repr(exc)));raise
