import sys,pathlib,json,time,subprocess,socket,traceback,shutil,math
sys.path.insert(0,str(pathlib.Path(__file__).parent))
import phase9_B_pilot_retry2 as b
OUT=b.OUT/'merge_control_retry'
OUT.mkdir(parents=True,exist_ok=False)
config=b.ROOT/'CarlaUE4'/'Config'/'DefaultEngine.ini'
original=config.read_bytes()
assert b'Town01_Opt.Town01_Opt' in original
survey=json.loads(pathlib.Path(__file__).with_name('phase9_B_multilane_survey.json').read_text())['Town04_Opt']
specs=[]
for i,challenge in enumerate((True,False)):
 row=[x for x in survey['candidates'] if x['route']==[40,0,-3] and x['side']=='left'][0]
 specs.append(dict(id=f'merge_{i:02d}',split='pilot_only',family='merge_cut_in',challenge=challenge,seed=916101,duration_s=10.,route=row['route'],start_index=20+i*15,adjacent_lane_offset_m=row['neighbor_offset_m'],adjacent_lane_id=row['neighbor_id']))
b.dump(OUT/'plan.json',specs)
original_pose=b.role_pose
def merge_pose(f,role,t,duration,challenge):
 if f!='merge_cut_in': return original_pose(f,role,t,duration,challenge)
 if role=='ego':return 4.*t,0.,0.
 u=max(0.,min(1.,(t-3.0)/3.0)); smooth=u*u*(3-2*u)
 # Target enters ego lane from same-direction neighboring lane; control stays adjacent.
 return 14.+2.8*t,offset*(1-smooth if challenge else 1.),0.
b.role_pose=merge_pose
results=[]
try:
 config.write_bytes(original.replace(b'Town01_Opt.Town01_Opt',b'Town04_Opt.Town04_Opt'))
 for spec in specs[1:]:
  with socket.socket() as s:s.settimeout(.3);assert s.connect_ex(('127.0.0.1',2000))!=0
  offset=spec['adjacent_lane_offset_m']
  proc=subprocess.Popen([str(b.ROOT/'CarlaUE4.exe'),'-quality-level=Low','-windowed','-ResX=640','-ResY=360','-nosound','-carla-rpc-port=2000','-fps=20'],cwd=b.ROOT)
  try:
   c=b.connect();w=c.get_world();m=w.get_map();assert 'Town04' in m.name,m.name
   routes=b.path_catalog(m);r=routes[tuple(spec['route'])]
   for wp in r[spec['start_index']:spec['start_index']+70]:
    q=wp.get_left_lane()
    assert q and q.lane_id==spec['adjacent_lane_id'] and q.lane_type==b.carla.LaneType.Driving and abs((q.transform.rotation.yaw-wp.transform.rotation.yaw+180)%360-180)<5
   result=b.episode(c,w,m,routes,spec,OUT/spec['id']);results.append(result)
   assert (result['footprint_overlap_ticks']>0)==spec['challenge'],result
   b.dump(OUT/'progress.json',{'results':results})
  finally:
   subprocess.run(['taskkill','/PID',str(proc.pid),'/T','/F'],capture_output=True,timeout=30)
   time.sleep(3)
 b.dump(OUT/'summary.json',{'status':'PASS','results':results,'scope':'same-direction lane cut-in vs matched hold-lane pilot; geometry, not physical collision'})
except BaseException as e:
 traceback.print_exc();b.dump(OUT/'failure.json',{'error':repr(e),'results':results});raise
finally:config.write_bytes(original)

