"""Join immutable old and expanded data packets without duplicating dense arrays."""
from pathlib import Path
import json,csv,hashlib,shutil
import numpy as np
R=Path(__file__).resolve().parents[2];V=R/'results/v2'
A=V/'phase4_development_cache';B=V/'phase4_iteration2_expanded_cache'
P=V/'phase4_iteration2';Q=V/'phase4_iteration2_expanded_appearance';O=V/'phase4_iteration2_expanded'
assert not O.exists();O.mkdir();I=O/'combined_inputs';I.mkdir()
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,rows):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for name in ['frames.csv','references.csv','detections.csv','measurements.csv','source_image_hashes.csv']:
 x,y=read(A/name),read(B/name);write(I/name,x+y)
for name in ['frame_geometry.json']:
 x=json.loads((A/name).read_text());y=json.loads((B/name).read_text());(I/name).write_text(json.dumps(x+y,indent=2)+'\n')
x=read(P/'detection_labels.csv');y=read(Q/'detection_labels.csv')
e=np.load(P/'appearance_embeddings.npy');f=np.load(Q/'appearance_embeddings.npy')
assert len(e)==len(x) and len(f)==len(y)
for r in y:r['embedding_index']=int(r['embedding_index'])+len(e)
write(O/'detection_labels.csv',x+y);np.save(O/'appearance_embeddings.npy',np.concatenate([e,f]))
assert len({(r['scene'],r['frame'],r['detection_id']) for r in x+y})==len(x+y)
assert len(read(I/'frames.csv'))==1609 and len(read(I/'detections.csv'))==len(x+y)
inputs=[A/n for n in ['frames.csv','references.csv','detections.csv','measurements.csv','frame_geometry.json']]+[B/n for n in ['frames.csv','references.csv','detections.csv','measurements.csv','frame_geometry.json']]+[P/n for n in ['detection_labels.csv','appearance_embeddings.npy']]+[Q/n for n in ['detection_labels.csv','appearance_embeddings.npy']]
(O/'combined_provenance.json').write_text(json.dumps(dict(source_hashes={str(p):sha(p) for p in inputs},frames=1609,detections=len(x+y),embeddings=len(x+y),scope='Combined immutable cached CSV and appearance arrays. No holdout scenes. Original full-resolution arrays in each cache, not duplicated here.'),indent=2)+'\n')
print('Merged 1609 frames',len(x+y),'detections',flush=True)
