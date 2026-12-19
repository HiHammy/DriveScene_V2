import carla, json, pathlib, math
import sys; sys.path.insert(0,str(pathlib.Path(__file__).parent))
from phase9_B_pilot import path_catalog
base=pathlib.Path(r"C:\Users\Michael\CARLA_0.9.16\CarlaUE4\Content\Carla\Maps\OpenDrive")
out={}
for town in ('Town04_Opt','Town05_Opt','Town03_Opt'):
 m=carla.Map(town,(base/(town+'.xodr')).read_text())
 routes=path_catalog(m); good=[]
 for key,r in routes.items():
  if len(r)<150:continue
  for side in ('left','right'):
   a=[]
   for p in r:
    q=getattr(p,'get_'+side+'_lane')()
    ok=q is not None and q.lane_type==carla.LaneType.Driving and q.road_id==p.road_id and q.lane_id*p.lane_id>0 and abs((q.transform.rotation.yaw-p.transform.rotation.yaw+180)%360-180)<5
    if not ok:break
    v=q.transform.location-p.transform.location; yaw=math.radians(p.transform.rotation.yaw); a.append(-math.sin(yaw)*v.x+math.cos(yaw)*v.y)
   if len(a)==len(r) and max(a)-min(a)<.5:good.append(dict(route=key,length=len(r),side=side,neighbor_offset_m=sum(a)/len(a),neighbor_id=q.lane_id))
 out[town]=dict(straight_routes=len(routes),adjacent_routes=len(good),candidates=sorted(good,key=lambda x:-x['length'])[:30])
 print(town,len(routes),len(good),out[town]['candidates'][:3],flush=True)
pathlib.Path(__file__).with_suffix('.json').write_text(json.dumps(out,indent=2))

