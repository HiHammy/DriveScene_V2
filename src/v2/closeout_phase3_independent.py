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
def main():
    OUT.mkdir(parents=True,exist_ok=True);DOC.mkdir(parents=True,exist_ok=True)
    summary=json.loads((SRC/"summary.json").read_text())
    manifest=json.loads((PREP/"frozen_independent_validation_scenes.json").read_text())
    assert json.loads((SRC/"handoff_status.json").read_text())["state"]=="complete"
    scene_names={r["name"] for r in manifest};assert len(scene_names)==146
    paths=sorted((SRC/"frames").glob("*.npz"));assert len(paths)==5857
    metrics={};by_scene=defaultdict(list);near=defaultdict(list)
    for p in sorted((SRC/"scenes").glob("*.csv")):
        with p.open() as f:
            for r in csv.DictReader(f):
                if r["variant"]!="surface_1":continue
                for k in list(r):
                    if k not in ("token","scene","variant","range"):r[k]=float(r[k]) if r[k] else None
                if r["range"]=="all":metrics[r["token"]]=r;by_scene[r["scene"]].append(r)
                if r["range"]=="0-10":near[r["scene"]].append(r)
    assert set(by_scene)==scene_names and len(metrics)==5857
    totals=defaultdict(int);seen=set();failure=[]
    for i,p in enumerate(paths,1):
        name,seq,tok=p.stem.split("_");r=metrics[tok];assert r["scene"]==name and tok not in seen;seen.add(tok)
        with np.load(p,allow_pickle=False) as z:
            st=z["state"];cf=z["conflict"];f=z["free_evidence"];o=z["occupied_surface_evidence"];rep=z["repeated_free_evidence"];rf=z["reference_free"];ro=z["reference_occupied"]
        assert st.shape==(160,100) and all(a.shape==st.shape for a in (cf,f,o,rep,rf,ro))
        assert set(np.unique(st))<={0,1,2} and np.array_equal(cf,f&o)
        assert np.array_equal(st,frozen.state_for(f,o)[0]) and not (rf&ro).any() and not (rep&~f).any()
        ff=(st==1)&ro;fn=ro&(st!=2);nu=~(rf|ro)
        checks={"reference_free":rf.sum(),"reference_occupied":ro.sum(),"reference_unknown":nu.sum(),"free_tp":((st==1)&rf).sum(),"false_free_cells":ff.sum(),"occupied_tp":((st==2)&ro).sum(),"false_occupied_cells":((st==2)&rf).sum(),"predicted_free":(st==1).sum(),"predicted_occupied":(st==2).sum(),"predicted_occupied_unknown":((st==2)&nu).sum()}
        for k,v in checks.items():assert int(v)==r[k],(tok,k);totals[k]+=int(v)
        totals["conflict_cells"]+=int(cf.sum());totals["reference_occupied_predicted_unknown"]+=int((ro&(st==0)).sum())
        totals["occupied_miss_no_surface_evidence"]+=int((fn&~o).sum())
        totals["occupied_miss_conflict"]+=int((ro&cf).sum())
        totals["predicted_free_reference_unknown"]+=int(((st==1)&nu).sum())
        nf=int(ff[:20].sum());nr=int(ro[:20].sum())
        failure.append({"scene":name,"token":tok,"file":p.name,"near_ref_occupied":nr,"near_false_free":nf,"near_false_free_rate":rate(nf,nr),"all_ref_occupied":int(ro.sum()),"all_occ_recall":r["occupied_recall"],"all_false_free":r["false_free"]})
        if i%1000==0:print(f"Audited {i}/{len(paths)} saved grids",flush=True)
    for k,v in totals.items():
        if k in summary["variants"]["surface_1"]:assert v==summary["variants"]["surface_1"][k]
    scene_rows=[]
    for n in sorted(scene_names):
        a=by_scene[n];b=near[n];nr=sum(r["reference_occupied"] for r in b);nf=sum(r["false_free_cells"] for r in b);occ=sum(r["reference_occupied"] for r in a)
        scene_rows.append({"scene":n,"frames":len(a),"location":summary["scene_metadata"][n]["location"],"description":summary["scene_metadata"][n]["description"],"near_ref_occupied":int(nr),"near_false_free":int(nf),"near_false_free_micro":rate(nf,nr),"occ_ref":int(occ),"occupied_recall_micro":rate(sum(r["occupied_tp"] for r in a),occ),"free_recall_micro":rate(sum(r["free_tp"] for r in a),sum(r["reference_free"] for r in a))})
    near_bad=sorted([r for r in scene_rows if r["near_ref_occupied"]>=100],key=lambda r:(-r["near_false_free_micro"],r["scene"]))
    occ_bad=sorted([r for r in scene_rows if r["occ_ref"]>=1000],key=lambda r:(r["occupied_recall_micro"],r["scene"]))
    typical=sorted([r for r in scene_rows if r["occ_ref"]>=1000],key=lambda r:(abs(r["occupied_recall_micro"]-summary["variants"]["surface_1"]["micro"]["occupied_recall"]),r["scene"]))
    assert near_bad and occ_bad and typical
    chosen=[]
    for kind,rank in (("near_false_free",near_bad),("low_occupied_recall",occ_bad),("typical_occupied_recall",typical)):
        r=next(r for r in rank if r["scene"] not in {c["scene"] for c in chosen});chosen.append({"selection":kind,**r})
    fail_top=sorted([r for r in failure if r["near_ref_occupied"]>=20],key=lambda r:(-r["near_false_free_rate"],-r["near_ref_occupied"],r["token"]))[:12]
    csvout(OUT/"scene_failure_rankings.csv",scene_rows);csvout(OUT/"near_field_failure_frames.csv",fail_top)
    audit={"audited_frames":len(seen),"audited_scenes":len(scene_names),"invariants":"PASS: state reconstruction, shape, exclusivity, temporal subset and per-frame count reconciliation","totals":dict(totals),"near_field_frames_with_at_least_20_reference_occupied":sum(r["near_ref_occupied"]>=20 for r in failure),"near_field_frames_with_false_free":sum(r["near_false_free"]>0 for r in failure),"selection":chosen,"top_near_field_failures":fail_top,"limits":"Post-test descriptive audit only. Sparse reference disagreement is not a verified collision. Scene ranking uses minimum reference support; visual selections are post hoc, not representative evidence of overall performance."}
    dump(OUT/"audit.json",audit)
    for name in ("summary.json","provenance.json","benchmark.log","handoff_status.json"):shutil.copy2(SRC/name,DOC/name)
    for name in ("dataset_verification.json","frozen_independent_validation_scenes.json","extraction.log"):shutil.copy2(PREP/name,DOC/name)
    for name in ("audit.json","scene_failure_rankings.csv","near_field_failure_frames.csv"):shutil.copy2(OUT/name,DOC/name)
    # Lossless archive of all generated benchmark masks and metric tables, no raw source dataset.
    import zipfile
    archive=OUT/"independent_evidence.zip"
    with zipfile.ZipFile(archive,"w",compression=zipfile.ZIP_STORED) as z:
        for folder in ("frames","scenes","reviews"):
            for p in sorted((SRC/folder).glob("*")):z.write(p,p.relative_to(SRC))
        for p in sorted(DOC.glob("*")):
            if p.is_file():z.write(p,"metadata/"+p.name)
    with zipfile.ZipFile(archive) as z:assert z.testzip() is None
    print(json.dumps({"totals":dict(totals),"chosen":chosen,"top_failure":fail_top[0],"archive_bytes":archive.stat().st_size},indent=2),flush=True)
    # Portable measured-results plot (no dataset imagery).
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    bands=["0-10","10-20","20-40","40-60","60-80"];labels=["0–10","10–20","20–40","40–60","60–80"]
    fig,ax=plt.subplots(figsize=(8.5,4.5))
    for k,label,marker in (("free_recall","FREE recall","o"),("occupied_recall","OCCUPIED recall","s"),("false_free","False-FREE rate","^")):
        ax.plot(labels,[100*summary["per_range"][b][k]["mean"] for b in bands],marker=marker,label=label)
    ax.set(xlabel="Forward range (m)",ylabel="Frame-macro rate (%)",ylim=(0,100),title="Phase 3: independent validation (146 scenes, 5,857 frames)")
    ax.grid(alpha=.25);ax.legend();fig.tight_layout()
    fig.savefig(ROOT/"docs/V2/final_report/figures/phase3_independent_range.png",dpi=180);plt.close(fig)
    print("Audit and archive complete. Rendering selected sequences using frozen models.",flush=True)
    cfg=frozen.base.load_config();spec=frozen.base.make_grid_spec(cfg)
    nusc=NuScenes(version="v1.0-trainval",dataroot=str(DATA),verbose=False)
    depth_model,_=frozen.base.make_depth_model(frozen.ASSET,"cuda");seg,_=frozen.sem.load_segformer(frozen.sem.DEFAULT_CHECKPOINT,"cuda");detector=YOLO(str(frozen.yolo.MODEL_PATH))
    # Fixed scale for metric depth across all frames (0-80 m).
    W,H=1600,890
    video=OUT/"phase3_final_measured_sequences.mp4"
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
            if i==len(samples)//2 or (selection["selection"]=="near_false_free" and tok==max([r for r in failure if r["scene"]==name],key=lambda r:r["near_false_free"])["token"]):
                f=OUT/f"{name}_{i:03d}_{selection['selection']}.jpg";assert cv2.imwrite(str(f),canvas);visuals.append(f.name)
        print(f"Rendered {name}: {len(samples)} frames; cumulative {rendered}",flush=True)
    writer.release();cap=cv2.VideoCapture(str(video));assert cap.isOpened();decoded=0
    while True:
        ok,frame=cap.read()
        if not ok:break
        assert frame.shape[:2]==(H,W);decoded+=1
    cap.release();assert decoded==rendered and parity==0
    render={"selected_scenes":chosen,"frames":rendered,"decoded_frames":decoded,"state_difference_cells":parity,"fps":2,"video":str(video),"stills":visuals,"local_only":"Dataset imagery and video are retained locally, not added to Git by this script."}
    dump(OUT/"visual_verification.json",render);shutil.copy2(OUT/"visual_verification.json",DOC/"visual_verification.json")
    print(json.dumps(render,indent=2),flush=True)
if __name__=="__main__":main()
