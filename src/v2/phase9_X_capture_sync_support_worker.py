import sys,pathlib,json,math,csv
sys.path.insert(0,str(pathlib.Path(__file__).parent))
import phase9_X_capture_sync_support_base as b
spec=json.loads(pathlib.Path(sys.argv[1]).read_text())
out=pathlib.Path(sys.argv[2])
v=spec['ego_speed_mps'];onset=spec['incursion_onset_s']
def smooth(t,at,d):
 u=max(0.,min(1.,(t-at)/d));return u*u*(3-2*u)
def role_pose(f,role,t,duration,challenge):
 if role=='ego':return v*t,0.,0.
 if f=='lead_braking':
  leadv=v-.8; start=spec['brake_start_s'];a=1.5
  u=max(0.,min(t-start,leadv/a))
  ds=leadv*min(t,start)+leadv*u-.5*a*u*u if challenge else (v+.25)*t
  return spec['lead_gap_m']+ds,0.,0.
 if f=='pedestrian_crossing':
  x=spec['crossing_x_m'];cross_start=x/v-3.2+(0. if challenge else 4.)
  return x,4.8-min(9.6,max(0.,t-cross_start)*1.5),-90.
 if f=='occlusion_reappearance':
  if role=='occluder':return spec['occluder_gap_m']+v*t,0.,0.
  return spec['target_gap_m']+v*t,spec['adjacent_lane_offset_m']*(smooth(t,onset,2.7) if challenge else 1.),0.
 if f=='merge_cut_in':
  return 14.+(v-1.2)*t,spec['adjacent_lane_offset_m']*(1-smooth(t,onset,3.) if challenge else 1.),0.
 if f=='weather':return spec['target_gap_m']+v*t,0.,0.
 raise ValueError(f)
b.role_pose=role_pose
c=b.connect();w=c.get_world();m=w.get_map();assert spec['map'] in m.name,m.name
routes=b.path_catalog(m);r=routes[tuple(spec['route'])]
if spec['family'] in ('merge_cut_in','occlusion_reappearance'):
 for wp in r[spec['start_index']:spec['start_index']+120]:
  q=wp.get_left_lane();assert q and q.lane_id==spec['adjacent_lane_id'] and q.lane_type==b.carla.LaneType.Driving and abs((q.transform.rotation.yaw-wp.transform.rotation.yaw+180)%360-180)<5
result=b.episode(c,w,m,routes,spec,out)
f=spec['family'];positive=result['footprint_overlap_ticks']>0
supported=True
if f in ('lead_braking','pedestrian_crossing','merge_cut_in'):supported=positive==spec['challenge']
if f=='occlusion_reappearance':
 n=result['occlusion_proxy_rgb_frames'];supported=(0<n<result['rgb_frames']) if spec['challenge'] else n==0
if f=='weather':supported=not positive
b.dump(out/'reference_gate.json',{'status':'PASS','raw_result':result,'event_supported':bool(supported),'scope':'Sensor integrity only; event support evaluated separately. No learned inference or exclusion.'})
