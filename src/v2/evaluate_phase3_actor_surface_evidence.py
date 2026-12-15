"""Phase 3 multi-pixel actor surface evidence ablation (development only).
Compare frozen point baseline to backprojected inner-box non-road elevated
pixels, with and without depth coherence. No annotation fields enter inference.
A cell hit is surface evidence, not a physical footprint or certified occupancy.
"""
import csv,json
from collections import defaultdict
from pathlib import Path
import cv2
import numpy as np
from nuscenes.nuscenes import NuScenes
from pyquaternion import Quaternion
import evaluate_phase3_depth_only_free_space as base
import evaluate_phase3_semantic_gated_free_space as sem
import evaluate_phase3_actor_occupied_measurements as actor
from evaluate_phase3_integrated_evidence import bev,image_panel
ROOT=base.ROOT
OUT=ROOT/"results/v2/phase3_actor_surface_evidence"
DET=ROOT/"results/v2/phase3_yolo_actor_occupancy/per_detection_measurements.csv"
def ratio(a,b):return float(a/b) if b else None
def score(mask,rf,ro,ru):
    tp=int((mask&ro).sum());fp=int((mask&rf).sum())
    return dict(predicted=int(mask.sum()),hits=tp,free_conflicts=fp,unknown=int((mask&ru).sum()),known_precision=ratio(tp,tp+fp),occupied_recall=ratio(tp,int(ro.sum())),false_occupied_free=ratio(fp,int(rf.sum())))
def main():
    cfg=base.load_config();spec=base.make_grid_spec(cfg)
    assert not ({x["name"] for x in cfg["development_scenes"]}&set(cfg["consumed_phase2_holdout_scenes"]))
    nusc=NuScenes(version=cfg["dataset"].split("nuScenes ")[-1],dataroot=cfg["dataroot"],verbose=False)
    tokens={x["token"] for x in cfg["development_scenes"]}
    samples=sorted([s for s in nusc.sample if s["scene_token"] in tokens],key=lambda s:(s["scene_token"],s["timestamp"]))
    det=defaultdict(list)
    with DET.open() as f:
        for r in csv.DictReader(f):det[r["sample_token"]].append(r)
    depth_model,_=base.make_depth_model(Path("/home/michael/DriveScene"),"cuda")
    seg,_=sem.load_segformer(sem.DEFAULT_CHECKPOINT,"cuda")
    OUT.mkdir(parents=True,exist_ok=True);(OUT/"frames").mkdir(exist_ok=True)
    all_rows=[];names=("point","surface_1","surface_3","coherent_3")
    rr,cc=np.indices(spec.shape);gx,gy=spec.grid_to_ego_center(rr,cc)
    for i,s in enumerate(samples):
        sd=nusc.get("sample_data",s["data"]["CAM_FRONT"])
        cal=nusc.get("calibrated_sensor",sd["calibrated_sensor_token"])
        K=np.asarray(cal["camera_intrinsic"]);R=Quaternion(cal["rotation"]).rotation_matrix;t=np.asarray(cal["translation"])[:,None]
        im=cv2.imread(str(Path(cfg["dataroot"])/sd["filename"]))
        depth=base.predict_depth(depth_model,im);semantic=sem.predict_semantics(seg,im,"cuda")
        h,w=depth.shape;counts=np.zeros(spec.shape,np.int32);coherent=counts.copy();points=counts.astype(bool)
        for r in det[s["token"]]:
            x1,y1,x2,y2=[float(r[k]) for k in ("x1","y1","x2","y2")]
            if r["measurement_valid"]=="True" and r["grid_valid"]=="True":
                pr,pc,ok=spec.ego_xy_to_grid(float(r["pred_forward_m"]),float(r["pred_left_m"]))
                if ok:points[pr,pc]=True
            if min(x2-x1,y2-y1)<12:continue
            xa,xb=np.clip([int(np.ceil(x1+.2*(x2-x1))),int(np.floor(x2-.2*(x2-x1)))+1],0,w)
            ya,yb=np.clip([int(np.ceil(y1+.2*(y2-y1))),int(np.floor(y2-.2*(y2-y1)))+1],0,h)
            u,v=np.meshgrid(np.arange(xa,xb,4),np.arange(ya,yb,4))
            z=depth[v,u];ok=np.isfinite(z)&(z>=1)&(z<80)&(semantic[v,u]==0)
            u,v,z=u[ok],v[ok],z[ok]
            if not len(z):continue
            p=R@np.stack([(u-K[0,2])*z/K[0,0],(v-K[1,2])*z/K[1,1],z])+t
            row,col,inside=spec.ego_xy_to_grid(p[0],p[1]);ok=inside&(p[2]>.25)&(p[2]<4.)
            np.add.at(counts,(row[ok],col[ok]),1)
            est=actor.robust_object_depth(depth,(x1,y1,x2,y2))
            if est is not None:
                center_z=est[2];k=ok&(np.abs(z-center_z)<=max(1.,.1*center_z))
                np.add.at(coherent,(row[k],col[k]),1)
        masks=dict(point=points,surface_1=counts>=1,surface_3=counts>=3,coherent_3=coherent>=3)
        rf,ro,ru=base.load_reference(s["token"],spec)
        for name,mask in masks.items():
            for label,range_mask in (("all",np.ones(spec.shape,bool)),("0-20",gx<20),("20-40",(gx>=20)&(gx<40)),("40-80",gx>=40)):
                all_rows.append(dict(token=s["token"],scene=s["scene_token"],variant=name,range=label,**score(mask&range_mask,rf&range_mask,ro&range_mask,ru&range_mask)))
        np.savez_compressed(OUT/"frames"/f"{i:03d}_{s['token']}.npz",**masks)
        if i%10==0 or i+1==len(samples):
            empty=np.zeros(spec.shape,bool)
            panel=np.hstack([image_panel(im,"Camera"),bev(empty,points,spec,"Point"),bev(empty,masks["surface_3"],spec,"Surface >=3"),bev(empty,masks["coherent_3"],spec,"Coherent >=3"),bev(rf,ro,spec,"Sparse reference")])
            cv2.imwrite(str(OUT/f"review_{i:03d}.jpg"),panel)
            print(f"Processed {i+1}/{len(samples)}",flush=True)
    summary={}
    for name in names:
        summary[name]={}
        for label in ("all","0-20","20-40","40-80"):
            rows=[r for r in all_rows if r["variant"]==name and r["range"]==label]
            summary[name][label]={k:float(np.mean([r[k] for r in rows if r[k] is not None])) if any(r[k] is not None for r in rows) else None for k in ("predicted","hits","free_conflicts","unknown","known_precision","occupied_recall","false_occupied_free")}
    report={"frames":len(samples),"variants":summary,"limits":"Development only. Sparse unknown excluded from known precision. Above-ground non-road pixels within detector inner box are uncalibrated actor surface hypotheses. Repeated pixels are not independent observations."}
    (OUT/"summary.json").write_text(json.dumps(report,indent=2,allow_nan=False))
    with (OUT/"per_frame.csv").open("w") as f:
        writer=csv.DictWriter(f,fieldnames=list(all_rows[0]));writer.writeheader();writer.writerows(all_rows)
    print(json.dumps({n:summary[n]["all"] for n in names},indent=2))
if __name__=="__main__":main()
