"""Frozen Phase 3 expanded mini diagnostic, with explicit scene provenance.
Run the exact selected rules without fitting or using the consumed holdout.
"""
import csv,json,time
from pathlib import Path
from collections import defaultdict
import numpy as np
import cv2
from pyquaternion import Quaternion
from nuscenes.nuscenes import NuScenes
from ultralytics import YOLO
import evaluate_phase3_depth_only_free_space as base
import evaluate_phase3_semantic_gated_free_space as sem
import evaluate_phase3_actor_occupied_measurements as actor
import evaluate_phase3_yolo_actor_occupancy as yolo
import build_phase3_sparse_occupancy_reference as ref
import evaluate_phase3_integrated_evidence as integrated
from export_phase3_candidate_interface import state_for,metrics,bev
ROOT=base.ROOT
ASSET=Path("/home/michael/DriveScene")
OUT=ROOT/"results/v2/phase3_expanded_mini_diagnostic"
ORIGINAL=ROOT/"results/v2/phase3_candidate_interface/frames"
def detect(detector,im,depth,K,cal,spec):
    result=detector.predict(source=im,conf=yolo.CONFIDENCE,iou=yolo.NMS_IOU,classes=yolo.YOLO_CLASS_IDS,device="cuda",imgsz=yolo.IMAGE_SIZE,verbose=False)[0]
    rows=[]
    if result.boxes is None:return rows
    for bb,conf,cid in zip(result.boxes.xyxy.cpu().numpy(),result.boxes.conf.cpu().numpy(),result.boxes.cls.cpu().numpy()):
        x1,y1,x2,y2=map(float,bb)
        r=dict(x1=x1,y1=y1,x2=x2,y2=y2,confidence=float(conf),class_id=int(cid),measurement_valid="False",grid_valid="False")
        if min(x2-x1,y2-y1)>=12:
            est=actor.robust_object_depth(depth,(x1,y1,x2,y2))
            if est is not None:
                u,v,z,_=est
                p=actor.camera_measurement_to_ego(u,v,z,K,cal)
                _,_,ok=spec.ego_xy_to_grid(p[0],p[1])
                r.update(measurement_valid="True",grid_valid=str(bool(ok)),pred_forward_m=float(p[0]),pred_left_m=float(p[1]))
        rows.append(r)
    return rows
def surface(rows,depth,semantic,K,cal,spec):
    h,w=depth.shape;counts=np.zeros(spec.shape,np.int32)
    R=Quaternion(cal["rotation"]).rotation_matrix;t=np.asarray(cal["translation"])[:,None]
    for r in rows:
        x1,y1,x2,y2=[r[k] for k in ("x1","y1","x2","y2")]
        if min(x2-x1,y2-y1)<12:continue
        xa,xb=np.clip([int(np.ceil(x1+.2*(x2-x1))),int(np.floor(x2-.2*(x2-x1)))+1],0,w)
        ya,yb=np.clip([int(np.ceil(y1+.2*(y2-y1))),int(np.floor(y2-.2*(y2-y1)))+1],0,h)
        u,v=np.meshgrid(np.arange(xa,xb,4),np.arange(ya,yb,4))
        z=depth[v,u];ok=np.isfinite(z)&(z>=1)&(z<80)&(semantic[v,u]==0)
        u,v,z=u[ok],v[ok],z[ok]
        if not len(z):continue
        p=R@np.stack([(u-K[0,2])*z/K[0,0],(v-K[1,2])*z/K[1,1],z])+t
        rr,cc,inside=spec.ego_xy_to_grid(p[0],p[1]);ok=inside&(p[2]>.25)&(p[2]<4.)
        np.add.at(counts,(rr[ok],cc[ok]),1)
    return counts>=1,counts>=3
def summarize(rows):
    keys=["free_recall","false_free","free_known_precision","occupied_recall","false_occupied","occupied_known_precision","occupied_reference_unknown_fraction"]
    result={"frames":len(rows)}
    for k in keys:
        v=[r[k] for r in rows if r[k] is not None]
        result[k]=dict(mean=float(np.mean(v)),median=float(np.median(v)),p10=float(np.percentile(v,10)),p90=float(np.percentile(v,90)),n=len(v)) if v else None
    for k in ("reference_free","reference_occupied","reference_unknown","free_tp","false_free_cells","occupied_tp","false_occupied_cells","predicted_free","predicted_occupied","predicted_occupied_unknown"):
        result[k]=sum(r[k] for r in rows)
    def d(a,b):return a/b if b else None
    result["micro"]={"free_recall":d(result["free_tp"],result["reference_free"]),"false_free":d(result["false_free_cells"],result["reference_occupied"]),"occupied_recall":d(result["occupied_tp"],result["reference_occupied"]),"false_occupied":d(result["false_occupied_cells"],result["reference_free"]),"occupied_known_precision":d(result["occupied_tp"],result["occupied_tp"]+result["false_occupied_cells"]),"free_known_precision":d(result["free_tp"],result["free_tp"]+result["false_free_cells"])}
    return result
def main():
    cfg=base.load_config();spec=base.make_grid_spec(cfg)
    split=json.loads((ASSET/"results/v2/phase2_splits/nuscenes_metric_calibration_split.json").read_text())
    old={s["token"]:s["name"] for s in split["internal_validation_scenes"]}
    extra={s["token"]:s["name"] for s in split["calibration_scenes"]}
    excluded={s["token"] for s in split["final_evaluation_holdout"]}
    assert set(old)=={s["token"] for s in cfg["development_scenes"]} and not (set(old)|set(extra))&excluded
    nusc=NuScenes(version="v1.0-mini",dataroot=cfg["dataroot"],verbose=False)
    scenes={**old,**extra}
    samples=sorted([s for s in nusc.sample if s["scene_token"] in scenes],key=lambda s:(s["scene_token"],s["timestamp"]))
    OUT.mkdir(parents=True,exist_ok=True);(OUT/"frames").mkdir(exist_ok=True);(OUT/"reviews").mkdir(exist_ok=True)
    depth_model,_=base.make_depth_model(ASSET,"cuda");seg,_=sem.load_segformer(sem.DEFAULT_CHECKPOINT,"cuda");detector=YOLO(str(yolo.MODEL_PATH))
    original={p.stem.split("_",1)[1]:p for p in ORIGINAL.glob("*.npz")}
    rows=[];prev=None;parity=[];start=time.perf_counter()
    rr,cc=np.indices(spec.shape);gx,gy=spec.grid_to_ego_center(rr,cc)
    ranges={"all":np.ones(spec.shape,bool),"0-10":gx<10,"10-20":(gx>=10)&(gx<20),"20-40":(gx>=20)&(gx<40),"40-60":(gx>=40)&(gx<60),"60-80":gx>=60}
    for i,s in enumerate(samples):
        tok=s["token"];scene=s["scene_token"];sd=nusc.get("sample_data",s["data"]["CAM_FRONT"]);cal=nusc.get("calibrated_sensor",sd["calibrated_sensor_token"]);pose=nusc.get("ego_pose",sd["ego_pose_token"]);K=np.asarray(cal["camera_intrinsic"],float)
        im=cv2.imread(str(Path(cfg["dataroot"])/sd["filename"]));assert im is not None
        depth=base.predict_depth(depth_model,im);semantic=sem.predict_semantics(seg,im,"cuda")
        det=detect(detector,im,depth,K,cal,spec);boxmask,points=integrated.detection_evidence(det,depth.shape,spec)
        dep=depth.copy();dep[boxmask]=np.nan
        free,_=sem.predict_free_variant(dep,semantic,(1,2,3),K,cal,spec);free &= ~points
        occ,support3=surface(det,depth,semantic,K,cal,spec)
        repeat=np.zeros_like(free);carry=free.copy();unaligned=free.copy()
        if prev is not None and prev[0]==scene and 0<(sd["timestamp"]-prev[1])/1e6<=.75:
            warped=integrated.transform_previous(prev[3],prev[2],pose,spec)
            veto=integrated.projection_veto(boxmask,K,cal,spec)|points
            repeat=free&warped;carry=free|(warped&~veto);unaligned=free|(prev[3]&~veto)
        prev=(scene,sd["timestamp"],pose,free.copy())
        # Reference does not enter any prediction.
        lidar,_,cam_pose=ref.visible_lidar_points_ego(nusc,s,Path(cfg["dataroot"]),cfg)
        ground,_=ref.ground_free_support(spec,lidar,cfg["development_reference"]["ground_abs_z_max_m"])
        ro,_,_=ref.visible_object_occupancy(nusc,s,s["data"]["CAM_FRONT"],cam_pose,spec)
        rf=(ground>0)&~ro;ru=~(rf|ro)
        states={}
        for variant,f,o in (("point",free,points),("surface_1",free,occ),("surface_3",free,support3),("repeat_surface_1",repeat,occ),("aligned_carry",carry,occ),("unaligned_carry",unaligned,occ)):
            state,conflict=state_for(f,o);states[variant]=(state,conflict)
            for band,rm in ranges.items():
                st=state[rm];cf=conflict[rm];fr=rf[rm];oc=ro[rm];un=ru[rm];pf=st==1;po=st==2
                rows.append(dict(token=tok,scene=scenes[scene],cohort="original_dev" if scene in old else "prior_depth_calibration",variant=variant,range=band,**metrics(st,cf,fr,oc,un),reference_free=int(fr.sum()),reference_occupied=int(oc.sum()),reference_unknown=int(un.sum()),free_tp=int((pf&fr).sum()),false_free_cells=int((pf&oc).sum()),occupied_tp=int((po&oc).sum()),false_occupied_cells=int((po&fr).sum()),predicted_free=int(pf.sum()),predicted_occupied=int(po.sum()),predicted_occupied_unknown=int((po&un).sum())))
        state,conflict=states["surface_1"]
        if tok in original:
            with np.load(original[tok],allow_pickle=False) as z: parity.append({"token":tok,"state_difference_cells":int((state!=z["state"]).sum())})
        np.savez_compressed(OUT/"frames"/f"{i:03d}_{tok}.npz",state=state,conflict=conflict,free_evidence=free,repeated_free_evidence=repeat,occupied_surface_evidence=occ,reference_free=rf,reference_occupied=ro)
        if i%20==0:
            truth=np.zeros(spec.shape,np.uint8);truth[rf]=1;truth[ro]=2
            panel=np.hstack([integrated.image_panel(im,scenes[scene],640,408),bev(state,conflict,"Selected candidate"),bev(truth,np.zeros_like(rf),"Sparse reference")])
            cv2.imwrite(str(OUT/"reviews"/f"{i:03d}_{scenes[scene]}.jpg"),panel)
        if (i+1)%25==0 or i+1==len(samples): print(f"Processed {i+1}/{len(samples)} elapsed={time.perf_counter()-start:.1f}s",flush=True)
    with (OUT/"per_frame_range_metrics.csv").open("w") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    variants=sorted({r["variant"] for r in rows})
    report={"frames":len(samples),"scenes":sorted(scenes.values()),"excluded":split["final_evaluation_holdout"],"parity":{"frames":len(parity),"total_different_cells":sum(x["state_difference_cells"] for x in parity),"max_difference_cells":max(x["state_difference_cells"] for x in parity)},"cohorts":{},"per_scene":{},"per_range":{},"limits":"Frozen candidate diagnostic only; six added scenes previously used in depth calibration; not an independent test. Sparse reference UNKNOWN is not negative. Correlated frames and cells; no IID confidence intervals."}
    for cohort in ("all","original_dev","prior_depth_calibration"):
        report["cohorts"][cohort]={v:summarize([r for r in rows if r["variant"]==v and r["range"]=="all" and (cohort=="all" or r["cohort"]==cohort)]) for v in variants}
    for scene_name in scenes.values():
        report["per_scene"][scene_name]=summarize([r for r in rows if r["scene"]==scene_name and r["variant"]=="surface_1" and r["range"]=="all"])
    for band in ranges:
        report["per_range"][band]=summarize([r for r in rows if r["variant"]=="surface_1" and r["range"]==band])
    (OUT/"summary.json").write_text(json.dumps(report,indent=2,allow_nan=False))
    print(json.dumps({"frames":report["frames"],"parity":report["parity"],"cohorts":{c:{k:v["mean"] for k,v in vals["surface_1"].items() if isinstance(v,dict) and "mean" in v} for c,vals in report["cohorts"].items()}},indent=2))
if __name__=="__main__":main()
