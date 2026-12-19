"""Temporal lane tracking experiment. No original source changes; no metric claims.
Reuses the existing candidate extractor, tracks polynomials and labels stale estimates.
"""
from pathlib import Path
import cv2, numpy as np, argparse, csv, sys, types, time
p=Path(__file__).resolve().parent
base=p.parent.parent/'classical_lane_baseline.py'
source=base.read_text(encoding='utf-8-sig')
assert source.count('return out,valid')==1
m=types.ModuleType('baseline_exposed')
exec(compile(source.replace('return out,valid','return out,valid,warp,inv,fits'),str(base),'exec'),m.__dict__)
out=p/'temporal'
out.mkdir(exist_ok=True)
anchors=np.array([0.,.25,.5,.75,1.])
grid=np.linspace(0,1,101)

def plausible(fits):
    if fits is None or any(f is None for f in fits): return False
    l,r=np.array([np.polyval(f,grid) for f in fits])
    w=r-l
    return bool(np.all(w>.18) and np.all(w<.90) and w.max()/w.min()<2.3 and np.all(l>=-.08) and np.all(r<1.08))

def distance(a,b):
    return float(np.max(np.abs(np.array([np.polyval(f,anchors) for f in a])-np.array([np.polyval(f,anchors) for f in b]))))

def guided(warp,prev):
    h,w=warp.shape
    yy,xx=np.nonzero(warp)
    xn=xx/(w-1);yn=yy/(h-1)
    results=[]
    for fit in prev:
        delta=np.abs(xn-np.polyval(fit,yn))
        pts=[]
        for i in range(9):
            q=(yn>=i/9)&(yn<(i+1)/9)&(delta<.045)
            if q.sum()>=max(12,round(25*w*h/(1280*720))):
                pts.append([np.median(yn[q]),np.median(xn[q])])
        if len(pts)<4:return None
        pts=np.asarray(pts)
        if np.ptp(pts[:,0])<.36:return None
        fit=np.polyfit(pts[:,0],pts[:,1],2)
        if np.median(np.abs(pts[:,1]-np.polyval(fit,pts[:,0])))>.018:return None
        results.append(fit)
    if not plausible(results) or distance(results,prev)>.065:return None
    return np.asarray(results)

def render(frame,inv,fits,status,age):
    h,w=frame.shape[:2]; im=frame.copy()
    if fits is not None:
        yy=np.arange(h)
        pts=[np.column_stack([np.polyval(f,yy/(h-1))*(w-1),yy]).round().astype(np.int32) for f in fits]
        paint=np.zeros_like(frame)
        fill=(35,180,45) if status!='HELD' else (0,170,230)
        cv2.fillPoly(paint,[np.vstack([pts[0],pts[1][::-1]])],fill)
        for pt,c in zip(pts,[(0,125,255),(255,100,20)]):cv2.polylines(paint,[pt],False,c,6,cv2.LINE_AA)
        back=cv2.warpPerspective(paint,inv,(w,h))
        mask=np.any(back>0,axis=2)
        im[mask]=cv2.addWeighted(frame,.65,back,.35,0)[mask]
    msg=status if status!='HELD' else f'HELD / NOT OBSERVED ({age})'
    m.put(im,msg,(12,32),(0,220,255) if status=='HELD' else (100,240,120) if fits is not None else (60,80,255))
    return im

def run(name):
    cap=cv2.VideoCapture(str(p/(name+'.mp4')))
    assert cap.isOpened(),name
    fps=cap.get(cv2.CAP_PROP_FPS)
    n=int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    args=argparse.Namespace(src=m.parse_quad('.43,.63,.57,.63,.91,.95,.09,.95'),grad_min=20,grad_max=100,sat_min=170,margin=.08,approx_meters=False)
    prev=None; age=0; writer=None; rows=[]; samples=[]
    sample_ids=set(np.linspace(0,n-1,12,dtype=int))
    start=time.monotonic()
    maxhold=max(1,round(.20*fps))
    stats={k:0 for k in ['RAW','GUIDED','HELD','REJECT']}
    i=0
    try:
        while True:
            ok,frame=cap.read()
            if not ok:break
            raw,valid,warp,inv,fits=m.lane_frame(frame,args)
            candidate=np.asarray(fits) if valid else None
            status='REJECT'
            if candidate is not None and (prev is None or distance(candidate,prev)<=.085):
                status='RAW'
            elif prev is not None:
                candidate=guided(warp,prev)
                if candidate is not None:status='GUIDED'
            if status in ['RAW','GUIDED']:
                prev=candidate if prev is None else .65*prev+.35*candidate
                age=0
            elif prev is not None and age<maxhold:
                age+=1;status='HELD'
            else:
                prev=None;age=0
            stats[status]+=1
            temporal=render(frame,inv,prev,status,age)
            # Side-by-side image, not double-width diagnostics.
            h,w=frame.shape[:2]
            ph=max(90,h//4)
            lhs=raw[ph:ph+h,:w]
            left=cv2.resize(lhs,(640,360))
            right=cv2.resize(temporal,(640,360))
            pair=np.hstack([left,right])
            m.put(pair,'INDEPENDENT FRAME',(10,345),scale=.6)
            m.put(pair,'TEMPORAL VARIANT',(650,345),scale=.6)
            if writer is None:
                writer=cv2.VideoWriter(str(out/(name+'_temporal_compare.mp4')),cv2.VideoWriter_fourcc(*'mp4v'),fps,(1280,360))
                assert writer.isOpened()
            writer.write(pair)
            if i in sample_ids:
                cv2.rectangle(pair,(0,0),(1280,18),(0,0,0),-1)
                m.put(pair,f'Frame {i} | {i/fps:.1f}s',(10,15),scale=.48)
                samples.append(pair)
            rows.append((i,int(valid),status,age))
            i+=1
            if i%150==0:print(name,i,stats,flush=True)
    finally:
        cap.release()
        if writer is not None:writer.release()
    assert i==n,(i,n)
    with (out/(name+'_states.csv')).open('w',newline='') as f:
        c=csv.writer(f);c.writerow(['frame','baseline_accept','temporal_state','hold_age']);c.writerows(rows)
    assert cv2.imwrite(str(out/(name+'_contact_sheet.jpg')),np.vstack(samples))
    raw_count=sum(r[1] for r in rows)
    print(f'FINAL {name} frames={n} baseline={raw_count} temporal={stats} observed={stats["RAW"]+stats["GUIDED"]} runtime_s={time.monotonic()-start:.1f}',flush=True)
    print('Observed = current-frame pixel-supported fit, not accuracy. Held = no new accepted evidence.',flush=True)

for name in sys.argv[1:]:run(name)
