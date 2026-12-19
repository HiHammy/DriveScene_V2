"""9D CARLA frozen tracking transfer: predictor and evaluator separate.
Use same RGB detections cached by 9C. Adapt Phase4 DS-Track-A, compare no GMC,
classical and metric hybrid; no reference in tracker. Same 2 Hz cadence.
"""
import argparse,csv,json,time,collections,hashlib,math
from pathlib import Path
import cv2,numpy as np
from drivescene_tracker import Tracker
from drivescene_tracker_iteration2_expanded import Iteration2Tracker
from phase4_diagnostic_metrics import evaluate,synthetic
from phase9_carla_geometry import ds_world_from_ego,ds_world_from_optical,ds_world_points,apply
ROOT=Path(__file__).resolve().parents[2]
BASE=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase9_Evidence')
DATA=BASE/'9B/collection_v1';P=BASE/'9C';OUT=BASE/'9D'
VARIANTS=['classical_raw','ds_track_a','appearance_no_gmc','hybrid_raw']
def read(p):return json.loads(p.read_text())
def rows(p):
    with p.open(newline='') as f:return list(csv.DictReader(f))
def write(p,rr):
    assert rr
    with p.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rr for k in r)));w.writeheader();w.writerows(rr)
def dump(p,x):
    t=p.with_suffix('.tmp');t.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n');t.replace(p)
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()
# Source-extracted exact frozen Phase4 functions, without module-level evaluation.
gmc=(ROOT/'src/v2/run_phase4_iteration3_final_holdout.py').read_text()
exec(gmc[gmc.index('def mask('):gmc.index('from drivescene_tracker import CV')])
def cls(c):return 7 if c==5 else c
def predicts(split):
    import torch
    from torchvision.models import resnet18,ResNet18_Weights
    cv2.setNumThreads(1);cv2.setRNGSeed(42);torch.set_num_threads(1)
    w=Path('/home/michael/.cache/torch/hub/checkpoints/resnet18-f37072fd.pth')
    assert sha(w)==read(ROOT/'configs/v2/phase4p_frozen_split.json')['appearance_sha']
    assert torch.cuda.is_available()
    net=resnet18(weights=ResNet18_Weights.IMAGENET1K_V1);net.fc=torch.nn.Identity();net.cuda().eval()
    mean=torch.tensor([.485,.456,.406],device='cuda')[None,:,None,None];std=torch.tensor([.229,.224,.225],device='cuda')[None,:,None,None]
    dest=OUT/split/'predictions';dest.mkdir(parents=True,exist_ok=True)
    eps=sorted((DATA/split).iterdir());assert len(eps)==(40 if split=='development' else 80)
    start=time.monotonic()
    for n,ep in enumerate(eps):
        final=dest/ep.name;tmp=dest/(ep.name+'.partial')
        if final.exists():
            for f,h in read(final/'manifest.json').items():assert sha(final/f)==h
            continue
        assert not tmp.exists(),tmp;tmp.mkdir()
        rr=[r for r in rows(ep/'input/sensor_frames.csv') if r['primary_2hz']=='1'];assert len(rr)==40
        tr={v:Iteration2Tracker('classical' if v=='classical_raw' else 'appearance') if v!='hybrid_raw' else Tracker('hybrid',high=.4) for v in VARIANTS}
        prev=pm=None;last={v:{} for v in VARIANTS};out=[];mem=[];ms=[];emb=[]
        t0=float(rr[0]['rgb_timestamp'])
        K=np.array(read(ep/'input/calibration.json')['K'])
        from phase9_carla_geometry import ds_ego_from_optical
        for i,r in enumerate(rr):
            t=float(r['rgb_timestamp'])-t0;f=r['frame'];im=cv2.imread(str(ep/r['rgb_path']));assert im.shape[:2]==(900,1600)
            E=ds_world_from_ego(json.loads(r['ego_world_matrix']));C=ds_world_from_optical(json.loads(r['camera_world_matrix']))
            det=read(P/split/'predictions'/ep.name/(f+'.json'))['detections']
            obs=[];crops=[]
            for j,b in enumerate(det):
                box=[float(b[k]) for k in ('x1','y1','x2','y2')]
                x1,y1,x2,y2=np.array(box,int);x1=max(0,x1);y1=max(0,y1);x2=min(1600,max(x1+1,x2));y2=min(900,max(y1+1,y2))
                crop=im[y1:y2,x1:x2];assert crop.size;crops.append(cv2.resize(cv2.cvtColor(crop,cv2.COLOR_BGR2RGB),(128,128)))
                world=None;depth=0.
                if b.get('measurement_valid')=='True':
                    world=apply(E,np.array([b['pred_forward_m'],b['pred_left_m'],0.]));depth=float(np.linalg.norm(world[:2]-E[:2,3]))
                obs.append(dict(key=(ep.name,f,j),id=j,box=box,class_id=int(b['class_id']),confidence=float(b['confidence']),metric=None if world is None else world[:2],R=None if world is None else np.eye(2)*max(2.,.2*depth)**2,depth=depth,sigma=max(2.,.2*depth),world=world))
            if crops:
                with torch.inference_mode():
                    x=torch.from_numpy(np.stack(crops)).permute(0,3,1,2).cuda().float()/255
                    vec=torch.nn.functional.normalize(net((x-mean)/std),dim=1).cpu().numpy().astype(np.float32)
                for d,v in zip(obs,vec):d['embedding']=v;emb.append(v)
            cur=cv2.cvtColor(cv2.resize(im,None,fx=.5,fy=.5),cv2.COLOR_BGR2GRAY);cm=mask(cur,obs)
            H,info=motion(prev,cur,pm,cm) if prev is not None else (np.eye(2,3),dict(valid=0,reason='first',points=0,inliers=0,residual_px=0.))
            ms.append(dict(frame=f,keyframe=i,**info,**{f'h{a}{b}':float(H[a,b]) for a in range(2) for b in range(3)}));prev,pm=cur,cm
            for v,trk in tr.items():
                if v=='ds_track_a' and info['valid']:
                    for track in trk.tracks:warp(track.image,H,info['residual_px'])
                if hasattr(trk,'samples'):trk.samples=[]
                q,states,costs=trk.step(obs,t);seen=set()
                for track,j,_ in q:
                    o=obs[j];seen.add(track.id)
                    entry=dict(episode=ep.name,frame=f,keyframe=i,t=t,variant=v,track_id=track.id,det_id=j,class_id=o['class_id'],confidence=o['confidence'],hits=track.hits,**dict(zip(('x1','y1','x2','y2'),o['box'])),world_x=None if o['world'] is None else o['world'][0],world_y=None if o['world'] is None else o['world'][1],sigma=o['sigma'],depth=o['depth'])
                    out.append(entry);last[v][track.id]=entry
                for tid,z in list(last[v].items()):
                    age=t-z['t']
                    if age>2.00001:del last[v][tid];continue
                    if tid in seen:continue
                    mem.append(dict(episode=ep.name,frame=f,keyframe=i,variant=v,track_id=tid,age_s=age,last_keyframe=z['keyframe'],last_world_x=z['world_x'],last_world_y=z['world_y'],hypothesis=1))
        write(tmp/'tracks.csv',out) if out else (tmp/'tracks.csv').write_text('episode,frame,keyframe,variant,track_id\n')
        write(tmp/'memory.csv',mem) if mem else (tmp/'memory.csv').write_text('episode,frame,keyframe,variant,track_id\n')
        write(tmp/'gmc.csv',ms);np.save(tmp/'appearance.npy',np.asarray(emb,np.float32).reshape(-1,512))
        dump(tmp/'manifest.json',{p.name:sha(p) for p in tmp.iterdir()});tmp.rename(final)
        dump(dest/'progress.json',dict(status='RUNNING',episodes=n+1,frames=(n+1)*40,elapsed_s=time.monotonic()-start))
        print('9D PRED',split,n+1,'/',len(eps),flush=True)
    dump(dest/'progress.json',dict(status='PASS',episodes=len(eps),frames=len(eps)*40,elapsed_s=time.monotonic()-start))
def evalref(ep,split):
    # Eligible surface support was computed separately in 9C, then projected cuboid
    # boxes reconstructed by exact sampled ray-box intersection.
    src=(ROOT/'src/v2/phase9_C_score.py').read_text(); ns={'np':np}; exec(src[src.index('def ray_box('):src.index('def box(')],ns); ray_box=ns['ray_box']
    K=np.array(read(ep/'input/calibration.json')['K']);v,u=np.mgrid[2:900:4,2:1600:4]
    camrays=np.stack([np.ones_like(u),(u-K[0,2])/K[0,0],-(v-K[1,2])/K[1,1]],axis=-1)
    ar=collections.defaultdict(list)
    for a in rows(ep/'reference/actor_states.csv'):
        if a['role']!='ego':ar[a['frame']].append(a)
    # per_actor CSV shared across split; filtered by episode.
    vis={(r['frame'],r['actor_id']):int(r['eligible']) for r in rows(P/split/'evaluation/per_actor.csv') if r['episode']==ep.name}
    frames=[r for r in rows(ep/'input/sensor_frames.csv') if r['primary_2hz']=='1'];ref={}
    for i,r in enumerate(frames):
        C=np.array(json.loads(r['camera_world_matrix']));worldrays=camrays@C[:3,:3].T;gg=[];ig=[]
        for a in ar[r['frame']]:
            B=np.array(json.loads(a['bbox_matrix']));half=np.array(json.loads(a['bbox_extent_xyz']))
            _,_,hit=ray_box((C[:3,3]-B[:3,3])@B[:3,:3],worldrays@B[:3,:3],half)
            if not hit.any():continue
            c=0 if a['class'].startswith('walker.') else 7 if 'carlamotors' in a['class'] else 2
            b=[float(u[hit].min()-2),float(v[hit].min()-2),float(u[hit].max()+2),float(v[hit].max()+2)]
            z=dict(id=a['actor_id'],class_id=c,box=b)
            (gg if vis.get((r['frame'],a['actor_id']),0) else ig).append(z)
        ref[i]=(gg,ig)
    return ref
def evaluate_split(split):
    dest=OUT/split/'predictions';assert read(dest/'progress.json')['status']=='PASS'
    ev=OUT/split/'evaluation';ev.mkdir(exist_ok=True)
    eps=sorted((DATA/split).iterdir());allmetrics=[];events=[];gaps=[];alltracks=[]
    synthetic()
    for n,ep in enumerate(eps):
        tr=rows(dest/ep.name/'tracks.csv');mem=rows(dest/ep.name/'memory.csv');ref=evalref(ep,split)
        by=collections.defaultdict(list)
        for r in tr:
            by[r['variant'],int(r['keyframe'])].append(r);alltracks.append(r)
        for variant in VARIANTS:
            seq=[(ep.name,i,g,[dict(id=r['track_id'],class_id=cls(int(r['class_id'])),box=[float(r[k]) for k in ('x1','y1','x2','y2')]) for r in by[variant,i]],ig) for i,(g,ig) in ref.items()]
            m,ee=evaluate(seq);allmetrics.append(dict(episode=ep.name,variant=variant,**m))
            events.extend(dict(variant=variant,**e) for e in ee)
            last={};byframe=collections.defaultdict(list)
            for e in ee:byframe[e['frame']].append(e)
            mm=collections.defaultdict(list)
            for r in mem:
                if r['variant']==variant:mm[int(r['keyframe'])].append(r)
            for i,(g,ig) in ref.items():
                for e in byframe[i]:
                    if e.get('track_id')!='' and e.get('reference_id')!='':last[e['track_id']]=e['reference_id']
                vis={z['id'] for z in g};hidden={z['id'] for z in ig}
                for r in mm[i]:
                    rid=last.get(r['track_id']);status='eligible_miss' if rid in vis else 'projected_noneligible' if rid in hidden else 'unsupported'
                    gaps.append(dict(**r,last_matched_reference=rid,reference_status=status))
        print('9D SCORE',split,n+1,'/',len(eps),flush=True)
    write(ev/'per_episode.csv',allmetrics);write(ev/'events.csv',events);write(ev/'all_tracks.csv',alltracks)
    if gaps:write(ev/'persistence.csv',gaps)
    summ={}
    for variant in VARIANTS:
        ss=[x for x in allmetrics if x['variant']==variant]
        keys=('gt','pred','tp','fp','fn','ignored_predictions','id_switches','fragments','idtp','idfp','idfn')
        z={k:sum(x[k] for x in ss) for k in keys};z['idf1']=2*z['idtp']/max(1,2*z['idtp']+z['idfp']+z['idfn']);z['mota']=1-(z['fp']+z['fn']+z['id_switches'])/max(1,z['gt'])
        z['persistence']=dict(collections.Counter(x['reference_status'] for x in gaps if x['variant']==variant));summ[variant]=z
    dump(ev/'summary.json',dict(status='PASS_EXECUTION',scope='CARLA box and rendered depth support proxies, not official MOT benchmark; raw identical cached 9C detections, Phase4 detector settings may differ. Holdout previously accessed by 9C, no tuning. Memory hypotheses not current observations, unsupported not false.',episodes=len(eps),frames=len(eps)*40,variants=summ))
    print(json.dumps(summ,indent=2),flush=True)
def main():
    a=argparse.ArgumentParser();a.add_argument('split',choices=['development','holdout']);a.add_argument('stage',choices=['predict','score']);z=a.parse_args()
    if z.stage=='predict':predicts(z.split)
    else:evaluate_split(z.split)
if __name__=='__main__':main()

