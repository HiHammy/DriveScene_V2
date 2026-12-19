"""Offline SDK transform and pinhole projection validation. No CARLA server required."""
import carla
import numpy as np
import json,csv,hashlib,sys,math
from pathlib import Path
from phase9_carla_geometry import *
P=Path(__file__).parent
rng=np.random.default_rng(9137)
def tf():
    v=rng.uniform(-200,200,3);r=rng.uniform([-25,-180,-25],[25,180,25])
    return carla.Transform(carla.Location(*map(float,v)),carla.Rotation(pitch=float(r[0]),yaw=float(r[1]),roll=float(r[2])))
def sdk_transform(t,points):
    a=[]
    for x in points:
        y=carla.Location(*map(float,x));ret=t.transform(y)
        if ret is not None:y=ret
        a.append([y.x,y.y,y.z])
    return np.array(a)
rows=[];checks=[]
N=240;M=64
for i in range(N):
    ego,cam=tf(),tf();TwE=np.array(ego.get_matrix());TwC=np.array(cam.get_matrix());sdk_inv=np.array(cam.get_inverse_matrix())
    E=ds_world_from_ego(TwE);C=ds_world_from_optical(TwC);cal=ds_ego_from_optical(TwE,TwC)
    assert np.linalg.det(E[:3,:3])>0.99999 and np.linalg.det(C[:3,:3])>0.99999
    K=calibration_matrix(1600,900,90)
    xyz=np.c_[rng.uniform(-20,20,M),rng.uniform(-8,8,M),rng.uniform(2,80,M)]
    cam_lh=apply(OPTICAL_FROM_CARLA_SENSOR.T,xyz)
    world_sdk=sdk_transform(cam,cam_lh)
    world_ds=ds_world_points(world_sdk)
    world_matrix=apply(C,xyz)
    optical=apply(np.linalg.inv(C),world_ds)
    optical_sdk=apply(OPTICAL_FROM_CARLA_SENSOR,apply(sdk_inv,world_sdk))
    uv,v=project(optical,K)
    uv0,v0=project(xyz,K)
    uv_sdk,v_sdk=project(optical_sdk,K)
    assert v.all() and v0.all() and v_sdk.all()
    err_world=np.linalg.norm(world_ds-world_matrix,axis=1)
    err_camera=np.linalg.norm(optical-optical_sdk,axis=1)
    err_pixel=np.linalg.norm(uv-uv_sdk,axis=1)
    err_anchor=np.linalg.norm(uv-uv0,axis=1)
    err_back=np.linalg.norm(backproject(uv,optical[:,2],K)-optical,axis=1)
    err_chain=np.max(np.abs(E@cal-C))
    for j in range(M):
        rows.append(dict(case=i,point=j,world_error_m=float(err_world[j]),camera_error_m=float(err_camera[j]),pixel_error_px=float(err_pixel[j]),sdk_world_precision_pixel_error_px=float(err_anchor[j]),backprojection_error_m=float(err_back[j]),chain_error=float(err_chain)))
K=calibration_matrix(1600,900,90)
pix,visible=project([[0,0,10],[2,0,10],[0,2,10],[0,0,-10]],K)
assert np.allclose(pix[:3],[[800,450],[960,450],[800,610]]) and visible.tolist()==[True,True,True,False]
p=P/'phase9_A_offline_transform_audit.csv'
with p.open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
summary={'scope':'SDK offline coordinate and calibration cross-check; not a live sensor or scene dataset','sdk_client_version':carla.Client('127.0.0.1',2000).get_client_version(),'seed':9137,'transform_cases':N,'points_per_case':M,'points':len(rows),'width':1600,'height':900,'horizontal_fov_deg':90,'focal_length_px':float(K[0,0]),'known_axis_projection_pass':True,'metrics':{},'sha256_csv':hashlib.sha256(p.read_bytes()).hexdigest()}
for k in list(rows[0])[2:]:
    a=np.array([r[k] for r in rows])
    summary['metrics'][k]={'mean':float(a.mean()),'max':float(a.max()),'p99':float(np.quantile(a,.99))}
m=summary['metrics']
gates={'sdk_world_m':m['world_error_m']['max']<2e-4,'sdk_camera_m':m['camera_error_m']['max']<2e-4,'sdk_projection_px':m['pixel_error_px']['max']<.5,'backprojection_m':m['backprojection_error_m']['max']<1e-9,'extrinsic_chain':m['chain_error']['max']<1e-9}
summary['gates']=gates;summary['all_pass']=all(gates.values())
(P/'phase9_A_offline_transform_summary.json').write_text(json.dumps(summary,indent=2))
print(json.dumps(summary,indent=2),flush=True)
assert summary['all_pass'],gates
