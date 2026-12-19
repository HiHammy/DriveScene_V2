"""Second 9C-B attempt: causal flat-ground and detection bottom-contact cues.
Development only, no claim of true traversability or deployable safety.
"""
from phase9_CB_diagnose import *
from pathlib import Path
O=OUT/'attempt2';O.mkdir(exist_ok=False)
res=[]
for j,ep in enumerate(sorted(DATA.iterdir())):
    R,rr,refs=source(ep)
    for r in rr:
        T,d,sem,st,t,det,rf,ro=load(ep,r,refs);box,core=masks(det)
        rz=R@T[:3,:3].T
        with np.errstate(divide='ignore',invalid='ignore'):ground=-T[2,3]/rz[:,:,2]
        valid=np.isfinite(ground)&(ground>=1)&(ground<80)
        pts=rz*ground[:,:,None]+T[:3,3]
        road=np.isin(sem,[1,2,3])
        # Candidate actor depth from bottom-center camera ray projected to assumed
        # flat plane; no simulator actor or depth reference enters prediction.
        masks_occ={False:np.zeros(S.shape,bool),True:np.zeros(S.shape,bool)}
        for b in det:
            x1,y1,x2,y2=[b[k] for k in ('x1','y1','x2','y2')]
            if min(x2-x1,y2-y1)<12:continue
            u,v=(x1+x2)/2,y2-2
            ix=int(np.clip(round((u-2)/4),0,U.shape[1]-1));iy=int(np.clip(round((v-2)/4),0,V.shape[0]-1))
            z=ground[iy,ix]
            if not np.isfinite(z) or not 1<=z<80:continue
            for gate in (False,True):
                m=(U>=x1+.2*(x2-x1))&(U<=x2-.2*(x2-x1))&(V>=y1+.2*(y2-y1))&(V<=y2-.2*(y2-y1))
                if gate:m&=sem==0
                p=rz[m]*z+T[:3,3];p=p[(p[:,2]>.25)&(p[:,2]<4)]
                masks_occ[gate]|=raster(p[:,:2])
        for name,free,occ in [('plane_road_boxcontact_gated',valid&road&~box,masks_occ[True]),('plane_road_boxcontact_ungated',valid&road&~box,masks_occ[False]),('plane_road_only',valid&road&~box,np.zeros(S.shape,bool))]:
            pf=raster(pts[free,:2])&~occ;res.append(dict(episode=ep.name,cohort=cohort(ep),frame=r['frame'],variant=name,**metrics(pf,occ,rf,ro)))
    print('9C-B attempt2',j+1,'/40',flush=True)
with (O/'per_frame.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(res[0]));w.writeheader();w.writerows(res)
summary={}
for c in ('fit','validation'):
    summary[c]={}
    for name in sorted({r['variant'] for r in res}):
        rr=[r for r in res if r['cohort']==c and r['variant']==name];z={k:sum(r[k] for r in rr) for k in metrics(np.zeros(S.shape,bool),np.zeros(S.shape,bool),np.zeros(S.shape,bool),np.zeros(S.shape,bool))}
        z.update(frames=len(rr),free_recall=z['free_tp']/max(1,z['free_ref']),occ_recall=z['occ_tp']/max(1,z['occ_ref']),false_free=z['free_false']/max(1,z['occ_ref']),free_known_precision=z['free_tp']/max(1,z['free_tp']+z['free_false']),occ_known_precision=z['occ_tp']/max(1,z['occ_tp']+z['occ_false']));summary[c][name]=z
dump(O/'summary.json',dict(status='PASS_EXECUTION',scope='Development-only flat-plane and bottom contact proxy; no fresh holdout, no promotion. Surface approximation not true footprint or traversability.',results=summary))
print(json.dumps(summary['validation'],indent=2),flush=True)
