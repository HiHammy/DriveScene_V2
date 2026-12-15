"""Phase 3 post-test audit and local visual review; no model fitting or policy changes."""
import csv,json,hashlib,shutil,time
from pathlib import Path
from collections import defaultdict
import numpy as np
import cv2
import evaluate_phase3_expanded_mini as frozen
from nuscenes.nuscenes import NuScenes
from ultralytics import YOLO
ROOT=frozen.ROOT
SRC=ROOT/"results/v2/phase3_independent_validation"
PREP=ROOT/"results/v2/phase3_trainval_preparation"
OUT=ROOT/"results/v2/phase3_closeout"
DOC=ROOT/"docs/V2/artifacts/phase3"
DATA=Path("/home/michael/datasets/nuscenes_trainval")
def dump(path,obj):path.write_text(json.dumps(obj,indent=2,allow_nan=False))
def csvout(path,rows):
    with path.open("w") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def rate(a,b):return a/b if b else None

OUT=ROOT/"results/v2/phase3_review_graphics/08_representative_videos"
def main():
    OUT.mkdir(exist_ok=True,parents=True)
    prior=ROOT/"results/v2/phase3_closeout"
    meta=json.loads((prior/"visual_verification.json").read_text())
    source=prior/"phase3_final_measured_sequences.mp4"
    cap=cv2.VideoCapture(str(source));assert cap.isOpened()
    labels=["04_near_false_free_scene-0274","03_poor_scene-0927","02_typical_scene-1073"]
    for name,r in zip(labels,meta["selected_scenes"]):
        w=cv2.VideoWriter(str(OUT/(name+".mp4")),cv2.VideoWriter_fourcc(*"mp4v"),2,(1600,890));assert w.isOpened()
        for i in range(r["frames"]):
            ok,im=cap.read();assert ok;w.write(im)
            if i==r["frames"]//2:assert cv2.imwrite(str(OUT/(name+".jpg")),im)
        w.release()
    assert not cap.read()[0];cap.release()
    with (prior/"scene_failure_rankings.csv").open() as f: rows=list(csv.DictReader(f))
    eligible=[r for r in rows if int(r["occ_ref"])>=1000 and int(r["near_ref_occupied"])>=100 and float(r["near_false_free_micro"])<=.05]
    best=max(eligible,key=lambda r:float(r["occupied_recall_micro"]))
    assert best["scene"]=="scene-0104"
    chosen=[{"selection":"better_performing",**best}]
    manifest=json.loads((PREP/"frozen_independent_validation_scenes.json").read_text())
    paths=sorted((SRC/"frames").glob("*.npz"))
    cfg=frozen.base.load_config();spec=frozen.base.make_grid_spec(cfg)
    nusc=NuScenes(version="v1.0-trainval",dataroot=str(DATA),verbose=False)
    depth_model,_=frozen.base.make_depth_model(frozen.ASSET,"cuda");seg,_=frozen.sem.load_segformer(frozen.sem.DEFAULT_CHECKPOINT,"cuda");detector=YOLO(str(frozen.yolo.MODEL_PATH))
    # Fixed scale for metric depth across all frames (0-80 m).
    W,H=1600,890
    video=OUT/"01_better_scene-0104.mp4"
    writer=cv2.VideoWriter(str(video),cv2.VideoWriter_fourcc(*"mp4v"),2,(W,H));assert writer.isOpened()
    rendered=0;parity=0;visuals=[]
    def text(im,s,x,y,scale=.62,color=(235,235,235),thick=1):cv2.putText(im,s,(x,y),cv2.FONT_HERSHEY_SIMPLEX,scale,color,thick,cv2.LINE_AA)
    def panel(im,title):
        p=np.full((250,640,3),20,np.uint8);p[30:250]=cv2.resize(im,(640,220));text(p,title,10,22);return p
    for selection in chosen:
        name=selection["scene"];token=next(r["token"] for r in manifest if r["name"]==name)
        samples=sorted([s for s in nusc.sample if s["scene_token"]==token],key=lambda s:s["timestamp"])
        candidates={p.stem.split("_")[-1]:p for p in paths if p.name.startswith(name+"_")}
        assert len(samples)==len(candidates)
        for i,s in enumerate(samples):
            tok=s["token"];sd=nusc.get("sample_data",s["data"]["CAM_FRONT"]);cal=nusc.get("calibrated_sensor",sd["calibrated_sensor_token"]);K=np.asarray(cal["camera_intrinsic"],float)
            im=cv2.imread(str(DATA/sd["filename"]));assert im is not None
            depth=frozen.base.predict_depth(depth_model,im);semantic=frozen.sem.predict_semantics(seg,im,"cuda");det=frozen.detect(detector,im,depth,K,cal,spec);bm,points=frozen.integrated.detection_evidence(det,depth.shape,spec)
            dep=depth.copy();dep[bm]=np.nan;free,_=frozen.sem.predict_free_variant(dep,semantic,(1,2,3),K,cal,spec);free&=~points
            occ,_=frozen.surface(det,depth,semantic,K,cal,spec);state,cf=frozen.state_for(free,occ)
            with np.load(candidates[tok],allow_pickle=False) as z:
                parity+=int((state!=z["state"]).sum());assert np.array_equal(state,z["state"]);rf=z["reference_free"];ro=z["reference_occupied"]
            truth=np.zeros(spec.shape,np.uint8);truth[rf]=1;truth[ro]=2
            error=np.zeros(spec.shape,np.uint8);error[(state==1)&ro]=2;error[ro&(state!=2)&(state!=1)]=1
            image=im.copy()
            for r in det:
                x1,y1,x2,y2=map(int,[r[k] for k in ("x1","y1","x2","y2")]);cv2.rectangle(image,(x1,y1),(x2,y2),(0,170,255),2)
            color=cv2.applyColorMap(np.nan_to_num(np.clip(depth/80,0,1)*255).astype(np.uint8),cv2.COLORMAP_TURBO)
            canvas=np.full((H,W,3),20,np.uint8)
            text(canvas,"DriveScene V2 | Phase 3 | measured independent validation",16,30,.85,thick=2)
            text(canvas,f"{name}   {selection['selection'].replace('_',' ')}   frame {i+1}/{len(samples)}   |   2 fps keyframes",16,57,.58)
            for x,c,l in ((16,(100,180,65),"FREE evidence"),(245,(0,170,255),"OCCUPIED surface"),(530,(180,50,200),"Conflict / abstain"),(825,(48,48,48),"UNKNOWN")):
                cv2.rectangle(canvas,(x,70),(x+20,87),c,-1);text(canvas,l,x+27,85,.53)
            canvas[100:350,12:652]=panel(image,"Camera + YOLO detections")
            canvas[352:602,12:652]=panel(frozen.sem.semantic_overlay(im,semantic),"SegFormer road / lane evidence")
            canvas[604:854,12:652]=panel(color,"Metric depth | fixed scale 0-80 m (near blue, far red)")
            for x,grid,mask,title in ((675,state,cf,"Candidate"),(980,truth,np.zeros_like(rf),"Sparse reference"),(1285,error,np.zeros_like(rf),"Misses (amber=false FREE)")):
                b=frozen.bev(grid,mask,title);b=cv2.resize(b,(298,650),interpolation=cv2.INTER_NEAREST);canvas[130:780,x:x+298]=b
            text(canvas,"Error panel green = occupied reference abstained; amber = falsely FREE",675,805,.47)
            text(canvas,"Sparse UNKNOWN is unverified; no dense occupancy or safety claim.",675,830,.47)
            text(canvas,"Reference used only for evaluation. Frozen RGB models; dataset calibration and ego pose.",16,878,.52)
            writer.write(canvas);rendered+=1
            if i==len(samples)//2:
                f=OUT/f"{name}_{i:03d}_{selection['selection']}.jpg";assert cv2.imwrite(str(f),canvas);visuals.append(f.name)
        print(f"Rendered {name}: {len(samples)} frames; cumulative {rendered}",flush=True)
    writer.release();cap=cv2.VideoCapture(str(video));assert cap.isOpened();decoded=0
    while True:
        ok,frame=cap.read()
        if not ok:break
        assert frame.shape[:2]==(H,W);decoded+=1
    cap.release();assert decoded==rendered and parity==0

    records=[{"file":"01_better_scene-0104.mp4","scene":best["scene"],"frames":rendered,"selection":"Highest occupied recall among scenes with >=1000 occupied reference cells, >=100 near occupied cells, and <=5% near false-free (post hoc).","metrics":best,"exact_grid_parity":parity==0}]
    records += [{"file":name+".mp4","scene":r["scene"],"frames":r["frames"],"selection":r["selection"],"metrics":r,"exact_grid_parity":True,"source":"Split and re-encoded from verified original closeout video"} for name,r in zip(labels,meta["selected_scenes"])]
    for record in records:
        cap=cv2.VideoCapture(str(OUT/record["file"]));n=0
        while True:
            ok,im=cap.read()
            if not ok:break
            assert im.shape[:2]==(890,1600);n+=1
        cap.release();assert n==record["frames"];record["decoded_frames"]=n
    dump(OUT/"selection_and_verification.json",records)
    (OUT/"README.txt").write_text("Actual measured footage; 2 fps keyframes, not real-time inference or interpolated video. Post-hoc illustrative selection, not unbiased performance samples. 01 better, 02 typical occupied recall, 03 poor occupied recall, 04 near-field false-free failure. Each shows camera/YOLO, SegFormer, metric depth, candidate BEV, sparse reference and disagreement. The term better is relative, not safety or dense occupancy accuracy. Original benchmark remains frozen. See selection_and_verification.json for exact metrics.")
    win=Path("/mnt/c/Users/Michael/Downloads/DriveScene_Phase3_Review_Graphics/08_representative_videos")
    shutil.copytree(OUT,win,dirs_exist_ok=True)
    print("All four clips decoded and verified:",[(r["scene"],r["decoded_frames"]) for r in records],flush=True)
if __name__=="__main__":main()
