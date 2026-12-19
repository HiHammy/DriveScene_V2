from pathlib import Path
import sys, csv, json, math, hashlib
import numpy as np, cv2
ROOT=Path('/home/michael/DriveScene-phase9')
sys.path.insert(0,str(ROOT/'src/v2'))
from phase9_X_visibility_guard import get_guards
from phase9_carla_geometry import ds_ego_from_optical
from export_phase3_candidate_interface import bev
X=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase9_Evidence/9X')
OUT=X.parent.parent/'DriveScene_Phase9_Report_Review'/'case_plates'
OUT.mkdir(exist_ok=True)
cv2.setNumThreads(1)
def read_csv(p):
    with p.open(newline='') as f:return list(csv.DictReader(f))
def read_json(p):return json.loads(p.read_text())
def key(r):return r['episode'],int(r['frame'])
def idx(p):return {key(r):r for r in read_csv(p)}
def num(x):return float(x) if x not in ('','None',None) else math.nan
p={v:X/v/'9C/holdout' for v in ('original','adapted')}
fr={v:idx(p[v]/'evaluation/per_frame.csv') for v in p}
actors={}
for v in p:
    a=read_csv(p[v]/'evaluation/per_actor.csv')
    actors[v]={key(r):r for r in a if r['role']=='target' and r['eligible']=='1' and r['matched']=='1'}
guard={(r['episode'],int(r['frame']),r['variant']):r for r in read_csv(X/'visibility_guard/fresh_per_frame.csv')}
plan={s['id']:s for s in read_json(X/'collection/fresh_plan.json')}
support=read_json(X/'collection/audit.json')
unsupported=set(support['unsupported_episodes'])
selection=read_json(X/'visibility_guard/frozen.json')['selected']
events={}; sensor={}
for e in plan:
    path=X/'collection/holdout'/e
    events[e]={int(r['frame']):r for r in read_csv(path/'reference/events.csv')}
    sensor[e]={int(r['frame']):r for r in read_csv(path/'input/sensor_frames.csv') if r['primary_2hz']=='1'}
rows=[]
for k,a in fr['adapted'].items():
    e,f=k
    if not plan[e]['challenge'] or e in unsupported or k not in actors['original'] or k not in actors['adapted']:continue
    o=fr['original'][k];v0=num(actors['original'][k]['visible_surface_xy_distance_m']);v1=num(actors['adapted'][k]['visible_surface_xy_distance_m'])
    if not math.isfinite(v0+v1) or int(a['surface_ref'])<1:continue
    event=events[e][f]; near=event['future_overlap_3s']=='1' and int(event['ego_target_footprint_overlap'])==0
    rows.append(dict(episode=e,frame=f,family=plan[e]['family'],event_near=near,overlap=int(event['ego_target_footprint_overlap']),before_after_distance=float(event['actor_center_distance_m']),old_surface=v0,new_surface=v1,surface_gain=v0-v1,mae=float(a['abs_sum'])/int(a['depth_n']),false_count=int(a['false_free_surface']),surface_ref=int(a['surface_ref']),occ_tp=int(a['occ_tp'])))
def choose(rs):
    # Prefer actual upcoming overlap windows, if enough matched valid primary observations exist.
    near=[r for r in rs if r['event_near']]
    pool=near if len(near)>=3 else [r for r in rs if r['overlap']==0]
    if len(pool)<3:pool=rs
    high=max(pool,key=lambda r:(r['surface_gain'],-r['false_count'],r['episode'],r['frame']))
    bad=max((r for r in pool if r['episode']!=high['episode']),key=lambda r:(r['false_count'],r['false_count']/r['surface_ref']),default=max(pool,key=lambda r:r['false_count']))
    rest=[r for r in pool if key(r) not in (key(high),key(bad)) and r['episode'] not in (high['episode'],bad['episode'])]
    if not rest:rest=[r for r in pool if key(r) not in (key(high),key(bad))]
    med=np.median([r['mae'] for r in pool]);typ=min(rest,key=lambda r:abs(r['mae']-med))
    return [('large_recovery',high),('typical_depth',typ),('false_free_failure',bad)],len(pool)
def label(img,text,x,y,size=.52,color=(235,235,235),th=1):cv2.putText(img,str(text),(x,y),cv2.FONT_HERSHEY_SIMPLEX,size,color,th,cv2.LINE_AA)
def panel(state,ro,name):
    # False FREE on reference actor surface highlighted magenta, not unknown-space false positives.
    return bev(state,(state==1)&ro,name)
def draw_case(row,typ,pool_n):
    e,f=key(row);q=X/'collection/holdout'/e
    z0=np.load(p['original']/f'predictions/{e}/{f}.npz',allow_pickle=False)
    z1=np.load(p['adapted']/f'predictions/{e}/{f}.npz',allow_pickle=False)
    zref=np.load(p['adapted']/f'evaluation/grids/{e}/{f}.npz',allow_pickle=False)
    s0=z0['state'];s1=z1['state'];rf=zref['reference_ground'];ro=zref['reference_visible_actor_surface']
    r=sensor[e][f];det=read_json(p['adapted']/f'predictions/{e}/{f}.json')['detections']
    T=ds_ego_from_optical(json.loads(r['ego_world_matrix']),json.loads(r['camera_world_matrix']))
    K=np.array(read_json(q/'input/calibration.json')['K'])
    masks=get_guards(s1==2,z1['depth_stride4'],K,T,det)
    g=s1.copy();g[(s1==1)&masks[selection]]=0
    ref=np.zeros(s1.shape,np.uint8);ref[rf]=1;ref[ro]=2
    assert np.array_equal(g==2,s1==2)
    gv=guard[e,f,selection]
    assert int(((g==1)&ro).sum())==int(gv['free_false'])
    assert int(((g==1)&rf).sum())==int(gv['free_tp'])
    assert int(((g==2)&ro).sum())==int(gv['occ_tp'])
    assert int(((s0==1)&ro).sum())==int(fr['original'][e,f]['false_free_surface'])
    assert int(((s1==1)&ro).sum())==int(fr['adapted'][e,f]['false_free_surface'])
    im=cv2.imread(str(q/r['rgb_path']));assert im is not None
    for b in det:
        x1,y1,x2,y2=(int(b[k]) for k in ('x1','y1','x2','y2'))
        cv2.rectangle(im,(x1,y1),(x2,y2),(0,220,255),3)
        label(im,f'class {b["class_id"]} {b["confidence"]:.2f}',x1,max(y1-6,18),.65,(0,220,255),2)
    im=cv2.resize(im,(996,560),interpolation=cv2.INTER_AREA)
    bottom=np.hstack([panel(s0,ro,'Original'),panel(s1,ro,'Adapted'),panel(g,ro,'Adapted + frozen shadow'),bev(ref,np.zeros(ro.shape,bool),'Reference proxy')])
    canvas=np.full((1085,996,3),20,np.uint8);canvas[70:630]=im;canvas[630:1038]=bottom
    label(canvas,e,12,22,.58);label(canvas,f'{typ} | frame {f} | t={int(r["step"])*.05:.2f}s | pre-overlap window: {row["event_near"]}',12,45,.52)
    label(canvas,'RGB detector boxes | green FREE | orange OCCUPIED | magenta false FREE on supported actor surface',12,65,.42)
    for j,state in enumerate((s0,s1,g)):
        free=int(((state==1)&rf).sum());ff=int(((state==1)&ro).sum());occ=int(((state==2)&ro).sum())
        label(canvas,f'FREE {free}/{int(rf.sum())} | false {ff}/{int(ro.sum())}',j*249+9,1055,.36)
        label(canvas,f'OCC {occ}/{int(ro.sum())}',j*249+9,1073,.39)
    label(canvas,f'ground cells {int(rf.sum())}',3*249+9,1055,.39);label(canvas,f'actor cells {int(ro.sum())}',3*249+9,1073,.39)
    path=OUT/f'{row["family"]}_{typ}_{e}_{f}.png';assert cv2.imwrite(str(path),canvas)
    return dict(**row,case_type=typ,pool_n=pool_n,file=path.name,guard_selected=selection,guard_false_free=int(gv['free_false']),guard_free_tp=int(gv['free_tp']),original_false_free=int(fr['original'][e,f]['false_free_surface']),original_occ_tp=int(fr['original'][e,f]['occ_tp']),sha256=hashlib.sha256(path.read_bytes()).hexdigest())
review=[]
for family in sorted(set(r['family'] for r in rows)):
    rs=[r for r in rows if r['family']==family]
    picks,n=choose(rs)
    for typ,r in picks:review.append(draw_case(r,typ,n))
    print(f'{family}: {len(picks)} case plates | eligible candidate pool {n}',flush=True)
assert len(review)==15
with (OUT/'case_inventory.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(review[0]));w.writeheader();w.writerows(review)
print(f'{len(review)} complete; all regenerated guard counts match archived ledgers',flush=True)
