"""Phase 3 integrated evidence prototype and one-step ego-motion ablation.
Dev only. Detector CSV is inference cache; annotation-derived columns never read
for prediction. Predicted occupied points are evidence, not confirmed footprints.
Temporal candidates are evaluated, not assumed safe.
"""
import csv
import json
from collections import defaultdict
from pathlib import Path
import cv2
import numpy as np
from pyquaternion import Quaternion
from nuscenes.nuscenes import NuScenes
import evaluate_phase3_depth_only_free_space as base
import evaluate_phase3_semantic_gated_free_space as sem

ROOT=sem.ROOT
OUT=ROOT/"results/v2/phase3_integrated_evidence_v2"
DET=ROOT/"results/v2/phase3_yolo_actor_occupancy/per_detection_measurements.csv"
VARIANTS=("broad","box_veto","point_veto","temporal_unaligned","temporal_aligned","temporal_confirmed")
def transform_previous(mask, prev, curr, spec):
    rr,cc=np.nonzero(mask)
    if not len(rr): return np.zeros(spec.shape,bool)
    x,y=spec.grid_to_ego_center(rr,cc)
    p=np.stack([x,y,np.zeros_like(x)])
    rp=Quaternion(prev["rotation"]).rotation_matrix
    rc=Quaternion(curr["rotation"]).rotation_matrix
    tp=np.asarray(prev["translation"])[:,None]
    tc=np.asarray(curr["translation"])[:,None]
    p=rc.T@(rp@p+tp-tc)
    r,c,v=spec.ego_xy_to_grid(p[0],p[1])
    out=np.zeros(spec.shape,bool);out[r[v],c[v]]=True
    return out

def projection_veto(boxmask,K,calib,spec):
    # A current detection blocks old FREE evidence whose ego-ground cell
    # projects inside its image rectangle. No reference used.
    rr,cc=np.indices(spec.shape)
    x,y=spec.grid_to_ego_center(rr,cc)
    p=np.stack([x.ravel(),y.ravel(),np.zeros(x.size)])
    R=Quaternion(calib["rotation"]).rotation_matrix
    t=np.asarray(calib["translation"])[:,None]
    cam=R.T@(p-t)
    good=cam[2]>1
    uv=K@cam[:,good]
    u=np.rint(uv[0]/uv[2]).astype(int);v=np.rint(uv[1]/uv[2]).astype(int)
    h,w=boxmask.shape
    inside=(u>=0)&(u<w)&(v>=0)&(v<h)
    blocked=np.zeros(x.size,bool);idx=np.flatnonzero(good)[inside]
    blocked[idx]=boxmask[v[inside],u[inside]]
    return blocked.reshape(spec.shape)

def detection_evidence(rows,shape,spec):
    h,w=shape
    mask=np.zeros(shape,bool)
    occ=np.zeros(spec.shape,bool)
    for r in rows:
        x1,y1,x2,y2=[float(r[k]) for k in ("x1","y1","x2","y2")]
        xa,xb=np.clip([int(np.floor(x1)),int(np.ceil(x2))+1],0,w)
        ya,yb=np.clip([int(np.floor(y1)),int(np.ceil(y2))+1],0,h)
        mask[ya:yb,xa:xb]=True
        if r["measurement_valid"]=="True" and r["grid_valid"]=="True":
            x,y=float(r["pred_forward_m"]),float(r["pred_left_m"])
            rr,cc,ok=spec.ego_xy_to_grid(x,y)
            if ok: occ[rr,cc]=True
    return mask,occ

def image_panel(im, label, width=640, height=360):
    out=cv2.resize(im,(width,height))
    cv2.rectangle(out,(0,0),(width-1,27),(20,20,20),-1)
    cv2.putText(out,label,(8,19),cv2.FONT_HERSHEY_SIMPLEX,.50,(245,245,245),1,cv2.LINE_AA)
    return out

def bev(free,occ,spec, label):
    # Unknown dark gray, FREE teal, actor measurement amber (not certainty).
    im=np.full(spec.shape+(3,), (48,48,48),np.uint8)
    im[free]=(100,180,65); im[occ]=(0,170,255)
    im=np.flipud(np.fliplr(im))
    im=cv2.resize(im,(225,360),interpolation=cv2.INTER_NEAREST)
    return image_panel(im,label,225,360)

def main():
    cfg=base.load_config();spec=base.make_grid_spec(cfg)
    assert not ({x["name"] for x in cfg["development_scenes"]}&set(cfg["consumed_phase2_holdout_scenes"]))
    nusc=NuScenes(version=cfg["dataset"].split("nuScenes ")[-1],dataroot=cfg["dataroot"],verbose=False)
    tokens={x["token"] for x in cfg["development_scenes"]}
    samples=sorted([s for s in nusc.sample if s["scene_token"] in tokens],key=lambda s:(s["scene_token"],s["timestamp"]))
    det=defaultdict(list)
    with DET.open() as f:
        for r in csv.DictReader(f): det[r["sample_token"]].append(r)
    depth_model,_=base.make_depth_model(Path("/home/michael/DriveScene"),"cuda")
    seg,_=sem.load_segformer(sem.DEFAULT_CHECKPOINT,"cuda")
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"frames").mkdir(exist_ok=True)
    prev_mask=prev_pose=prev_scene=prev_time=None
    records=defaultdict(list); details=[]
    video=None
    for i,s in enumerate(samples):
        sd=nusc.get("sample_data",s["data"]["CAM_FRONT"])
        calib=nusc.get("calibrated_sensor",sd["calibrated_sensor_token"])
        pose=nusc.get("ego_pose",sd["ego_pose_token"])
        K=np.asarray(calib["camera_intrinsic"],float)
        im=cv2.imread(str(Path(cfg["dataroot"])/sd["filename"]))
        assert im is not None
        depth=base.predict_depth(depth_model,im)
        semantic=sem.predict_semantics(seg,im,"cuda")
        boxmask,occ=detection_evidence(det[s["token"]],depth.shape,spec)
        broad,_=sem.predict_free_variant(depth,semantic,(1,2,3),K,calib,spec)
        masked_depth=depth.copy();masked_depth[boxmask]=np.nan
        masked,_=sem.predict_free_variant(masked_depth,semantic,(1,2,3),K,calib,spec)
        current=masked&~occ
        aligned=unaligned=current.copy()
        confirmed=np.zeros(spec.shape,bool)
        if prev_scene==s["scene_token"] and 0<(sd["timestamp"]-prev_time)/1e6<=.75:
            veto=projection_veto(boxmask,K,calib,spec)|occ
            warped=transform_previous(prev_mask,prev_pose,pose,spec)
            aligned=current|(warped&~veto)
            unaligned=current|(prev_mask&~veto)
            confirmed=current&warped
        # No recursive carry; one previous frame only, no actor accumulation.
        prev_mask,prev_pose,prev_scene,prev_time=current.copy(),pose,s["scene_token"],sd["timestamp"]
        ref_f,ref_o,ref_u=base.load_reference(s["token"],spec)
        variants=dict(broad=broad,box_veto=masked,point_veto=current,temporal_unaligned=unaligned,temporal_aligned=aligned,temporal_confirmed=confirmed)
        for name,free in variants.items():
            m=base.evaluate_free(free,ref_f,ref_o,ref_u);m["known_space_free_f1"]=sem.known_space_f1(m)
            m.update(sample_token=s["token"],scene_token=s["scene_token"],variant=name)
            records[name].append(m)
        details.append(dict(sample_token=s["token"],occupied_evidence_cells=int(occ.sum()),
            actor_evidence_on_reference_occupied=int((occ&ref_o).sum()),
            actor_evidence_on_reference_free=int((occ&ref_f).sum()),
            actor_evidence_on_reference_unknown=int((occ&ref_u).sum()),
            carried_free_cells=int((aligned&~current).sum())))
        camera=im.copy()
        for r in det[s["token"]]:
            x1,y1,x2,y2=[int(float(r[k])) for k in ("x1","y1","x2","y2")]
            cv2.rectangle(camera,(x1,y1),(x2,y2),(0,170,255),2)
        row1=np.hstack([image_panel(camera,"CAM_FRONT + YOLO"),bev(current,occ,spec,"Current evidence"),bev(aligned,occ,spec,"One-frame aligned")])
        row2=np.hstack([image_panel(sem.semantic_overlay(im,semantic),"SegFormer road semantics"),bev(broad,np.zeros_like(occ),spec,"Broad FREE"),bev(ref_f,ref_o,spec,"Sparse reference")])
        canvas=np.vstack([row1,row2])
        footer=np.full((48,canvas.shape[1],3),20,np.uint8)
        cv2.putText(footer,"Green: FREE evidence | Amber: actor point (reference: footprint) | Gray: UNKNOWN",(12,19),cv2.FONT_HERSHEY_SIMPLEX,.51,(240,240,240),1,cv2.LINE_AA)
        cv2.putText(footer,"DEV prototype - not a safety-certified or dense occupancy map",(12,39),cv2.FONT_HERSHEY_SIMPLEX,.48,(240,240,240),1,cv2.LINE_AA)
        canvas=np.vstack([canvas,footer])
        if video is None:
            video=cv2.VideoWriter(str(OUT/"occupancy_evidence_sequence.mp4"),cv2.VideoWriter_fourcc(*"mp4v"),2,(canvas.shape[1],canvas.shape[0]))
            if not video.isOpened(): raise RuntimeError("VideoWriter failed")
        video.write(canvas)
        cv2.imwrite(str(OUT/"frames"/f"{i:03d}_{s['token']}.jpg"),canvas)
        state=spec.empty_grid();state[current]=1;state[occ]=2
        np.savez_compressed(OUT/"frames"/f"{i:03d}_{s['token']}.npz",candidate_state=state,current_free=current,aligned_free=aligned,confirmed_free=confirmed,actor_point_evidence=occ,reference_free=ref_f,reference_occupied=ref_o)
        if (i+1)%10==0 or i+1==len(samples): print(f"Processed {i+1}/{len(samples)}",flush=True)
    video.release()
    summary={n:sem.aggregate([{**m,"semantic_allowed_fraction":0.0} for m in rows]) for n,rows in records.items()}
    for v in summary.values(): v.pop("semantic_allowed_fraction_mean",None);v.pop("semantic_allowed_fraction_median",None)
    report={"frames":len(samples),"variants":summary,"actor_evidence":{k:sum(r[k] for r in details) for k in details[0] if k!="sample_token"},"limits":"Dev only; One-step carry with identical historical-only veto in aligned and unaligned arms. Confirmed means repeated FREE evidence, not proof of physical free space. No dynamic occupancy history; reference used solely for scoring. State 2 marks uncalibrated actor point evidence, not confirmed occupancy."}
    (OUT/"summary.json").write_text(json.dumps(report,indent=2,allow_nan=False))
    for name,rows in (("per_frame_metrics.csv",[m for a in records.values() for m in a]),("actor_evidence.csv",details)):
        with (OUT/name).open("w") as f:
            writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    print(json.dumps(report,indent=2))
if __name__=="__main__": main()
