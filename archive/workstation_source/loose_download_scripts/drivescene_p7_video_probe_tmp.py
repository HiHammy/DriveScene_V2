from pathlib import Path
import csv,json,shutil
import cv2,numpy as np
R=Path('/home/michael/DriveScene-phase7');V=R/'results/v2';D=Path('/home/michael/datasets/nuscenes_trainval')
print('dataset dirs',[(p.name,p.is_dir()) for p in D.iterdir()])
for p in [D/'sweeps/CAM_FRONT',D/'v1.0-trainval',D/'samples/CAM_FRONT']:
 print(p,p.exists(),next(p.iterdir(),None) if p.exists() else '')
print('npz data',np.load(V/'phase67_scaling_data_test/trajectory.npz').files)
print('npz predictions',np.load(V/'phase67_scaling_confirmation/predictions.npz').files)
print('cv writers',cv2.getBuildInformation().split('Video I/O:')[1].split('Parallel framework')[0][:800])
test=Path('/tmp/drivescene_p7_encoder_test.mp4')
for codec in ['avc1','mp4v']:
 w=cv2.VideoWriter(str(test),cv2.VideoWriter_fourcc(*codec),10,(640,360));print(codec,w.isOpened());w.release()
 if test.exists():test.unlink()
