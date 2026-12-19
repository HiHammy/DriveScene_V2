from pathlib import Path
import csv,shutil,sys
R=Path('/home/michael/DriveScene-phase7');V=R/'results/v2'
print('ffmpeg',shutil.which('ffmpeg'));print('ffprobe',shutil.which('ffprobe'))
for m in ['cv2','matplotlib','numpy','PIL','imageio','imageio_ffmpeg']:
 try:
  a=__import__(m);print(m,getattr(a,'__version__','ok'))
 except Exception as e:print(m,str(e))
def read(p):return list(csv.DictReader(p.open()))
cases=read(V/'phase7_chat_review_20261216/plot_sources/camera_cases.csv');idx=read(V/'phase67_scaling_data_test/trajectory_index.csv')
for z in cases:
 sc,tid=z['scene'],z['id']; f=[r for r in read(V/'phase67_scaling_test_cache'/sc/'frames.csv') if r['camera']=='CAM_FRONT']
 ar=[r for r in read(V/'phase67_scaling_actor_test'/sc/'actors_gap0.csv') if r['id']==tid]
 rows=[r for r in idx if r['scene']==sc and r['id']==tid]
 print(z['case'],sc,tid,'frames',len(f),'timestamps',f[0]['timestamp_us'],f[-1]['timestamp_us'],'actor frames',[(r['frame'],r['status']) for r in ar],'forecast frames',[(r['frame'],r['reference_valid']) for r in rows])
 print('image root example',Path('/home/michael/datasets/nuscenes_trainval')/f[0]['image'])
print('downloads')
for p in Path('/mnt/c/Users/Michael/Downloads').glob('DriveScene*'):
 print(p.name)
