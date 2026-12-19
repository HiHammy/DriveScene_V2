"""9A paired live RGB + simulator-depth reference audit; development smoke only."""
from pathlib import Path
import sys,time,queue,json,csv,hashlib,traceback,socket,subprocess
from datetime import datetime,timezone
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P))
import carla,numpy as np
from phase9_carla_geometry import *
W,H=1600,900; DT=.05; CAM_DT=.1
O=P/'phase9_A_dual_audit';O.mkdir(exist_ok=False)
for k in ('rgb','depth'):(O/k).mkdir()
R=Path.home()/'CARLA_0.9.16'
summary={'scope':'9A actual rendered simulator RGB and reference depth, no inference or evaluation','status':'FAIL'}
server=None
def mat(t):return np.asarray(t.get_matrix(),dtype=np.float64)
def ready():
    with socket.create_connection(('127.0.0.1',2000),timeout=2) as s:
        s.settimeout(3);s.sendall(bytes.fromhex('940001a776657273696f6e9191c2'))
        return b'0.9.16' in s.recv(4096)
try:
    with socket.socket() as s:
        s.settimeout(.3);assert s.connect_ex(('127.0.0.1',2000))!=0,'existing server'
    with (O/'server_stdout.log').open('wb') as f:
        server=subprocess.Popen([str(R/'CarlaUE4.exe'),'-quality-level=Low','-windowed','-ResX=640','-ResY=360','-nosound','-carla-rpc-port=2000','-fps=20'],cwd=R,stdout=f,stderr=subprocess.STDOUT)
        print('Starting Town01_Opt with paired full-resolution cameras',flush=True)
        deadline=time.monotonic()+300;c=None
        while time.monotonic()<deadline:
            try:
                if ready():
                    fresh=carla.Client('127.0.0.1',2000,2);fresh.set_timeout(8)
                    if fresh.get_server_version()==fresh.get_client_version()=='0.9.16':c=fresh;break
            except Exception:pass
            time.sleep(4)
        assert c is not None,'handshake failure'
        c.set_timeout(45);world=c.get_world();map_=world.get_map();assert 'Town01' in map_.name
        summary.update(map=map_.name,server_version=c.get_server_version(),client_version=c.get_client_version(),image_size=[W,H],simulation_step_s=DT,camera_period_s=CAM_DT)
        lib=world.get_blueprint_library();ego=None
        for p in map_.get_spawn_points()[:20]:
            ego=world.try_spawn_actor(lib.find('vehicle.tesla.model3'),p)
            if ego:break
        assert ego
        ego.apply_control(carla.VehicleControl(brake=1,hand_brake=True))
        mount=carla.Transform(carla.Location(x=1.5,z=1.7))
        cameras={};queues={k:queue.Queue() for k in ('rgb','depth')}
        for k,q in queues.items():
            bp=lib.find('sensor.camera.'+k)
            for name,val in [('image_size_x',W),('image_size_y',H),('fov',90),('sensor_tick',CAM_DT)]:bp.set_attribute(name,str(val))
            cameras[k]=world.spawn_actor(bp,mount,attach_to=ego,attachment_type=carla.AttachmentType.Rigid)
        settings=world.get_settings();settings.synchronous_mode=True;settings.fixed_delta_seconds=DT;settings.no_rendering_mode=False
        world.apply_settings(settings)
        for k,cam in cameras.items():cam.listen(queues[k].put)
        state={};images={k:{} for k in queues};elapsed=[]
        def drain():
            for k,q in queues.items():
                while True:
                    try:im=q.get_nowait()
                    except queue.Empty:break
                    images[k][im.frame]=im
        for j in range(50):
            start=time.monotonic();frame=world.tick(30);snap=world.get_snapshot();elapsed.append(time.monotonic()-start)
            assert snap.frame==frame
            ego_snap=snap.find(ego.id);assert ego_snap
            state[frame]=(snap.timestamp.elapsed_seconds,mat(ego_snap.get_transform()))
            drain()
            if (j+1)%10==0:print('Ticks',j+1,'RGB',len(images['rgb']),'depth',len(images['depth']),flush=True)
        for _ in range(20):drain();time.sleep(.1)
        frames=sorted(state);eligible=set(frames[4:44]);matches=sorted(eligible&set(images['rgb'])&set(images['depth']))
        assert len(matches)>=19,(len(matches),20)
        K=calibration_matrix(W,H,90);rows=[]
        for frame in matches:
            a,b=images['rgb'][frame],images['depth'][frame];ts,E=state[frame];A=mat(a.transform);B=mat(b.transform)
            assert (a.width,a.height,b.width,b.height)==(W,H,W,H)
            data=np.frombuffer(b.raw_data,dtype=np.uint8).reshape(H,W,4).astype(np.uint32)
            z=1000.*(data[:,:,2]+256*data[:,:,1]+65536*data[:,:,0])/(256**3-1)
            assert np.isfinite(z).all() and z.min()>=0 and z.max()<=1000.
            lum=np.frombuffer(a.raw_data,dtype=np.uint8).reshape(H,W,4)[:,:,:3]
            rows.append(dict(frame=frame,sim_timestamp=ts,rgb_timestamp=a.timestamp,depth_timestamp=b.timestamp,timestamp_abs_error_s=max(abs(a.timestamp-ts),abs(b.timestamp-ts)),rgb_depth_pose_error=float(np.max(np.abs(A-B))),rgb_ego_mount_error=float(np.max(np.abs(A-E@mat(mount)))),depth_median_m=float(np.median(z)),depth_min_m=float(z.min()),depth_max_m=float(z.max()),depth_nonfar_fraction=float((z<999.9).mean()),rgb_std=float(lum.std())))
            a.save_to_disk(str(O/'rgb'/f'{frame:06d}.png'));b.save_to_disk(str(O/'depth'/f'{frame:06d}.png'))
        with (O/'paired_sync.csv').open('w',newline='') as f:
            wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)
        np.savez_compressed(O/'paired_calibration.npz',K=K,frame=matches,timestamp=[state[f][0] for f in matches],carla_world_from_ego=np.stack([state[f][1] for f in matches]),carla_world_from_rgb=np.stack([mat(images['rgb'][f].transform) for f in matches]),carla_world_from_depth=np.stack([mat(images['depth'][f].transform) for f in matches]))
        gates={'pair_count':len(rows)>=19,'camera_frame_cadence':all(y-x==2 for x,y in zip(matches,matches[1:])),'sensor_timestamp_alignment':max(r['timestamp_abs_error_s'] for r in rows)<1e-4,'rgb_depth_pose_alignment':max(r['rgb_depth_pose_error'] for r in rows)<1e-4,'camera_ego_mount_alignment':max(r['rgb_ego_mount_error'] for r in rows)<2e-4,'depth_nontrivial':min(r['depth_nonfar_fraction'] for r in rows)>.05,'rgb_nontrivial':min(r['rgb_std'] for r in rows)>5}
        summary.update({'pair_count':len(rows),'ticks':len(state),'received_rgb':len(images['rgb']),'received_depth':len(images['depth']),'K':K.tolist(),'max_timestamp_error_s':max(r['timestamp_abs_error_s'] for r in rows),'max_rgb_depth_pose_error':max(r['rgb_depth_pose_error'] for r in rows),'max_camera_mount_error':max(r['rgb_ego_mount_error'] for r in rows),'median_depth_m':float(np.median([r['depth_median_m'] for r in rows])),'min_nonfar_fraction':min(r['depth_nonfar_fraction'] for r in rows),'mean_tick_wall_s':float(np.mean(elapsed)),'gates':gates,'depth_note':'Decoded simulator depth is an evaluator reference, not available to DriveScene inference. No calibrated real-world sensor claim.'})
        assert all(gates.values()),gates
        summary['status']='PASS'
except BaseException as e:
    summary['error']=repr(e);traceback.print_exc()
finally:
    summary['utc_completed']=datetime.now(timezone.utc).isoformat()
    summary['sha256']={str(f.relative_to(O)).replace('\\','/'):hashlib.sha256(f.read_bytes()).hexdigest() for f in O.rglob('*') if f.is_file()}
    (O/'summary.json').write_text(json.dumps(summary,indent=2))
    print(json.dumps({k:v for k,v in summary.items() if k!='sha256'},indent=2),flush=True)
    if server is not None:
        try:subprocess.run(['taskkill','/PID',str(server.pid),'/T','/F'],capture_output=True,timeout=30)
        except Exception as e:print('cleanup error',e,flush=True)
if summary['status']!='PASS':sys.exit(1)
