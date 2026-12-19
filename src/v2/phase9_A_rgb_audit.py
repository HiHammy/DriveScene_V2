"""9A native server and single-camera synchronous capture validation.
Uses fresh SDK connection only after raw version RPC confirms readiness.
Creates only short development smoke material, not scientific evaluation dataset.
"""
from pathlib import Path
import sys,time,queue,json,csv,math,hashlib,traceback,socket,subprocess
from datetime import datetime,timezone
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P))
import carla,numpy as np
from phase9_carla_geometry import *
O=P/'phase9_A_rgb_audit';O.mkdir(exist_ok=False);(O/'rgb').mkdir()
root=Path.home()/'CARLA_0.9.16'
summary={'scope':'Live 9A static development smoke only; no 9B or 9G evaluation data','status':'FAIL'}
server=None;world=None;original=None;ego=None;camera=None
def mat(t):return np.asarray(t.get_matrix(),dtype=np.float64)
def raw_version():
    with socket.create_connection(('127.0.0.1',2000),timeout=2) as s:
        s.settimeout(3);s.sendall(bytes.fromhex('940001a776657273696f6e9191c2'))
        data=s.recv(4096)
        return b'0.9.16' in data
try:
    with socket.socket() as s:
        s.settimeout(.3);assert s.connect_ex(('127.0.0.1',2000))!=0,'Existing server not ours'
    log=O/'server_stdout.log'
    with log.open('wb') as f:
        server=subprocess.Popen([str(root/'CarlaUE4.exe'),'-quality-level=Low','-windowed','-ResX=640','-ResY=360','-nosound','-carla-rpc-port=2000','-fps=20'],cwd=root,stdout=f,stderr=subprocess.STDOUT)
        print('Launched native Windows CARLA, waiting for version RPC.',flush=True)
        deadline=time.monotonic()+300
        c=None
        while time.monotonic()<deadline:
            try:
                if raw_version():
                    fresh=carla.Client('127.0.0.1',2000,2);fresh.set_timeout(8)
                    if fresh.get_server_version()==fresh.get_client_version()=='0.9.16':
                        c=fresh;break
            except Exception:pass
            time.sleep(4)
        assert c is not None,'Fresh bundled client failed to connect'
        c.set_timeout(45);world=c.get_world();map_=world.get_map()
        print('Fresh handshake passed. Map:',map_.name,flush=True)
        summary.update(version_server=c.get_server_version(),version_client=c.get_client_version(),map=map_.name,available_maps=c.get_available_maps(),launch_command=server.args)
        assert 'Town01' in map_.name,('Expected smaller default map',map_.name)
        original=world.get_settings()
        bp=world.get_blueprint_library().find('vehicle.tesla.model3')
        for sp in map_.get_spawn_points()[:20]:
            ego=world.try_spawn_actor(bp,sp)
            if ego is not None:break
        assert ego is not None
        ego.apply_control(carla.VehicleControl(throttle=0,brake=1,hand_brake=True))
        mount=carla.Transform(carla.Location(x=1.5,z=1.7))
        b=world.get_blueprint_library().find('sensor.camera.rgb')
        for k,v in [('image_size_x','640'),('image_size_y','360'),('fov','90'),('sensor_tick','0.1')]:b.set_attribute(k,v)
        camera=world.spawn_actor(b,mount,attach_to=ego,attachment_type=carla.AttachmentType.Rigid)
        settings=world.get_settings();settings.synchronous_mode=True;settings.fixed_delta_seconds=.05;settings.no_rendering_mode=False
        world.apply_settings(settings)
        q=queue.Queue();camera.listen(q.put)
        print('RGB camera attached; synchronous step and capture beginning.',flush=True)
        state={};images={};elapsed=[]
        def drain():
            while True:
                try:im=q.get_nowait()
                except queue.Empty:return
                images[im.frame]=im
        for j in range(50):
            t=time.monotonic();frame=world.tick(30);snap=world.get_snapshot();elapsed.append(time.monotonic()-t)
            assert snap.frame==frame
            actor=snap.find(ego.id);assert actor
            state[frame]=(snap.timestamp.elapsed_seconds,mat(actor.get_transform()))
            drain()
            if (j+1)%10==0:print('Ticks',j+1,'RGB packets',len(images),flush=True)
        for i in range(15):drain();time.sleep(.1)
        frames=sorted(state);eligible=set(frames[4:44]);match=sorted(eligible&set(images))
        assert len(match)>=19,(len(match),20)
        assert all(y-x==2 for x,y in zip(match,match[1:])),match
        K=calibration_matrix(640,360,90);rows=[]
        for frame in match:
            im=images[frame];ts,E0=state[frame];C0=mat(im.transform)
            C=ds_world_from_optical(C0);E=ds_world_from_ego(E0);cal=ds_ego_from_optical(E0,C0)
            p=np.array([[1.0,0.,12.],[0.,1.,12.],[-1.,0.,12.]])
            worldpoints=apply(C,p);opt=apply(np.linalg.inv(C),worldpoints)
            uv,valid=project(opt,K);assert valid.all()
            error=np.max(np.abs(backproject(uv,opt[:,2],K)-p))
            rows.append(dict(frame=frame,timestamp=ts,camera_timestamp=im.timestamp,timestamp_abs_error_s=abs(ts-im.timestamp),mount_matrix_max_error=float(np.max(np.abs(C0-E0@mat(mount)))),chain_max_error=float(np.max(np.abs(E@cal-C))),backprojection_max_error_m=float(error)))
            im.save_to_disk(str(O/'rgb'/f'{frame:06d}.png'))
        with (O/'rgb_sync.csv').open('w',newline='') as f:
            wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)
        np.savez_compressed(O/'calibration.npz',K=K,frames=match,timestamps=[state[f][0] for f in match],carla_world_from_ego=np.stack([state[f][1] for f in match]),carla_world_from_camera=np.stack([mat(images[f].transform) for f in match]),camera_mount=mat(mount))
        gates={'frame_pair_count':len(match)>=19,'cadence_10hz':all(y-x==2 for x,y in zip(match,match[1:])),'snapshot_sensor_timestamp':max(r['timestamp_abs_error_s'] for r in rows)<1e-4,'camera_ego_extrinsic':max(r['mount_matrix_max_error'] for r in rows)<2e-4,'transform_chain':max(r['chain_max_error'] for r in rows)<1e-9,'projection_backprojection':max(r['backprojection_max_error_m'] for r in rows)<1e-9}
        summary.update(pair_count=len(match),ticks=len(state),received_rgb=len(images),simulation_step_s=.05,camera_period_s=.1,image_size=[640,360],hfov_deg=90,K=K.tolist(),gates=gates,max_timestamp_error_s=max(r['timestamp_abs_error_s'] for r in rows),max_mount_error=max(r['mount_matrix_max_error'] for r in rows),mean_tick_wall_s=float(np.mean(elapsed)),sim_seconds_per_wall_second=float(.05/np.mean(elapsed)))
        assert all(gates.values()),gates
        summary['status']='PASS'
except BaseException as e:
    summary['error']=repr(e);traceback.print_exc()
finally:
    summary['utc_completed']=datetime.now(timezone.utc).isoformat()
    summary['sha256']={str(f.relative_to(O)).replace('\\','/'):hashlib.sha256(f.read_bytes()).hexdigest() for f in O.rglob('*') if f.is_file()}
    (O/'summary.json').write_text(json.dumps(summary,indent=2))
    print(json.dumps({k:v for k,v in summary.items() if k not in ('sha256','available_maps')},indent=2),flush=True)
    cleanup=[]
    if server is not None:
        try:subprocess.run(['taskkill','/PID',str(server.pid),'/T','/F'],capture_output=True,timeout=30)
        except Exception as e:cleanup.append(repr(e))
    summary['server_cleanup_errors']=cleanup
    (O/'summary.json').write_text(json.dumps(summary,indent=2))
if summary['status']!='PASS':sys.exit(1)
