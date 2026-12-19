#!/usr/bin/env python3
"""Standalone Sobel/HLS -> IPM -> histogram/windows -> quadratic lane demo.
No learned model or temporal smoothing. Optional metric values are assumptions,
not calibrated measurements. Input: image, video, or ordered frame directory.
"""
import argparse
from pathlib import Path
import re
import cv2
import numpy as np


def parse_quad(s):
    v = np.asarray([float(x) for x in s.split(',')], dtype=np.float32)
    if v.size != 8 or np.any(v < 0) or np.any(v > 1):
        raise argparse.ArgumentTypeError('Supply eight normalized values in [0,1]: TL,TR,BR,BL')
    q = v.reshape(4, 2)
    if not cv2.isContourConvex(q) or abs(cv2.contourArea(q)) < .005:
        raise argparse.ArgumentTypeError('Source points must form a nondegenerate convex quadrilateral')
    return q


def put(im, s, xy, color=(255,255,255), scale=.65):
    cv2.putText(im, s, xy, cv2.FONT_HERSHEY_SIMPLEX, scale, (0,0,0), 3, cv2.LINE_AA)
    cv2.putText(im, s, xy, cv2.FONT_HERSHEY_SIMPLEX, scale, color, 1, cv2.LINE_AA)


def lane_frame(frame, a):
    h,w = frame.shape[:2]
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    gx = np.abs(cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3))
    gx = (gx * (255.0 / max(float(gx.max()), 1e-6))).astype(np.uint8)
    hue, light, sat = cv2.split(cv2.cvtColor(frame, cv2.COLOR_BGR2HLS))
    # Local bright paint contrast; use chromatic evidence for yellow.
    k=max(9, int(w/80)|1)
    local=cv2.morphologyEx(light,cv2.MORPH_TOPHAT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)))
    white=(light>=90)&(sat<=120)&(local>=18)
    yellow=(hue>=10)&(hue<=40)&(sat>=85)&(light>=55)&(local>=8)
    binary=(white|yellow).astype(np.uint8)
    src = a.src * np.array([w-1,h-1], np.float32)
    dst = np.float32([[.25*(w-1),0],[.75*(w-1),0],[.75*(w-1),h-1],[.25*(w-1),h-1]])
    roi = np.zeros_like(binary)
    cv2.fillConvexPoly(roi, np.rint(src).astype(np.int32), 1)
    masked = binary & roi
    M = cv2.getPerspectiveTransform(src,dst)
    inv = cv2.getPerspectiveTransform(dst,src)
    warp = cv2.warpPerspective(masked,M,(w,h),flags=cv2.INTER_NEAREST)
    hist = warp[h//2:].sum(axis=0)
    yy,xx = np.nonzero(warp)
    dbg = cv2.cvtColor(warp*255,cv2.COLOR_GRAY2BGR)
    bases = [int(np.argmax(hist[:w//2])), int(np.argmax(hist[w//2:])+w//2)]
    margin = max(12, round(a.margin*w))
    minpix = max(5, round(30*w*h/(1280*720)))
    fits=[]
    for base, side in zip(bases, ['L','R']):
        center=base; inds=[]; bands=0
        if hist[base] == 0:
            fits.append(None); continue
        for i in range(9):
            y0=h-(i+1)*h//9; y1=h-i*h//9
            x0=max(0,center-margin); x1=min(w,center+margin)
            cv2.rectangle(dbg,(x0,y0),(x1-1,y1-1),(65,210,95),2)
            idx=np.flatnonzero((yy>=y0)&(yy<y1)&(xx>=x0)&(xx<x1))
            if len(idx)>=minpix:
                inds.append(idx); bands+=1; center=int(np.mean(xx[idx]))
        if bands < 4:
            fits.append(None); continue
        idx=np.concatenate(inds)
        # Fit in normalized coordinates for numerical conditioning.
        yn=yy[idx]/(h-1); xn=xx[idx]/(w-1)
        fit=np.polyfit(yn,xn,2)
        # Remove extreme residuals once, then refit if enough points remain.
        residual=np.abs(xn-np.polyval(fit,yn))
        keep=residual<=max(.012, 2.5*float(np.median(residual)))
        if keep.sum()>=max(30,minpix*4) and np.ptp(yn[keep])>=.35:
            fit=np.polyfit(yn[keep],xn[keep],2)
        fits.append(fit)
        dbg[yy[idx],xx[idx]]=(45,100,255) if side=='L' else (255,130,40)
    overlay=frame.copy()
    ys=np.linspace(0,1,h)
    valid=all(f is not None for f in fits)
    if valid:
        left,right=(np.polyval(f,ys)*(w-1) for f in fits)
        widths=right-left
        # Reject impossible pairs instead of painting an arbitrary lane polygon.
        valid=bool(np.all(widths>.18*w) and np.all(widths<.9*w)
                   and widths.max()/widths.min()<2.3
                   and np.all(left>=-margin) and np.all(right<w+margin))
    status='LANE FIT ACCEPTED (heuristic)' if valid else 'NO RELIABLE LANE PAIR'
    if valid:
        lp=np.column_stack([left,np.arange(h)]).round().astype(np.int32)
        rp=np.column_stack([right,np.arange(h)]).round().astype(np.int32)
        paint=np.zeros_like(frame)
        cv2.fillPoly(paint,[np.vstack([lp,rp[::-1]])],(35,180,45))
        cv2.polylines(paint,[lp],False,(0,125,255),max(3,w//160),cv2.LINE_AA)
        cv2.polylines(paint,[rp],False,(255,100,20),max(3,w//160),cv2.LINE_AA)
        back=cv2.warpPerspective(paint,inv,(w,h))
        mask=np.any(back>0,axis=2)
        blended=cv2.addWeighted(frame,.65,back,.35,0)
        overlay[mask]=blended[mask]
        cv2.polylines(dbg,[lp,rp],False,(0,210,255),3,cv2.LINE_AA)
        if a.approx_meters:
            # Assumed 3.7m across destination rectangle and 30m along it.
            # Convert normalized x,y polynomial coefficients into meters first.
            sx=3.7/.5; sy=30.
            f=(fits[0]+fits[1])/2
            A,B,C=f[0]*sx/sy**2,f[1]*sx/sy,f[2]*sx
            radius=(1+(2*A*sy+B)**2)**1.5/max(abs(2*A),1e-12)
            ego=np.float32([[[.5*(w-1),src[2,1]]]])
            ego_warp=float(cv2.perspectiveTransform(ego,M)[0,0,0])/(w-1)
            offset=(ego_warp-np.polyval(f,1.))*sx
            put(overlay,f'ASSUMED scale: R={radius:.0f} m | lateral offset={offset:+.2f} m',(12,65),(0,220,255),.62)
    put(overlay,status,(12,32),(90,240,120) if valid else (60,80,255))
    histim=np.zeros((h,w,3),np.uint8)
    norm=hist/max(1,int(hist.max()))
    for x,y in enumerate(norm):
        cv2.line(histim,(x,h-1),(x,h-1-int(y*(h-45))),(220,180,40),1)
    for b in bases:
        if hist[b]>0: cv2.line(histim,(b,20),(b,h-1),(0,210,255),2)
    roiim=frame.copy();cv2.polylines(roiim,[np.rint(src).astype(np.int32)],True,(0,210,255),3)
    panels=[(roiim,'Source ROI'),(cv2.cvtColor(masked*255,cv2.COLOR_GRAY2BGR),'Sobel OR HLS'),(dbg,'Warp + 9 windows'),(histim,'Bottom-half column sum')]
    pw=w//4; ph=max(90,h//4)
    row=[]
    for im,label in panels:
        im=cv2.resize(im,(pw,ph),interpolation=cv2.INTER_AREA)
        put(im,label,(5,19),(255,255,255),max(.35,min(.58,pw/600)))
        row.append(im)
    top=np.hstack(row)
    top=cv2.copyMakeBorder(top,0,0,0,w-top.shape[1],cv2.BORDER_CONSTANT)
    out=np.vstack([top,overlay])
    out=cv2.copyMakeBorder(out,0,out.shape[0]%2,0,out.shape[1]%2,cv2.BORDER_CONSTANT)
    return out,valid


def natural(p):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r'(\d+)',p.name)]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input',required=True,type=Path)
    p.add_argument('--output',type=Path,default=Path('lane_demo.mp4'))
    p.add_argument('--src',type=parse_quad,default=parse_quad('.43,.63,.57,.63,.91,.95,.09,.95'),help='Normalized TL,TR,BR,BL image points; default is a starting guess')
    p.add_argument('--grad-min',type=int,default=20);p.add_argument('--grad-max',type=int,default=100)
    p.add_argument('--sat-min',type=int,default=170);p.add_argument('--margin',type=float,default=.08)
    p.add_argument('--fps',type=float,default=None,help='Output FPS; default source video FPS or 10 for image directory')
    p.add_argument('--max-frames',type=int,default=0,help='0 = all')
    p.add_argument('--approx-meters',action='store_true',help='Show unvalidated 3.7m lane / 30m span assumptions')
    a=p.parse_args()
    if not a.input.exists():p.error(f'Input not found: {a.input}')
    if not (0<=a.grad_min<=a.grad_max<=255 and 0<=a.sat_min<=255 and 0<a.margin<.5) or (a.fps is not None and a.fps<=0) or a.max_frames<0:
        p.error('Invalid threshold, margin, FPS, or frame limit')
    images={'.jpg','.jpeg','.png','.bmp','.webp'}
    cap=None
    if a.input.is_dir():
        files=sorted([f for f in a.input.iterdir() if f.suffix.lower() in images],key=natural)
        frames=(cv2.imread(str(f)) for f in files);fps=a.fps or 10.
    elif a.input.suffix.lower() in images:
        frames=iter([cv2.imread(str(a.input))]);fps=a.fps or 10.
    else:
        cap=cv2.VideoCapture(str(a.input))
        if not cap.isOpened():p.error('Cannot open video')
        fps=a.fps or cap.get(cv2.CAP_PROP_FPS) or 10.
        def video_frames():
            while True:
                ok,frame=cap.read()
                if not ok:break
                yield frame
        frames=video_frames()
    a.output.parent.mkdir(parents=True,exist_ok=True)
    writer=None;n=0;accepted=0
    try:
        for frame in frames:
            if frame is None:raise RuntimeError('Could not decode an input frame')
            out,ok=lane_frame(frame,a)
            if n==0:
                if not cv2.imwrite(str(a.output.with_suffix('.jpg')),out):raise RuntimeError('Preview write failed')
                writer=cv2.VideoWriter(str(a.output),cv2.VideoWriter_fourcc(*'mp4v'),fps,(out.shape[1],out.shape[0]))
                if not writer.isOpened():raise RuntimeError('Could not open output video')
            writer.write(out);n+=1;accepted+=int(ok)
            if n%50==0:print(f'Frames {n} | heuristic accepts {accepted}',flush=True)
            if a.max_frames and n>=a.max_frames:break
    finally:
        if writer is not None:writer.release()
        if cap is not None:cap.release()
    if not n:raise SystemExit('No frames found')
    print(f'Frames: {n}; accepted lane pairs: {accepted}/{n} ({100*accepted/n:.1f}%)')
    print('Acceptance is NOT accuracy; no ground truth comparison performed.')
    print(f'Video: {a.output}\nFirst-frame preview: {a.output.with_suffix(".jpg")}')

if __name__=='__main__':main()
