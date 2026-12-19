"""Audit pixel identity and actual sequential index of seek-decoded frames."""
import csv,collections,hashlib,json,pathlib,sys
import cv2
B=pathlib.Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase10_Footage')
RUNS=('Phase10_Research_Run_v1','Phase10_Research_Supplement_v1')
def sha(p):
 h=hashlib.sha256()
 with pathlib.Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def read(p):return json.loads(p.read_text())
def rd(p):
 with p.open(newline='') as f:return list(csv.DictReader(f))
def put(p,x):
 t=p.with_suffix('.tmp');t.write_text(json.dumps(x,indent=2));t.replace(p)
def table(p,rows):
 t=p.with_suffix('.tmp')
 with t.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 t.replace(p)
def pix(a):return hashlib.sha256(a.tobytes()).hexdigest()
def decode(source,frames,seek):
 cap=cv2.VideoCapture(str(source));assert cap.isOpened() and cap.getBackendName()=='FFMPEG'
 a=frames[0] if seek else 0
 if seek:assert cap.set(cv2.CAP_PROP_POS_FRAMES,a)
 wanted=set(frames);rr={}
 try:
  for n in range(a,frames[-1]+1):
   assert cap.grab()
   if n in wanted:
    ok,im=cap.retrieve();assert ok
    rr[n]=(pix(im),cap.get(cv2.CAP_PROP_POS_FRAMES),cap.get(cv2.CAP_PROP_POS_MSEC)/1000)
 finally:cap.release()
 assert len(rr)==len(frames)
 return rr
def find(source,wanted):
 cap=cv2.VideoCapture(str(source));assert cap.isOpened();hits=collections.defaultdict(list);i=0
 try:
  while cap.grab():
   ok,im=cap.retrieve();assert ok;h=pix(im)
   if h in wanted:hits[h].append((i,cap.get(cv2.CAP_PROP_POS_MSEC)/1000))
   i+=1
 finally:cap.release()
 return hits,i
def main():
 cv2.setNumThreads(1);d=pathlib.Path(sys.argv[1]);jid=sys.argv[2];p=read(d/'protocol.json');assert sha(__file__)==p['script_sha256']
 for f,h in p['frozen_files'].items():assert sha(f)==h,f
 ss=[]
 for run in RUNS:
  for c in rd(B/run/'freeze/clip_manifest_private.csv'):
   cid=c['clip_id'];out=d/cid;out.mkdir(exist_ok=True);mark=out/'complete.json'
   if mark.exists():
    m=read(mark);assert m['source_sha']==c['sha256'] and sha(out/'alignment.csv')==m['csv_sha'];ss.append(m['summary']);continue
   G=d.parent/'10G_calibration_feasibility_v1'/cid;assert sha(G/'timestamps.csv')==read(G/'complete.json')['timestamp_sha']
   r=rd(G/'timestamps.csv');frames=[int(x['source_frame']) for x in r];assert len(frames)==197
   source=B/'Phase10_Intake'/c['relative_path'];assert sha(source)==c['sha256']
   a=decode(source,frames,False);b=decode(source,frames,True);bad=[i for i in frames if a[i][0]!=b[i][0]]
   hits,n=find(source,{b[i][0] for i in bad}) if bad else ({},0)
   zz=[]
   for j,i in enumerate(frames):
    ah,ap,at=a[i];bh,bp,bt=b[i];eq=ah==bh;match=hits.get(bh,[]) if not eq else [(i,at)]
    zz.append(dict(clip_id=cid,cohort=run,sample_idx=j,source_frame=i,original_2hz=int(j%4==0),sequential_sha=ah,seek_sha=bh,pixel_equal=int(eq),sequential_reported_pos=ap,seek_reported_pos=bp,sequential_pts_s=at,seek_pts_s=bt,seek_minus_seq_pts_s=bt-at,seek_exact_sequential_count=len(match),seek_exact_sequential_indices=';'.join(str(x[0]) for x in match),seek_exact_sequential_pts_s=';'.join(str(x[1]) for x in match),unique_offset=match[0][0]-i if len(match)==1 else None))
   table(out/'alignment.csv',zz);z=dict(clip_id=cid,cohort=run,frames=197,pixel_equal=197-len(bad),mismatch=len(bad),common_mismatch=sum(1-int(x['pixel_equal']) for x in zz if x['original_2hz']),mismatch_unique_exact=sum(not x['pixel_equal'] and x['seek_exact_sequential_count']==1 for x in zz),mismatch_no_exact=sum(not x['pixel_equal'] and x['seek_exact_sequential_count']==0 for x in zz),mismatch_multiple_exact=sum(not x['pixel_equal'] and x['seek_exact_sequential_count']>1 for x in zz),offsets=';'.join(str(v) for v in sorted({x['unique_offset'] for x in zz if not x['pixel_equal'] and x['unique_offset'] is not None})),full_source_frames_scanned=n)
   put(mark,dict(source_sha=c['sha256'],csv_sha=sha(out/'alignment.csv'),summary=z));ss.append(z);print('checkpoint',cid,z['mismatch'],'offsets',z['offsets'],flush=True)
 assert len(ss)==30
 table(d/'clip_alignment_summary.csv',ss)
 put(d/'result.json',dict(status='PASS',job_id=jid,clips=30,frames=5910,aligned_clips=sum(int(x['mismatch'])==0 for x in ss),mismatched_clips=[x['clip_id'] for x in ss if int(x['mismatch'])],mismatched_frames=sum(int(x['mismatch']) for x in ss),common_mismatched_frames=sum(int(x['common_mismatch']) for x in ss),scope='decoded pixel identity audit, not model accuracy; preserve all earlier runs'))
if __name__=='__main__':
 if len(sys.argv)==2 and sys.argv[1]=='--selftest':
  import numpy as np
  a=np.zeros((4,4,3),np.uint8);b=a.copy();b[0,0,0]=1;assert pix(a)==pix(a.copy()) and pix(a)!=pix(b);print('synthetic pixel hash identity PASS')
 else:main()
