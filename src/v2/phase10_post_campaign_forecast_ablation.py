"""Phase 10 new, frozen, cache-only forecast ablation; local data only."""
import csv, hashlib, json, sys, time
from collections import defaultdict, Counter
from pathlib import Path
import numpy as np
from phase4_diagnostic_metrics import assign

BASE=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase10_Footage')
OLD=BASE/'Phase10_Campaign_20261218_1045'/'E_tesla_repair_v2'
OUT=BASE/'Phase10_Research_Forecast_v1'
VS=('D8_M0','D8_M8')
HS=(.5,1.,2.)
MS=('CP','CV','KF','robust','CA','CA_blend25')
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    return h.hexdigest()
def load(p):return json.loads(p.read_text())
def put(name,d):
    p=OUT/name;t=p.with_suffix('.tmp');t.write_text(json.dumps(d,indent=2,allow_nan=False)+'\n');t.replace(p)
def read(p):
    with p.open(newline='') as f:return list(csv.DictReader(f))
def center(b):
    b=np.asarray(b,float);return (b[:2]+b[2:])/2.
def box(row):return np.array([float(row[k]) for k in ('x1','y1','x2','y2')],dtype=np.float32)
def fit(x,t,dt):
    # Anchored models: observed endpoint fixed, only past data used.
    q=t-t[-1];y=x-x[-1]
    v=(q[:,None]*y).sum(0)/(q@q)
    cv=x[-1]+dt[:,None]*v
    a=np.column_stack((q,.5*q*q));coef=np.linalg.lstsq(a,y,rcond=None)[0]
    ca=x[-1]+np.column_stack((dt,.5*dt*dt))@coef
    return cv,ca,.75*cv+.25*ca
def err(p,y):
    e=np.linalg.norm(p-y,axis=1);return float(e.mean()),float(e[-1])
def write(name,rows):
    assert rows
    with (OUT/name).open('x',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def main():
    e=load(OLD/'receipt.json');assert e['status']=='PASS' and e['completed_clips']==73
    assert sha(OLD/'result.json')==e['result_sha']
    assert sha(OLD/'protocol.json')==e['e_protocol_sha']
    t=np.linspace(-2,0,17);x=np.column_stack((3*t+t*t,7*t-.5*t*t))
    dt=np.array([.5,1.,2.]);cv,ca,blend=fit(x,t,dt)
    assert np.allclose(ca,np.column_stack((3*dt+dt*dt,7*dt-.5*dt*dt)))
    assert np.allclose(blend,.75*cv+.25*ca)
    protocol=dict(status='FROZEN',source_sha=sha(Path(__file__)),input_receipt_sha=sha(OLD/'receipt.json'),input_result_sha=e['result_sha'],clip_roster=73,variants=list(VS),horizons_s=list(HS),methods=list(MS),history='actual PTS, <=2sec past, >=5 samples for CA; shared both-variant support for all 6 methods',reference='Same-class detector IoU>=0.3 assignment on 2Hz endpoints, confidence>=0.4; detector proxies only',ca='Anchored quadratic least squares; CA_blend25=0.75*CV+0.25*CA; fixed before evaluation, never selected against test',checks='Every consumed input hash, exact CP/CV recomputation tolerance 1e-5 px, pair comparisons only on matched anchors, report clip and chronology-group denominators',limits='All groups development only; no independently verified identity/metric target or promotion; no training, no raw footage export')
    assert not (OUT/'protocol.json').exists()
    put('protocol.json',protocol)
    dirs=sorted(p for p in OLD.iterdir() if p.is_dir() and (p/'complete.json').is_file());assert len(dirs)==73
    allrows=[];coverage=[];baseline=[];max_diff=0.;nchecked=0
    for ix,p in enumerate(dirs):
        m=load(p/'complete.json');cid=m['candidate_id'];assert p.name==cid
        for n in ('frames.csv','detections.csv','tracks.csv','forecast_proxy.csv'):
            assert sha(p/n)==m['hashes'][n],(cid,n)
        fr=read(p/'frames.csv');ts=np.array([float(r['container_pts_s']) for r in fr]);assert len(ts)==m['frames'] and np.all(np.diff(ts)>0)
        dets=defaultdict(list);raw={};links={};history=defaultdict(list);look={}
        for r in read(p/'detections.csv'):
            i=int(r['sample_idx']);k=int(r['detection_id'])
            if i%4==0 and float(r['confidence'])>=.4:
                b=box(r);dets[i].append(dict(id=k,class_id=int(r['class_id']),box=b));raw[i,k]=center(b)
        for i in range(4,len(ts),4):
            a,b=dets[i-4],dets[i]
            for ai,bi in assign(a,b,thr=.3):links[i-4,a[ai]['id']]=(i,b[bi]['id'])
        for r in read(p/'tracks.csv'):
            v=r['variant'];i=int(r['sample_idx']);k=int(r['detection_id']);tid=int(r['track_id'])
            if v in VS:
                history[v,tid].append((i,center(box(r))));look[v,i,k]=tid
        hist={k:(np.array([a for a,b in v]),np.stack([b for a,b in v])) for k,v in history.items()}
        eligible={v:{} for v in VS};possible=Counter();caeligible={v:{} for v in VS}
        for r in read(p/'forecast_proxy.csv'):
            v=r['variant'];i=int(r['anchor_idx']);k=int(r['anchor_det']);h=float(r['horizon_s'])
            key=(i,k,h);possible[v,h]+=1
            if r['joint_eligible']!='1':continue
            hops=int(round(h*2));end=i+4*hops
            cur=(i,k);y=[]
            for _ in range(hops):cur=links[cur];y.append(raw[cur])
            y=np.asarray(y);dt=ts[i+4:end+1:4]-ts[i]
            tid=look[v,i,k];jj,xx=hist[v,tid];mask=(jj<=i)&(ts[i]-ts[jj]<=2.+1e-9)
            q=jj[mask];x=xx[mask];tt=ts[q]
            assert len(q)>=2 and q[-1]==i and np.allclose(x[-1],raw[i,k])
            rel=tt-tt[-1];vel=(rel[:,None]*(x-x[-1])).sum(0)/(rel@rel)
            cp=np.broadcast_to(x[-1],y.shape);cv=x[-1]+dt[:,None]*vel
            results={}
            for method,pred in [('CP',cp),('CV',cv)]:
                ade,fde=err(pred,y)
                for metric,s in [('ADE',ade),('FDE',fde)]:
                    old=float(r[f'{method}_{metric}_px']);diff=abs(old-s);max_diff=max(max_diff,diff);nchecked+=1
                    assert diff<=1e-5,(cid,v,key,method,metric,old,s,diff)
            for method in MS[:4]:
                results[method]=(float(r[method+'_ADE_px']),float(r[method+'_FDE_px']))
            eligible[v][key]=results.copy()
            if len(q)>=5:
                _,ca,bl=fit(x,tt,dt)
                results['CA']=err(ca,y);results['CA_blend25']=err(bl,y)
                caeligible[v][key]=results
        for h in HS:
            common=set(eligible[VS[0]])&set(eligible[VS[1]])
            common={key for key in common if key[2]==h}
            commonca=(set(caeligible[VS[0]])&set(caeligible[VS[1]]))&common
            coverage.append(dict(clip=cid,group=m['group'],cluster=m['cluster'],horizon_s=h,possible_M0=possible[VS[0],h],possible_M8=possible[VS[1],h],joint_M0=sum(k[2]==h for k in eligible[VS[0]]),joint_M8=sum(k[2]==h for k in eligible[VS[1]]),common_baseline=len(common),common_CA=len(commonca)))
            for key in sorted(common):
                i,k,_=key
                for v in VS:
                    a=eligible[v][key]
                    baseline.append(dict(clip=cid,group=m['group'],cluster=m['cluster'],anchor_idx=i,anchor_det=k,horizon_s=h,variant=v,**{f'{method}_{metric}_px':a[method][n] for method in MS[:4] for n,metric in enumerate(('ADE','FDE'))}))
            for key in sorted(commonca):
                i,k,_=key
                for v in VS:
                    a=caeligible[v][key]
                    allrows.append(dict(clip=cid,group=m['group'],cluster=m['cluster'],anchor_idx=i,anchor_det=k,horizon_s=h,variant=v,**{f'{method}_{metric}_px':a[method][n] for method in MS for n,metric in enumerate(('ADE','FDE'))}))
        if (ix+1)%5==0 or ix==0 or ix+1==len(dirs):
            put('progress.json',dict(completed_clips=ix+1,total_clips=len(dirs),common_CA_rows=len(allrows),common_base_rows=len(baseline),max_replay_difference_px=max_diff))
            print('completed',ix+1,'/',len(dirs),'common CA rows',len(allrows),flush=True)
    write('matched_anchor_baselines.csv',baseline);write('matched_anchor_all_methods.csv',allrows);write('coverage.csv',coverage)
    agg=[]
    for cohort,rs,methods in [('common_baseline',baseline,MS[:4]),('common_CA',allrows,MS)]:
        scopes=['ALL']+sorted({r['group'] for r in rs})
        for g in scopes:
            for h in HS:
                for v in VS:
                    rr=[r for r in rs if (g=='ALL' or r['group']==g) and r['horizon_s']==h and r['variant']==v]
                    if not rr:continue
                    for method in methods:
                        ade=[r[method+'_ADE_px'] for r in rr];fde=[r[method+'_FDE_px'] for r in rr]
                        clips=defaultdict(list)
                        for r,y in zip(rr,fde):clips[r['clip']].append(y)
                        agg.append(dict(cohort=cohort,group=g,horizon_s=h,variant=v,method=method,anchors=len(rr),clips=len(clips),clusters=len({r['cluster'] for r in rr}),mean_ADE_px=float(np.mean(ade)),mean_FDE_px=float(np.mean(fde)),median_FDE_px=float(np.median(fde)),equal_clip_mean_FDE_px=float(np.mean([np.mean(a) for a in clips.values()]))))
    write('summary.csv',agg)
    names=['matched_anchor_baselines.csv','matched_anchor_all_methods.csv','coverage.csv','summary.csv','protocol.json']
    put('result.json',dict(status='COMPLETE',completed_clips=73,common_baseline_rows=len(baseline),common_CA_rows=len(allrows),replay_values_checked=nchecked,max_replay_difference_px=max_diff,hashes={n:sha(OUT/n) for n in names},scope=protocol['limits']))
    print('COMPLETE',len(allrows),'new method rows; replay checked',nchecked,'values',flush=True)
if __name__=='__main__':main()
