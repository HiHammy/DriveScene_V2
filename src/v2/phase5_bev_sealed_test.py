"""Phase 5B/E sealed test integration: frozen Phase3 observed grid + separate actor hypotheses.
Frozen test only after selection. Recompute exact Phase3 candidate with its own frozen detector threshold;
do not overwrite observed occupancy with persistent hypotheses.
"""
from pathlib import Path
import csv,json,hashlib,collections,time
import numpy as np,cv2,torch
from ultralytics import YOLO
from pyquaternion import Quaternion
from nuscenes.nuscenes import NuScenes
import evaluate_phase3_expanded_mini as frozen
import phase5_actor_pilot as pilot
from phase5_actor_pilot import load,read,write,sha,dump,group
R=Path(__file__).resolve().parents[2];V=R/'results/v2';C=R/'configs/v2';A=Path('/home/michael/DriveScene');D=Path('/home/michael/datasets/nuscenes_trainval');O=V/'phase5_bev_test';pilot.CACHE=V/'phase5_test_cache'
base,sem,actor,yolo,ref,integrated=frozen.base,frozen.sem,frozen.actor,frozen.yolo,frozen.ref,frozen.integrated
selection=json.loads((C/'phase5_frozen_test_selection.json').read_text());assert selection['source_sha']['src/v2/phase5_bev_sealed_test.py']==sha(Path(__file__));assert (V/'phase5_actor_test/summary.json').exists();assert not O.exists();O.mkdir()
split=json.loads((C/'phase5_frozen_split.json').read_text());p4=json.loads((C/'phase4p_frozen_split.json').read_text());cfg=base.load_config();cfg['dataroot']=str(D);cfg['dataset']='nuScenes v1.0-trainval';spec=base.make_grid_spec(cfg)
assert sha(sem.DEFAULT_CHECKPOINT)=='6d83858a79d58052ee045165d0308faa69cf6c50517fa4579a1ebdbdc99f9f79'
assert sha(A/'models/v2/phase2_metric_depth_head_finetune_run2/epoch1_range_balanced.pth')==p4['depth_sha']
cfg4=json.loads((C/'phase4_detector_smoke.json').read_text());assert sha(yolo.MODEL_PATH)==cfg4['sha256']
print('BEV TEST loading frozen Phase1/2/3 models',flush=True)
torch.set_num_threads(1);cv2.setNumThreads(1);nusc=NuScenes(version='v1.0-trainval',dataroot=str(D),verbose=False)
dm,_=base.make_depth_model(A,'cuda');seg,_=sem.load_segformer(sem.DEFAULT_CHECKPOINT,'cuda');detector=YOLO(str(yolo.MODEL_PATH))
dump(O/'provenance.json',dict(split_sha=sha(C/'phase5_frozen_split.json'),seg_sha=sha(sem.DEFAULT_CHECKPOINT),depth_sha=p4['depth_sha'],detector_sha=cfg4['sha256'],phase3_frozen_source={n:sha(R/'src/v2'/n) for n in ['evaluate_phase3_expanded_mini.py','evaluate_phase3_integrated_evidence.py','evaluate_phase3_semantic_gated_free_space.py','evaluate_phase3_depth_only_free_space.py']},scope='Sealed test. Observed FREE/OCC/UNKNOWN grid retained separately; per-actor point hypotheses are overlay, not dense footprint or occupancy. Exact dataset pose. Phase3 own detector threshold, P4 tracking detector cache separately.'))
total=[];t0=time.monotonic()
for s in split['test']:
 name=s['name'];fr,_,_,ge,_=load(name);folder=O/name;folder.mkdir();ar=group(read(V/'phase5_actor_test'/name/'actors_gap0.csv'),'frame');rows=[]
 for i,f in enumerate(fr):
  k=f['frame'];g=ge[k];ca=g['calibration'];pose=g['ego_pose'];K=np.asarray(ca['camera_intrinsic'],float);im=cv2.imread(str(D/f['image']));assert im is not None and sha(D/f['image'])==f['sha256']
  depth=base.predict_depth(dm,im);semantic=sem.predict_semantics(seg,im,'cuda')
  det=frozen.detect(detector,im,depth,K,ca,spec);boxmask,points=integrated.detection_evidence(det,depth.shape,spec);dep=depth.copy();dep[boxmask]=np.nan
  free,_=sem.predict_free_variant(dep,semantic,(1,2,3),K,ca,spec);free&=~points;occ,_=frozen.surface(det,depth,semantic,K,ca,spec);state,conflict=frozen.state_for(free,occ)
  # Actor memory output is separate, not used to alter observation grid.
  hypotheses=np.zeros(spec.shape,np.uint16);observed=np.zeros(spec.shape,np.uint16)
  for r in ar[k]:
   if r['variant']!='learned_selected' or not r['grid_row']:continue
   rr,cc=int(r['grid_row']),int(r['grid_col']);assert 0<=rr<spec.rows and 0<=cc<spec.cols
   (observed if r['status']=='observed' else hypotheses)[rr,cc]+=1
  sample=nusc.get('sample',f['sample_token']);lidar,_,cp=ref.visible_lidar_points_ego(nusc,sample,D,cfg);ground,_=ref.ground_free_support(spec,lidar,cfg['development_reference']['ground_abs_z_max_m']);ro,_,_=ref.visible_object_occupancy(nusc,sample,sample['data']['CAM_FRONT'],cp,spec);rf=(ground>0)&~ro
  np.savez_compressed(folder/f'{int(k):03d}.npz',state=state,conflict=conflict,free_evidence=free,occupied_surface_evidence=occ,observed_actor_point_count=observed,hypothesis_point_count=hypotheses,reference_free=rf,reference_occupied=ro)
  for layer,mask in [('observed',observed>0),('hypothesis',hypotheses>0)]:
   rows.append(dict(scene=name,frame=k,layer=layer,actor_points=int((observed if layer=='observed' else hypotheses).sum()),cells=int(mask.sum()),observed_free=int((mask&(state==1)).sum()),observed_occupied=int((mask&(state==2)).sum()),observed_unknown=int((mask&(state==0)).sum()),reference_free=int((mask&rf).sum()),reference_occupied=int((mask&ro).sum()),reference_unknown=int((mask&~(rf|ro)).sum())))
  if i in [0,len(fr)//2,len(fr)-1]:
   panel=np.zeros((*spec.shape,3),np.uint8)+40;panel[state==1]=(80,160,80);panel[state==2]=(0,160,240);panel[observed>0]=(240,200,60);panel[hypotheses>0]=(230,80,220);panel=cv2.resize(np.flipud(panel),(400,640),interpolation=cv2.INTER_NEAREST)
   for yy in range(0,640,40):cv2.line(panel,(0,yy),(399,yy),(80,80,80),1)
   for xx in range(0,400,40):cv2.line(panel,(xx,0),(xx,639),(80,80,80),1)
   pic=cv2.resize(im,(1040,640));cv2.rectangle(pic,(0,0),(1040,35),(25,25,25),-1);cv2.putText(pic,f'{name} frame {k} | observed grid + actor hypotheses', (10,23),cv2.FONT_HERSHEY_SIMPLEX,.65,(255,255,255),2)
   cv2.imwrite(str(folder/f'{int(k):03d}.jpg'),np.hstack([pic,panel]))
  if (i+1)%10==0:print('BEV TEST',name,i+1,'/',len(fr),flush=True)
 write(folder/'actor_grid_agreement.csv',rows);total+=rows
 dump(folder/'summary.json',dict(frames=len(fr),sha256={p.name:sha(p) for p in folder.iterdir()}))
write(O/'actor_grid_agreement.csv',total);dump(O/'summary.json',dict(scenes=len(split['test']),frames=len(total)//2,wall_s=time.monotonic()-t0,scope='Sealed test; observed grid and hypotheses separate, support disagreements not physical truth. No extent inference yet.'))
print('BEV TEST COMPLETE',len(total)//2,'frames',flush=True)
