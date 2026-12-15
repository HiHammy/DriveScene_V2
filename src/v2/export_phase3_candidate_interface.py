"""Phase 3 candidate evidence interface, conflict ablation and artifact export.
Prediction uses only cached inference masks. Reference arrays are scoring only.
State codes: 0 unknown/abstain, 1 free evidence, 2 occupied surface evidence.
Neither evidence label is a physical certainty or calibrated probability.
"""
import csv,json
from pathlib import Path
from collections import defaultdict
import numpy as np
import cv2
import evaluate_phase3_depth_only_free_space as base
ROOT=base.ROOT
IN=ROOT/"results/v2/phase3_integrated_evidence_v2"
SURF=ROOT/"results/v2/phase3_actor_surface_evidence/frames"
OUT=ROOT/"results/v2/phase3_candidate_interface"
def div(a,b):return float(a/b) if b else None
def state_for(free,occ):
    conflict=free&occ
    state=np.zeros(free.shape,np.uint8)
    state[free&~conflict]=1;state[occ&~conflict]=2
    return state,conflict
def metrics(state,conflict,rf,ro,ru):
    f=state==1;o=state==2
    ft=int((f&rf).sum());ff=int((f&ro).sum());ot=int((o&ro).sum());of=int((o&rf).sum())
    return dict(free_cells=int(f.sum()),occupied_cells=int(o.sum()),unknown_cells=int((state==0).sum()),conflict_cells=int(conflict.sum()),free_recall=div(ft,int(rf.sum())),false_free=div(ff,int(ro.sum())),free_known_precision=div(ft,ft+ff),occupied_recall=div(ot,int(ro.sum())),false_occupied=div(of,int(rf.sum())),occupied_known_precision=div(ot,ot+of),occupied_reference_unknown_fraction=div(int((o&ru).sum()),int(o.sum())))
def bev(state,conflict,title):
    palette=np.array([[48,48,48],[100,180,65],[0,170,255]],np.uint8)
    im=palette[state];im[conflict]=(180,50,200)
    im=cv2.resize(np.flipud(np.fliplr(im)),(225,360),interpolation=cv2.INTER_NEAREST)
    panel=np.full((408,249,3),20,np.uint8);panel[28:388,12:237]=im
    cv2.putText(panel,title,(6,19),cv2.FONT_HERSHEY_SIMPLEX,.45,(240,240,240),1,cv2.LINE_AA)
    for m in (0,20,40,60,80):
        y=int(387-m/80*359)
        cv2.line(panel,(12,y),(17,y),(240,240,240),1)
        cv2.putText(panel,str(m),(18,min(387,max(39,y))),cv2.FONT_HERSHEY_SIMPLEX,.3,(245,245,245),1,cv2.LINE_AA)
    cv2.putText(panel,"-25m   EGO   +25m",(34,403),cv2.FONT_HERSHEY_SIMPLEX,.39,(240,240,240),1,cv2.LINE_AA)
    # Left side of displayed grid corresponds to positive ego-left.
    panel[389:408]=20;cv2.putText(panel,"left      EGO      right",(20,403),cv2.FONT_HERSHEY_SIMPLEX,.38,(240,240,240),1,cv2.LINE_AA)
    return panel
def main():
    cfg=base.load_config();spec=base.make_grid_spec(cfg)
    files=sorted((IN/"frames").glob("*.npz"));assert len(files)==81
    with (IN/"per_frame_metrics.csv").open() as f:
        scenes={r["sample_token"]:r["scene_token"] for r in csv.DictReader(f)}
    assert set(scenes.values())=={x["token"] for x in cfg["development_scenes"]}
    assert not ({x["name"] for x in cfg["development_scenes"]}&set(cfg["consumed_phase2_holdout_scenes"]))
    OUT.mkdir(parents=True,exist_ok=True);(OUT/"frames").mkdir(exist_ok=True);(OUT/"review").mkdir(exist_ok=True)
    rows=[];writer=None;panels={}
    variants=("point","surface_1","surface_3","repeat_surface_1")
    for i,file in enumerate(files):
        token=file.stem.split("_",1)[1]
        with np.load(file,allow_pickle=False) as z:
            f=z["current_free"];repeat=z["confirmed_free"];history=z["aligned_free"]&~f;point=z["actor_point_evidence"];rf=z["reference_free"];ro=z["reference_occupied"]
        with np.load(SURF/file.name,allow_pickle=False) as z:
            s1=z["surface_1"];s3=z["surface_3"];assert np.array_equal(z["point"],point)
        assert not (s3&~s1).any();ru=~(rf|ro)
        pairs=dict(point=(f,point),surface_1=(f,s1),surface_3=(f,s3),repeat_surface_1=(repeat,s1))
        states={};conflicts={}
        for name,(free,occ) in pairs.items():
            state,conflict=state_for(free,occ);states[name]=state;conflicts[name]=conflict
            assert state.shape==spec.shape and not (state[conflict]!=0).any()
            rows.append(dict(token=token,scene=scenes[token],variant=name,**metrics(state,conflict,rf,ro,ru)))
        selected=states["surface_1"];conflict=conflicts["surface_1"]
        np.savez_compressed(OUT/"frames"/file.name,state=selected,conflict=conflict,free_evidence=f,repeated_free_evidence=repeat,history_only_free_evidence=history,occupied_surface_evidence=s1,occupied_surface_support3=s3,actor_point_evidence=point)
        prior=cv2.imread(str(file.with_suffix(".jpg")));assert prior is not None
        camera=cv2.resize(prior[:360,:640],(640,360));semantic=cv2.resize(prior[360:720,:640],(640,360))
        left=np.vstack([camera,semantic]);left=cv2.resize(left,(640,816))
        ref=np.zeros(spec.shape,np.uint8);ref[rf]=1;ref[ro]=2
        right=np.vstack([np.hstack([bev(states["point"],conflicts["point"],"Point baseline"),bev(selected,conflict,"Surface candidate"),bev(ref,np.zeros_like(rf),"Sparse reference")]),np.hstack([bev(states["surface_3"],conflicts["surface_3"],"Surface support >=3"),bev(states["repeat_surface_1"],conflicts["repeat_surface_1"],"Repeated FREE + surface"),bev(np.where(history,1,0).astype(np.uint8),np.zeros_like(rf),"History only: advisory")])])
        canvas=np.hstack([left,right]);footer=np.full((56,canvas.shape[1],3),20,np.uint8)
        cv2.putText(footer,"Green: FREE evidence | Amber: OCCUPIED evidence | Magenta: conflict -> UNKNOWN | Gray: UNKNOWN",(12,22),cv2.FONT_HERSHEY_SIMPLEX,.54,(240,240,240),1,cv2.LINE_AA)
        cv2.putText(footer,"Development baseline; uncalibrated monocular evidence, not confirmed traversability or obstacle footprint.",(12,44),cv2.FONT_HERSHEY_SIMPLEX,.52,(240,240,240),1,cv2.LINE_AA)
        canvas=np.vstack([canvas,footer])
        if canvas.shape[1]%2:canvas=cv2.copyMakeBorder(canvas,0,0,0,1,cv2.BORDER_CONSTANT,value=(20,20,20))
        if writer is None:
            writer=cv2.VideoWriter(str(OUT/"phase3_candidate_sequence.mp4"),cv2.VideoWriter_fourcc(*"mp4v"),2,(canvas.shape[1],canvas.shape[0]))
            assert writer.isOpened()
        writer.write(canvas);path=OUT/"frames"/file.with_suffix(".jpg").name;assert cv2.imwrite(str(path),canvas);panels[token]=path
        if (i+1)%20==0 or i+1==len(files):print(f"Processed {i+1}/{len(files)}",flush=True)
    writer.release()
    cap=cv2.VideoCapture(str(OUT/"phase3_candidate_sequence.mp4"));assert cap.isOpened()
    decoded=0
    while True:
        ok,frame=cap.read()
        if not ok:break
        assert frame is not None and frame.size;decoded+=1
    cap.release();assert decoded==81
    summary={}
    for name in variants:
        v=[r for r in rows if r["variant"]==name]
        summary[name]={k:float(np.mean([r[k] for r in v if r[k] is not None])) if any(r[k] is not None for r in v) else None for k in v[0] if k not in ("token","scene","variant")}
    selected_rows=[r for r in rows if r["variant"]=="surface_1"]
    review=[]
    for label,key,reverse in (("high_occupied_recall","occupied_recall",True),("high_false_free","false_free",True),("low_occupied_recall","occupied_recall",False)):
        candidates=sorted([r for r in selected_rows if r[key] is not None],key=lambda r:r[key],reverse=reverse)[:3]
        for rank,r in enumerate(candidates,1):
            filename=f"{label}_{rank:02d}_{r['token']}.jpg"
            import shutil
            shutil.copy2(panels[r["token"]],OUT/"review"/filename)
            review.append(dict(selection=label,rank=rank,file=filename,**r))
    for name,data in (("per_frame.csv",rows),("review_manifest.csv",review)):
        with (OUT/name).open("w") as f:
            w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
    report={"frames":81,"video_decoded_frames":decoded,"fps_export":2,"variants":summary,"selected_candidate":"surface_1","interface":"0 UNKNOWN (including conflicting evidence), 1 FREE evidence, 2 OCCUPIED surface evidence. Independent advisory masks are retained. No history-only FREE or accumulated actor states in primary state.","limits":"Selection is development-only. Sparse UNKNOWN is not a true negative. Surface pixels are correlated. No dense occupancy, final holdout, or physical footprint accuracy claim."}
    (OUT/"summary.json").write_text(json.dumps(report,indent=2,allow_nan=False));print(json.dumps(report,indent=2))
if __name__=="__main__":main()
