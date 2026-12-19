"""Frozen blind, evaluation-only raw imagery and annotation templates; no model predictions."""
import csv,collections,hashlib,json,pathlib,sys
import cv2
from phase10_L_decoder_alignment import B,RUNS,sha,read,rd,put,pix,table
SALT='DriveScene10M-blind-v1'
WINDOW=range(21,30)
MASK_POS={2,6}
def blind(cid):return 'S'+hashlib.sha256((SALT+':'+cid).encode()).hexdigest()[:16]
def outputs(p,fields,rows=()):
 t=p.with_suffix(p.suffix+'.tmp')
 with t.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
 t.replace(p)
def png(p,im):
 ok,buf=cv2.imencode('.png',im);assert ok
 t=p.with_suffix('.tmp');t.write_bytes(buf.tobytes());t.replace(p)
 assert pix(cv2.imread(str(p),cv2.IMREAD_COLOR))==pix(im)
def verify(d,m):
 for name,h in m['files'].items():assert sha(d/name)==h,name
def main():
 cv2.setNumThreads(1);d=pathlib.Path(sys.argv[1]);jid=sys.argv[2];p=read(d/'protocol.json')
 assert sha(__file__)==p['script_sha256']
 for f,h in p['frozen_files'].items():assert sha(f)==h,f
 private=d/'private_key';private.mkdir(exist_ok=True)
 anon=d/'annotator_package';anon.mkdir(exist_ok=True)
 allrows=[];checkpoints=[];seen=set()
 for run in RUNS:
  clips=rd(B/run/'freeze/clip_manifest_private.csv')
  double={blind(c['clip_id']) for c in sorted(clips,key=lambda c:blind(c['clip_id']))[:3]}
  for c in clips:
   cid=c['clip_id'];sid=blind(cid);assert sid not in seen;seen.add(sid)
   cp=private/(sid+'.json');out=anon/'raw'/sid;out.mkdir(parents=True,exist_ok=True)
   if cp.exists():
    m=read(cp);assert m['source_sha']==c['sha256'] and m['blind_sequence']==sid;verify(d,m)
   else:
    audit=d.parent/'10L_decoder_alignment_v1'/cid
    assert sha(audit/'alignment.csv')==read(audit/'complete.json')['csv_sha']
    ar=rd(audit/'alignment.csv');rr=[ar[i*4] for i in WINDOW]
    assert len(rr)==9 and all(int(x['original_2hz'])==1 for x in rr)
    source=B/'Phase10_Intake'/c['relative_path'];assert sha(source)==c['sha256']
    cap=cv2.VideoCapture(str(source));assert cap.isOpened() and cap.getBackendName()=='FFMPEG'
    frame_map={int(x['source_frame']):(j,x) for j,x in enumerate(rr)};rows=[];files={}
    try:
     for i in range(max(frame_map)+1):
      assert cap.grab()
      if i not in frame_map:continue
      j,x=frame_map[i];ok,im=cap.retrieve();assert ok
      h=pix(im);assert h==x['sequential_sha'],(cid,i)
      t=cap.get(cv2.CAP_PROP_POS_MSEC)/1000;assert abs(t-float(x['sequential_pts_s']))<1e-6
      path=out/f'F{j:02d}.png';png(path,im);rel=str(path.relative_to(d));files[rel]=sha(path)
      rows.append(dict(sequence_id=sid,frame_id=f'F{j:02d}',image_path=str(path.relative_to(anon)),width=im.shape[1],height=im.shape[0],relative_s=t-float(rr[0]['sequential_pts_s']),mask_required=int(j in MASK_POS),double_review=int(sid in double),cohort=run,clip_id=cid,source_frame=i,source_pts_s=t,source_sha=c['sha256'],pixel_sha=h,png_sha=files[rel],audit_sha=sha(audit/'alignment.csv')))
    finally:cap.release()
    assert len(rows)==9
    m=dict(blind_sequence=sid,source_sha=c['sha256'],rows=rows,files=files);put(cp,m)
   allrows+=m['rows'];checkpoints.append(dict(marker=str(cp.relative_to(d)),sha256=sha(cp)));print('checkpoint',sid,'9 exact frames',flush=True)
 assert len(allrows)==270 and len(seen)==30
 # No source/cohort/condition/model identity or private keys in the annotator package.
 allrows.sort(key=lambda x:(x['sequence_id'],x['frame_id']))
 fields=['sequence_id','frame_id','image_path','width','height','relative_s','mask_required']
 public=[{k:r[k] for k in fields} for r in allrows]
 outputs(anon/'frames.csv',fields,public)
 outputs(anon/'secondary_frames.csv',fields,[x for x,r in zip(public,allrows) if r['double_review']])
 table(private/'source_key.csv',allrows);table(private/'checkpoints.csv',checkpoints)
 fieldsbox=['sequence_id','frame_id','object_id','class','x1','y1','x2','y2','occlusion','truncated','identity_uncertain','ignore_reason']
 fieldsstatus=['sequence_id','frame_id','box_status','mask_status','reviewer_id','notes']
 for tag,subset in [('primary',public),('secondary',[x for x,r in zip(public,allrows) if r['double_review']])]:
  outputs(anon/(tag+'_boxes.csv'),fieldsbox)
  outputs(anon/(tag+'_frame_status.csv'),fieldsstatus,[dict(sequence_id=r['sequence_id'],frame_id=r['frame_id'],box_status='PENDING',mask_status='PENDING' if r['mask_required'] else 'NOT_REQUIRED',reviewer_id='',notes='') for r in subset])
  outputs(anon/(tag+'_masks.csv'),['sequence_id','frame_id','mask_path','reviewer_id','notes'])
  put(anon/(tag+'_attestation_template.json'),dict(reviewer_id='',reviewer_name='',date_utc='',independent_human=False,no_model_or_ai_labels=False,not_seen_other_review=False,signature_or_verification_reference='',status='PENDING'))
 (anon/'README.txt').write_text(pathlib.Path('docs/V2/phase10_M_annotation_rubric.md').read_text())
 inv=[]
 for rel in p['label_candidates']:
  f=pathlib.Path(rel);rows=rd(f);key='human_annotation_status' if 'human_annotation_status' in rows[0] else 'review_status'
  counts=dict(collections.Counter(r[key] for r in rows));assert set(counts)<= {'PENDING','PENDING_MANUAL_REVIEW'}
  inv.append(dict(source=str(f),sha256=sha(f),rows=len(rows),status_counts=counts,verified_independent_human_rows=0))
 put(private/'existing_label_inventory.json',inv)
 manifest={str(f.relative_to(d)):sha(f) for f in sorted(anon.rglob('*')) if f.is_file()}
 for f in [private/'source_key.csv',private/'checkpoints.csv',private/'existing_label_inventory.json']:manifest[str(f.relative_to(d))]=sha(f)
 put(d/'package_manifest.json',manifest)
 put(d/'result.json',dict(status='PASS',job_id=jid,sequences=30,box_frames=270,mask_frames=sum(r['mask_required'] for r in allrows),secondary_sequences=6,secondary_box_frames=sum(r['double_review'] for r in allrows),secondary_mask_frames=sum(r['mask_required']*r['double_review'] for r in allrows),verified_human_labels=0,manifest_sha256=sha(d/'package_manifest.json'),scope='evaluation-only raw blinded annotation package; actual independent human benchmark pending'))
if __name__=='__main__':
 if sys.argv[1:] == ['--selftest']:
  assert len(WINDOW)==9 and len(MASK_POS)==2 and blind('a')==blind('a')!=blind('b')
  import tempfile,numpy as np
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d)/'frame.png';a=np.arange(60,dtype=np.uint8).reshape(4,5,3);png(p,a);assert pix(cv2.imread(str(p)))==pix(a)
  print('blind keys and lossless PNG roundtrip PASS')
 else:main()
