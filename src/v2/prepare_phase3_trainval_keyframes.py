"""Install official nuScenes keyframe archives and verify split coverage.

No model inference or evaluation is performed. Original mini data is untouched.
Archives remain in Downloads, and successful extraction markers support restart.
"""
import json
import subprocess
import time
from collections import Counter
from pathlib import Path
from nuscenes.utils import splits

DOWNLOADS=Path("/mnt/c/Users/Michael/Downloads")
ROOT=Path("/home/michael/datasets/nuscenes_trainval")
MINI=Path("/home/michael/datasets/nuscenes/v1.0-mini/scene.json")
OUT=Path(__file__).resolve().parents[2]/"results/v2/phase3_trainval_preparation"
ARCHIVES=[DOWNLOADS/"v1.0-trainval_meta.tgz"]+[DOWNLOADS/f"v1.0-trainval{i:02d}_keyframes.tgz" for i in range(1,11)]

def read_json(name):
    return json.loads((ROOT/"v1.0-trainval"/name).read_text())

def main():
    assert ROOT.resolve()!=MINI.parent.parent.resolve()
    for a in ARCHIVES:
        assert a.is_file() and a.stat().st_size>1_000_000,a
    ROOT.mkdir(parents=True,exist_ok=True)
    OUT.mkdir(parents=True,exist_ok=True)
    markers=OUT/"extracted";markers.mkdir(exist_ok=True)
    t0=time.monotonic()
    for i,a in enumerate(ARCHIVES,1):
        marker=markers/(a.name+".json")
        identity={"name":a.name,"bytes":a.stat().st_size,"mtime_ns":a.stat().st_mtime_ns}
        if marker.exists() and json.loads(marker.read_text())==identity:
            print(f"[{i}/11] Already extracted: {a.name}",flush=True)
            continue
        print(f"[{i}/11] Extracting {a.name} ({identity['bytes']/1e9:.2f} GB)",flush=True)
        subprocess.run(["tar","--no-same-owner","--no-same-permissions","-xzf",str(a),"-C",str(ROOT)],check=True)
        marker.write_text(json.dumps(identity))
        print(f"[{i}/11] Complete; elapsed {time.monotonic()-t0:.1f}s",flush=True)
    print("Verifying trainval metadata, scene split and required files...",flush=True)
    scene=read_json("scene.json")
    mini_names={s["name"] for s in json.loads(MINI.read_text())}
    val_names=set(splits.val);train_names=set(splits.train)
    assert len(scene)==850 and len(val_names)==150 and not val_names&train_names
    assert {s["name"] for s in scene}==val_names|train_names
    name_by_token={s["token"]:s["name"] for s in scene}
    samples=read_json("sample.json")
    by_sample={s["token"]:name_by_token[s["scene_token"]] for s in samples}
    assert len(by_sample)==len(samples)
    clean_names=val_names-mini_names
    channel_by_sensor={s["token"]:s["channel"] for s in read_json("sensor.json")}
    channel_by_calib={c["token"]:channel_by_sensor[c["sensor_token"]] for c in read_json("calibrated_sensor.json")}
    rows=read_json("sample_data.json")
    keyframes=Counter(); missing=[]; required=Counter(); pairs=Counter()
    for r in rows:
        if not r["is_key_frame"]:continue
        token=r["sample_token"]
        assert token in by_sample
        name=by_sample[token];ch=channel_by_calib[r["calibrated_sensor_token"]]
        keyframes[ch]+=1
        if name in clean_names and ch in ("CAM_FRONT","LIDAR_TOP"):
            required[ch]+=1;pairs[(token,ch)]+=1
        if not (ROOT/r["filename"]).is_file():
            if len(missing)<50:missing.append(r["filename"])
    clean_samples=[s for s in samples if by_sample[s["token"]] in clean_names]
    incomplete=[s["token"] for s in clean_samples if any(pairs[(s["token"],ch)]!=1 for ch in ("CAM_FRONT","LIDAR_TOP"))]
    report={"dataset_root":str(ROOT),"archives":len(ARCHIVES),"archive_bytes":sum(a.stat().st_size for a in ARCHIVES),"trainval_scenes":len(scene),"trainval_samples":len(samples),"official_validation_scenes":len(val_names),"official_validation_samples":sum(n in val_names for n in by_sample.values()),"mini_names_excluded":sorted(mini_names),"excluded_validation_scenes":sorted(val_names&mini_names),"independent_validation_scenes":len(clean_names),"independent_validation_samples":len(clean_samples),"keyframe_files_by_channel":dict(keyframes),"independent_required_files_by_channel":dict(required),"missing_keyframe_file_examples":missing,"incomplete_validation_sample_examples":incomplete[:50],"complete":not missing and not incomplete,"elapsed_seconds":time.monotonic()-t0}
    (OUT/"dataset_verification.json").write_text(json.dumps(report,indent=2))
    (OUT/"frozen_independent_validation_scenes.json").write_text(json.dumps([{"name":s["name"],"token":s["token"]} for s in sorted(scene,key=lambda r:r["name"]) if s["name"] in clean_names],indent=2))
    print(json.dumps(report,indent=2),flush=True)
    if not report["complete"]:raise SystemExit("Dataset verification failed")

if __name__=="__main__":
    main()
