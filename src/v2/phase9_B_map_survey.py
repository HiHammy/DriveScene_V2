from pathlib import Path
import time,socket,subprocess,json,sys,math,collections
import carla
P=Path(__file__).resolve().parent
R=Path.home()/'CARLA_0.9.16'
def ready():
 with socket.create_connection(('127.0.0.1',2000),timeout=2) as s:
  s.settimeout(3);s.sendall(bytes.fromhex('940001a776657273696f6e9191c2'));return b'0.9.16' in s.recv(4096)
with socket.socket() as s:s.settimeout(.2);assert s.connect_ex(('127.0.0.1',2000))!=0
proc=subprocess.Popen([str(R/'CarlaUE4.exe'),'-quality-level=Low','-windowed','-ResX=640','-ResY=360','-nosound','-carla-rpc-port=2000','-fps=20'],cwd=R)
try:
 end=time.monotonic()+240;c=None
 while time.monotonic()<end:
  try:
   if ready():
    c=carla.Client('127.0.0.1',2000,2);c.set_timeout(8)
    if c.get_server_version()==c.get_client_version()=='0.9.16':break
  except Exception:pass
  time.sleep(3)
 assert c is not None;c.set_timeout(30);w=c.get_world();m=w.get_map()
 groups=collections.defaultdict(list)
 for q in m.generate_waypoints(1.0):
  if q.lane_type==carla.LaneType.Driving and not q.is_junction:groups[(q.road_id,q.section_id,q.lane_id)].append(q)
 routes=[]
 for (rid,sec,lid),points in groups.items():
  if len(points)<65:continue
  points.sort(key=lambda q:q.s,reverse=lid>0)
  xyz=[[q.transform.location.x,q.transform.location.y,q.transform.location.z] for q in points]
  yaw=[q.transform.rotation.yaw for q in points]
  adj=[]
  for q in points:
   valid=[]
   for side,other in [('left',q.get_left_lane()),('right',q.get_right_lane())]:
    if other is not None and other.lane_type==carla.LaneType.Driving and other.lane_id*q.lane_id>0:valid.append(side)
   adj.append(valid)
  angle_span=max(abs((v-yaw[0]+180)%360-180) for v in yaw)
  if angle_span<=15:
   x={'road_id':rid,'section_id':sec,'lane_id':lid,'count':len(points),'yaw_span_deg':angle_span,'first_s':points[0].s,'last_s':points[-1].s,'first_xyz':xyz[0],'same_direction_adjacent_count':sum(bool(x) for x in adj),'first_yaw':yaw[0]}
   routes.append(x)
 print('Map',m.name,'waypoint groups',len(groups),'straight route candidates',len(routes),flush=True)
 for x in sorted(routes,key=lambda x:x['count'],reverse=True)[:35]:print(x,flush=True)
 (P/'phase9_B_map_survey.json').write_text(json.dumps({'map':m.name,'routes':routes},indent=2))
finally:subprocess.run(['taskkill','/PID',str(proc.pid),'/T','/F'],capture_output=True)
