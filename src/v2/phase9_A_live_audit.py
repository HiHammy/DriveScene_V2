"""Phase 9A live CARLA camera, timing and coordinate integration audit.
Static development smoke scene, never included in 9B/9G evaluation.
Requires a ready, owned CARLA 0.9.16 local server.
"""
from pathlib import Path
import sys,time,queue,json,csv,math,hashlib,traceback
from datetime import datetime,timezone
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
import carla,numpy as np
from phase9_carla_geometry import *
O=P/'phase9_A_live_audit'
O.mkdir(exist_ok=False)
(O/'rgb').mkdir();(O/'depth').mkdir()
actors=[];sensors=[];world=None;original=None
summary={'scope':'9A live synthetic development-only smoke, no DriveScene inference, no heldout or scientific transfer performance claim','seed':9137,'status':'FAIL'}
rgbq=queue.Queue();depthq=queue.Queue()
def mat(t):return np.asarray(t.get_matrix(),dtype=np.float64)
def loc(v):return np.array([v.x,v.y,v.z])
def rounded(a):return np.asarray(a).tolist()
try:
    client=carla.Client('127.0.0.1',2000,1);client.set_timeout(30)
    cv=client.get_client_version();sv=client.get_server_version()
    assert cv==sv=='0.9.16',(cv,sv)
    world=client.get_world();map_=world.get_map()
    print('Connected:',cv,sv,map_.name,flush=True)
    summary.update(client_version=cv,server_version=sv,loaded_map=map_.name,available_maps=client.get_available_maps())
    original=world.get_settings()
    settings=world.get_settings();settings.synchronous_mode=True;settings.fixed_delta_seconds=.05;settings.no_rendering_mode=False
    world.apply_settings(settings)
    w=800;h=450;fov=90.;dt=.05;sensor_dt=.1
    lib=world.get_blueprint_library()
    ego_bp=lib.find('vehicle.tesla.model3')
    ego=None;target=None
    for sp in map_.get_spawn_points()[:50]:
        wp=map_.get_waypoint(sp.location)
        wpnext=wp.next(15.0)
        if not wpnext:continue
        near=wpnext[0].transform
        ahead=carla.Transform(near.location+carla.Location(z=.4),near.rotation)
        ego=world.try_spawn_actor(ego_bp,sp)
        if ego is None:continue
        target=world.try_spawn_actor(ego_bp,ahead)
        if target is not None:
            actors.extend([ego,target]);break
        ego.destroy();ego=None
    assert ego is not None and target is not None,'could not spawn paired vehicles'
    ego.set_simulate_physics(False);target.set_simulate_physics(False)
    cam_pose=carla.Transform(carla.Location(x=1.5,z=1.7),carla.Rotation(pitch=0.0))
    for kind,q in [('rgb',rgbq),('depth',depthq)]:
        bp=lib.find('sensor.camera.'+kind)
        for key,value in [('image_size_x',w),('image_size_y',h),('fov',fov),('sensor_tick',sensor_dt)]:bp.set_attribute(key,str(value))
        camera=world.spawn_actor(bp,cam_pose,attach_to=ego)
        actors.append(camera);sensors.append(camera);camera.listen(q.put)
    print('Paired RGB and depth sensors attached; ticking at 20 Hz simulation clock.',flush=True)
    K=calibration_matrix(w,h,fov)
    state={};rgb={};dep={};duration=[];n=80
    def drain(q,d):
        while True:
            try:im=q.get_nowait()
            except queue.Empty:return
            assert im.frame not in d,('duplicate',im.frame)
            d[im.frame]=im
    for j in range(n+10):
        t=time.monotonic();frame=world.tick(30);snapshot=world.get_snapshot()
        assert frame==snapshot.frame
        eg=snapshot.find(ego.id);tg=snapshot.find(target.id)
        assert eg and tg
        et=eg.get_transform();tt=tg.get_transform()
        state[frame]={'timestamp':snapshot.timestamp.elapsed_seconds,'ego':mat(et),'target':mat(tt),'target_bbox_world':np.array([loc(v) for v in target.bounding_box.get_world_vertices(tt)]),'target_velocity':loc(tg.get_velocity()),'ego_velocity':loc(eg.get_velocity())}
        duration.append(time.monotonic()-t)
        drain(rgbq,rgb);drain(depthq,dep)
        if (j+1)%20==0:print('Ticks',j+1,'RGB',len(rgb),'depth',len(dep),flush=True)
    end=time.monotonic()+6
    while time.monotonic()<end:
        drain(rgbq,rgb);drain(depthq,dep)
        if len(set(rgb)&set(dep)&set(state))>=n//2:break
        time.sleep(.1)
    # Exclude initial 4 ticks for startup and final 6 flush ticks from analysis.
    keys=sorted(state);eligible=set(keys[4:n])
    paired=sorted(set(rgb)&set(dep)&eligible)
    expected=len(eligible)//2
    assert len(paired)>=expected-1,(len(paired),expected)
    assert all(b-a==2 for a,b in zip(paired,paired[1:])),paired
    rows=[]
    for frame in paired:
        ri=rgb[frame];di=dep[frame];s=state[frame]
        assert ri.width==di.width==w and ri.height==di.height==h
        ts_err=max(abs(ri.timestamp-s['timestamp']),abs(di.timestamp-s['timestamp']))
        pair_pose=float(np.max(np.abs(mat(ri.transform)-mat(di.transform))))
        expected_cam=s['ego']@mat(cam_pose)
        cam_pose_err=float(np.max(np.abs(mat(ri.transform)-expected_cam)))
        W=ds_world_from_optical(mat(ri.transform));E=ds_world_from_ego(s['ego'])
        cal=ds_ego_from_optical(s['ego'],mat(ri.transform));chain=float(np.max(np.abs(E@cal-W)))
        corners=apply(np.linalg.inv(W),ds_world_points(s['target_bbox_world']))
        uv,vis=project(corners,K);assert vis.all(),('target not in front',frame)
        left,top=uv.min(axis=0);right,bottom=uv.max(axis=0)
        assert right>0 and left<w and bottom>0 and top<h,('target outside image',frame)
        center_world=np.mean(s['target_bbox_world'],axis=0)
        center=apply(np.linalg.inv(W),ds_world_points(center_world[None,:]))
        pix,visible=project(center,K);u,v=pix[0]
        b=backproject(pix,center[:,2],K)
        back=float(np.max(np.abs(b-center)))
        raw=np.frombuffer(di.raw_data,dtype=np.uint8).reshape(h,w,4).astype(np.uint32)
        depth=1000.*(raw[:,:,2]+256*raw[:,:,1]+65536*raw[:,:,0])/(256**3-1)
        ix=int(round(u));iy=int(round(v))
        local_depth=float(depth[iy,ix]) if 0<=ix<w and 0<=iy<h else None
        ri.save_to_disk(str(O/'rgb'/f'{frame:06d}.png'));di.save_to_disk(str(O/'depth'/f'{frame:06d}.png'))
        rows.append(dict(frame=frame,sim_timestamp_s=s['timestamp'],rgb_timestamp_s=ri.timestamp,depth_timestamp_s=di.timestamp,timestamp_error_s=ts_err,pair_pose_max_abs=pair_pose,camera_extrinsic_max_abs=cam_pose_err,transform_chain_max_abs=chain,center_backproj_error_m=back,center_u=u,center_v=v,box_left=left,box_top=top,box_right=right,box_bottom=bottom,center_optical_depth_m=float(center[0,2]),encoded_depth_at_center_pixel_m=local_depth,ego_world_x=s['ego'][0,3],ego_world_y=s['ego'][1,3],target_world_x=s['target'][0,3],target_world_y=s['target'][1,3]))
    with (O/'synchronization_and_projection.csv').open('w',newline='') as f:
        wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)
    np.savez_compressed(O/'calibration_and_reference.npz',frame=np.array(paired),timestamp=np.array([state[f]['timestamp'] for f in paired]),K=K,ego_world_from_ego=np.stack([state[f]['ego'] for f in paired]),carla_world_from_camera=np.stack([mat(rgb[f].transform) for f in paired]),target_bbox_world=np.stack([state[f]['target_bbox_world'] for f in paired]),target_world_from_actor=np.stack([state[f]['target'] for f in paired]),target_velocity=np.stack([state[f]['target_velocity'] for f in paired]),ego_velocity=np.stack([state[f]['ego_velocity'] for f in paired]))
    gates={'paired_frame_support':len(rows)>=expected-1,'monotonic_10hz_cadence':all(b-a==2 for a,b in zip(paired,paired[1:])),'timestamp_match':max(r['timestamp_error_s'] for r in rows)<1e-4,'paired_sensor_pose':max(r['pair_pose_max_abs'] for r in rows)<1e-4,'ego_camera_extrinsic':max(r['camera_extrinsic_max_abs'] for r in rows)<2e-4,'transform_chain':max(r['transform_chain_max_abs'] for r in rows)<1e-9,'projection_backprojection':max(r['center_backproj_error_m'] for r in rows)<1e-9}
    summary.update({'paired_frames':len(rows),'expected_frame_pairs':expected,'total_ticks':len(state),'rgb_frames_received':len(rgb),'depth_frames_received':len(dep),'fixed_delta_seconds':dt,'sensor_tick_seconds':sensor_dt,'image_size':[w,h],'hfov_degree':fov,'K':K.tolist(),'ego_actor_id':ego.id,'target_actor_id':target.id,'ego_blueprint':ego.type_id,'target_blueprint':target.type_id,'camera_mount_matrix':mat(cam_pose).tolist(),'gates':gates,'timing':{'mean_tick_wall_s':float(np.mean(duration)),'p95_tick_wall_s':float(np.quantile(duration,.95)),'sim_seconds_per_wall_second':float(dt/np.mean(duration))},'maximum_timestamp_error_s':max(r['timestamp_error_s'] for r in rows),'maximum_sensor_pose_difference':max(r['pair_pose_max_abs'] for r in rows),'maximum_ego_camera_extrinsic_error':max(r['camera_extrinsic_max_abs'] for r in rows),'maximum_projection_backprojection_error_m':max(r['center_backproj_error_m'] for r in rows),'depth_reference_note':'Encoded CARLA depth at projected center pixel is a visible surface/ray sample, not the annotated 3D actor center; no estimator accuracy claim.'})
    assert all(gates.values()),gates
    summary['status']='PASS'
except Exception as e:
    summary['status']='FAIL';summary['error']=repr(e);traceback.print_exc()
finally:
    cleanup=[]
    for sensor in sensors:
        try:sensor.stop()
        except Exception as e:cleanup.append(repr(e))
    for actor in reversed(actors):
        try:actor.destroy()
        except Exception as e:cleanup.append(repr(e))
    if world is not None and original is not None:
        try:world.apply_settings(original)
        except Exception as e:cleanup.append(repr(e))
    summary['cleanup_errors']=cleanup
    summary['completed_utc']=datetime.now(timezone.utc).isoformat()
    summary['sha256']={str(f.relative_to(O)).replace('\\','/'):hashlib.sha256(f.read_bytes()).hexdigest() for f in O.rglob('*') if f.is_file()}
    (O/'summary.json').write_text(json.dumps(summary,indent=2))
    print(json.dumps({k:v for k,v in summary.items() if k not in ('sha256','available_maps')},indent=2),flush=True)
if summary['status']!='PASS':sys.exit(1)
