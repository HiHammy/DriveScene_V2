"""Derived, low-resolution privacy-reduced thumbnails for private coarse visual audit."""
from pathlib import Path
import cv2,numpy as np,csv,sys
root=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase10_Footage/Phase10_Research_Supplement_v1')
out=root/'privacy_reduced_visual_audit';out.mkdir(exist_ok=True)
with (root/'freeze/review_frames.csv').open() as f: rows=list(csv.DictReader(f))
assert len(rows)==30
# Strongly reduce spatial detail; no full-resolution media or source metadata are exposed.
def sanitized(p):
 im=cv2.imread(str(p));assert im is not None
 im=cv2.resize(im,(112,84),interpolation=cv2.INTER_AREA)
 return cv2.resize(cv2.GaussianBlur(im,(3,3),.65),(224,168),interpolation=cv2.INTER_NEAREST)
def raw():
 for k in range(1):
  canvas=np.full((6*195,5*224,3),25,np.uint8)
  for n,r in enumerate(rows[k*30:(k+1)*30]):
   y=n//5*195;x=n%5*224
   canvas[y:y+168,x:x+224]=sanitized(root/'freeze'/r['raw_frame'])
   cv2.putText(canvas,r['review_id'],(x+5,y+187),cv2.FONT_HERSHEY_SIMPLEX,.45,(240,240,240),1)
  assert cv2.imwrite(str(out/f'raw_conditions_{k+1}.png'),canvas)
def paired():
 colors=np.array([[0,0,0],[0,180,0],[0,140,255],[255,255,255]],np.uint8)
 for k in range(3):
  canvas=np.full((5*192,4*224,3),25,np.uint8)
  for n,r in enumerate(rows[k*10:(k+1)*10]):
   y=(n%5)*192;x=(n//5)*448
   rawim=sanitized(root/'freeze'/r['raw_frame'])
   c=r['clip_id'];rid=r['review_id'];sg=cv2.imread(str(root/'inference'/c/'review_masks'/(rid+'.png')),0);assert sg is not None
   h,w=sg.shape;sg=cv2.resize(sg,(224,168),interpolation=cv2.INTER_NEAREST)
   overlay=rawim.copy();mask=sg>0;overlay[mask]=cv2.addWeighted(rawim,.60,colors[sg],.40,0)[mask]
   with (root/'inference'/c/'tracks.csv').open() as f: tr=list(csv.DictReader(f))
   for b in tr:
    if b['variant']!='DS_Track_A' or b['source_frame']!=r['source_frame']:continue
    a=(int(float(b['x1'])*224/w),int(float(b['y1'])*168/h));z=(int(float(b['x2'])*224/w),int(float(b['y2'])*168/h))
    cv2.rectangle(overlay,a,z,(0,255,255),1)
   canvas[y:y+168,x:x+224]=rawim;canvas[y:y+168,x+224:x+448]=overlay
   cv2.putText(canvas,rid+' raw | prediction',(x+3,y+185),cv2.FONT_HERSHEY_SIMPLEX,.45,(240,240,240),1)
  assert cv2.imwrite(str(out/f'paired_audit_{k+1:02}.png'),canvas)
if sys.argv[1]=='raw':raw()
else:paired()

