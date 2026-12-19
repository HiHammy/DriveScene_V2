"""Image-driven vanishing point ROI diagnostic; fixed rules, development split only."""
from pathlib import Path
import csv,types,time
from collections import defaultdict,Counter
p=Path(__file__).resolve().parent
o=types.ModuleType('oracle_defs');o.__dict__['__file__']=str(p/'oracle_geometry.py')
exec(compile((p/'oracle_geometry.py').read_text(encoding='utf-8-sig').split('configs=[')[0],'<defs>','exec'),o.__dict__)
np,cv2,argparse=o.np,o.cv2,o.argparse
# Reuse original image evidence, not the oracle injection.
m=types.ModuleType('base')
exec(compile(o.source.replace('return out,valid','return out,valid,warp,inv,fits'),'<base>','exec'),m.__dict__)
out=p/'adaptive_roi';out.mkdir(exist_ok=True)
lsd=cv2.createLineSegmentDetector(cv2.LSD_REFINE_STD)
default='.43,.63,.57,.63,.91,.95,.09,.95'
def estimate(frame):
    w,h=512,288
    g=cv2.cvtColor(cv2.resize(frame,(w,h),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY)
    lines=lsd.detect(g)[0]
    if lines is None:return None
    groups=[[],[]]
    for x1,y1,x2,y2 in lines.reshape(-1,4):
        dx=x2-x1;dy=y2-y1;length=float(np.hypot(dx,dy))
        if length<22 or min(y1,y2)<.40*h or max(y1,y2)>.93*h:continue
        if abs(dy)<.30*length or abs(dx)<.18*length:continue
        a=float(dx/dy);b=float(x1-a*y1)
        xb=a*.9*h+b
        if a<0 and xb<.55*w:side=0
        elif a>0 and xb>.45*w:side=1
        else:continue
        groups[side].append((a,b,length))
    if min(map(len,groups))<2:return None
    L=np.array(sorted(groups[0],key=lambda q:-q[2])[:25]);R=np.array(sorted(groups[1],key=lambda q:-q[2])[:25])
    yy=(R[None,:,1]-L[:,None,1])/(L[:,None,0]-R[None,:,0])
    xx=L[:,None,0]*yy+L[:,None,1]
    good=(xx>.20*w)&(xx<.80*w)&(yy>.22*h)&(yy<.65*h)
    pts=np.column_stack([xx[good],yy[good]])
    if len(pts)<4:return None
    # Score candidate consensus on BOTH sides, normalized line residual.
    q=pts
    def count(A):
        dist=np.abs(q[:,0,None]-q[:,1,None]*A[None,:,0]-A[None,:,1])/np.sqrt(1+A[None,:,0]**2)
        return (dist<=7).sum(1)
    cL=count(L);cR=count(R);score=np.minimum(cL,cR)*2+.25*(cL+cR)
    best=int(np.argmax(score))
    if min(cL[best],cR[best])<2:return None
    v=q[best]/[w,h]
    yt=float(np.clip(v[1]+.15,.48,.72))
    # Trapezoid top follows vanishing point toward lower image center.
    frac=(yt-v[1])/(.95-v[1])
    cx=float(v[0]+(.5-v[0])*frac)
    half=float(np.clip(.41*frac,.055,.20))
    vals=[cx-half,yt,cx+half,yt,.91,.95,.09,.95]
    if min(vals)<0 or max(vals)>1:return None
    return m.parse_quad(','.join(map(str,vals)))
with (o.root/'data/manifests/v2/bdd100k_lane_split.csv').open(newline='') as f:dev=[r for r in csv.DictReader(f) if r['split']=='dev']
counts=defaultdict(Counter);rows=[];tiles=[];t0=time.monotonic()
sample=set(np.linspace(0,len(dev)-1,12,dtype=int))
for i,r in enumerate(dev):
    f=cv2.imread(str(o.root/r['image_path']));assert f is not None
    h,w=f.shape[:2]
    gt,_,_=o.masks(o.root/r['label_path'],w,h);gt=o.resized(gt)
    dist=cv2.distanceTransform((~gt).astype(np.uint8),cv2.DIST_L2,cv2.DIST_MASK_PRECISE) if np.any(gt) else np.full(o.size[::-1],1e6)
    adaptive=estimate(f)
    vals=[];panels=[]
    for name,src in [('fixed',m.parse_quad(default)),('adaptive',adaptive if adaptive is not None else m.parse_quad(default))]:
        a=argparse.Namespace(src=src,grad_min=20,grad_max=100,sat_min=170,margin=.08,approx_meters=False)
        diag,ok,warp,inv,fits=m.lane_frame(f,a)
        proximity=o.support(fits,inv,w,h,dist) if ok else 0.
        supported=bool(ok and proximity>=.7)
        for group in ['all','scene:'+r['scene'],'time:'+r['timeofday'],'vp:'+('found' if adaptive is not None else 'fallback')]:
            c=counts[group,name];c['n']+=1;c['accepted']+=int(ok);c['supported']+=int(supported)
        vals.extend([int(ok),proximity,int(supported)])
        if i in sample:
            im=cv2.resize(diag,(512,360));cv2.putText(im,name,(5,20),cv2.FONT_HERSHEY_SIMPLEX,.5,(0,255,255),1,cv2.LINE_AA);panels.append(im)
    rows.append([r['sample_id'],int(adaptive is not None),*vals])
    if panels:tiles.append(np.hstack(panels))
    if (i+1)%200==0:print('Processed',i+1,'/',len(dev),'seconds',round(time.monotonic()-t0,1),flush=True)
with (out/'summary.csv').open('w',newline='') as f:
    wr=csv.writer(f);wr.writerow(['group','method','images','accepted','supported'])
    for (group,name),c in sorted(counts.items()):
        wr.writerow([group,name,c['n'],c['accepted'],c['supported']])
        if group=='all' or group.startswith('vp:'):print(group,name,dict(c),flush=True)
with (out/'per_image.csv').open('w',newline='') as f:
    wr=csv.writer(f);wr.writerow(['id','adaptive_vp_found','fixed_accept','fixed_near4','fixed_supported','adaptive_accept','adaptive_near4','adaptive_supported']);wr.writerows(rows)
for j in range(0,len(tiles),4):cv2.imwrite(str(out/f'review_{j//4+1}.jpg'),np.vstack(tiles[j:j+4]))
print('FINISHED',round(time.monotonic()-t0,1),'seconds; image-only adaptive ROI, optimistic support not ego accuracy.',flush=True)
