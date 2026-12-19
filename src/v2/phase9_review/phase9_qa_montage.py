"""Compact visual inspection sheet, not a report plate."""
from pathlib import Path
import cv2,numpy as np
R=Path(__file__).resolve().parent
paths=sorted((R/'downstream_cases').glob('*.png'))+[R/'uncertainty_coverage_correction.png',R/'9H_weather_raw_tracking.png']
panels=[]
for p in paths:
    a=cv2.imread(str(p));assert a is not None
    scale=min(790/a.shape[1],570/a.shape[0])
    a=cv2.resize(a,None,fx=scale,fy=scale,interpolation=cv2.INTER_AREA)
    b=np.full((600,800,3),255,np.uint8)
    cv2.putText(b,p.name,(8,20),cv2.FONT_HERSHEY_SIMPLEX,.55,(0,0,0),1,cv2.LINE_AA)
    b[28:28+a.shape[0],:a.shape[1]]=a
    panels.append(b)
while len(panels)%2: panels.append(np.full_like(panels[0],255))
assert cv2.imwrite(str(R/'qa_downstream_montage.png'),np.vstack([np.hstack(panels[i:i+2]) for i in range(0,len(panels),2)]))
