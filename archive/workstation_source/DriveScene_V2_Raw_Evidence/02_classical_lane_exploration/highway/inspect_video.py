import cv2
import numpy as np
from pathlib import Path

p=Path(__file__).parent
cap=cv2.VideoCapture(str(p/'full_default.mp4'))
assert cap.isOpened()
n=int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
fps=cap.get(cv2.CAP_PROP_FPS)
print(f'Video {n} frames at {fps:.3f} fps, {n/fps:.2f}s')
tiles=[]
for i in np.linspace(0,n-1,12,dtype=int):
    cap.set(cv2.CAP_PROP_POS_FRAMES,int(i))
    ok,f=cap.read()
    assert ok, i
    # Preserve the actual overlay plus diagnostic panels.
    t=cv2.resize(f,(640,450),interpolation=cv2.INTER_AREA)
    cv2.rectangle(t,(0,420),(640,450),(0,0,0),-1)
    cv2.putText(t,f'Frame {i} | {i/fps:.1f}s',(10,441),cv2.FONT_HERSHEY_SIMPLEX,.6,(255,255,255),1,cv2.LINE_AA)
    tiles.append(t)
cap.release()
sheet=np.vstack([np.hstack(tiles[i:i+3]) for i in range(0,12,3)])
assert cv2.imwrite(str(p/'full_default_contact_sheet.jpg'),sheet)
print('Saved full_default_contact_sheet.jpg')
