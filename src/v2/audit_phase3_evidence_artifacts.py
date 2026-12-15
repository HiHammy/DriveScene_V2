"""Validate stored Phase 3 evidence contract and select reproducible review frames."""
import csv
import json
from collections import defaultdict
from pathlib import Path
import shutil
import numpy as np
import cv2
ROOT=Path(__file__).resolve().parents[2]
SRC=ROOT/"results/v2/phase3_integrated_evidence_v2"
OUT=ROOT/"results/v2/phase3_evidence_artifact_audit"

def main():
    with (SRC/"per_frame_metrics.csv").open() as f:
        rows=[r for r in csv.DictReader(f) if r["variant"]=="point_veto"]
    files=sorted((SRC/"frames").glob("*.npz"))
    assert len(rows)==len(files)==81
    meta={r["sample_token"]:r for r in rows}
    assert len(meta)==81
    seen=set();first=set();last_scene=None;counts=defaultdict(int);images={}
    for file in files:
        token=file.stem.split("_",1)[1];assert token in meta and token not in seen
        seen.add(token);scene=meta[token]["scene_token"]
        with np.load(file,allow_pickle=False) as z:
            state=z["candidate_state"];f=z["current_free"];a=z["aligned_free"];c=z["confirmed_free"];o=z["actor_point_evidence"];rf=z["reference_free"];ro=z["reference_occupied"]
            assert all(x.shape==(160,100) for x in (state,f,a,c,o,rf,ro))
            assert all(x.dtype==bool for x in (f,a,c,o,rf,ro))
            assert set(np.unique(state)).issubset({0,1,2})
            assert np.array_equal(state==1,f) and np.array_equal(state==2,o)
            assert not (f&o).any() and not (a&o).any() and not (rf&ro).any()
            assert not (c&~f).any() and not (f&~a).any()
            if scene!=last_scene:
                assert scene not in first and not c.any() and np.array_equal(a,f)
                first.add(scene)
            last_scene=scene
            counts["current_free"]+=int(f.sum());counts["actor_evidence"]+=int(o.sum());counts["repeated_free"]+=int(c.sum())
            counts["reference_free"]+=int(rf.sum());counts["reference_occupied"]+=int(ro.sum())
            assert int(f.sum())==int(meta[token]["predicted_free_cells"])
            assert int((f&ro).sum())==int(meta[token]["false_free_on_occupied_cells"])
        jpg=file.with_suffix(".jpg")
        image=cv2.imread(str(jpg))
        assert image is not None and image.size>0
        images[token]=jpg
    assert len(first)==2 and seen==set(meta)
    OUT.mkdir(parents=True,exist_ok=True);(OUT/"review").mkdir(exist_ok=True)
    finite=[r for r in rows if np.isfinite(float(r["known_space_free_f1"]))]
    # Select by observed frame-level metrics, not subjective aesthetics.
    rankings=[
        ("high_f1",sorted(finite,key=lambda r:float(r["known_space_free_f1"]),reverse=True)[:3]),
        ("high_false_free",sorted(finite,key=lambda r:float(r["false_free_rate_on_reference_occupied"]),reverse=True)[:3]),
        ("low_recall",sorted(finite,key=lambda r:float(r["free_recall_on_sparse_reference"]))[:3])
    ]
    selected=[]
    for kind,group in rankings:
        for idx,r in enumerate(group,1):
            path=OUT/"review"/f"{kind}_{idx:02d}_{r['sample_token']}.jpg"
            shutil.copy2(images[r["sample_token"]],path)
            selected.append(dict(selection=kind,rank=idx,file=str(path.relative_to(ROOT)),**r))
    result={"frames_checked":len(seen),"scene_resets_checked":len(first),"grid_contract":"PASS","saved_image_decode":"PASS","selected_review_frames":len(selected),"counts":dict(counts),"limits":"Artifact and logical invariants only; state 2 is an uncalibrated actor point hypothesis, not confirmed occupancy. Video playback not audited here."}
    (OUT/"summary.json").write_text(json.dumps(result,indent=2))
    with (OUT/"review_manifest.csv").open("w") as f:
        w=csv.DictWriter(f,fieldnames=list(selected[0]));w.writeheader();w.writerows(selected)
    print(json.dumps(result,indent=2))
if __name__=="__main__":main()
