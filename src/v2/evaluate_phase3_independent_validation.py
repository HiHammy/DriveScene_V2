"""One-time independent Phase 3 evaluation, frozen candidate a8764db.
All mini scenes excluded; official validation only. No training or tuning.
Per-scene CSV checkpoints make an interrupted run resumable.
"""
import csv, hashlib, json, time, gc, subprocess
from pathlib import Path
from collections import defaultdict
import cv2
import numpy as np
from pyquaternion import Quaternion
from nuscenes.nuscenes import NuScenes
from nuscenes.utils import splits
from ultralytics import YOLO
import evaluate_phase3_expanded_mini as frozen

ROOT=frozen.ROOT
PREP=ROOT/"results/v2/phase3_trainval_preparation"
OUT=ROOT/"results/v2/phase3_independent_validation"
DATA=Path("/home/michael/datasets/nuscenes_trainval")
ASSET=frozen.ASSET
base,sem,actor,yolo,ref,integrated=frozen.base,frozen.sem,frozen.actor,frozen.yolo,frozen.ref,frozen.integrated
def write_json(path,obj):
    tmp=path.with_suffix(path.suffix+".tmp")
    tmp.write_text(json.dumps(obj,indent=2,allow_nan=False));tmp.replace(path)
def write_csv(path,rows):
    tmp=path.with_suffix(path.suffix+".tmp")
    with tmp.open("w") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    tmp.replace(path)
def sha(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
    return h.hexdigest()
def main():
    verification=json.loads((PREP/"dataset_verification.json").read_text())
    manifest=json.loads((PREP/"frozen_independent_validation_scenes.json").read_text())
    assert verification["complete"] and len(manifest)==verification["independent_validation_scenes"]
    mini={s["name"] for s in json.loads((ASSET.parent/"datasets/nuscenes/v1.0-mini/scene.json").read_text())}
    assert {r["name"] for r in manifest}==set(splits.val)-mini
    names={r["token"]:r["name"] for r in manifest}
    cfg=base.load_config();cfg["dataroot"]=str(DATA);cfg["dataset"]="nuScenes v1.0-trainval"
    spec=base.make_grid_spec(cfg)
    OUT.mkdir(parents=True,exist_ok=True)
    for folder in ("scenes","frames","reviews"): (OUT/folder).mkdir(exist_ok=True)
    depth_path=ASSET/"models/v2/phase2_metric_depth_head_finetune_run2/epoch1_range_balanced.pth"
    paths=[depth_path,sem.DEFAULT_CHECKPOINT,yolo.MODEL_PATH,ROOT/"src/v2/evaluate_phase3_expanded_mini.py",ROOT/"src/v2/evaluate_phase3_integrated_evidence.py",ROOT/"src/v2/evaluate_phase3_semantic_gated_free_space.py",ROOT/"src/v2/build_phase3_sparse_occupancy_reference.py",ROOT/"src/v2/evaluate_phase3_depth_only_free_space.py",ROOT/"src/v2/export_phase3_candidate_interface.py",ROOT/"src/v2/evaluate_phase3_actor_occupied_measurements.py",ROOT/"src/v2/evaluate_phase3_yolo_actor_occupancy.py",ROOT/"src/v2/phase3_occupancy_grid.py",ROOT/"configs/v2/phase3_occupancy.json",Path(__file__),PREP/"frozen_independent_validation_scenes.json"]
    provenance={"candidate_commit":"a8764db","sha256":{str(p):sha(p) for p in paths},"scenes":len(names),"expected_frames":verification["independent_validation_samples"],"policy":"official validation excluding every mini scene; selected surface_1 and predeclared comparison variants; no tuning"}
    if (OUT/"provenance.json").exists():assert json.loads((OUT/"provenance.json").read_text())==provenance,"Frozen inputs changed"
    else:write_json(OUT/"provenance.json",provenance)
    print("Loading full trainval metadata...",flush=True)
    nusc=NuScenes(version="v1.0-trainval",dataroot=str(DATA),verbose=False)
    groups=defaultdict(list)
    for s in nusc.sample:
        if s["scene_token"] in names:groups[s["scene_token"]].append(s)
    assert set(groups)==set(names) and sum(map(len,groups.values()))==provenance["expected_frames"]
    depth_model,_=base.make_depth_model(ASSET,"cuda");seg,_=sem.load_segformer(sem.DEFAULT_CHECKPOINT,"cuda");detector=YOLO(str(yolo.MODEL_PATH))
    rr,cc=np.indices(spec.shape);gx,gy=spec.grid_to_ego_center(rr,cc)
    ranges={"all":np.ones(spec.shape,bool),"0-10":gx<10,"10-20":(gx>=10)&(gx<20),"20-40":(gx>=20)&(gx<40),"40-60":(gx>=40)&(gx<60),"60-80":gx>=60}
    variants=("point","surface_1","surface_3","repeat_surface_1","aligned_carry","unaligned_carry")
    t0=time.monotonic();done=0;total=provenance["expected_frames"]
    scene_info={}
    for index,(scene,name) in enumerate(sorted(names.items(),key=lambda x:x[1]),1):
        samples=sorted(groups[scene],key=lambda s:s["timestamp"])
        meta=nusc.get("scene",scene);log=nusc.get("log",meta["log_token"])
        scene_info[name]={"description":meta["description"],"location":log["location"],"frames":len(samples)}
        path=OUT/"scenes"/f"{name}.csv"
        if path.exists():
            with path.open() as f: existing=list(csv.DictReader(f))
            assert len(existing)==len(samples)*len(ranges)*len(variants) and {r["token"] for r in existing}=={s["token"] for s in samples}
            done+=len(samples);print(f"Resume {index}/{len(names)} {name}; {done}/{total}",flush=True);continue
        rows=[];prev=None
        for i,s in enumerate(samples):
            tok=s["token"];sd=nusc.get("sample_data",s["data"]["CAM_FRONT"]);cal=nusc.get("calibrated_sensor",sd["calibrated_sensor_token"]);pose=nusc.get("ego_pose",sd["ego_pose_token"]);K=np.asarray(cal["camera_intrinsic"],float)
            im=cv2.imread(str(DATA/sd["filename"]));assert im is not None
            depth=base.predict_depth(depth_model,im);semantic=sem.predict_semantics(seg,im,"cuda")
            det=frozen.detect(detector,im,depth,K,cal,spec);boxmask,points=integrated.detection_evidence(det,depth.shape,spec)
            dep=depth.copy();dep[boxmask]=np.nan
            free,_=sem.predict_free_variant(dep,semantic,(1,2,3),K,cal,spec);free &= ~points
            occ,support3=frozen.surface(det,depth,semantic,K,cal,spec)
            repeat=np.zeros_like(free);carry=free.copy();unaligned=free.copy()
            if prev is not None and 0<(sd["timestamp"]-prev[0])/1e6<=.75:
                warped=integrated.transform_previous(prev[2],prev[1],pose,spec)
                veto=integrated.projection_veto(boxmask,K,cal,spec)|points
                repeat=free&warped;carry=free|(warped&~veto);unaligned=free|(prev[2]&~veto)
            prev=(sd["timestamp"],pose,free.copy())
            lidar,_,cam_pose=ref.visible_lidar_points_ego(nusc,s,DATA,cfg)
            ground,_=ref.ground_free_support(spec,lidar,cfg["development_reference"]["ground_abs_z_max_m"])
            ro,_,_=ref.visible_object_occupancy(nusc,s,s["data"]["CAM_FRONT"],cam_pose,spec)
            rf=(ground>0)&~ro;ru=~(rf|ro);states={}
            for variant,f,o in (("point",free,points),("surface_1",free,occ),("surface_3",free,support3),("repeat_surface_1",repeat,occ),("aligned_carry",carry,occ),("unaligned_carry",unaligned,occ)):
                state,conflict=frozen.state_for(f,o);states[variant]=(state,conflict)
                for band,rm in ranges.items():
                    st=state[rm];cf=conflict[rm];fr=rf[rm];oc=ro[rm];un=ru[rm];pf=st==1;po=st==2
                    rows.append(dict(token=tok,scene=name,variant=variant,range=band,**frozen.metrics(st,cf,fr,oc,un),reference_free=int(fr.sum()),reference_occupied=int(oc.sum()),reference_unknown=int(un.sum()),free_tp=int((pf&fr).sum()),false_free_cells=int((pf&oc).sum()),occupied_tp=int((po&oc).sum()),false_occupied_cells=int((po&fr).sum()),predicted_free=int(pf.sum()),predicted_occupied=int(po.sum()),predicted_occupied_unknown=int((po&un).sum())))
            state,conflict=states["surface_1"]
            np.savez_compressed(OUT/"frames"/f"{name}_{i:03d}_{tok}.npz",state=state,conflict=conflict,free_evidence=free,repeated_free_evidence=repeat,occupied_surface_evidence=occ,reference_free=rf,reference_occupied=ro)
            if i in (0,len(samples)//2,len(samples)-1):
                truth=np.zeros(spec.shape,np.uint8);truth[rf]=1;truth[ro]=2
                panel=np.hstack([integrated.image_panel(im,name,640,408),frozen.bev(state,conflict,"Frozen candidate"),frozen.bev(truth,np.zeros_like(rf),"Sparse reference")])
                cv2.imwrite(str(OUT/"reviews"/f"{name}_{i:03d}_{tok}.jpg"),panel)
        write_csv(path,rows);done+=len(samples)
        print(f"Scene {index}/{len(names)} {name} | frames {done}/{total} | elapsed {time.monotonic()-t0:.1f}s",flush=True)
    assert done==total
    del nusc,depth_model,seg,detector;gc.collect()
    data=[]
    for name in sorted(names.values()):
        with (OUT/"scenes"/f"{name}.csv").open() as f:
            for r in csv.DictReader(f):
                data.append({k:(v if k in ("token","scene","variant","range") else float(v) if v!="" else None) for k,v in r.items()})
    assert len(data)==total*len(ranges)*len(variants)
    report={"frames":total,"scenes":len(names),"scene_metadata":scene_info,"variants":{},"per_scene":{},"per_range":{},"per_location":{},"limits":"Independent of DriveScene tuning; unknown reference not a true negative; camera-visible LiDAR ground/3D annotation sparse reference, exact dataset ego pose used. No dense physical occupancy or safety claim."}
    for v in variants:report["variants"][v]=frozen.summarize([r for r in data if r["variant"]==v and r["range"]=="all"])
    candidate=[r for r in data if r["variant"]=="surface_1"]
    for name in sorted(names.values()):report["per_scene"][name]=frozen.summarize([r for r in candidate if r["scene"]==name and r["range"]=="all"])
    for band in ranges:report["per_range"][band]=frozen.summarize([r for r in candidate if r["range"]==band])
    for loc in sorted({v["location"] for v in scene_info.values()}):report["per_location"][loc]=frozen.summarize([r for r in candidate if r["range"]=="all" and scene_info[r["scene"]]["location"]==loc])
    # Scene-cluster bootstrap, rather than treating pixels or adjacent frames as IID.
    rng=np.random.default_rng(42);report["scene_macro_bootstrap_95pct"]={}
    for key in ("free_recall","false_free","occupied_recall","false_occupied"):
        a=np.array([v[key]["mean"] for v in report["per_scene"].values() if v[key] is not None])
        draws=rng.choice(a,size=(2000,len(a)),replace=True).mean(axis=1)
        report["scene_macro_bootstrap_95pct"][key]={"scene_mean":float(a.mean()),"low":float(np.quantile(draws,.025)),"high":float(np.quantile(draws,.975)),"scenes":len(a)}
    report["elapsed_seconds_current_invocation"]=time.monotonic()-t0
    write_json(OUT/"summary.json",report)
    print(json.dumps({"frames":total,"scenes":len(names),"selected":report["variants"]["surface_1"],"scene_macro_bootstrap_95pct":report["scene_macro_bootstrap_95pct"]},indent=2),flush=True)
if __name__=="__main__":main()
