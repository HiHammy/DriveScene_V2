"""Phase 3 actor localization diagnostic; dev only, oracle box scaffolding."""
import csv
import json
from pathlib import Path
import numpy as np
import cv2
from nuscenes.nuscenes import NuScenes
from nuscenes.utils.geometry_utils import BoxVisibility
from pyquaternion import Quaternion
from shapely.geometry import Point, box
import evaluate_phase3_actor_occupied_measurements as actor
import evaluate_phase3_depth_only_free_space as base

OUT = actor.ROOT / "results/v2/phase3_actor_ground_contact_diagnostic"
VARIANTS = ("central_depth", "lower_depth", "flat_ground_ray")
def patch_depth(depth, bbox, fraction):
    x1,y1,x2,y2 = bbox
    u = (x1+x2)/2
    v = y1+fraction*(y2-y1)
    r = int(np.clip(.1*min(x2-x1,y2-y1),3,12))
    h,w = depth.shape
    x,y = int(round(u)),int(round(v))
    p = depth[max(0,y-r):min(h,y+r+1),max(0,x-r):min(w,x+r+1)]
    valid = np.isfinite(p)&(p>0)&(p<=80)
    return (u,v,float(np.median(p[valid]))) if valid.any() else None

def ground_ray(bbox,K,calib,h):
    x1,y1,x2,y2 = bbox
    if y2 >= h-2:
        return None
    u=(x1+x2)/2
    ray=np.linalg.solve(K,np.array([u,y2,1.]))
    R=Quaternion(calib["rotation"]).rotation_matrix
    t=np.asarray(calib["translation"],float)
    direction=R@ray
    if direction[2]>=-1e-6:
        return None
    scale=-t[2]/direction[2]
    if not (0<scale<=80):
        return None
    return t+scale*direction

def stats(rows):
    v=[r["distance_m"] for r in rows if r["valid"]]
    return {"eligible":len(rows),"valid":len(v),"coverage":len(v)/len(rows) if rows else None,
            "inside":float(np.mean(np.array(v)<=1e-9)) if v else None,
            "within_0_5m":float(np.mean(np.array(v)<=.5)) if v else None,
            "within_1m":float(np.mean(np.array(v)<=1)) if v else None,
            "median_m":float(np.median(v)) if v else None,
            "p90_m":float(np.percentile(v,90)) if v else None}
def main():
    config=base.load_config()
    dev={x["token"] for x in config["development_scenes"]}
    assert not ({x["name"] for x in config["development_scenes"]}&set(config["consumed_phase2_holdout_scenes"]))
    nusc=NuScenes(version=config["dataset"].split("nuScenes ")[-1],dataroot=config["dataroot"],verbose=False)
    samples=[s for s in nusc.sample if s["scene_token"] in dev]
    model,_=base.make_depth_model(Path("/home/michael/DriveScene"),"cuda")
    rows=[]
    for i,s in enumerate(samples,1):
        cam=s["data"]["CAM_FRONT"]
        sd=nusc.get("sample_data",cam)
        calib=nusc.get("calibrated_sensor",sd["calibrated_sensor_token"])
        pose=nusc.get("ego_pose",sd["ego_pose_token"])
        K=np.asarray(calib["camera_intrinsic"],float)
        im=cv2.imread(str(Path(config["dataroot"])/sd["filename"]))
        h,w=im.shape[:2]
        depth=base.predict_depth(model,im)
        _,boxes,_=nusc.get_sample_data(cam,box_vis_level=BoxVisibility.ANY)
        for b in boxes:
            ann=nusc.get("sample_annotation",b.token)
            category=ann["category_name"]
            if not actor.eligible_category(category):
                continue
            poly=actor.actor_polygon_ego(ann,pose)
            # Restrict reference population to footprints intersecting the configured grid.
            if not poly.intersects(box(0,-25,80,25)):
                continue
            bb=actor.project_camera_box_to_2d(b,K,w,h)
            if bb is None or min(bb[2]-bb[0],bb[3]-bb[1])<12:
                continue
            pts={}
            for name,f in (("central_depth",.5),("lower_depth",.8)):
                p=patch_depth(depth,bb,f)
                pts[name]=actor.camera_measurement_to_ego(*p,K,calib) if p else None
            pts["flat_ground_ray"]=ground_ray(bb,K,calib,h)
            center=actor.global_to_ego(ann["translation"],pose)
            for name,p in pts.items():
                valid=p is not None and np.all(np.isfinite(p))
                distance=float(poly.distance(Point(float(p[0]),float(p[1])))) if valid else None
                rows.append(dict(sample=s["token"],annotation=b.token,category=category,
                    range_bin=actor.range_bin(float(center[0])),variant=name,valid=bool(valid),
                    clipped_bottom=bb[3]>=h-2,distance_m=distance,
                    forward_m=float(p[0]) if valid else None,left_m=float(p[1]) if valid else None))
        if i%20==0 or i==len(samples): print(f"Processed {i}/{len(samples)}",flush=True)
    common=set.intersection(*[{(r["sample"],r["annotation"]) for r in rows if r["variant"]==n and r["valid"]} for n in VARIANTS])
    report={"frames":len(samples),"common_valid_actors":len(common),"all":{},"common":{},"common_by_range":{},"common_by_category":{},
            "limits":"Exact 2D box scaffolding; flat ground assumed at ego z=0; bottom clipping rejected; footprint intersects grid; dev only."}
    for n in VARIANTS:
        v=[r for r in rows if r["variant"]==n]
        c=[r for r in v if (r["sample"],r["annotation"]) in common]
        report["all"][n]=stats(v);report["common"][n]=stats(c)
        report["common_by_range"][n]={k:stats([r for r in c if r["range_bin"]==k]) for k in sorted({r["range_bin"] for r in c})}
        report["common_by_category"][n]={k:stats([r for r in c if r["category"]==k]) for k in sorted({r["category"] for r in c})}
    OUT.mkdir(parents=True,exist_ok=True)
    with (OUT/"measurements.csv").open("w") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    (OUT/"summary.json").write_text(json.dumps(report,indent=2,allow_nan=False))
    print(json.dumps({"common_valid_actors":len(common),"all":report["all"],"common":report["common"]},indent=2))
if __name__=="__main__": main()
