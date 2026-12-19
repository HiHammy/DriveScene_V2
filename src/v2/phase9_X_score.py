"""Phase 9C evaluator. Reference-only depth/cuboids; cannot enter predictor."""
import argparse,csv,json,collections,time
from pathlib import Path
import cv2,numpy as np
from scipy.optimize import linear_sum_assignment
from phase9_carla_geometry import ds_ego_from_optical,ds_world_from_ego,ds_world_points,apply
from phase3_occupancy_grid import OccupancyGridSpec
from phase9_C_predict import ROOT,sha,dump,rows
from phase9_X_adapt import X,COLLECTION,M,check
import os
DATA=COLLECTION
OUT=X/os.environ["PHASE9_X_VARIANT"]/"9C"
assert os.environ["PHASE9_X_VARIANT"] in ("original","adapted")

SPEC=OccupancyGridSpec(x_min_m=0,x_max_m=80,y_min_m=-25,y_max_m=25,resolution_m=.5)
BANDS=[(1,10),(10,20),(20,40),(40,60),(60,80)]
def raster(p):
    m=np.zeros(SPEC.shape,bool)
    if len(p):
        rr,cc,ok=SPEC.ego_xy_to_grid(p[:,0],p[:,1]);m[rr[ok],cc[ok]]=True
    return m
def decode(path):
    b=cv2.imread(str(path),cv2.IMREAD_COLOR);assert b is not None
    b=b[2::4,2::4].astype(np.float64)
    return 1000*(b[:,:,2]+256*b[:,:,1]+65536*b[:,:,0])/(256**3-1)
def ray_box(o,d,half):
    parallel=np.abs(d)<1e-10
    bad=np.any(parallel&(np.abs(o)>half),axis=-1)
    with np.errstate(divide='ignore',invalid='ignore'):
        a=(-half-o)/d;b=(half-o)/d
    lo=np.where(parallel,-np.inf,np.minimum(a,b)).max(-1)
    hi=np.where(parallel,np.inf,np.maximum(a,b)).min(-1)
    return lo,hi,(~bad)&(hi>=np.maximum(lo,0))&(hi>0)
def box(mask,u,v):
    if not mask.any():return None
    return [float(u[mask].min()-2),float(v[mask].min()-2),float(u[mask].max()+2),float(v[mask].max()+2)]
def iou(a,b):
    c=max(0,min(a[2],b[2])-max(a[0],b[0]))*max(0,min(a[3],b[3])-max(a[1],b[1]))
    return c/((a[2]-a[0])*(a[3]-a[1])+(b[2]-b[0])*(b[3]-b[1])-c) if c else 0.
def compatible(actor,c):
    if actor.startswith('walker.'):return c==0
    if 'carlamotors' in actor:return c in (5,7)
    if actor.startswith('vehicle.'):return c==2
    return False
def write(path,rr):
    assert rr
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rr[0]));w.writeheader();w.writerows(rr)
def ratio(n,d):return float(n/d) if d else None
def summary(rs):
    sums={k:sum(r[k] for r in rs) for k in ('depth_n','abs_sum','sq_sum','absrel_sum','ground_ref','surface_ref','free_tp','false_free_surface','occ_tp','false_occ_ground','pred_free','pred_occ','pred_free_unknown','pred_occ_unknown','visible_actors','matched_actors','detections','semantic_ground_hits','semantic_ground_n')}
    s=sums.copy();s.update(frames=len(rs),depth_mae_m=ratio(s['abs_sum'],s['depth_n']),depth_rmse_m=np.sqrt(s['sq_sum']/s['depth_n']).item() if s['depth_n'] else None,depth_absrel=ratio(s['absrel_sum'],s['depth_n']),free_recall=ratio(s['free_tp'],s['ground_ref']),false_free_visible_surface=ratio(s['false_free_surface'],s['surface_ref']),occupied_surface_recall=ratio(s['occ_tp'],s['surface_ref']),occupied_known_precision=ratio(s['occ_tp'],s['occ_tp']+s['false_occ_ground']),free_known_precision=ratio(s['free_tp'],s['free_tp']+s['false_free_surface']),visible_actor_detection_recall=ratio(s['matched_actors'],s['visible_actors']),ground_semantic_support=ratio(s['semantic_ground_hits'],s['semantic_ground_n']))
    return s
def main():
    p=argparse.ArgumentParser();p.add_argument('split',choices=['development','holdout']);p.add_argument('--smoke',action='store_true');a=p.parse_args()
    assert not(a.smoke and a.split!='development')
    assert a.split=='holdout' and not a.smoke
    check()
    assert json.loads((COLLECTION/'summary.json').read_text())['status']=='PASS'
    for variant in ('original','adapted'):
        pp=json.loads((X/variant/'9C/holdout/predictions/progress.json').read_text())
        assert pp['status']=='PASS' and pp['frames']==3200 and pp['plan_sha256']==sha(COLLECTION/'fresh_plan.json') and pp['adapter_protocol_sha256']==sha(M/'protocol.json')
    work=OUT/('development_smoke' if a.smoke else a.split);pred=work/'predictions'
    pg=json.loads((pred/'progress.json').read_text());assert pg['status']=='PASS'
    dest=work/'evaluation';dest.mkdir(exist_ok=False)
    allrows=[];objects=[];dr=[];t=time.monotonic()
    for ep in sorted(p for p in pred.iterdir() if p.is_dir()):
        src=DATA/a.split/ep.name;I=src/'input';R=src/'reference'
        K=np.array(json.loads((I/'calibration.json').read_text())['K'])
        actors=collections.defaultdict(list)
        for ar in rows(R/'actor_states.csv'):
            if ar['role']!='ego':actors[ar['frame']].append(ar)
        refs={r['frame']:r for r in rows(R/'reference_sensor_index.csv') if r['depth_path']}
        v,u=np.mgrid[2:900:4,2:1600:4]
        rays=np.stack([(u-K[0,2])/K[0,0],(v-K[1,2])/K[1,1],np.ones_like(u)],axis=-1)
        camrays=np.stack([np.ones_like(u),rays[:,:,0],-rays[:,:,1]],axis=-1)
        frows=[r for r in rows(I/'sensor_frames.csv') if r['primary_2hz']=='1']
        if a.smoke:frows=frows[::10]
        assert len(frows)==len(list(ep.glob('*.npz')))
        for r in frows:
            f=r['frame'];C=np.array(json.loads(r['camera_world_matrix']));E=np.array(json.loads(r['ego_world_matrix']))
            T=ds_ego_from_optical(E,C);d=decode(src/refs[f]['depth_path']);valid=(d>=1)&(d<80)
            pts=(rays*d[:,:,None])@T[:3,:3].T+T[:3,3]
            worldrays=camrays@C[:3,:3].T
            actor_pixels=np.zeros(d.shape,bool);infos=[]
            for ar in actors[f]:
                B=np.array(json.loads(ar['bbox_matrix']));half=np.array(json.loads(ar['bbox_extent_xyz']))
                o=(C[:3,3]-B[:3,3])@B[:3,:3];dire=worldrays@B[:3,:3]
                lo,hi,hit=ray_box(o,dire,half)
                # Depth support inside exact oriented cuboid (+/-0.15m tolerance);
                # proxy for rendered surface, not an instance mask.
                support=valid&hit&(d>=lo-.15)&(d<=hi+.15)
                actor_pixels|=support
                surface=pts[support];eligible=int(support.sum())>=9
                center=apply(np.linalg.inv(ds_world_from_ego(E)),ds_world_points(B[:3,3]).reshape(1,3))[0]
                infos.append(dict(actor=ar,eligible=eligible,support=support,visible_box=box(support,u,v),projected_box=box(hit,u,v),surface=surface,center=center))
            ground=valid&~actor_pixels&(np.abs(pts[:,:,2])<=.25)
            rf=raster(pts[ground]);ro=raster(pts[actor_pixels]);rf &= ~ro
            with np.load(ep/(f+'.npz'),allow_pickle=False) as z:
                pd=z['depth_stride4'];sg=z['semantic'][2::4,2::4];state=z['state']
            assert pd.shape==d.shape and state.shape==SPEC.shape and np.isin(state,[0,1,2]).all()
            detections=json.loads((ep/(f+'.json')).read_text())['detections']
            pf=state==1;po=state==2;unknown=~(rf|ro)
            err=pd-d;good=valid&np.isfinite(pd)
            eligible=[x for x in infos if x['eligible']]
            mat=np.zeros((len(eligible),len(detections)))
            for i,x in enumerate(eligible):
                for j,b in enumerate(detections):
                    if compatible(x['actor']['class'],b['class_id']):
                        val=iou(x['projected_box'],[b[k] for k in ('x1','y1','x2','y2')])
                        mat[i,j]=val if val>=.5 else 0.
            matches={}
            if mat.size:
                ii,jj=linear_sum_assignment(-mat)
                matches={id(eligible[i]):(detections[j],float(mat[i,j])) for i,j in zip(ii,jj) if mat[i,j]>=.5}
            for x in infos:
                b,overlap=matches.get(id(x),(None,None));dist=center_dist=None
                if b is not None and b['measurement_valid']=='True':
                    pxy=np.array([b['pred_forward_m'],b['pred_left_m']])
                    dist=float(np.linalg.norm(x['surface'][:,:2]-pxy,axis=1).min())
                    center_dist=float(np.linalg.norm(x['center'][:2]-pxy))
                objects.append(dict(episode=ep.name,frame=f,actor_id=x['actor']['actor_id'],role=x['actor']['role'],actor_class=x['actor']['class'],visible_support_pixels=int(x['support'].sum()),eligible=int(x['eligible']),matched=int(b is not None),iou=overlap,visible_surface_xy_distance_m=dist,center_xy_offset_m=center_dist))
            rr=dict(episode=ep.name,frame=f,depth_n=int(good.sum()),abs_sum=float(np.abs(err[good]).sum()),sq_sum=float(np.square(err[good]).sum()),absrel_sum=float((np.abs(err[good])/d[good]).sum()),ground_ref=int(rf.sum()),surface_ref=int(ro.sum()),free_tp=int((pf&rf).sum()),false_free_surface=int((pf&ro).sum()),occ_tp=int((po&ro).sum()),false_occ_ground=int((po&rf).sum()),pred_free=int(pf.sum()),pred_occ=int(po.sum()),pred_free_unknown=int((pf&unknown).sum()),pred_occ_unknown=int((po&unknown).sum()),visible_actors=len(eligible),matched_actors=len(matches),detections=len(detections),semantic_ground_hits=int((ground&np.isin(sg,[1,2,3])).sum()),semantic_ground_n=int(ground.sum()))
            allrows.append(rr)
            # Save every scored grid in compact form; reference-only outputs remain separate.
            grid_dir=dest/'grids'/ep.name;grid_dir.mkdir(parents=True,exist_ok=True)
            np.savez_compressed(grid_dir/(f+'.npz'),reference_ground=rf,reference_visible_actor_surface=ro,reference_unknown=unknown)
            if (ep/(f+'.png')).exists():
                from export_phase3_candidate_interface import bev
                refstate=np.zeros(SPEC.shape,np.uint8);refstate[rf]=1;refstate[ro]=2
                panel=cv2.imread(str(ep/(f+'.png')));assert panel is not None
                review=dest/'reviews'/ep.name;review.mkdir(parents=True,exist_ok=True)
                assert cv2.imwrite(str(review/(f+'.png')),np.hstack([panel,bev(refstate,np.zeros(SPEC.shape,bool),'Reference proxy')]))
            for l,h in BANDS:
                m=good&(d>=l)&(d<h)
                dr.append(dict(episode=ep.name,frame=f,range_min=l,range_max=h,n=int(m.sum()),abs_sum=float(np.abs(err[m]).sum()),sq_sum=float(np.square(err[m]).sum()),absrel_sum=float((np.abs(err[m])/d[m]).sum())))
        print('9C evaluation',ep.name,len(allrows),flush=True)
    assert len(allrows)==pg['frames']
    write(dest/'per_frame.csv',allrows);write(dest/'per_actor.csv',objects);write(dest/'depth_ranges.csv',dr)
    result=dict(status='PASS_EXECUTION',scope='Model accuracy measured; no performance promotion gate. Ground geometry proxy not semantic road/lane truth; surface visibility inferred from depth-cuboid support not exact instance masks; reference unknown excluded from precision and recall. Actor detection association uses clipped sampled full cuboid projection IoU>=.5, class compatible, >=9 depth-supported pixels. Center offset not surface error.',overall=summary(allrows),per_episode={e:summary([r for r in allrows if r['episode']==e]) for e in sorted(set(r['episode'] for r in allrows))},elapsed_s=time.monotonic()-t)
    result['family_condition']={}
    for family in ('lead_braking','pedestrian_crossing','occlusion_reappearance','merge_cut_in','weather'):
        for cond in ('challenge','control'):
            rs=[r for r in allrows if ('_'+family+'_') in r['episode'] and r['episode'].endswith('_'+cond)]
            if rs:result['family_condition'][family+'_'+cond]=summary(rs)
    result['depth_ranges']={}
    for l,h in BANDS:
        rs=[r for r in dr if r['range_min']==l];n=sum(r['n'] for r in rs)
        result['depth_ranges'][f'{l}-{h}']=dict(n=n,mae_m=ratio(sum(r['abs_sum'] for r in rs),n),absrel=ratio(sum(r['absrel_sum'] for r in rs),n))
    vals=[r['visible_surface_xy_distance_m'] for r in objects if r['visible_surface_xy_distance_m'] is not None]
    result['actor_surface_xy_distance']=dict(n=len(vals),median_m=float(np.median(vals)) if vals else None,p90_m=float(np.percentile(vals,90)) if vals else None)
    dump(dest/'summary.json',result);print(json.dumps(result['overall'],indent=2),flush=True)
if __name__=='__main__':main()
