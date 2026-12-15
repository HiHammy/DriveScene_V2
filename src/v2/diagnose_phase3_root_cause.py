"""Development-only Phase 3 root cause diagnostic. No fitting, no test access.
Oracle boxes/ray intersections and LiDAR are evaluation scaffolding only."""
import csv,json,time
from collections import defaultdict
from pathlib import Path
import cv2,numpy as np
from pyquaternion import Quaternion
from nuscenes.nuscenes import NuScenes
from nuscenes.utils.geometry_utils import BoxVisibility,points_in_box
from nuscenes.utils.data_classes import Box
from ultralytics import YOLO
import evaluate_phase3_expanded_mini as ex
import evaluate_phase3_depth_only_free_space as base
import evaluate_phase3_semantic_gated_free_space as sem
import evaluate_phase3_actor_occupied_measurements as actor
import evaluate_phase3_yolo_actor_occupancy as yolo
import build_phase3_sparse_occupancy_reference as ref
import evaluate_phase3_integrated_evidence as integ
from export_phase3_candidate_interface import state_for
OUT=ex.ROOT/"results/v2/phase3_root_cause_dev"
def footprint(ann,pose,spec):
    b=Box(ann["translation"],ann["size"],Quaternion(ann["rotation"]))
    xy=ref.global_to_ego(b.bottom_corners(),pose)
    r=(xy[0]-spec.x_min_m)/spec.resolution_m
    c=(xy[1]-spec.y_min_m)/spec.resolution_m
    m=np.zeros(spec.shape,np.uint8)
    if not (np.all(r<0) or np.all(r>=spec.rows) or np.all(c<0) or np.all(c>=spec.cols)):
        cv2.fillPoly(m,[np.rint(np.column_stack([c,r])).astype(np.int32)],1)
    return m.astype(bool)
def uv_grid(bb,h,w):
    x1,y1,x2,y2=bb
    if min(x2-x1,y2-y1)<12:return np.empty(0,int),np.empty(0,int)
    xa,xb=np.clip([int(np.ceil(x1+.2*(x2-x1))),int(np.floor(x2-.2*(x2-x1)))+1],0,w)
    ya,yb=np.clip([int(np.ceil(y1+.2*(y2-y1))),int(np.floor(y2-.2*(y2-y1)))+1],0,h)
    u,v=np.meshgrid(np.arange(xa,xb,4),np.arange(ya,yb,4))
    return u.ravel(),v.ravel()
def rays(u,v,K):
    return np.stack([(u-K[0,2])/K[0,0],(v-K[1,2])/K[1,1],np.ones(len(u))])
def oracle_z(box,d):
    # Ray vs oriented annotation cuboid, optical-axis Z. Occlusion NOT modeled.
    R=box.orientation.rotation_matrix
    o=-R.T@np.asarray(box.center)
    q=R.T@d
    half=np.asarray(box.wlh)[[1,0,2]]/2
    parallel=np.abs(q)<1e-10
    bad=np.any(parallel & (np.abs(o[:,None])>half[:,None]),axis=0)
    with np.errstate(divide="ignore",invalid="ignore"):
        a=(-half[:,None]-o[:,None])/q;b=(half[:,None]-o[:,None])/q
    lo=np.where(parallel,-np.inf,np.minimum(a,b)).max(axis=0)
    hi=np.where(parallel,np.inf,np.maximum(a,b)).min(axis=0)
    z=np.where((~bad)&(hi>=lo)&(lo>0),lo,np.nan)
    return z
def raster(d,z,sg,R,t,spec,semantic_gate=True,height_gate=True):
    ok=np.isfinite(z)&(z>=1)&(z<80)
    if semantic_gate:ok &= sg==0
    p=R@(d[:,ok]*z[ok])+t
    rr,cc,inside=spec.ego_xy_to_grid(p[0],p[1])
    if height_gate:inside &= (p[2]>.25)&(p[2]<4.)
    m=np.zeros(spec.shape,bool);m[rr[inside],cc[inside]]=True
    return m
def summary(rows,fields):
    result={}
    for k in fields:
        hit=sum(r[k] for r in rows);den=sum(r["reference"] for r in rows)
        result[k]={"hits":hit,"reference":den,"micro":hit/den if den else None,"macro":float(np.mean([r[k]/r["reference"] for r in rows if r["reference"]])) if den else None}
    return result
def csvout(path,rows):
    with path.open("w") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def main():
    cfg=base.load_config();spec=base.make_grid_spec(cfg);names={x["token"]:x["name"] for x in cfg["development_scenes"]}
    assert set(names.values())=={"scene-0655","scene-0796"}
    assert not set(names.values())&set(cfg["consumed_phase2_holdout_scenes"])
    nusc=NuScenes(version="v1.0-mini",dataroot=cfg["dataroot"],verbose=False)
    samples=sorted([s for s in nusc.sample if s["scene_token"] in names],key=lambda s:(s["scene_token"],s["timestamp"]))
    assert len(samples)==81
    OUT.mkdir(exist_ok=False,parents=True)
    depth_model,_=base.make_depth_model(ex.ASSET,"cuda");seg,_=sem.load_segformer(sem.DEFAULT_CHECKPOINT,"cuda");detector=YOLO(str(yolo.MODEL_PATH))
    original={p.stem.split("_",1)[1]:p for p in ex.ORIGINAL.glob("*.npz")}
    frames=[];objects=[];st=time.perf_counter()
    for i,s in enumerate(samples):
        tok=s["token"];cam=s["data"]["CAM_FRONT"];sd=nusc.get("sample_data",cam);cal=nusc.get("calibrated_sensor",sd["calibrated_sensor_token"]);pose=nusc.get("ego_pose",sd["ego_pose_token"]);K=np.asarray(cal["camera_intrinsic"],float);R=Quaternion(cal["rotation"]).rotation_matrix;t=np.asarray(cal["translation"])[:,None]
        im=cv2.imread(str(Path(cfg["dataroot"])/sd["filename"]));assert im is not None
        depth=base.predict_depth(depth_model,im);semantic=sem.predict_semantics(seg,im,"cuda");h,w=depth.shape
        det=ex.detect(detector,im,depth,K,cal,spec);bboxes=[tuple(r[k] for k in ("x1","y1","x2","y2")) for r in det]
        boxmask,points=integ.detection_evidence(det,depth.shape,spec);dep=depth.copy();dep[boxmask]=np.nan
        free,_=sem.predict_free_variant(dep,semantic,(1,2,3),K,cal,spec);free &= ~points
        occ,_=ex.surface(det,depth,semantic,K,cal,spec);state,_=state_for(free,occ)
        with np.load(original[tok],allow_pickle=False) as stored:
            assert np.array_equal(state,stored["state"]),tok
        rf,ro,ru=base.load_reference(tok,spec)
        union=np.zeros(spec.shape,bool);gt=[];all_gt=[]
        _,boxes,_=nusc.get_sample_data(cam,box_vis_level=BoxVisibility.ANY)
        for box in boxes:
            ann=nusc.get("sample_annotation",box.token);m=footprint(ann,pose,spec);union |=m
            if not m.any():continue
            bb=actor.project_camera_box_to_2d(box,K,w,h)
            x=ref.global_to_ego(np.asarray(ann["translation"]),pose)[0]
            row=dict(box=box,ann=ann,mask=m,bbox=bb,category=ann["category_name"],forward=float(x))
            all_gt.append(row)
            if bb is not None and min(bb[2]-bb[0],bb[3]-bb[1])>=12:gt.append(row)
        assert np.array_equal(union,ro),tok
        matches,_,_=yolo.associate_detections([dict(bbox=b,class_id=r["class_id"]) for b,r in zip(bboxes,det)],gt)
        matched={m["gt_index"]:di for di,m in matches.items()}
        gt_index={x["ann"]["token"]:j for j,x in enumerate(gt)}
        def calc(bb,box=None):
            u,v=uv_grid(bb,h,w);d=rays(u,v,K);z=depth[v,u];sg=semantic[v,u]
            result={"normal":raster(d,z,sg,R,t,spec),"no_semantic":raster(d,z,sg,R,t,spec,False,True),"no_height":raster(d,z,sg,R,t,spec,True,False),"neither":raster(d,z,sg,R,t,spec,False,False)}
            if box is not None:
                oz=oracle_z(box,d);common=np.isfinite(oz)&(oz>=1)&(oz<80)
                result["common_pred"]=raster(d[:,common],z[common],sg[common],R,t,spec,False,False)
                result["oracle_depth"]=raster(d[:,common],oz[common],sg[common],R,t,spec,False,False)
                result["oracle_depth_gated"]=raster(d[:,common],oz[common],sg[common],R,t,spec,True,True)
            return result
        d_masks=[calc(bb) for bb in bboxes]
        d_union={k:np.logical_or.reduce([x[k] for x in d_masks]) if d_masks else np.zeros(spec.shape,bool) for k in ("normal","no_semantic","no_height","neither")}
        assert np.array_equal(d_union["normal"],occ)
        g_union={k:np.zeros(spec.shape,bool) for k in ("normal","no_semantic","no_height","neither","common_pred","oracle_depth","oracle_depth_gated")}
        lidar,_,_=ref.visible_lidar_points_ego(nusc,s,Path(cfg["dataroot"]),cfg)
        lidar_cam=R.T@(lidar-t)
        lidar_union=np.zeros(spec.shape,bool)
        for g in all_gt:
            m=g["mask"];ann=g["ann"];j=gt_index.get(ann["token"]);di=matched.get(j)
            row={"token":tok,"scene":names[s["scene_token"]],"annotation":ann["token"],"category":g["category"],"forward":g["forward"],"eligible":int(j is not None),"matched":int(di is not None),"reference":int(m.sum()),"baseline_any":int((occ&m).sum()),"selected":int(((state==2)&m).sum())}
            for k in d_union:row["det_"+k]=int((d_masks[di][k]&m).sum()) if di is not None else 0
            gr=calc(g["bbox"],g["box"]) if j is not None else {}
            for k in g_union:
                if k in gr:g_union[k]|=gr[k]
                row["gt_"+k]=int((gr[k]&m).sum()) if k in gr else 0
            keep=points_in_box(g["box"],lidar_cam)
            pp=lidar[:,keep];rr,cc,ok=spec.ego_xy_to_grid(pp[0],pp[1]);lm=np.zeros(spec.shape,bool);lm[rr[ok],cc[ok]]=True
            lidar_union |= lm;row["lidar_surface"]=int((lm&m).sum());row["lidar_points"]=int(keep.sum());objects.append(row)
        masks={"selected":state==2,"baseline_any":occ,**{"det_"+k:v for k,v in d_union.items()},**{"gt_"+k:v for k,v in g_union.items()},"lidar_surface":lidar_union}
        row={"token":tok,"scene":names[s["scene_token"]],"reference":int(ro.sum()),"reference_free":int(rf.sum()),"reference_unknown":int(ru.sum())}
        for k,v in masks.items():
            row[k]=int((v&ro).sum());row[k+"_free"]=int((v&rf).sum());row[k+"_unknown"]=int((v&ru).sum());row[k+"_pred"]=int(v.sum())
        frames.append(row)
        if (i+1)%10==0 or i==80:print(f"{i+1}/81 frames, {time.perf_counter()-st:.1f}s",flush=True)
    csvout(OUT/"per_frame.csv",frames);csvout(OUT/"per_actor.csv",objects)
    fields=list(masks);ofields=["baseline_any","selected","det_normal","det_no_semantic","det_no_height","det_neither","gt_normal","gt_no_semantic","gt_no_height","gt_neither","gt_common_pred","gt_oracle_depth","gt_oracle_depth_gated","lidar_surface"]
    def obj_summary(xs):
        return {"actors":len(xs),"eligible":sum(x["eligible"] for x in xs),"matched":sum(x["matched"] for x in xs),"supported_lidar":sum(x["lidar_points"]>0 for x in xs),"metrics":summary(xs,ofields)}
    groups={}
    for k in sorted({x["category"] for x in objects}):groups[k]=obj_summary([x for x in objects if x["category"]==k])
    ranges={}
    for low,hi in [(0,10),(10,20),(20,40),(40,80)]:
        ranges[f"{low}-{hi}"]=obj_summary([x for x in objects if low<=x["forward"]<hi])
    report={"frames":81,"scenes":list(names.values()),"seconds":time.perf_counter()-st,"parity":"81 selected state grids and reference occupied unions exactly reproduced","frame_union":summary(frames,fields),"frame_extra":{k:{s:sum(r[k+"_"+s] for r in frames) for s in ("free","unknown","pred")} for k in fields},"actors":obj_summary(objects),"eligible_actors":obj_summary([x for x in objects if x["eligible"]]),"matched_actors":obj_summary([x for x in objects if x["matched"]]),"by_class":groups,"by_range":ranges,"limitations":"Oracle projected boxes and ray-cuboid intersections are privileged and ignore occlusion; same-ray oracle depth compares only rays hitting cuboid. LiDAR support is sparse, not dense visible-camera truth. Per-actor footprints may overlap; actor totals not unique grid cells. Ablations interact, not additive causal shares. No independent data accessed or tuning performed."}
    (OUT/"summary.json").write_text(json.dumps(report,indent=2,allow_nan=False))
    print(json.dumps({"seconds":report["seconds"],"frame_union":report["frame_union"],"frame_extra":report["frame_extra"],"actors":{k:v for k,v in report["actors"].items() if k!="metrics"},"eligible":report["eligible_actors"]["metrics"],"matched":report["matched_actors"]["metrics"]},indent=2),flush=True)
if __name__=="__main__":main()
