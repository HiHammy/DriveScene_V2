from pathlib import Path
import cv2
import numpy as np
import sys
import argparse
import types

p=Path(__file__).resolve().parent
base=p.parent.parent/'classical_lane_baseline.py'
source=base.read_text(encoding='utf-8-sig')
old="""    sat = cv2.cvtColor(frame, cv2.COLOR_BGR2HLS)[:,:,2]
    binary = (((gx >= a.grad_min) & (gx <= a.grad_max)) | (sat >= a.sat_min)).astype(np.uint8)"""
new="""    hue, light, sat = cv2.split(cv2.cvtColor(frame, cv2.COLOR_BGR2HLS))
    # Local bright paint contrast; use chromatic evidence for yellow.
    k=max(9, int(w/80)|1)
    local=cv2.morphologyEx(light,cv2.MORPH_TOPHAT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)))
    white=(light>=90)&(sat<=120)&(local>=18)
    yellow=(hue>=10)&(hue<=40)&(sat>=85)&(light>=55)&(local>=8)
    binary=(white|yellow).astype(np.uint8)"""
assert source.count(old)==1
orig=types.ModuleType('orig')
alt=types.ModuleType('alt')
exec(compile(source,str(base),'exec'),orig.__dict__)
exec(compile(source.replace(old,new),str(base),'exec'),alt.__dict__)
args=argparse.Namespace(src=orig.parse_quad('.43,.63,.57,.63,.91,.95,.09,.95'),grad_min=20,grad_max=100,sat_min=170,margin=.08,approx_meters=False)
out=p/'paint_comparison'
out.mkdir(exist_ok=True)
altpath=out/'classical_lane_paint_variant.py'
altpath.write_text(source.replace(old,new),encoding='utf-8')
for name in ['udacity_project_video','challenge_video','harder_challenge_video']:
    cap=cv2.VideoCapture(str(p/(name+'.mp4')))
    assert cap.isOpened()
    n=int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    sample=np.linspace(0,n-1,48,dtype=int)
    scores=np.zeros(2,dtype=int)
    rows=[]
    for j,i in enumerate(sample):
        cap.set(cv2.CAP_PROP_POS_FRAMES,int(i))
        ok,f=cap.read()
        assert ok,(name,i)
        x,a=orig.lane_frame(f,args)
        y,b=alt.lane_frame(f,args)
        scores+=np.array([a,b],int)
        if j%5==0:
            tiles=[]
            for im,lab in [(x,'Original'),(y,'Paint filter')]:
                im=cv2.resize(im,(640,450),interpolation=cv2.INTER_AREA)
                cv2.rectangle(im,(0,420),(640,450),(0,0,0),-1)
                cv2.putText(im,f'{lab} | Frame {i}',(8,441),cv2.FONT_HERSHEY_SIMPLEX,.65,(255,255,255),1,cv2.LINE_AA)
                tiles.append(im)
            rows.append(np.hstack(tiles))
    cap.release()
    assert cv2.imwrite(str(out/(name+'_compare.jpg')),np.vstack(rows))
    print(f'{name}: original {scores[0]}/48 | paint {scores[1]}/48',flush=True)
print('Development comparison only; acceptance is not accuracy.',flush=True)
