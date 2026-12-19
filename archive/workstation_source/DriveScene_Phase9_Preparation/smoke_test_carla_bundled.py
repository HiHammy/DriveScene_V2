from pathlib import Path
import json,time,subprocess,socket,queue,math,sys,traceback,os
from datetime import datetime,timezone
import carla
home=Path.home()
prep=home/'Downloads/DriveScene_Phase9_Preparation'
install=home/'CARLA_0.9.16'
exe=install/'CarlaUE4.exe'
assert exe.is_file()
manifest_path=prep/'carla_install_manifest.json'
manifest=json.loads(manifest_path.read_text())
server=None; world=None; original=None; actors=[]; camera=None
report={'version_expected':'0.9.16','python':sys.version,'intended_scope':'Installation smoke test only (not Phase 9 evaluation data).'}
try:
    with socket.socket() as s:
        s.settimeout(.5)
        assert s.connect_ex(('127.0.0.1',2000))!=0,'Port 2000 is already occupied; refusing to touch existing simulator.'
    print('Launching explicit Town01, offscreen, DX11, low graphics',flush=True)
    log=prep/'carla_server_smoke.log'
    with log.open('wb') as logfile:
        server=subprocess.Popen([str(exe),'/Game/Carla/Maps/Town01','-carla-server','-quality-level=Low','-RenderOffScreen','-dx11','-ResX=960','-ResY=540','-nosound','-carla-rpc-port=2000'],cwd=install,stdout=logfile,stderr=subprocess.STDOUT)
        client=carla.Client('127.0.0.1',2000)
        client.set_timeout(15.0)
        deadline=time.monotonic()+360
        while True:
            try:
                sv=client.get_server_version(); print('RPC server response:',sv,flush=True)
                world=client.get_world()
                break
            except RuntimeError as e:
                if time.monotonic()>deadline:raise RuntimeError(f'Server startup timed out: {e}') from e
                if server.poll() not in (None,0):raise RuntimeError(f'CARLA process exit code {server.returncode}.')
                print('Waiting for simulator to initialize...',flush=True); time.sleep(5)
        client.set_timeout(30)
        cv=client.get_client_version()
        report.update({'server_version':sv,'client_version':cv,'map':world.get_map().name,'available_maps':client.get_available_maps()})
        assert sv==cv,(sv,cv)
        print('Server and client matched:',sv,'map:',report['map'],flush=True)
        original=world.get_settings()
        settings=world.get_settings()
        settings.synchronous_mode=True
        settings.fixed_delta_seconds=.05
        world.apply_settings(settings)
        bp=world.get_blueprint_library()
        ego_bp=bp.find('vehicle.tesla.model3')
        for sp in world.get_map().get_spawn_points()[:30]:
            ego=world.try_spawn_actor(ego_bp,sp)
            if ego is not None:break
        else:raise RuntimeError('No valid ego spawn point')
        actors.append(ego)
        cam_bp=bp.find('sensor.camera.rgb')
        cam_bp.set_attribute('image_size_x','640')
        cam_bp.set_attribute('image_size_y','360')
        cam_bp.set_attribute('fov','90')
        cam_bp.set_attribute('sensor_tick','0.0')
        camera=world.spawn_actor(cam_bp,carla.Transform(carla.Location(x=1.5,z=2.0)),attach_to=ego)
        actors.append(camera)
        q=queue.Queue()
        camera.listen(q.put)
        snapshots={}; matched=[]; times=[]
        for _ in range(15):
            t=time.monotonic()
            frame=world.tick(30.0)
            snap=world.get_snapshot()
            assert snap.frame==frame
            snapshots[frame]=snap.timestamp.elapsed_seconds
            times.append(time.monotonic()-t)
            while not q.empty():
                image=q.get_nowait()
                if image.frame in snapshots:
                    dt=abs(image.timestamp-snapshots[image.frame])
                    assert dt<1e-4,(image.frame,dt)
                    matched.append((image,dt))
        end=time.monotonic()+10
        while len(matched)<3 and time.monotonic()<end:
            try: img=q.get(timeout=1)
            except queue.Empty:continue
            if img.frame in snapshots:
                dt=abs(img.timestamp-snapshots[img.frame])
                assert dt<1e-4
                matched.append((img,dt))
        assert len(matched)>=3, f'Only {len(matched)} frame matches.'
        matched[-1][0].save_to_disk(str(prep/'carla_install_smoke_rgb.png'))
        report.update({'ticks':len(snapshots),'matched_rgb_frames':len(matched),'fixed_delta_seconds':.05,'max_rgb_snapshot_timestamp_difference_seconds':max(x[1] for x in matched),'camera_resolution':[640,360],'average_tick_wall_seconds':sum(times)/len(times),'sample_rgb':'carla_install_smoke_rgb.png','status':'PASS','actual_ego_pose_sample':str(ego.get_transform())})
        print('RGB sensor + synchronous snapshot smoke test passed:',len(matched),'matched frames',flush=True)
except BaseException as e:
    report['status']='FAIL'; report['error']=repr(e)
    traceback.print_exc()
finally:
    cleanup=[]
    if camera is not None:
        try:camera.stop()
        except Exception as e:cleanup.append(repr(e))
    for a in reversed(actors):
        try:a.destroy()
        except Exception as e:cleanup.append(repr(e))
    if original is not None and world is not None:
        try:world.apply_settings(original)
        except Exception as e:cleanup.append(repr(e))
    if server is not None:
        try:
            subprocess.run(['taskkill','/PID',str(server.pid),'/T','/F'],capture_output=True,text=True,timeout=30)
        except Exception as e:cleanup.append(repr(e))
    report['cleanup_errors']=cleanup
    report['utc_completed']=datetime.now(timezone.utc).isoformat()
    (prep/'carla_install_smoke_report.json').write_text(json.dumps(report,indent=2))
    manifest['smoke_test_status']=report.get('status','FAIL')
    manifest['smoke_test_report_file']='carla_install_smoke_report.json'
    manifest_path.write_text(json.dumps(manifest,indent=2))
    print(json.dumps(report,indent=2),flush=True)
if report['status']!='PASS':sys.exit(1)


