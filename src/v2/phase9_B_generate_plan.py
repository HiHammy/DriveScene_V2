import sys,pathlib,json,random,hashlib
sys.path.insert(0,str(pathlib.Path(__file__).parent))
import carla
import phase9_B_pilot_retry2 as b
r=b.OUT/'collection_v1';r.mkdir(exist_ok=True);assert not (r/'protocol.json').exists()
base=b.ROOT/'CarlaUE4'/'Content'/'Carla'/'Maps'/'OpenDrive'
catalog={}
for town in ('Town01_Opt','Town04_Opt'):
 m=carla.Map(town,(base/(town+'.xodr')).read_text())
 catalog[town]=b.path_catalog(m)
families=('lead_braking','pedestrian_crossing','occlusion_reappearance','merge_cut_in','weather')
plan=[]
randomizer=random.Random(916900)
for split,groups in [('development',4),('holdout',8)]:
 for fi,f in enumerate(families):
  for i in range(groups):
   seed=9161000+10000*(split=='holdout')+100*fi+i
   rng=random.Random(seed)
   mapname='Town04_Opt' if f=='merge_cut_in' else 'Town01_Opt'
   routes=catalog[mapname]
   offset=None;neighbor=None
   if f=='merge_cut_in':
    # Carriageways disjoint; shared road and simulator assets, not map-independent.
    route=(40,0,(-3,-2)[i%2] if split=='development' else (4,5)[i%2])
    neighbor=route[2]+1 if route[2]<0 else route[2]-1
    wp=routes[route][20];q=wp.get_left_lane();assert q and q.lane_id==neighbor,(route,neighbor,q)
    import math
    yaw=math.radians(wp.transform.rotation.yaw);v=q.transform.location-wp.transform.location
    offset=-math.sin(yaw)*v.x+math.cos(yaw)*v.y
    assert abs(abs(offset)-3.5)<.25
   else:
    roadgroups=[8,4,12] if split=='development' else [15,6,1,10]
    keys=sorted(k for k in routes if k[0] in roadgroups and len(routes[k])>=150)
    route=keys[(i+fi)%len(keys)]
   speed=round(rng.uniform(3.8,4.3),3)
   # Ensure full trajectory remains inside straight-route support.
   start=rng.randint(12,min(100,len(routes[route])-125))
   gap=round(rng.uniform(16.5,19.0),3);brake=round(rng.uniform(2.7,3.5),3)
   cross=round(rng.uniform(23.,29.),3);occluder_gap=round(rng.uniform(11.,13.),3)
   target_gap=round(rng.uniform(22.5,24.5),3);incursion_onset=round(rng.uniform(2.6,3.4),3)
   pair=f'{split}_{f}_{i:02d}'
   for challenge in (True,False):
    plan.append(dict(id=pair+('_challenge' if challenge else '_control'),pair_id=pair,split=split,family=f,challenge=challenge,seed=seed,map=mapname,duration_s=20.,route=route,start_index=start,ego_speed_mps=speed,lead_gap_m=gap,brake_start_s=brake,crossing_x_m=cross,occluder_gap_m=occluder_gap,target_gap_m=target_gap,incursion_onset_s=incursion_onset,adjacent_lane_offset_m=offset,adjacent_lane_id=neighbor))
assert len(plan)==120
# No same pair across splits, and no Town01 road shared. Town04 split by carriageway.
assert len({x['id'] for x in plan})==120
assert not ({x['route'][0] for x in plan if x['map']=='Town01_Opt' and x['split']=='development'} & {x['route'][0] for x in plan if x['map']=='Town01_Opt' and x['split']=='holdout'})
for split in ('development','holdout'):
 group=[x for x in plan if x['split']==split]
 b.dump(r/(split+'_plan.json'),group)
b.dump(r/'protocol.json',{'status':'frozen candidate before generation','episodes':120,'development':40,'holdout':80,'duration_s':20,'primary_rate_hz':2,'rgb_rate_hz':10,'truth_rate_hz':20,'primary_rgb_depth':'original PNG','secondary_rgb':'JPEG quality 75 4:2:0; diagnostic only','storage_cap_bytes':20*1024**3,'storage_includes_9B_pilots':True,'gates':{'required':'200 RGB / 40 lossless pairs / 400 ticks each; exact frame cadence and timestamps; challenge and control event support; weather paired geometry and seeds; zero holdout before dev reference QA','occlusion':'center-ray proxy transition for challenge and no hidden center-ray frames for control; not exact visibility mask','cut_in':'same-direction lane occupancy change, geometric overlap challenge and no overlap control','lead_and_pedestrian':'positive vs zero footprint overlap','weather':'matched trajectories and actor identities by seed and geometry, no extra speed difference'},'limitations':'Scripted kinematic scenarios, overlap not physical collision, repeated roads and simulator assets, no real-world safety claims; holdout group disjoint by Town01 road and Town04 carriageway not independent maps; highrate JPEG is diagnostic. Storage estimate uncertain, stop and keep partial collection if cap threatened.','holdout_release':'manual action after development collection reference QA; no learned-model scoring here','plan_hash':{x:hashlib.sha256((r/(x+'_plan.json')).read_bytes()).hexdigest() for x in ('development','holdout')}})
print('FROZEN PLAN',len(plan),'episodes; 40 dev + 80 holdout; generation not invoked',flush=True)

