#!/usr/bin/env python3
"""10G metadata preflight; no inference of true calibration from video metadata."""
import csv,json,pathlib,sys,hashlib,collections,zipfile,math
import cv2
O=pathlib.Path(sys.argv[1]); J=sys.argv[2]
B=pathlib.Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase10_Footage')
def put(p,v):
 t=p.with_suffix('.tmp');t.write_text(json.dumps(v,indent=2));t.replace(p)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for block in iter(lambda:f.read(1048576),b''):h.update(block)
 return h.hexdigest()
def rows(p):
 with p.open(newline='') as f:return list(csv.DictReader(f))
data=[]
for name in ['Phase10_Research_Run_v1','Phase10_Research_Supplement_v1']:
 manifest=B/name/'freeze/clip_manifest_private.csv'
 for c in rows(manifest):
  path=B/'Phase10_Intake'/c['relative_path']; cid=c['clip_id']; cp=O/(cid+'.json')
  if cp.exists():
   saved=json.loads(cp.read_text());assert saved['source_sha']==c['sha256'];data.append(saved);continue
  h=sha(path);assert h==c['sha256'],cid
  cap=cv2.VideoCapture(str(path));assert cap.isOpened(),cid
  w=int(cap.get(cv2.CAP_PROP_FRAME_WIDTH));height=int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT));n=int(cap.get(cv2.CAP_PROP_FRAME_COUNT));fps=float(cap.get(cv2.CAP_PROP_FPS));cap.release()
  assert w==int(c['width']) and height==int(c['height']) and n==int(c['source_frames']) and math.isclose(fps,float(c['source_fps']),rel_tol=1e-4),cid
  v=dict(clip_id=cid,cohort=name,source_sha=h,width=w,height=height,frame_count=n,container_fps=fps,nominal_duration_s=n/fps,calibrated_intrinsics_verified=False,reference_pose_verified=False)
  put(cp,v);data.append(v);print(cid,w,height,fps,flush=True)
assert len(data)==30
with (O/'clip_metadata.csv').open('w',newline='') as f:
 writer=csv.DictWriter(f,fieldnames=list(data[0]));writer.writeheader();writer.writerows(data)
extensions=collections.Counter(); members=collections.Counter(); hints=[]; errors=[]
keywords=('calib','intrinsic','extrinsic','telemetry','pose','odometry','canbus','gps','imu','vehicle_state')
for folder in [B/'Phase10_Intake',B/'Decrypted_ZIPs']:
 for p in folder.rglob('*'):
  if not p.is_file():continue
  extensions[p.suffix.lower()]+=1
  if any(k in p.name.lower() for k in keywords):hints.append(str(p.relative_to(B)))
  if p.suffix.lower()=='.zip':
   try:
    with zipfile.ZipFile(p) as z:
     for m in z.namelist():
      members[pathlib.PurePosixPath(m).suffix.lower()]+=1
      if any(k in pathlib.PurePosixPath(m).name.lower() for k in keywords):hints.append(str(p.relative_to(B))+'::'+m)
   except Exception as e:errors.append(dict(archive=str(p.relative_to(B)),error=repr(e)))
put(O/'approved_source_metadata_inventory.json',dict(file_suffix_counts=dict(extensions),zip_member_suffix_counts=dict(members),candidate_metadata_names=hints,archive_errors=errors,scope='Approved intake and decrypted archives only, filename/suffix hints not proof of synchronized telemetry or calibration.'))
put(O/'result.json',dict(status='PASS',job_id=J,selected_clips=len(data),source_integrity='verified',candidate_metadata_names=len(hints),archive_errors=len(errors),calibration_verified=False,reference_pose_verified=False,meaning='Metadata inventory only; Phase10G scientific design/feasibility remains open.'))
