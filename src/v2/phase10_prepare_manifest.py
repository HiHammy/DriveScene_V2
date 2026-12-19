"""Phase10 explicit personal clip intake; no arbitrary media scanning or inference."""
from pathlib import Path
import argparse,csv,json,hashlib,tempfile,sys,math,collections
import cv2,numpy as np
FIELDS=['relative_path','event_id','drive_group','camera','conditions']
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def write(p,rs):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)
def prepare(root,selection,out):
 root=root.resolve();out=out.resolve()
 with selection.open(newline='',encoding='utf-8-sig') as f:
  reader=csv.DictReader(f);assert reader.fieldnames==FIELDS;src=list(reader)
 assert len(src)>=20,'Need >=20 individually selected clips'
 assert all(r['event_id'] and r['drive_group'] and r['conditions'] for r in src)
 assert len({r['event_id'] for r in src})==len(src),'Use distinct events, not adjacent fragments'
 assert not out.exists(),'Do not overwrite a frozen manifest'
 clip=[];sample=[];seen=set()
 for i,r in enumerate(src):
  assert r['camera']=='front','Front camera only'
  rel=Path(r['relative_path']);assert not rel.is_absolute()
  p=(root/rel).resolve();assert p.is_relative_to(root) and p.is_file()
  h=sha(p);assert h not in seen,('duplicate clip content',r['event_id']);seen.add(h)
  cap=cv2.VideoCapture(str(p));assert cap.isOpened(),r['event_id']
  try:
   nf=int(cap.get(cv2.CAP_PROP_FRAME_COUNT));fps=float(cap.get(cv2.CAP_PROP_FPS));width=int(cap.get(cv2.CAP_PROP_FRAME_WIDTH));height=int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
   assert nf>=10 and width>0 and height>0 and math.isfinite(fps) and fps>0
   indices=[int(round((nf-1)*x)) for x in (.1,.3,.5,.7,.9)];assert len(set(indices))==5
   cid=f'P10_{i+1:03d}';clip.append(dict(clip_id=cid,relative_path=rel.as_posix(),event_id=r['event_id'],drive_group=r['drive_group'],camera=r['camera'],conditions=r['conditions'],sha256=h,bytes=p.stat().st_size,frames=nf,nominal_fps=fps,width=width,height=height,nominal_duration_s=nf/fps))
   for j,idx in enumerate(indices):
    cap.set(cv2.CAP_PROP_POS_FRAMES,idx)
    ok,im=cap.read();assert ok and im is not None,('decode failed',cid,idx)
    pos=int(round(cap.get(cv2.CAP_PROP_POS_FRAMES)))
    if pos>0:assert pos==idx+1,('seek index mismatch',cid,idx,pos)
    sample.append(dict(clip_id=cid,review_id=f'{cid}_{j+1}',frame_index=idx,nominal_time_s=idx/fps,opencv_position_ms=cap.get(cv2.CAP_PROP_POS_MSEC),review_status='PENDING',conditions=r['conditions']))
  finally:cap.release()
 out.mkdir(parents=True,exist_ok=False)
 write(out/'clip_manifest_private.csv',clip);write(out/'review_frames.csv',sample)
 coverage=collections.Counter(c.strip() for r in src for c in r['conditions'].split(';') if c.strip())
 (out/'protocol.json').write_text(json.dumps(dict(status='FROZEN_BEFORE_INFERENCE',clips=len(clip),events=len({r['event_id'] for r in src}),drive_groups=len({r['drive_group'] for r in src}),review_frames=len(sample),coverage=dict(coverage),selection_sha256=sha(selection),clip_manifest_sha256=sha(out/'clip_manifest_private.csv'),review_frames_sha256=sha(out/'review_frames.csv'),time_note='Frame indices authoritative for review; times based on nominal frame rate and OpenCV metadata, not verified variable-rate timestamps or camera synchronization.',privacy='Private selection, raw files are not copied. No GPS extraction, image export or model inference.',limitations='No metric or real-world safety claim; calibration and ego state must be established separately.'),indent=2)+'\n')
 return len(clip),len(sample)
def selftest():
 with tempfile.TemporaryDirectory() as tmp:
  root=Path(tmp)/'clips';root.mkdir();rs=[]
  for i in range(20):
   p=root/f'fixture_{i:02d}.avi';w=cv2.VideoWriter(str(p),cv2.VideoWriter_fourcc(*'MJPG'),10.,(64,48));assert w.isOpened()
   for j in range(10):
    im=np.full((48,64,3),(i*11+j)%255,np.uint8);w.write(im)
   w.release();rs.append(dict(relative_path=p.name,event_id=f'synthetic_event_{i}',drive_group=f'fixture_group_{i//4}',camera='front',conditions='synthetic_only'))
  sel=Path(tmp)/'selection.csv';write(sel,rs)
  assert prepare(root,sel,Path(tmp)/'out')==(20,100)
  assert json.loads((Path(tmp)/'out/protocol.json').read_text())['coverage']=={'synthetic_only':20}
  # No user footage used; validate frozen/non-overwrite guard.
  try:prepare(root,sel,Path(tmp)/'out')
  except AssertionError:pass
  else:raise RuntimeError('froze manifest twice')
  print('SYNTHETIC SELFTEST PASS: 20 clips, 100 unique review indices, 5 drive groups; no personal media processed')
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--selftest',action='store_true');a.add_argument('--root',type=Path);a.add_argument('--selection',type=Path);a.add_argument('--out',type=Path);z=a.parse_args()
 if z.selftest:selftest()
 else:
  assert z.root and z.selection and z.out,'Explicit user-approved root, selection CSV, and new output path required'
  print('FROZEN',prepare(z.root,z.selection,z.out))
