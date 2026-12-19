from pathlib import Path
import csv,json,collections,math,numpy as np
X=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase9_Evidence/9X')
OUT=X.parent.parent/'DriveScene_Phase9_Report_Review'
def rows(p):
    with p.open(newline='') as f:return list(csv.DictReader(f))
def key(r):return (r['episode'],r['frame'],r['track_id'],r['reference_id'],r['uncertainty_method'])
out=[]
for variant in ('original','adapted'):
    p=X/variant/'9F/holdout'
    archive={key(r):r for r in rows(p/'coverage_risk.csv')}
    groups=collections.defaultdict(list)
    for r in rows(p/'future_geometry.csv'):groups[key(r)].append(r)
    assert set(groups)==set(archive)
    for k,rr in groups.items():
        assert len(rr)==6
        a=archive[k];scores=[]
        for r in rr:
            theta=float(r['yaw']);R=np.array([[math.cos(theta),-math.sin(theta)],[math.sin(theta),math.cos(theta)]])
            error=np.array([float(r['reference_x'])-float(r['pred_x']),float(r['reference_y'])-float(r['pred_y'])])@R
            S=np.array([[float(r['Sxx']),float(r['Sxy'])],[float(r['Sxy']),float(r['Syy'])]])
            scores.append(float(np.sqrt(max(0,error@np.linalg.solve(S,error)))))
        out.append(dict(variant=variant,episode=k[0],frame=k[1],track_id=k[2],reference_id=k[3],method=k[4],archive_joint=int(a['joint_covered']),unit_ellipse_joint=int(max(scores)<=1+1e-10),unit_ellipse_point=sum(s<=1+1e-10 for s in scores)/6,max_score=max(scores),mean_area_m2=a['mean_area_m2']))
    print(variant,len(groups),'matched uncertainty windows',flush=True)
with (OUT/'uncertainty_membership_audit.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
for v in ('original','adapted'):
    for m in sorted({r['method'] for r in out}):
        rr=[r for r in out if r['variant']==v and r['method']==m]
        print(v,m,len(rr),'archived',np.mean([r['archive_joint'] for r in rr]),'unit-ellipse',np.mean([r['unit_ellipse_joint'] for r in rr]),'point',np.mean([r['unit_ellipse_point'] for r in rr]),'disagreements',sum(r['archive_joint']!=r['unit_ellipse_joint'] for r in rr),flush=True)
