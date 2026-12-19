"""Phase 9C RGB-only replay. No reference reads. Development first."""
import argparse, csv, hashlib, json, time
from pathlib import Path
import numpy as np
import cv2
import torch
from pyquaternion import Quaternion
from ultralytics import YOLO
import evaluate_phase3_depth_only_free_space as base
import evaluate_phase3_semantic_gated_free_space as sem
import evaluate_phase3_expanded_mini as ex
import evaluate_phase3_yolo_actor_occupancy as yolo
import evaluate_phase3_integrated_evidence as integ
from export_phase3_candidate_interface import state_for, bev
from phase9_carla_geometry import ds_ego_from_optical

ROOT=Path(__file__).resolve().parents[2]
DATA=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase9_Evidence/9B/collection_v1')
OUT=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase9_Evidence/9C')
ASSET=Path('/home/michael/DriveScene')
WEIGHTS={ASSET/'models/v2/phase2_metric_depth_head_finetune_run2/epoch1_range_balanced.pth':'f628a4e5bd5edb033f7ca1c9649b0710015d45c7c4609122b193b058e177de83',sem.DEFAULT_CHECKPOINT:'6d83858a79d58052ee045165d0308faa69cf6c50517fa4579a1ebdbdc99f9f79',yolo.MODEL_PATH:'5d4a90cdc7a21786cc59cd19778e9eafff836df9e2da32524737c7ee6efe4fe5'}
def sha(p):
    with p.open('rb') as f:
        h=hashlib.sha256()
        for block in iter(lambda:f.read(1048576),b''):h.update(block)
        return h.hexdigest()
def rows(p):
    with p.open(newline='') as f:return list(csv.DictReader(f))
def dump(p,j):
    tmp=p.with_suffix('.tmp')
    tmp.write_text(json.dumps(j,indent=2,allow_nan=False)+'\n')
    tmp.replace(p)
def calibration(r):
    T=ds_ego_from_optical(json.loads(r['ego_world_matrix']),json.loads(r['camera_world_matrix']))
    assert np.allclose(T[:3,:3].T@T[:3,:3],np.eye(3),atol=2e-6)
    assert np.isclose(np.linalg.det(T[:3,:3]),1,atol=2e-6)
    return dict(rotation=Quaternion(matrix=T[:3,:3],atol=2e-6).elements.tolist(),translation=T[:3,3].tolist())
def main():
    p=argparse.ArgumentParser();p.add_argument('split',choices=['development','holdout']);p.add_argument('--smoke',action='store_true');a=p.parse_args()
    assert not(a.smoke and a.split!='development')
    if a.split=='holdout':
        assert (ROOT/'docs/V2/phase9_C_frozen_protocol.json').is_file(), 'No freeze'
        frozen=json.loads((ROOT/'docs/V2/phase9_C_frozen_protocol.json').read_text())
        assert frozen['predict_sha256']==sha(Path(__file__))
        assert frozen['holdout_plan_sha256']==sha(DATA/'holdout_plan_rev2.json')
    dest=OUT/('development_smoke' if a.smoke else a.split)/'predictions'
    dest.mkdir(parents=True,exist_ok=False)
    for path,h in WEIGHTS.items():assert sha(path)==h,path
    assert torch.cuda.is_available()
    spec=base.make_grid_spec(base.load_config())
    dm,_=base.make_depth_model(ASSET,'cuda');sm,_=sem.load_segformer(sem.DEFAULT_CHECKPOINT,'cuda');detector=YOLO(str(yolo.MODEL_PATH))
    episodes=sorted((DATA/a.split).iterdir())
    assert len(episodes)==(40 if a.split=='development' else 80)
    if a.smoke:
        episodes=[e for e in episodes if '_00_challenge' in e.name]
        assert len(episodes)==5
    t=time.monotonic();count=0
    dump(dest/'progress.json',dict(status='RUNNING',split=a.split,frames=0,episodes=0,smoke=a.smoke,weight_sha={str(k):v for k,v in WEIGHTS.items()}))
    for i,e in enumerate(episodes):
        I=e/'input';d=dest/e.name;d.mkdir()
        K=np.array(json.loads((I/'calibration.json').read_text())['K'])
        frames=[r for r in rows(I/'sensor_frames.csv') if r['primary_2hz']=='1']
        assert len(frames)==40
        if a.smoke:frames=frames[::10]
        for j,r in enumerate(frames):
            im=cv2.imread(str(e/r['rgb_path']));assert im is not None and im.shape[:2]==(900,1600)
            cal=calibration(r)
            depth=base.predict_depth(dm,im);sg=sem.predict_semantics(sm,im,'cuda')
            assert depth.shape==sg.shape==im.shape[:2] and np.isfinite(depth).all()
            detections=ex.detect(detector,im,depth,K,cal,spec)
            mask,points=integ.detection_evidence(detections,depth.shape,spec)
            dep=depth.copy();dep[mask]=np.nan
            free,_=sem.predict_free_variant(dep,sg,(1,2,3),K,cal,spec);free &= ~points
            occ,_=ex.surface(detections,depth,sg,K,cal,spec)
            state,conflict=state_for(free,occ)
            f=d/r['frame']
            np.savez_compressed(f.with_suffix('.npz'),depth_stride4=depth[2::4,2::4].astype(np.float32),semantic=sg.astype(np.uint8),state=state,conflict=conflict,free=free,occupied_surface=occ)
            dump(f.with_suffix('.json'),dict(frame=int(r['frame']),timestamp=float(r['rgb_timestamp']),detections=detections,source=r['rgb_path']))
            if j in (0,10,20,30,39) or a.smoke:
                overlay=im.copy()
                color=sem.CLASS_COLORS_BGR[sg]; valid=sg!=0
                overlay[valid]=cv2.addWeighted(im,.70,color,.30,0)[valid]
                for b in detections:
                    x1,y1,x2,y2=[int(b[k]) for k in ('x1','y1','x2','y2')]
                    cv2.rectangle(overlay,(x1,y1),(x2,y2),(0,255,255),2)
                    cv2.putText(overlay,f"{b['class_id']} {b['confidence']:.2f}",(x1,max(20,y1)),cv2.FONT_HERSHEY_SIMPLEX,.7,(0,255,255),2)
                panel=np.hstack([cv2.resize(overlay,(725,408)),bev(state,conflict,'Predicted evidence')])
                assert cv2.imwrite(str(f.with_suffix('.png')),panel)
            count+=1
        dump(dest/'progress.json',dict(status='RUNNING',split=a.split,episodes=i+1,frames=count,elapsed_s=time.monotonic()-t,smoke=a.smoke))
        print('Phase9C RGB prediction',a.split,i+1,len(episodes),count,flush=True)
    dump(dest/'progress.json',dict(status='PASS',split=a.split,episodes=len(episodes),frames=count,elapsed_s=time.monotonic()-t,smoke=a.smoke,weight_sha={str(k):v for k,v in WEIGHTS.items()},scope='RGB-only; original frozen Phase3 surface_1, current frame; no truth reads. sampled depth stride 4 plus full segmentation retained.'))
if __name__=='__main__':main()
