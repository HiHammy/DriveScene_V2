import cv2
import numpy as np
import sys
from pathlib import Path
p=Path(__file__).parent
for name in sys.argv[1:]:
    cap=cv2.VideoCapture(str(p/(name+'.mp4')))
    assert cap.isOpened(),name
    n=int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps=cap.get(cv2.CAP_PROP_FPS)
    tiles=[]
    for i in np.linspace(0,n-1,12,dtype=int):
        cap.set(cv2.CAP_PROP_POS_FRAMES,int(i))
        ok,f=cap.read()
        assert ok,(name,i)
        t=cv2.resize(f,(640,450),interpolation=cv2.INTER_AREA)
        cv2.rectangle(t,(0,420),(640,450),(0,0,0),-1)
        cv2.putText(t,f'{name} | {i} | {i/fps:.1f}s',(8,441),cv2.FONT_HERSHEY_SIMPLEX,.53,(255,255,255),1,cv2.LINE_AA)
        tiles.append(t)
    cap.release()
    assert cv2.imwrite(str(p/(name+'_contact_sheet.jpg')),np.vstack([np.hstack(tiles[i:i+3]) for i in range(0,12,3)]))
    print(f'{name}: {n} frames, {fps:.3f}fps, {n/fps:.2f}s')
