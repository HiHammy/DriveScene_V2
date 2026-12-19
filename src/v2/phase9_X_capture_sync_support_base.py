"""Phase 9B pilot: controlled CARLA kinematic actor scripts, exact recorded poses,
10 Hz camera stream and 2 Hz lossless RGB/depth keyframes. No DriveScene inference.
Actual collision physics is NOT validated; footprint intersections are geometric reference.
"""
from pathlib import Path
import sys,time,socket,subprocess,json,math,csv,queue,hashlib,shutil,random,traceback,collections,os,argparse
from datetime import datetime,timezone
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P))
import carla,numpy as np
from PIL import Image
from phase9_carla_geometry import calibration_matrix,ds_world_from_ego,ds_world_from_optical
ROOT=Path.home()/'CARLA_0.9.16';OUT=P.parent/'DriveScene_Phase9_Evidence'/'9B'
DT=.05; W=1600; H=900; HFOV=90.; K=calibration_matrix(W,H,HFOV)
CAP=20*1024**3
FAMILIES=('lead_braking','pedestrian_crossing','occlusion_reappearance','lateral_incursion','weather')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def write(p,rows):
 if not rows:return
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def mat(t):return np.array(t.get_matrix(),dtype=float)
def loc(v):return np.array([v.x,v.y,v.z],float)
def ready():
 with socket.create_connection(('127.0.0.1',2000),timeout=2) as s:
  s.settimeout(3);s.sendall(bytes.fromhex('940001a776657273696f6e9191c2'));return b'0.9.16' in s.recv(4096)
def connect():
 end=time.monotonic()+300
 while time.monotonic()<end:
  try:
   if ready():
    x=carla.Client('127.0.0.1',2000,2);x.set_timeout(8)
    if x.get_server_version()==x.get_client_version()=='0.9.16':x.set_timeout(30);return x
  except Exception:pass
  time.sleep(4)
 raise RuntimeError('fresh version handshake timeout')
def transform(x,y,z,yaw):return carla.Transform(carla.Location(x=float(x),y=float(y),z=float(z)),carla.Rotation(yaw=float(yaw)))
def path_catalog(m):
 g=collections.defaultdict(list)
 for q in m.generate_waypoints(1.0):
  if q.lane_type==carla.LaneType.Driving and not q.is_junction:g[q.road_id,q.section_id,q.lane_id].append(q)
 routes={}
 for key,pts in g.items():
  pts.sort(key=lambda p:p.s,reverse=key[2]>0)
  if len(pts)<150:continue
  y0=pts[0].transform.rotation.yaw
  if max(abs((p.transform.rotation.yaw-y0+180)%360-180) for p in pts)>5:continue
  # Reject gaps and lane-direction inconsistency using observed centerline distances.
  a=np.array([loc(p.transform.location) for p in pts])
  if np.max(np.linalg.norm(np.diff(a,axis=0),axis=1))>1.5:continue
  routes[key]=pts
 return routes
def role_pose(f,role,t,duration,challenge):
 # All motion is deliberately scripted at 20 Hz. No controller under test.
 ego_v=4.0
 if role=='ego':return (ego_v*t,0.,0.)
 if f=='lead_braking':
  initial=18. if challenge else 30.
  start=3.; decel=1.5; v=3.2
  u=max(0.,min(t-start,v/decel))
  dist=v*min(t,start)+v*u-.5*decel*u*u
  if not challenge:dist=4.2*t
  return (initial+dist,0.,0.)
 if f=='pedestrian_crossing':
  # Crossing the lane at the reference interaction point. Controls cross after ego passes.
  x=24.
  onset=3.6 if challenge else 8.5
  lateral=4.8-min(9.6,max(0.,t-onset)*1.5)
  return (x,lateral,-90.)
 if f=='occlusion_reappearance':
  if role=='occluder':return (12.+4.*t,0.,0.)
  u=max(0.,min(1.,(t-3.5)/2.7));smooth=u*u*(3-2*u)
  return (23.+4.*t,(6.0*smooth if challenge else 6.0),0.)
 if f=='lateral_incursion':
  # Town01 has no same-direction adjacent driving lane. This is a wrong-side
  # lateral encroachment, NOT a legal highway merge or a same-direction lane change.
  u=max(0.,min(1.,(t-3.0)/3.0));smooth=u*u*(3.-2.*u)
  return (14.+(2.8 if challenge else 4.2)*t,(-3.8)*(1-smooth),0.)
 if f=='weather':return (20.+4.0*t,0.,0.)
 raise ValueError(f)
def hull(points):
 pts=sorted(set(tuple(x) for x in points))
 if len(pts)<3:return np.array(pts)
 def cross(o,a,b):return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
 lo=[];up=[]
 for x in pts:
  while len(lo)>=2 and cross(lo[-2],lo[-1],x)<=1e-10:lo.pop()
  lo.append(x)
 for x in reversed(pts):
  while len(up)>=2 and cross(up[-2],up[-1],x)<=1e-10:up.pop()
  up.append(x)
 return np.array(lo[:-1]+up[:-1])
def overlaps(a,b):
 a=hull(a);b=hull(b)
 for poly in (a,b):
  for j in range(len(poly)):
   edge=poly[(j+1)%len(poly)]-poly[j];axis=np.array([-edge[1],edge[0]])
   if np.linalg.norm(axis)<1e-9:continue
   pa=a@axis;pb=b@axis
   if pa.max()<pb.min()-1e-7 or pb.max()<pa.min()-1e-7:return False
 return True
def seg_hits_bbox(origin,target,boxmatrix,ext):
 # Slab intersection of segment camera -> target center and known actor cuboid.
 inv=np.linalg.inv(boxmatrix);a=inv[:3,:3]@origin+inv[:3,3];b=inv[:3,:3]@target+inv[:3,3];d=b-a
 mn=0.;mx=1.
 for i in range(3):
  if abs(d[i])<1e-9:
   if abs(a[i])>ext[i]:return False
  else:
   t0,t1=sorted(((-ext[i]-a[i])/d[i],(ext[i]-a[i])/d[i]))
   mn=max(mn,t0);mx=min(mx,t1)
   if mx<mn:return False
 return mn<.98 and mx>0.
def weather_for(f,challenge):
 w=carla.WeatherParameters.ClearNoon
 if f=='weather' and challenge:
  return carla.WeatherParameters(cloudiness=90,precipitation=70,precipitation_deposits=65,wind_intensity=40,sun_altitude_angle=-8,sun_azimuth_angle=45,fog_density=12,fog_distance=30,wetness=75)
 return w
def episode(c,world,map_,routes,spec,out):
 out.mkdir(exist_ok=False)
 input_=out/'input';truth=out/'reference'
 for d in (input_/'rgb_keyframes',input_/'rgb_highrate_jpeg',truth/'depth_keyframes'):d.mkdir(parents=True)
 family=spec['family'];duration=float(spec['duration_s']);n=int(round(duration/DT));challenge=spec['challenge']
 route=routes[tuple(spec['route'])]
 rng=np.random.default_rng(spec['seed'])
 start=int(spec['start_index']);base=route[start]
 orig=world.get_settings();actors={};bbox={};mount=carla.Transform(carla.Location(x=1.5,z=1.7))
 weather=weather_for(family,challenge)
 world.set_weather(weather)
 def route_transform(arclength,lat,rel_yaw,zoffset):
  frac=start+arclength
  i=int(math.floor(frac));a=frac-i
  assert 0<=i<len(route)-1,(family,frac,len(route))
  p0=route[i].transform;p1=route[i+1].transform
  p=(1-a)*loc(p0.location)+a*loc(p1.location);yaw=p0.rotation.yaw
  rad=math.radians(yaw);p+=np.array([-math.sin(rad)*lat,math.cos(rad)*lat,zoffset])
  return transform(*p,yaw+rel_yaw)
 def wanted(role,t):
  s,l,yaw=role_pose(family,role,t,duration,challenge);return route_transform(s,l,yaw,bbox[role]['origin_z'])
 lib=world.get_blueprint_library()
 roles=['ego','target']+(['occluder'] if family=='occlusion_reappearance' else [])
 cameras={};queues={k:queue.Queue() for k in ('rgb','depth')}
 state={};cam_data={k:{} for k in queues};rows=[];truthrows=[];eventrows=[];frames=[];elapsed=[]
 try:
  settings=world.get_settings();settings.synchronous_mode=True;settings.fixed_delta_seconds=DT;settings.no_rendering_mode=False
  world.apply_settings(settings)
  print("SYNC INIT: fixed timestep configured before actor spawn",flush=True)
  for role in roles:
   if role=='target' and family=='pedestrian_crossing':
    choices=sorted(lib.filter('walker.pedestrian.*'),key=lambda b:b.id);bp=choices[spec['seed']%len(choices)]
   elif role=='occluder':bp=lib.find('vehicle.carlamotors.carlacola')
   else:
    models=['vehicle.tesla.model3','vehicle.audi.tt','vehicle.lincoln.mkz_2020']
    bp=lib.find(models[0 if role=='ego' else spec['seed']%len(models)])
   if bp.has_attribute('role_name'):bp.set_attribute('role_name','phase9_'+role)
   s,l,y=role_pose(family,role,0.,duration,challenge)
   actor=world.try_spawn_actor(bp,route_transform(s,l,y,.3 if 'vehicle' in bp.id else .9))
   assert actor is not None,('spawn failed',role,bp.id);actors[role]=actor
   b=actor.bounding_box
   # Snapshot transforms, rather than commands, are reference labels.
   box_local=carla.Transform(b.location,b.rotation)
   bbox[role]={'bbox':b,'local_matrix':mat(box_local),'extent':loc(b.extent),'origin_z':max(.03,float(b.extent.z-b.location.z)+.03),'type_id':actor.type_id}
   actor.set_simulate_physics(False)
   actor.set_transform(wanted(role,0.))
  for k,q in queues.items():
   bp=lib.find('sensor.camera.'+k)
   for a,v in [('image_size_x',W),('image_size_y',H),('fov',HFOV),('sensor_tick',.1)]:bp.set_attribute(a,str(v))
   cameras[k]=world.spawn_actor(bp,mount,attach_to=actors['ego'],attachment_type=carla.AttachmentType.Rigid)
  for k,q in queues.items():cameras[k].listen(q.put)
  def drain():
   for k,q in queues.items():
    while True:
     try:im=q.get_nowait()
     except queue.Empty:break
     cam_data[k][im.frame]=im
  def save_ready():
   nonlocal cam_data
   for frame in sorted(set(cam_data['rgb'])&set(cam_data['depth'])):
    a=cam_data['rgb'].pop(frame);b=cam_data['depth'].pop(frame)
    if frame not in state:continue
    st=state[frame]
    if st['step']<0 or st['step']>=n:continue
    poseerr=float(np.max(np.abs(mat(a.transform)-mat(b.transform))))
    tserr=max(abs(a.timestamp-st['time']),abs(b.timestamp-st['time']))
    assert tserr<1e-4 and poseerr<1e-4,(family,frame,tserr,poseerr)
    aarr=np.frombuffer(a.raw_data,np.uint8).reshape(H,W,4)
    is_key=(len(rows)%5)==0
    if is_key:
     ap=input_/'rgb_keyframes'/f'{frame:08d}.png';a.save_to_disk(str(ap))
     dp=truth/'depth_keyframes'/f'{frame:08d}.png';b.save_to_disk(str(dp))
    else:
     ap=input_/'rgb_highrate_jpeg'/f'{frame:08d}.jpg'
     Image.fromarray(aarr[:,:,:3][:,:,::-1]).save(ap,quality=75,subsampling=2)
     dp=None
    T=mat(a.transform);expected=st['poses']['ego']@mat(mount)
    mount_error=float(np.max(np.abs(T-expected)))
    assert mount_error<1e-3,(frame,mount_error)
    camera_origin=T[:3,3];target_center=st['box_matrices']['target'][:3,3]
    occluded=False
    if 'occluder' in st['box_matrices']:occluded=seg_hits_bbox(camera_origin,target_center,st['box_matrices']['occluder'],bbox['occluder']['extent'])
    rows.append({'frame':frame,'step':st['step'],'sim_timestamp':st['time'],'rgb_timestamp':a.timestamp,'depth_timestamp':b.timestamp,'timestamp_error_s':tserr,'rgb_depth_pose_error':poseerr,'camera_mount_matrix_error':mount_error,'primary_2hz':int(is_key),'rgb_path':ap.relative_to(out).as_posix(),'depth_path':dp.relative_to(out).as_posix() if dp else '','camera_world_matrix':json.dumps(T.tolist(),separators=(',',':')),'ego_world_matrix':json.dumps(st['poses']['ego'].tolist(),separators=(',',':')),'scripted_actor_point_occlusion_proxy':int(occluded)})
  # 10 warmup frames stabilize camera pipeline before beginning data.
  for step in range(-10,n+10):
   t=max(0.,min(duration-DT,step*DT))
   if step>=0:
    batch=[carla.command.ApplyTransform(actors[r].id,wanted(r,t)) for r in roles]
    results=c.apply_batch_sync(batch,False);assert not any(x.error for x in results),[x.error for x in results]
   before=time.monotonic();frame=world.tick(30);snap=world.get_snapshot();elapsed.append(time.monotonic()-before)
   assert frame==snap.frame
   ps={};boxes={};verts={}
   for role,actor in actors.items():
    a=snap.find(actor.id);assert a,('missing actor',role)
    t0=a.get_transform();ps[role]=mat(t0);boxes[role]=ps[role]@bbox[role]['local_matrix']
    verts[role]=np.array([loc(v) for v in bbox[role]['bbox'].get_world_vertices(t0)])
   state[frame]={'step':step,'time':snap.timestamp.elapsed_seconds,'poses':ps,'box_matrices':boxes}
   if 0<=step<n:
    for role,actor in actors.items():
     p=ps[role];v=verts[role];prev=None
     if step and frames:prev=state[frames[-1]]['poses'][role][:3,3]
     vel=(p[:3,3]-prev)/DT if prev is not None else np.full(3,np.nan)
     lane=map_.get_waypoint(carla.Location(*map(float,p[:3,3])),project_to_road=True,lane_type=carla.LaneType.Driving)
     truthrows.append({'frame':frame,'step':step,'timestamp':snap.timestamp.elapsed_seconds,'role':role,'actor_id':actor.id,'class':actor.type_id,'world_x':p[0,3],'world_y':p[1,3],'world_z':p[2,3],'pose_matrix':json.dumps(p.tolist(),separators=(',',':')),'bbox_matrix':json.dumps(boxes[role].tolist(),separators=(',',':')),'bbox_extent_xyz':json.dumps(bbox[role]['extent'].tolist()),'corners_world':json.dumps(v.tolist(),separators=(',',':')),'pose_fd_vx':vel[0] if prev is not None else '','pose_fd_vy':vel[1] if prev is not None else '','pose_fd_vz':vel[2] if prev is not None else '','nearest_road_id':lane.road_id if lane else '','nearest_lane_id':lane.lane_id if lane else '','nearest_lane_s':lane.s if lane else ''})
    frames.append(frame)
    overlap=overlaps(verts['ego'][:,:2],verts['target'][:,:2])
    eventrows.append({'frame':frame,'step':step,'timestamp':snap.timestamp.elapsed_seconds,'ego_target_footprint_overlap':int(overlap),'actor_center_distance_m':float(np.linalg.norm(boxes['ego'][:2,3]-boxes['target'][:2,3]))})
   drain();save_ready()
   # remove unmatched packets older than retained window
   for k in cam_data:
    for old in [f for f in cam_data[k] if f<frame-30]:cam_data[k].pop(old)
   if (step+1)%100==0 and step>=0:print('  episode',spec['id'],'tick',step+1,'camera pairs',len(rows),flush=True)
  for _ in range(25):drain();save_ready();time.sleep(.03)
  rows.sort(key=lambda x:x['frame'])
  expected=n//2
  assert len(rows)==expected,('camera support',len(rows),expected)
  assert all(b['frame']-a['frame']==2 for a,b in zip(rows,rows[1:])),('cadence loss',spec['id'])
  keyframes=[r for r in rows if r['primary_2hz']]
  assert len(keyframes)==n//10 and all(b['frame']-a['frame']==10 for a,b in zip(keyframes,keyframes[1:]))
  # Event labels derived only after full episode from recorded footprints.
  horizon=60
  for j,e in enumerate(eventrows):e['future_overlap_3s']=int(any(x['ego_target_footprint_overlap'] for x in eventrows[j+1:j+horizon+1])) if j+horizon<len(eventrows) else ''
  write(input_/'sensor_frames.csv',[{k:v for k,v in r.items() if k not in ('depth_path','scripted_actor_point_occlusion_proxy')} for r in rows])
  write(truth/'reference_sensor_index.csv',[{'frame':r['frame'],'depth_path':r['depth_path'],'scripted_actor_point_occlusion_proxy':r['scripted_actor_point_occlusion_proxy']} for r in rows]);write(truth/'actor_states.csv',truthrows);write(truth/'events.csv',eventrows)
  dump(input_/'calibration.json',{'K':K.tolist(),'W':W,'H':H,'hfov':HFOV,'dt':DT,'camera_period_s':.1,'primary_period_s':.5,'camera_mount_carla':mat(mount).tolist(),'coordinate_convention':'CARLA native left-handed x forward y right z up; adapter maps into right-handed DS world + optical','lossless_primary':True,'highrate_jpeg_quality':75,'highrate_chroma_subsampling':'4:2:0'})
  dump(truth/'scenario.json',{**spec,'map':map_.name,'weather':{k:float(getattr(weather,k)) for k in ['cloudiness','precipitation','wetness','sun_altitude_angle','fog_density']},'actor_bboxes':{r:{'type':b['type_id'],'actor_id':actors[r].id,'extent':b['extent'].tolist(),'bbox_local_transform':b['local_matrix'].tolist()} for r,b in bbox.items()},'kinematic_script':True,'velocity_reference':'finite difference of actual CARLA snapshot poses; no true dynamics claims','collision_reference':'time-matched 2D projected cuboid footprint overlap, not physical impact','visibility_reference':'center-line intersection with known occluder cuboid, not exact rendered mask'})
  files=sorted(p for p in out.rglob('*') if p.is_file())
  summary={'spec':spec,'map':map_.name,'status':'PASS','ticks':len(frames),'rgb_frames':len(rows),'primary_rgb_depth_pairs':len(keyframes),'reference_actor_rows':len(truthrows),'footprint_overlap_ticks':sum(e['ego_target_footprint_overlap'] for e in eventrows),'positive_future_overlap_windows':sum(e['future_overlap_3s']==1 for e in eventrows),'occlusion_proxy_rgb_frames':sum(r['scripted_actor_point_occlusion_proxy'] for r in rows),'max_timestamp_error_s':max(r['timestamp_error_s'] for r in rows),'max_pose_error':max(r['rgb_depth_pose_error'] for r in rows),'mean_tick_wall_s':float(np.mean(elapsed)),'bytes':sum(p.stat().st_size for p in files),'sha256':{p.relative_to(out).as_posix():sha(p) for p in files}}
  dump(out/'summary.json',summary)
  print('EPISODE PASS',spec['id'],family,len(rows),'RGB',len(keyframes),'keyframes',summary['footprint_overlap_ticks'],'overlap ticks',summary['occlusion_proxy_rgb_frames'],'occlusion proxy frames',round(summary['bytes']/1e6,2),'MB',flush=True)
  return {k:v for k,v in summary.items() if k!='sha256'}
 finally:
  # Destroy cameras and actors while server healthy; phase-local owned actors only.
  for cam in cameras.values():
   try:cam.stop();cam.destroy()
   except Exception as e:print('camera cleanup',repr(e),flush=True)
  for a in actors.values():
   try:a.destroy()
   except Exception as e:print('actor cleanup',repr(e),flush=True)
  try:world.apply_settings(orig)
  except Exception as e:print('settings cleanup',repr(e),flush=True)
def build_pilot(routes):
 keys=sorted(routes,key=lambda k:len(routes[k]),reverse=True)
 specs=[]
 for i,f in enumerate(FAMILIES):
  key=keys[i%len(keys)]
  specs.append({'id':f'pilot_{i:02d}_{f}','split':'pilot_only','family':f,'challenge':True,'seed':916000+i,'duration_s':10.,'route':list(key),'start_index':15+i*3})
 return specs
def run():
 OUT.mkdir(exist_ok=True,parents=True)
 pilot=OUT/'pilot_retry2';pilot.mkdir(exist_ok=False)
 with socket.socket() as s:s.settimeout(.3);assert s.connect_ex(('127.0.0.1',2000))!=0
 proc=subprocess.Popen([str(ROOT/'CarlaUE4.exe'),'-quality-level=Low','-windowed','-ResX=640','-ResY=360','-nosound','-carla-rpc-port=2000','-fps=20'],cwd=ROOT)
 start=time.monotonic();results=[]
 try:
  c=connect();world=c.get_world();m=world.get_map();assert 'Town01' in m.name
  routes=path_catalog(m);assert len(routes)>=10, len(routes)
  specs=build_pilot(routes)[2:];dump(pilot/'pilot_plan.json',specs)
  for spec in specs:
   results.append(episode(c,world,m,routes,spec,pilot/spec['id']))
   used=sum(x['bytes'] for x in results)
   assert used<CAP and shutil.disk_usage(OUT).free>80*1024**3
   dump(pilot/'progress.json',{'completed':len(results),'planned':len(specs),'bytes':used,'results':results})
  assert 0<results[0]['occlusion_proxy_rgb_frames']<results[0]['rgb_frames'],('no visibility transition',results[0]); summary={'status':'PASS','scope':'3 corrected 10 s engineering pilot episodes, excluded from final split','episodes':len(results),'total_rgb':sum(x['rgb_frames'] for x in results),'total_keyframes':sum(x['primary_rgb_depth_pairs'] for x in results),'total_truth_rows':sum(x['reference_actor_rows'] for x in results),'total_bytes':sum(x['bytes'] for x in results),'projected_120x20s_bytes_from_pilot':sum(x['bytes'] for x in results)*80,'elapsed_wall_s':time.monotonic()-start,'lateral_incursion_not_true_merge':True,'results':results}
  dump(pilot/'summary.json',summary);print('PILOT COMPLETE',json.dumps({k:v for k,v in summary.items() if k!='results'}),flush=True)
 except BaseException as e:
  traceback.print_exc();dump(pilot/'failure.json',{'status':'FAIL','error':repr(e),'completed':len(results),'results':results,'utc':datetime.now(timezone.utc).isoformat()});raise
 finally:subprocess.run(['taskkill','/PID',str(proc.pid),'/T','/F'],capture_output=True,timeout=30)
if __name__=='__main__':run()


