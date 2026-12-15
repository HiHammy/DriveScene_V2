"""Cross-scene spatial uncertainty audit for Phase 3 actor points.

This is an empirical proposal region, NOT calibrated probability of occupancy.
Match labels are used only to estimate radii on the OTHER development scene
and for evaluation. All valid in-grid predictions, including unmatched ones,
generate regions. No Phase 2 holdout is used.
"""
import csv
import json
from collections import defaultdict
from pathlib import Path
import numpy as np
from pyquaternion import Quaternion
import evaluate_phase3_depth_only_free_space as base
from evaluate_phase3_integrated_evidence import transform_previous
ROOT=Path(__file__).resolve().parents[2]
IN=ROOT/"results/v2/phase3_integrated_evidence_v2"
OUT=ROOT/"results/v2/phase3_actor_uncertainty"
DET=ROOT/"results/v2/phase3_yolo_actor_occupancy/per_detection_measurements.csv"
QS=(.5,.8,.9)

def pose(x=0,y=0,yaw=0):
    return {"translation":[x,y,0],"rotation":list(Quaternion(axis=[0,0,1],angle=yaw))}
def test_warp(spec):
    mask=np.zeros(spec.shape,bool)
    r,c,v=spec.ego_xy_to_grid(10.25,.25);assert v;mask[r,c]=True
    assert np.array_equal(transform_previous(mask,pose(),pose(),spec),mask)
    for target,cur in [((9.25,.25),pose(x=1)),((.25,-10.25),pose(yaw=np.pi/2))]:
        warped=transform_previous(mask,pose(),cur,spec)
        r,c,v=spec.ego_xy_to_grid(*target);assert v and warped[r,c] and warped.sum()==1
    assert not transform_previous(mask,pose(),pose(x=20),spec).any()

def band(x):
    return "0-20" if x<20 else "20-40" if x<40 else "40-80"

def valid(r):
    return r["measurement_valid"]=="True" and r["grid_valid"]=="True"

def matched(r):
    return r["matched_gt"]=="True" and valid(r) and np.isfinite(float(r["distance_to_matched_footprint_m"]))

def summary(rows):
    return {"n":len(rows),"mean":float(np.mean(rows)) if rows else None}

def main():
    cfg=base.load_config();spec=base.make_grid_spec(cfg);test_warp(spec)
    with (IN/"per_frame_metrics.csv").open() as f:
        scenes={r["sample_token"]:r["scene_token"] for r in csv.DictReader(f)}
    with DET.open() as f:
        rows=[r for r in csv.DictReader(f) if valid(r)]
    assert set(scenes.values())=={x["token"] for x in cfg["development_scenes"]}
    assert all(r["sample_token"] in scenes for r in rows)
    grouped=defaultdict(list)
    for r in rows:
        r["scene"]=scenes[r["sample_token"]]
        r["x"]=float(r["pred_forward_m"]);r["y"]=float(r["pred_left_m"])
        r["band"]=band(r["x"]);grouped[r["sample_token"]].append(r)
    rr,cc=np.indices(spec.shape);xx,yy=spec.grid_to_ego_center(rr,cc)
    folds=[];frame_metrics=[]
    for scene in sorted(set(scenes.values())):
        train=[r for r in rows if r["scene"]!=scene and matched(r)]
        test=[r for r in rows if r["scene"]==scene and matched(r)]
        assert train and test
        radii={}
        for b in ("0-20","20-40","40-80"):
            vals=[float(r["distance_to_matched_footprint_m"]) for r in train if r["band"]==b]
            pool=vals if len(vals)>=15 else [float(r["distance_to_matched_footprint_m"]) for r in train]
            radii[b]={"band_support":len(vals),"calibration_support":len(pool),"radii_m":{str(q):float(np.quantile(pool,q)) for q in QS}}
        fold={"test_scene":scene,"train_matched":len(train),"test_matched":len(test),"radii":radii,"test_intersection":{}}
        for q in QS:
            key=str(q)
            hits=[float(r["distance_to_matched_footprint_m"])<=radii[r["band"]]["radii_m"][key] for r in test]
            fold["test_intersection"][key]={"hits":int(sum(hits)),"n":len(hits),"rate":float(np.mean(hits))}
        folds.append(fold)
        for sample,ss in scenes.items():
            if ss!=scene:continue
            ref_f,ref_o,ref_u=base.load_reference(sample,spec)
            for q in QS:
                mask=np.zeros(spec.shape,bool)
                for r in grouped[sample]:
                    rad=radii[r["band"]]["radii_m"][str(q)]
                    mask|=((xx-r["x"])**2+(yy-r["y"])**2<=(rad+spec.resolution_m/2)**2)
                frame_metrics.append({"sample_token":sample,"scene":scene,"quantile":q,"region_cells":int(mask.sum()),"region_grid_fraction":float(mask.mean()),"reference_occupied_covered_fraction":float((mask&ref_o).sum()/ref_o.sum()) if ref_o.any() else None,"reference_free_conflict_fraction":float((mask&ref_f).sum()/ref_f.sum()) if ref_f.any() else None})
    totals={}
    for q in QS:
        f=[r for r in frame_metrics if r["quantile"]==q]
        hits=sum(x["test_intersection"][str(q)]["hits"] for x in folds);n=sum(x["test_intersection"][str(q)]["n"] for x in folds)
        totals[str(q)]={"matched_intersection_rate":hits/n,"matched_n":n,**{k:summary([r[k] for r in f if r[k] is not None]) for k in ("region_grid_fraction","reference_occupied_covered_fraction","reference_free_conflict_fraction")}}
    result={"synthetic_warp_tests":"PASS identity, translation, yaw, outside grid","folds":folds,"aggregate":totals,"limits":"Two dev scenes only, correlated frames, matched actors only for calibration and continuous intersection scoring. Region merely intersects true footprint, not estimated footprint or calibrated probability. All in-grid detections contribute to region grid metrics; UNKNOWN reference not treated as negative."}
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False))
    with (OUT/"per_frame_regions.csv").open("w") as f:
        w=csv.DictWriter(f,fieldnames=list(frame_metrics[0]));w.writeheader();w.writerows(frame_metrics)
    print(json.dumps(result,indent=2))
if __name__=="__main__": main()
