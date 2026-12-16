from pathlib import Path
import csv,hashlib,collections,cv2
W=Path('/mnt/c/Users/Michael/Downloads');R=Path('/home/michael/DriveScene-phase7');O=R/'results/v2/phase1_2_A6_media_replay_20261216';O.mkdir(exist_ok=True)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
rows=[]
for phase,folder in [('3','DriveScene_Phase3_Review_Graphics'),('4','DriveScene_Phase4_Evidence'),('5','DriveScene_Phase5_Review_Graphics'),('6','DriveScene_Phase6_Review_Graphics'),('7','DriveScene_Phase7_Review_Graphics')]:
 base=W/folder;vs=sorted(base.rglob('*.mp4'))
 for p in vs:
  c=cv2.VideoCapture(str(p));n=int(c.get(cv2.CAP_PROP_FRAME_COUNT));fps=c.get(cv2.CAP_PROP_FPS);w=int(c.get(cv2.CAP_PROP_FRAME_WIDTH));h=int(c.get(cv2.CAP_PROP_FRAME_HEIGHT))
  sampled=0
  for frame in sorted({0,n//2,max(0,n-1)}) if n else []:
   c.set(cv2.CAP_PROP_POS_FRAMES,frame);ok,img=c.read();sampled+=int(ok and img is not None)
  c.release()
  rows.append(dict(phase=phase,folder=folder,path=str(p.relative_to(base)),bytes=p.stat().st_size,sha256=sha(p),frames=n,fps=fps,width=w,height=h,duration_s=n/fps if fps else '',sampled_frames_decoded=sampled,expected_sampled_frames=len({0,n//2,max(0,n-1)}) if n else 0,status='sample_pass' if n and fps and sampled==len({0,n//2,n-1}) else 'review_needed'))
 print(phase,len(vs),flush=True)
with (O/'existing_video_index.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
print('EXISTING',len(rows),'unique_hashes',len({z['sha256'] for z in rows}),'status',dict(collections.Counter(z['status'] for z in rows)),flush=True)
