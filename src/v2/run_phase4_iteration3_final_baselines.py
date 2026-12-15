"""Stronger public tracker baselines on same frozen development inputs."""
from pathlib import Path
import csv,json,collections,time
import numpy as np,cv2
from types import SimpleNamespace
from ultralytics.engine.results import Boxes
from ultralytics.trackers.oc_sort import OCSORT
from ultralytics.trackers.byte_tracker import BYTETracker
from ultralytics.trackers.deep_oc_sort import DeepOCSORT
from ultralytics.trackers.bot_sort import BOTSORT
from phase4_diagnostic_metrics import evaluate,iou
from trackeval.metrics import HOTA
R=Path(__file__).resolve().parents[2];O=R/'results/v2/phase4_iteration3_final_holdout_cache';I=O;OUT=R/'results/v2/phase4_iteration3_final_baselines'
assert not OUT.exists();OUT.mkdir()
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,rows):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)),lineterminator='\n');w.writeheader();w.writerows(rows)
def group(rows):
 d=collections.defaultdict(list)
 for r in rows:d[r['scene'],r['frame']].append(r)
 return d
def obj(r,k):return dict(id=r[k],class_id=int(r['class_id']),box=[float(r[a]) for a in ['x1','y1','x2','y2']])
src=(R/'src/v2/train_phase4_iteration2_association.py').read_text()
exec(src[src.index("metric=HOTA("):src.index("variants=[('classical'")])
frames=read(I/'frames.csv');refs=group(read(I/'references.csv'));dets=group(read(I/'detections.csv'))
labels={(r['scene'],r['frame'],r['detection_id']):int(r['embedding_index']) for r in read(O/'detection_labels.csv')};emb=np.load(O/'appearance_embeddings.npy')
split=json.loads((R/'configs/v2/phase4_iteration3_final_selection.json').read_text());dev={x['name'] for x in split['holdout']};scenes=collections.defaultdict(list)
for f in frames:
 if f['scene'] in dev:scenes[f['scene']].append(f)
base=dict(track_high_thresh=.4,track_low_thresh=.1,new_track_thresh=.4,track_buffer=4,match_thresh=.8,fuse_score=True,delta_t=3,inertia=.2,use_byte=False,model='auto',proximity_thresh=.5,appearance_thresh=.8,alpha_fixed_emb=.95,with_reid=False,gmc_method='none')
variants=[('bytetrack_4_high040',BYTETracker,{}),('bytetrack_4_default025',BYTETracker,dict(track_high_thresh=.25,new_track_thresh=.25)),('bytetrack_30_default025',BYTETracker,dict(track_high_thresh=.25,new_track_thresh=.25,track_buffer=30)),('ocsort',OCSORT,{}),('ocsort_low_conf',OCSORT,dict(use_byte=True)),('deep_ocsort_resnet',DeepOCSORT,dict(with_reid=True,appearance_thresh=.9)),('botsort_resnet',BOTSORT,dict(with_reid=True)),('botsort_resnet_gmc',BOTSORT,dict(with_reid=True,gmc_method='sparseOptFlow'))]
variants=[v for v in variants if v[0] in ['bytetrack_4_high040','ocsort','botsort_resnet_gmc']]
summary={}
for label,cls,opts in variants:
 m={};h={};rows=[];ev=[];t0=time.monotonic()
 for scene,fs in scenes.items():
  tracker=cls(SimpleNamespace(**(base|opts)));seq=[]
  for f in fs:
   k=scene,f['frame'];ds=dets[k];arr=np.array([[float(r[a]) for a in ['x1','y1','x2','y2','confidence','class_id']] for r in ds],np.float32).reshape(-1,6)
   feats=np.array([emb[labels[k+(r['detection_id'],)]] for r in ds],np.float32).reshape(-1,512)
   img=cv2.imread('/home/michael/datasets/nuscenes_trainval/'+f['image']) if opts.get('gmc_method')=='sparseOptFlow' else None
   q=tracker.update(Boxes(arr,(int(f['height']),int(f['width']))),img=img,feats=feats if opts.get('with_reid') else None);p=[]
   for x1,y1,x2,y2,tid,score,cl,j in q:
    bb=np.clip([x1,y1,x2,y2],[0,0,0,0],[int(f['width']),int(f['height']),int(f['width']),int(f['height'])])
    if bb[2]<=bb[0] or bb[3]<=bb[1]:continue
    p.append(dict(id=int(tid),class_id=int(cl),box=bb));rows.append(dict(scene=scene,frame=f['frame'],track_id=int(tid),detection_id=ds[int(j)]['detection_id'],class_id=int(cl),confidence=float(score),**dict(zip(['x1','y1','x2','y2'],map(float,bb)))))
   gt=[obj(r,'instance_id') for r in refs[k] if r['status']=='eligible'];ig=[obj(r,'instance_id') for r in refs[k] if r['status']!='eligible'];seq.append((scene,int(f['frame']),gt,p,ig))
  d,e,a=assess(seq);m[scene]=d;h[scene]=a;ev.extend(e)
 keys=['gt','pred','tp','fp','fn','ignored_predictions','id_switches','fragments','idtp','idfp','idfn'];d={k:sum(x[k] for x in m.values()) for k in keys}
 d.update(idf1=2*d['idtp']/(2*d['idtp']+d['idfp']+d['idfn']),mota=1-(d['fp']+d['fn']+d['id_switches'])/d['gt'])
 agg=metric.combine_sequences(h);d.update({k:float(np.mean(agg[k])) for k in ['HOTA','DetA','AssA','LocA']})
 summary[label]=dict(aggregate=d,scenes=m,config=base|opts,elapsed_s=time.monotonic()-t0);write(OUT/(label+'_tracks.csv'),rows);write(OUT/(label+'_events.csv'),ev)
 print(label,d,flush=True)
(OUT/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
write(OUT/'comparison.csv',[dict(variant=k,**v['aggregate']) for k,v in summary.items()])
