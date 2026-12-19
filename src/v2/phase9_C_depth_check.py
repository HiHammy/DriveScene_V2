"""Development-only CARLA encoded depth convention check; no learned predictions."""
import csv,json
from pathlib import Path
import cv2,numpy as np
from phase9_carla_geometry import ds_ego_from_optical
DATA=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase9_Evidence/9B/collection_v1/development')
O=DATA.parent.parent.parent/'9C'/'development_depth_convention.json'
# For a horizontal lower-image ray, ground should be close to ego origin z.
# Actual slope/road surface and intervening actors are confounds. Report both hypotheses.
obs=[]
for ep in sorted(DATA.iterdir()):
    if '_00_challenge' not in ep.name:continue
    with (ep/'input/sensor_frames.csv').open() as f: frames=[r for r in csv.DictReader(f) if r['primary_2hz']=='1']
    K=np.array(json.loads((ep/'input/calibration.json').read_text())['K'])
    for r in frames[::10]:
        z=cv2.imread(str(ep/'reference/depth_keyframes'/Path(r['rgb_path']).name),cv2.IMREAD_COLOR).astype(float)
        d=1000*(z[:,:,2]+256*z[:,:,1]+65536*z[:,:,0])/(256**3-1)
        v,u=np.mgrid[700:850:4,100:1500:4]
        rays=np.stack([(u-K[0,2])/K[0,0],(v-K[1,2])/K[1,1],np.ones_like(u)],axis=-1)
        T=ds_ego_from_optical(json.loads(r['ego_world_matrix']),json.loads(r['camera_world_matrix']))
        values=d[v,u]; ok=(values>1)&(values<20)
        for name,x in [('optical_axis',values),('ray_range',values/np.linalg.norm(rays,axis=-1))]:
            p=(rays*x[:,:,None])@T[:3,:3].T+T[:3,3]
            err=np.abs(p[:,:,2][ok])
            obs.append(dict(episode=ep.name,frame=r['frame'],hypothesis=name,n=int(ok.sum()),median_abs_ego_z_m=float(np.median(err)),within_025=float(np.mean(err<=.25))))
report=dict(scope='Dev-only lower-image ground-consistency check; not a formal proof of depth sensor convention; no learned output read',rows=obs)
report['aggregate']={n:{'median_frame_abs_z_m':float(np.median([r['median_abs_ego_z_m'] for r in obs if r['hypothesis']==n])),'median_frame_fraction_within_025':float(np.median([r['within_025'] for r in obs if r['hypothesis']==n]))} for n in ('optical_axis','ray_range')}
O.write_text(json.dumps(report,indent=2));print(json.dumps(report['aggregate'],indent=2))
