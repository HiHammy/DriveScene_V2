import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from phase9_X_capture import *
specs=plan()
base=ROOT/'CarlaUE4'/'Content'/'Carla'/'Maps'/'OpenDrive'
catalog={town:b.path_catalog(carla.Map(town,(base/(town+'.xodr')).read_text())) for town in {s['map'] for s in specs}}
for s in specs:
 if s['family'] in ('merge_cut_in','occlusion_reappearance'):
  rr=catalog[s['map']][tuple(s['route'])]
  for wp in rr[s['start_index']:s['start_index']+120]:
   q=wp.get_left_lane()
   assert q and q.lane_id==s['adjacent_lane_id'] and q.lane_type==carla.LaneType.Driving and abs((q.transform.rotation.yaw-wp.transform.rotation.yaw+180)%360-180)<5,s['id']
print('OFFLINE ROUTE QA PASS',len(specs))
