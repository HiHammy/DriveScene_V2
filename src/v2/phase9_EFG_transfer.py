"""9Eâ€“G causal frozen transfer and explicitly separate label-only diagnostics.
Uses original 9C metric observations (no promotion of 9C-B repairs).
"""
import argparse,csv,json,collections,math,time
from pathlib import Path
import numpy as np
import joblib
from phase9_D_transfer import BASE,DATA,P,ROOT,rows,read,write,dump,sha
from phase9_carla_geometry import ds_world_from_ego,ds_world_from_optical,ds_ego_from_optical,apply,ds_world_points
SRC=(ROOT/'src/v2/phase6_motion_development.py').read_text()
exec(SRC[SRC.index('class State:'):SRC.index('# Synthetic causality sanity')])
H=np.arange(.5,3.01,.5)
O=BASE/'9E';F=BASE/'9F';G=BASE/'9G'
SELECTION=read(ROOT/'configs/v2/phase8G_transfer_selection.json')
FEATURES=read(ROOT/'configs/v2/phase6_geometry_train_selection.json')['features']
CAL=Path('/home/michael/DriveScene-phase5/results/v2/phase5_actor_pilot/radial_proxy.json')
def sigma(z):
    return read(CAL)['sigma_per_axis_m'][int(np.clip(np.searchsorted([0,10,20,40,60,1000],z,side='right')-1,0,4))]
def predict(split):
    dest=O/split/'predictions';dest.mkdir(parents=True,exist_ok=False)
    mp=Path(SELECTION['model_path']);assert sha(mp)==SELECTION['model_sha'];assert sha(CAL)==SELECTION['radial_proxy_sha']
    model=joblib.load(mp);out=[];features=[];counts=collections.Counter()
    for ep in sorted((DATA/split).iterdir()):
        K=np.array(read(ep/'input/calibration.json')['K'])
        fr=[r for r in rows(ep/'input/sensor_frames.csv') if r['primary_2hz']=='1']
        tr=collections.defaultdict(list)
        for r in rows(BASE/'9D'/split/'predictions'/ep.name/'tracks.csv'):
            if r['variant']=='ds_track_a':tr[int(r['keyframe'])].append(r)
        states={};hist=collections.defaultdict(list);pe=None;pt=None
        for i,f in enumerate(fr):
            t=float(f['rgb_timestamp']);E=ds_world_from_ego(json.loads(f['ego_world_matrix']));C=ds_world_from_optical(json.loads(f['camera_world_matrix']));T=ds_ego_from_optical(json.loads(f['ego_world_matrix']),json.loads(f['camera_world_matrix']))
            ego=E[:3,3];rot=E[:3,:3];yaw=math.atan2(rot[1,0],rot[0,0]);Q=np.array([[math.cos(yaw),-math.sin(yaw)],[math.sin(yaw),math.cos(yaw)]])
            ev=(ego[:2]-pe)/(t-pt) if pe is not None else np.zeros(2);pe=ego[:2].copy();pt=t
            det=read(P/split/'predictions'/ep.name/(f['frame']+'.json'))['detections']
            for r in tr[i]:
                counts['observed']+=1;tid=r['track_id'];b=det[int(r['det_id'])]
                if b.get('measurement_valid')!='True':counts['no_metric']+=1;continue
                box=np.array([float(r[k]) for k in ('x1','y1','x2','y2')]);sz=np.maximum(box[2:]-box[:2],1)
                uv=(box[:2]+box[2:])/2;bear=(uv-K[:2,2])/np.diag(K)[:2]
                ray=np.r_[bear,1.];direction=T[:3,:3]@ray
                xy=np.array([b['pred_forward_m'],b['pred_left_m']]);z=float((xy-T[:2,3])@direction[:2]/max(direction[:2]@direction[:2],1e-12))
                if not np.isfinite(z) or not 1<=z<80:counts['invalid_depth']+=1;continue
                assert np.allclose((T[:3,:3]@(z*ray)+T[:3,3])[:2],xy,atol=1e-5)
                pos=apply(C,z*ray);sig=sigma(z)
                st=states.setdefault(tid,State());pred=st.step(t,pos[:2],sig);h=hist[tid]
                if h and t-h[-1]['t']>2.05:h.clear()
                h.append(dict(t=t,pos=pos,sz=sz,bearing=bear,z=z));h[:]=[x for x in h if t-x['t']<=2.05]
                if pred['cv_kf'] is None:counts['first_or_gap']+=1;continue
                assert len(h)==len(st.hist);d={}
                for k,v in zip(['ego_vx','ego_vy'],Q.T@ev):d[k]=v
                for k,v in zip(['local_x','local_y'],Q.T@(pos-ego)[:2]):d[k]=v
                d.update(sigma=sig,range=float(np.linalg.norm(pos[:2]-ego[:2])),history_count=len(h),span=t-h[0]['t'],depth=z,log_w=math.log(sz[0]),log_h=math.log(sz[1]),bearing_u=bear[0],bearing_v=bear[1],hits=float(r['hits']),confidence_proxy=float(r['confidence']))
                for method in ['fd','ema','wls','cv_kf']:
                    d[method+'_x'],d[method+'_y']=Q.T@pred[method]
                for nm,pr in [('last',h[-2]),('first',h[0])]:
                    dt=t-pr['t'];static=C[:3,:3].T@(pr['pos']-C[:3,3]);delta=Q.T@(pos-pr['pos'])[:2]/dt
                    bstatic=static[:2]/max(static[2],.5)
                    d.update({nm+'_dx':delta[0],nm+'_dy':delta[1],nm+'_bearing_resid_u':(bear[0]-bstatic[0])/dt,nm+'_bearing_resid_v':(bear[1]-bstatic[1])/dt,nm+'_log_w_rate':math.log(sz[0]/pr['sz'][0])/dt,nm+'_log_h_rate':math.log(sz[1]/pr['sz'][1])/dt,nm+'_depth_rate':(z-static[2])/dt,nm+'_scale_resid_h':(math.log(sz[1]/pr['sz'][1])-math.log(max(pr['z'],.5)/max(static[2],.5)))/dt})
                path=sum(np.linalg.norm(y['pos'][:2]-x['pos'][:2]) for x,y in zip(h,h[1:]));d['net_over_path']=np.linalg.norm(pos[:2]-h[0]['pos'][:2])/max(path,1e-9)
                for k in [2,7,5,0,1,3]:d['class_'+str(k)]=float(int(r['class_id'])==k)
                assert list(d)==FEATURES;X=np.clip(np.array(list(d.values())), -1000,1000);assert np.isfinite(X).all()
                pred['hgb']=Q@model.predict(X[None,:])[0];key=dict(episode=ep.name,frame=f['frame'],keyframe=i,track_id=tid,class_id=r['class_id'],t=t)
                features.append(dict(**key,**{k:float(x) for k,x in zip(FEATURES,X)}))
                for method,v in pred.items():
                    if v is None:continue
                    out.append(dict(**key,method=method,px=pos[0],py=pos[1],vx=v[0],vy=v[1],ex=ego[0],ey=ego[1],evx=ev[0],evy=ev[1],yaw=yaw,range=d['range'],history_count=len(h),sigma=sig))
        print('9E PRED',split,ep.name,len(out),flush=True)
    write(dest/'prediction_rows.csv',out);write(dest/'features.csv',features)
    dump(dest/'summary.json',dict(status='PASS_EXECUTION',rows=len(out),history_rows=len(features),counts=dict(counts),model_sha=sha(mp),scope='RGB-only original 9C measurements; exact depth reconstructed from calibrated box center and saved ego XY; scaled Phase6 HGB frozen; CARLA adapter uses detection confidence as score proxy. No reference reads.'))
def norm(x):return np.linalg.norm(x,axis=-1)
def score(split):
    pred=O/split/'predictions';assert read(pred/'summary.json')['status']=='PASS_EXECUTION'
    dest=O/split/'evaluation';dest.mkdir(exist_ok=False);fd=F/split;fd.mkdir(parents=True,exist_ok=False)
    pp=collections.defaultdict(list)
    for r in rows(pred/'prediction_rows.csv'):pp[r['episode']].append(r)
    event={(r['scene'],int(r['frame']),r['track_id']):r['reference_id'] for r in rows(BASE/'9D'/split/'evaluation/events.csv') if r['variant']=='ds_track_a' and r['track_id'] and r['reference_id']}
    qpath=Path('/home/michael/DriveScene-phase8/results/v2/phase8_F/fitted_uncertainty_parameters.json')
    assert sha(qpath)==SELECTION['fitted_parameter_sha'];params=read(qpath)
    E=[];U=[];Qrows=[];count=collections.Counter()
    for ep in sorted((DATA/split).iterdir()):
        frames=[r for r in rows(ep/'input/sensor_frames.csv') if r['primary_2hz']=='1'];ar={(r['frame'],r['actor_id']):r for r in rows(ep/'reference/actor_states.csv')};ego={r['frame']:r for r in ar.values() if r['role']=='ego'}
        events={r['frame']:r for r in rows(ep/'reference/events.csv')}
        def center(a):return ds_world_points(np.array(json.loads(a['bbox_matrix']))[:3,3])[:2]
        for r in pp[ep.name]:
            i=int(r['keyframe']);rid=event.get((ep.name,i,r['track_id']));count['pred_windows']+=1
            if not rid:count['unmatched']+=1;continue
            a=ar.get((r['frame'],rid))
            if a is None:count['missing_actor']+=1;continue
            pos=np.array([float(r['px']),float(r['py'])]);v=np.array([float(r['vx']),float(r['vy'])]);e=np.array([float(r['ex']),float(r['ey'])]);ev=np.array([float(r['evx']),float(r['evy'])]);ref=center(a)
            rv=np.array([float(a['pose_fd_vx']),-float(a['pose_fd_vy'])]) if a['pose_fd_vx'] and a['pose_fd_vy'] else None
            if rv is None:count['velocity_unknown']+=1
            key=dict(episode=ep.name,keyframe=i,frame=r['frame'],track_id=r['track_id'],reference_id=rid,method=r['method'],actor_class=a['class'],role=a['role'])
            los=(ref-e)/max(float(norm(ref-e)),1e-9)
            base=dict(**key,velocity_error=None if rv is None else float(norm(v-rv)),closing_error=None if rv is None else float(abs((v-rv)@los)),anchor_error=float(norm(pos-ref)),reference_speed=None if rv is None else float(norm(rv)),future_supported=0,ade=None,fde=None,displacement_ade=None,displacement_fde=None,oracle_anchor_ade=None,oracle_velocity_ade=None,oracle_both_ade=None)
            if i+6>=len(frames):E.append(base);count['end_of_episode']+=1;continue
            target=[ar.get((frames[i+j]['frame'],rid)) for j in range(1,7)]
            if any(x is None for x in target):E.append(base);count['future_unknown']+=1;continue
            true=np.array([center(x) for x in target]);actual_ego=np.array([center(ego[frames[i+j]['frame']]) for j in range(1,7)])
            times=np.array([float(frames[i+j]['rgb_timestamp'])-float(r['t']) for j in range(1,7)]);assert np.allclose(times,H,atol=1e-3)
            pr=pos+times[:,None]*v;err=norm(pr-true);derr=norm(times[:,None]*v-(true-ref))
            base.update(future_supported=1,ade=float(err.mean()),fde=float(err[-1]),displacement_ade=float(derr.mean()),displacement_fde=float(derr[-1]),oracle_anchor_ade=float(norm(ref+times[:,None]*v-true).mean()),oracle_velocity_ade=None if rv is None else float(norm(pos+times[:,None]*rv-true).mean()),oracle_both_ade=None if rv is None else float(norm(ref+times[:,None]*rv-true).mean()))
            E.append(base)
            if r['method']!='hgb':continue
            yaw=float(r['yaw']);R=np.array([[math.cos(yaw),-math.sin(yaw)],[math.sin(yaw),math.cos(yaw)]])
            errors=(true-pr)@R;projected=e+times[:,None]*ev;relative=(projected-pr)@R
            A=np.zeros((6,2,4));A[:,:,:2]=np.eye(2);A[:,:,2:]=times[:,None,None]*np.eye(2)
            group=int(np.digitize(float(r['range']),[15,30,50]))*2+int(int(r['history_count'])>=4)
            M4=np.array(params['state_second_moment']);CG=np.array(params['conditioned_state_second_moment'])
            Tgt=norm(true-actual_ego)<=2;Tnom=norm(true-projected)<=2;nom=norm(relative)<=2
            actual_footprint=None
            if a['role']=='target' and r['frame'] in events and events[r['frame']]['future_overlap_3s']!='':
                actual_footprint=int(events[r['frame']]['future_overlap_3s'])
            for method in ('fixed_circle','fixed_propagated_ellipse','conditioned_propagated_ellipse'):
                B=np.broadcast_to(np.eye(2),(6,2,2)) if method=='fixed_circle' else A@(M4 if method=='fixed_propagated_ellipse' else CG[group])@A.transpose(0,2,1)
                par=params['method'][method];q=np.array(par['fit_score_scale'])*float(par['joint_quantile']['0.9']);S=B*q[:,None,None]**2
                score=np.sqrt(np.maximum(0,np.einsum('ti,tij,tj->t',errors,np.linalg.inv(S),errors)))
                eig,V=np.linalg.eigh(S);assert (eig>0).all();zz=np.abs(np.einsum('tji,tj->ti',V,relative));axes=np.sqrt(eig);inside=np.sum((zz/axes)**2,axis=1)<=1
                lo=np.zeros(6);hi=norm(axes*zz)+1e-9
                for _ in range(36):
                    mid=(lo+hi)/2;fun=np.sum(eig*zz**2/(eig+mid[:,None])**2,axis=1);lo=np.where(fun>1,mid,lo);hi=np.where(fun>1,hi,mid)
                dist=np.where(inside,0,norm(zz-eig*zz/(eig+hi[:,None])))
                exact=dist<=2;outer=norm(relative)-axes.max(1)<=2
                assert np.all(~nom|exact) and np.all(~exact|outer)
                U.append(dict(**{k:x for k,x in key.items() if k!='method'},uncertainty_method=method,group=group,joint_covered=int((score<=q).all()),point_coverage=float((score<=q).mean()),mean_area_m2=float((np.pi*np.sqrt(np.linalg.det(S))).mean()),nominal=int(nom.any()),possible_exact=int(exact.any()),possible_outer=int(outer.any()),truth_actual_disk=int(Tgt.any()),truth_cv_ego_disk=int(Tnom.any()),truth_target_footprint=actual_footprint))
                for h in range(6):Qrows.append(dict(**{k:x for k,x in key.items() if k!='method'},uncertainty_method=method,horizon_s=float(times[h]),pred_x=pr[h,0],pred_y=pr[h,1],reference_x=true[h,0],reference_y=true[h,1],ego_cv_x=projected[h,0],ego_cv_y=projected[h,1],ego_actual_x=actual_ego[h,0],ego_actual_y=actual_ego[h,1],Sxx=S[h,0,0],Sxy=S[h,0,1],Syy=S[h,1,1],yaw=yaw))
        print('9E/F SCORE',split,ep.name,len(E),len(U),flush=True)
    write(dest/'scored.csv',E);write(fd/'coverage_risk.csv',U);write(fd/'future_geometry.csv',Qrows)
    def mean(rr,k):
        x=[r[k] for r in rr if r[k] is not None];return float(np.mean(x)) if x else None
    summary={}
    for method in sorted({x['method'] for x in E}):
        rr=[x for x in E if x['method']==method];summary[method]=dict(n=len(rr),future_n=sum(x['future_supported'] for x in rr),**{k:mean(rr,k) for k in ('velocity_error','closing_error','anchor_error','ade','fde','displacement_ade','displacement_fde','oracle_anchor_ade','oracle_velocity_ade','oracle_both_ade')})
    dump(dest/'summary.json',dict(status='PASS_EXECUTION',scope='Matched current actors; exact pose finite differences and future center labels separate from prediction. Missing histories/labels unknown. Oracle diagnostics not deployable results. Absolute anchors are surface proxies.',methods=summary,counts=dict(count)))
    fs={}
    for m in sorted({x['uncertainty_method'] for x in U}):
        rr=[x for x in U if x['uncertainty_method']==m];z=dict(n=len(rr),joint_coverage=mean(rr,'joint_covered'),area_m2=mean(rr,'mean_area_m2'),unique_positive_actors=len({(x['episode'],x['reference_id']) for x in rr if x['truth_actual_disk']}))
        for target in ('truth_actual_disk','truth_cv_ego_disk','truth_target_footprint'):
            for mode in ('nominal','possible_exact','possible_outer'):
                a=[x for x in rr if x[target] is not None];z[target+'_'+mode]=dict(n=len(a),tp=sum(x[target]==1 and x[mode]==1 for x in a),fp=sum(x[target]==0 and x[mode]==1 for x in a),fn=sum(x[target]==1 and x[mode]==0 for x in a),tn=sum(x[target]==0 and x[mode]==0 for x in a))
        fs[m]=z
    dump(fd/'summary.json',dict(status='PASS_EXECUTION',scope='Frozen Phase8 90% joint parameter transfer. Possible region intersection is not probability; target footprint event separate from 2m disk, causal CV ego vs actual scripted future. No safety claim.',methods=fs))
def integrated():
    G.mkdir(exist_ok=False);rr=[]
    for split in ('development','holdout'):
        a=read(P/split/'evaluation/summary.json');d=read(BASE/'9D'/split/'evaluation/summary.json');e=read(O/split/'evaluation/summary.json');f=read(F/split/'summary.json')
        fam=collections.defaultdict(list)
        for x in rows(O/split/'evaluation/scored.csv'):
            if x['method']=='hgb':fam['_'.join(x['episode'].split('_')[1:-2])].append(x)
        m=[]
        for k,v in fam.items():
            z=dict(split=split,family=k,windows=len(v),episodes=len({x['episode'] for x in v}))
            for col in ('anchor_error','ade','oracle_anchor_ade','oracle_velocity_ade','oracle_both_ade','velocity_error'):
                w=[float(x[col]) for x in v if x[col]!=''];z[col]=float(np.mean(w)) if w else None
            m.append(z)
        rr+=m
    write(G/'family_propagation.csv',rr)
    dump(G/'summary.json',dict(status='PASS_EXECUTION',scope='Frozen pipeline diagnostic across all 120 episodes, 4800 keyframes; previously accessed geometry holdout not fresh for a tuned candidate. Separate oracle anchor/velocity diagnostics on matched supported future windows only.',data_rows=rr))
def main():
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['predict','score','integrate']);p.add_argument('split',nargs='?',choices=['development','holdout']);a=p.parse_args()
    if a.stage=='predict':predict(a.split)
    elif a.stage=='score':score(a.split)
    else:integrated()
if __name__=='__main__':main()

