"""9C-B development-only geometry attribution. No consumed holdout access.
Cached 2Hz predictions; matched sampling lattice. Oracle variants are diagnostic only.
"""
import csv,json,time,hashlib,collections,os
from pathlib import Path
import numpy as np,cv2
from phase9_carla_geometry import ds_ego_from_optical
from phase3_occupancy_grid import OccupancyGridSpec
DATA=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase9_Evidence/9B/collection_v1/development')
P=DATA.parent.parent.parent/'9C'/'development'
OUT=DATA.parent.parent.parent/'9C-B'
S=OccupancyGridSpec(x_min_m=0,x_max_m=80,y_min_m=-25,y_max_m=25,resolution_m=.5)
V,U=np.mgrid[2:900:4,2:1600:4]
def read(p):return json.loads(p.read_text())
def rows(p):
    with p.open(newline='') as f:return list(csv.DictReader(f))
def dump(p,o):
    tmp=p.with_suffix('.tmp');tmp.write_text(json.dumps(o,indent=2,allow_nan=False)+'\n');tmp.replace(p)
def raster(xy):
    out=np.zeros(S.shape,bool)
    if len(xy):
        r,c,ok=S.ego_xy_to_grid(xy[:,0],xy[:,1]);out[r[ok],c[ok]]=True
    return out
def source(ep):
    k=np.array(read(ep/'input/calibration.json')['K'])
    R=np.stack([(U-k[0,2])/k[0,0],(V-k[1,2])/k[1,1],np.ones_like(U)],axis=-1)
    rr=[r for r in rows(ep/'input/sensor_frames.csv') if r['primary_2hz']=='1']
    refs={r['frame']:r['depth_path'] for r in rows(ep/'reference/reference_sensor_index.csv') if r['depth_path']}
    assert len(rr)==40
    return R,rr,refs
def load(ep,r,refs):
    f=r['frame'];C=np.array(json.loads(r['camera_world_matrix']));E=np.array(json.loads(r['ego_world_matrix']))
    T=ds_ego_from_optical(E,C)
    p=P/'predictions'/ep.name/f
    with np.load(p.with_suffix('.npz'),allow_pickle=False) as z:
        d=z['depth_stride4'];sem=z['semantic'][2::4,2::4];state=z['state']
    b=cv2.imread(str(ep/refs[f]),cv2.IMREAD_COLOR)
    assert b is not None
    b=b[2::4,2::4].astype(np.float64)
    truth=1000*(b[:,:,2]+256*b[:,:,1]+65536*b[:,:,0])/(256**3-1)
    det=read(p.with_suffix('.json'))['detections']
    with np.load(P/'evaluation'/'grids'/ep.name/(f+'.npz'),allow_pickle=False) as z:
        rf=z['reference_ground'];ro=z['reference_visible_actor_surface']
    return T,d,sem,state,truth,det,rf,ro
def cohort(e):return 'fit' if int(e.name.split('_')[-2])<2 else 'validation'
def metrics(pf,po,rf,ro):
    return dict(free_tp=int((pf&rf).sum()),free_false=int((pf&ro).sum()),free_unknown=int((pf&~(rf|ro)).sum()),free_pred=int(pf.sum()),free_ref=int(rf.sum()),occ_tp=int((po&ro).sum()),occ_false=int((po&rf).sum()),occ_unknown=int((po&~(rf|ro)).sum()),occ_pred=int(po.sum()),occ_ref=int(ro.sum()))
def score_depth(pred,truth):
    ok=(truth>=1)&(truth<80)&np.isfinite(pred)
    e=pred[ok]-truth[ok]
    return dict(depth_n=int(ok.sum()),abs_sum=float(abs(e).sum()),sq_sum=float((e*e).sum()),absrel_sum=float((abs(e)/truth[ok]).sum()))
def masks(dets):
    box=np.zeros(U.shape,bool);core=box.copy()
    for b in dets:
        x1,y1,x2,y2=[b[k] for k in ('x1','y1','x2','y2')]
        box|=(U>=x1)&(U<=x2)&(V>=y1)&(V<=y2)
        if min(x2-x1,y2-y1)>=12:
            core|=(U>=x1+.2*(x2-x1))&(U<=x2-.2*(x2-x1))&(V>=y1+.2*(y2-y1))&(V<=y2-.2*(y2-y1))
    return box,core
def grids(dep,R,T,sem,box,core,gated=True,occ_sem=True):
    pts=(R*dep[:,:,None])@T[:3,:3].T+T[:3,3]
    valid=np.isfinite(dep)&(dep>=1)&(dep<80)
    free=valid&~box&(abs(pts[:,:,2])<=.25)
    occ=valid&core&(pts[:,:,2]>.25)&(pts[:,:,2]<4)
    if gated:free&=np.isin(sem,[1,2,3])
    if occ_sem:occ&=sem==0
    pf=raster(pts[free,:2]);po=raster(pts[occ,:2]);pf&=~po
    return pf,po
def main():
    OUT.mkdir(exist_ok=False)
    eps=sorted(DATA.iterdir());assert len(eps)==40
    # Fit scalar and affine depth on subsampled valid pixels in 20 complete paired dev episodes.
    xs=[];ys=[]
    for e in eps:
        if cohort(e)!='fit':continue
        R,rr,refs=source(e)
        for r in rr[::5]:
            T,d,sem,st,t,det,rf,ro=load(e,r,refs)
            x=d[::8,::8];y=t[::8,::8];ok=(y>=1)&(y<80)&np.isfinite(x)&(x>0)
            xs.append(x[ok]);ys.append(y[ok])
    x=np.concatenate(xs);y=np.concatenate(ys);scale=float(np.median(y/x))
    # monotone robust binned median mapping, interpolated, finite and positive
    edges=np.unique(np.quantile(x,np.linspace(0,1,21)));xp=[];yp=[]
    for lo,hi in zip(edges[:-1],edges[1:]):
        m=(x>=lo)&(x<=hi)
        if m.sum()>20:xp.append(float(np.median(x[m])));yp.append(float(np.median(y[m])))
    yp=np.maximum.accumulate(yp).tolist()
    dump(OUT/'fit.json',dict(scope='Development fit only; paired episode IDs 00/01, validation IDs 02/03; no holdout access',scale=scale,xp=xp,yp=yp,fit_pixels=len(x)))
    res=[];start=time.monotonic()
    for j,e in enumerate(eps):
        R,rr,refs=source(e)
        for r in rr:
            T,d,sem,st,t,det,rf,ro=load(e,r,refs);box,core=masks(det)
            rz=R@T[:3,:3].T
            with np.errstate(divide='ignore',invalid='ignore'): expected=-T[2,3]/rz[:,:,2]
            ok=np.isin(sem,[1,2,3])&~box&(expected>2)&(expected<40)&(d>1)&np.isfinite(d)
            sf=float(np.clip(np.median(expected[ok]/d[ok]),.25,4)) if ok.sum()>=100 else 1.
            vals={'frozen_exact':(d,st==1,st==2)}
            for name,dep,g,occ in [('lattice_original',d,True,True),('raw_ungated',d,False,False),('oracle_gated',t,True,True),('oracle_ungated',t,False,False),('fit_scale',d*scale,True,True),('fit_monotonic',np.interp(d,xp,yp),True,True),('causal_ground_scale',d*sf,True,True)]:
                pf,po=grids(dep,R,T,sem,box,core,g,occ);vals[name]=(dep,pf,po)
            for name,(dep,pf,po) in vals.items():
                res.append(dict(episode=e.name,cohort=cohort(e),frame=r['frame'],variant=name,ground_scale=sf,**metrics(pf,po,rf,ro),**score_depth(dep,t)))
        dump(OUT/'progress.json',dict(status='RUNNING',episodes=j+1,frames=(j+1)*40,elapsed_s=time.monotonic()-start))
        print('9C-B',j+1,'/ 40',flush=True)
    with (OUT/'per_frame.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(res[0]));w.writeheader();w.writerows(res)
    def div(n,d):return n/d if d else None
    report={}
    for c in ('fit','validation'):
        report[c]={}
        for variant in sorted({r['variant'] for r in res}):
            rr=[r for r in res if r['cohort']==c and r['variant']==variant]
            z={k:sum(r[k] for r in rr) for k in metrics(np.zeros(S.shape,bool),np.zeros(S.shape,bool),np.zeros(S.shape,bool),np.zeros(S.shape,bool))}
            for k in ('depth_n','abs_sum','sq_sum','absrel_sum'):z[k]=sum(r[k] for r in rr)
            z.update(frames=len(rr),episodes=len({r['episode'] for r in rr}),depth_mae=div(z['abs_sum'],z['depth_n']),depth_absrel=div(z['absrel_sum'],z['depth_n']),free_recall=div(z['free_tp'],z['free_ref']),occ_recall=div(z['occ_tp'],z['occ_ref']),false_free=div(z['free_false'],z['occ_ref']),free_known_precision=div(z['free_tp'],z['free_tp']+z['free_false']),occ_known_precision=div(z['occ_tp'],z['occ_tp']+z['occ_false']))
            report[c][variant]=z
    dump(OUT/'summary.json',dict(status='PASS_EXECUTION',scope='Development diagnostics, not independent promotion. Oracle variants evaluator only. Sparse supported reference; unknown not negative. Lattice reconstruction differs from exact frozen surface sampling.',results=report));dump(OUT/'progress.json',dict(status='PASS',episodes=40,frames=1600,elapsed_s=time.monotonic()-start))
    print(json.dumps(report['validation'],indent=2),flush=True)
if __name__=='__main__':main()
