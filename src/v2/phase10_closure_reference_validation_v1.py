"""Phase10 closure A: frozen historical nuScenes label-backed proxy reliability diagnostic.
No GPU, new training, tuning or manual annotations. All private Tesla input stays local.
"""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
os.environ['MKL_NUM_THREADS']='1'
import csv, json, hashlib, shutil, time, fcntl, sys
from pathlib import Path
from collections import defaultdict, Counter
import numpy as np
from scipy.stats import spearmanr
from drivescene_tracker import image_box
from drivescene_tracker_iteration2_expanded import Iteration2Tracker
from phase4_diagnostic_metrics import assign, evaluate, iou

B=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase10_Footage')
OUT=B/'Phase10_Closure_ReferenceValidation_v1'
R=Path('/home/michael/DriveScene-phase10')
R7=Path('/home/michael/DriveScene-phase7')
CACHE=R7/'results/v2/phase67_scaling_test_cache'
SPLIT=R7/'configs/v2/phase67_scaling_split.json'
PKG=B/'Phase10_Expanded_Evidence/10M_blind_benchmark_v1'
MOTION=B/'Phase10_Research_Motion_v1'
BDDSPLIT=Path('/home/michael/DriveScene/data/manifests/v2/bdd100k_lane_split.csv')
E=B/'Phase10_Campaign_20261218_1045/E_tesla_repair_v2'
CLASSES={0,1,2,3,5,7}
ARMS=[('D2_age2',1,2.),('D1_age2',2,2.),('D0.5_age2',4,2.),('D0.5_age2.25',4,2.25)]

def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
def load(p):return json.loads(p.read_text())
def read(p):
    with p.open(newline='',encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def put(p,obj):
    q=p.with_suffix(p.suffix+'.tmp');q.write_text(json.dumps(obj,indent=2,allow_nan=False,default=lambda z:z.item() if isinstance(z,np.generic) else str(z))+'\n');q.replace(p)
def write(p,rows,fields=None):
    if fields is None:fields=list(dict.fromkeys(k for r in rows for k in r))
    tmp=p.with_suffix(p.suffix+'.tmp')
    with tmp.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader();w.writerows(rows)
    tmp.replace(p)
def ratio(n,d):return 100.*n/d if d else None
def box(r):return [float(r[k]) for k in ('x1','y1','x2','y2')]
def obj(r,k): return dict(id=str(r[k]),class_id=int(r['class_id']),box=box(r))
def framegroups(rows):
    g=defaultdict(list)
    for r in rows:g[int(r['frame'])].append(r)
    return g
def pred_only(tr,t):
    dt=t-tr.lasttime;assert 0<dt<=2
    tr.lasttime=t
    tr.tracks=[o for o in tr.tracks if t-o.last<=tr.max_age+1e-8]
    for o in tr.tracks:
        o.image.predict(dt)
        if o.metric is not None:o.metric.predict(dt)
def compare(g,p,ignore):
    m=assign(g,p,thr=.5);gi={i for i,j in m};pi={j for i,j in m};ignored={j for j,q in enumerate(p) if j not in pi and any(z['class_id']==q['class_id'] and iou(z['box'],q['box'])>=.5 for z in ignore)}
    return m,{i:j for i,j in m},{j:i for i,j in m},ignored
def audit_packages():
    result=load(PKG/'result.json');man=load(PKG/'package_manifest.json');assert sha(PKG/'package_manifest.json')==result['manifest_sha256']
    for name,h in man.items():assert sha(PKG/name)==h,name
    a=PKG/'annotator_package';frames=read(a/'frames.csv');sec=read(a/'secondary_frames.csv')
    infos={}
    for name,ff in [('primary',frames),('secondary',sec)]:
        st=read(a/(name+'_frame_status.csv'));boxes=read(a/(name+'_boxes.csv'));masks=read(a/(name+'_masks.csv'))
        assert len(st)==len(ff)
        assert {(r['sequence_id'],r['frame_id']) for r in st}=={(r['sequence_id'],r['frame_id']) for r in ff}
        infos[name]=dict(frames=len(ff),sequences=len({r['sequence_id'] for r in ff}),mask_required=sum(int(r['mask_required']) for r in ff),box_status=dict(Counter(r['box_status'] for r in st)),mask_status=dict(Counter(r['mask_status'] for r in st)),box_rows=len(boxes),mask_rows=len(masks),attestation=load(a/(name+'_attestation_template.json')))
    assert len(frames)==270 and len(sec)==54 and infos['primary']['mask_required']==60 and infos['secondary']['mask_required']==12
    assert all((a/r['image_path']).is_file() for r in frames)
    mm=read(MOTION/'annotation_blind/manifest.csv');mk=read(MOTION/'annotation_private_key.csv');mk={r['image_id']:r for r in mk}
    assert len(mm)==len(mk)==365
    for row in mm:assert row['image_id'] in mk and sha(MOTION/'annotation_blind'/row['file'])==mk[row['image_id']]['png_sha']
    queues=[]
    for x in load(PKG/'private_key/existing_label_inventory.json'):
        p=Path(x['source']);rr=read(p);col='human_annotation_status' if 'human_annotation_status' in rr[0] else 'review_status'
        queues.append(dict(queue=p.name,rows=len(rr),sha256=sha(p),status_counts=dict(Counter(r[col] for r in rr)),same_as_initial=sha(p)==x['sha256']))
    bd=read(BDDSPLIT);br=Path('/home/michael/DriveScene')
    bdd=dict(split_sha=sha(BDDSPLIT),rows=len(bd),split_counts=dict(Counter(r['split'] for r in bd)),unique_sample_ids=len({r['sample_id'] for r in bd}),existing_image_labels=sum((br/r['image_path']).exists() and (br/r['label_path']).exists() for r in bd),scope='Existing labeled BDD dev/test historical; no new fit or re-selection, no GPU re-inference. Prior results retained.')
    return dict(benchmark=dict(manifest_files=len(man),all_hashes_match=True,annotation_templates=infos),still_images=dict(rows=len(mm),clips=len({r['clip'] for r in mk.values()}),annotation_status=dict(Counter(r['annotation_status'] for r in mm)),all_hashes_match=True),historical_review_queues=queues,bdd=bdd,ground_truth_disposition='Frozen template and review queue integrity are not independent human labels. No scoring against unverified annotations. Existing 10M window set is development evidence, not a fresh independent drive holdout.')
def counts(rows):
    fields=['frames','gt','dense','pred','gt_tp','dense_tp','proxy_tp','gt_ignored_pred','dense_ignored_gt','gt_direct_dense_tp','both_gt_hit','both_gt_miss','only_dense_gt_hit','only_track_gt_hit','pred_both_hit','pred_only_proxy_hit','pred_only_gt_hit','pred_neither_hit','pred_ignored_truth']
    z={k:sum(int(r[k]) for r in rows) for k in fields}
    z.update(gt_recall_pct=ratio(z['gt_tp'],z['gt']),gt_precision_pct=ratio(z['gt_tp'],z['pred']-z['gt_ignored_pred']),proxy_agreement_pct=ratio(z['proxy_tp'],z['dense']),proxy_precision_pct=ratio(z['proxy_tp'],z['pred']),dense_gt_recall_pct=ratio(z['gt_direct_dense_tp'],z['gt']),dense_gt_precision_pct=ratio(z['gt_direct_dense_tp'],z['dense']-z['dense_ignored_gt']),dual_miss_gt_pct=ratio(z['both_gt_miss'],z['gt']),missed_by_dense_pct=ratio(z['both_gt_miss']+z['only_track_gt_hit'],z['gt']))
    return z
def summary_for(rows,groups):
    agg=[]
    for cohort in ['all_frames','common_unobserved_odd']:
        rr=rows if cohort=='all_frames' else [r for r in rows if int(r['frame'])%2]
        for arm,_,_ in ARMS:
            ss=[r for r in rr if r['arm']==arm]
            for key in groups:
                gg=defaultdict(list)
                for r in ss:gg[r[key] if key else 'ALL'].append(r)
                for k,v in gg.items():agg.append(dict(cohort=cohort,arm=arm,group_type=key or 'aggregate',group=k,**counts(v)))
    return agg
def main():
    OUT.mkdir(exist_ok=False);lock=(OUT/'run.lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    deadline=time.time()+3*3600
    assert shutil.disk_usage(OUT).free>=85*2**30
    prov=load(CACHE/'provenance.json');assert sha(SPLIT)==prov['split_sha']
    split=load(SPLIT);test={x['name']:x for x in split['test']}
    assert len(test)==58 and {p.name for p in CACHE.iterdir() if p.is_dir()}==set(test)
    trainlogs={x['log_token'] for x in split['train']};devlogs={x['log_token'] for x in split['development']} if 'development' in split else {x['log_token'] for x in split['dev']};testlogs={x['log_token'] for x in test.values()}
    assert not trainlogs&testlogs and not devlogs&testlogs
    original=load(E/'protocol.json');tracker_inputs={n:sha(R/'src/v2'/n) for n in ['drivescene_tracker.py','drivescene_tracker_iteration2_expanded.py','phase4_diagnostic_metrics.py']}
    for n,h in tracker_inputs.items():assert original['inputs'][str(R/'src/v2'/n)]==h
    cfg=load(R/'configs/v2/phase4_detector_smoke.json');assert cfg['sha256']==prov['detector_sha'] and set(cfg['classes'])==CLASSES and cfg['conf']==.1
    meta={n:load(CACHE/n/'summary.json') for n in sorted(test)}
    for n,m in meta.items():
        assert m['scene']==n and m['keyframes']==test[n]['nbr_samples'] and m['split_sha']==prov['split_sha']
        for file,h in m['sha256'].items():assert sha(CACHE/n/file)==h,(n,file)
    package=audit_packages();put(OUT/'annotation_readiness_audit.json',package)
    protocol=dict(status='FROZEN',created=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),scope='Historically used nuScenes confirmation camera cache, projected official 3D annotation reference; diagnostic not fresh holdout, no tuning or rank-based selection, no Tesla true labels.',cache_provenance=prov,split_sha=sha(SPLIT),cache_summary_sha={n:sha(CACHE/n/'summary.json') for n in sorted(test)},source_sha=sha(Path(__file__)),tracker_inputs=tracker_inputs,classes=sorted(CLASSES),test_scenes=sorted(test),test_log_count=len(testlogs),train_test_log_overlap=0,dev_test_log_overlap=0,cohort='all 58 previously evaluated historical confirmation scenes; no scene excluded on performance; actual recorded timestamps, nominal 2Hz keyframes; no image/motion transform or metric tracking',arms=[dict(name=n,measurement_stride=g,max_age_s=a,nominal_measure_hz=2/g,prediction_hz=2) for n,g,a in ARMS],comparison='Use same frozen 0.1+ cached raw detections and embeddings; all arms predict at every keyframe, measured stride only; 0.4 high threshold and 0.1 low threshold inherited from frozen tracker; no GMC. Compare confirmed posterior/coast boxes to high-confidence dense detections and same projected eligible GT (IoU>=.5 one-to-one class-compatible assignment). Other projected references are ignore, same-class overlap>=.5 ignores unmatched predictions for GT precision only. Keep fixed cohort all frames and shared odd-index keyframes skipped by both sparse measurement strides. Report direct detector truth, per-object jointly missed rate, per-prediction discordance, recall/precision, descriptive IDF1/MOTA using existing Phase4 evaluator with same ignore policy, cluster/log-wise descriptive bootstrapped difference in recall drop vs proxy agreement drop. No official nuScenes 3D metric and no causal runtime or Tesla generalization claim.',deadline_unix=deadline)
    put(OUT/'protocol.json',protocol);print('FROZEN',len(test),'scenes',len(testlogs),'logs',flush=True)
    allrows=[];tracks=[];gtlinks=[];predlinks=[];ids=[];statrows=[];start=time.monotonic()
    for si,n in enumerate(sorted(test)):
        assert time.time()<deadline and not (OUT/'STOP').exists();assert shutil.disk_usage(OUT).free>=85*2**30
        p=CACHE/n;ls=test[n]['log_token'];fr=read(p/'frames.csv');fs=[int(x['frame']) for x in fr];assert fs==list(range(len(fs))) and len(fs)==meta[n]['keyframes'] and all(x['camera']=='CAM_FRONT' and x['scene']==n for x in fr)
        tt=np.array([float(r['timestamp_us'])*1e-6 for r in fr]);tt-=tt[0];assert np.all(np.diff(tt)>0) and np.max(np.diff(tt))<=2
        dr=read(p/'detections.csv');gr=read(p/'references.csv');assert len(dr)==meta[n]['detections'] and len(gr)==meta[n]['reference_rows']
        assert all(x['scene']==n and x['camera']=='CAM_FRONT' for x in dr+gr)
        dg=framegroups(dr);gg=framegroups(gr);assert set(dg)<=set(fs) and set(gg)<=set(fs)
        em=np.load(p/'appearance_embeddings.npy',allow_pickle=False);assert len(em)==len(dr) and em.shape==(len(dr),512) and np.isfinite(em).all()
        assert {int(r['embedding_index']) for r in dr}==set(range(len(dr)))
        trk={a:Iteration2Tracker('appearance') for a,_,_ in ARMS}
        for a,g,age in ARMS:trk[a].max_age=age
        evalargs=defaultdict(list)
        for i in fs:
            gt=[obj(r,'instance_id') for r in gg[i] if r['status']=='eligible'];ig=[obj(r,'instance_id') for r in gg[i] if r['status']!='eligible']
            obs=[dict(obj(r,'detection_id'),confidence=float(r['confidence']),key=(i,r['detection_id']),embedding=em[int(r['embedding_index'])],metric=None,R=None,depth=0.,sigma=0.) for r in dg[i]]
            assert all(z['class_id'] in CLASSES for z in gt+ig+obs)
            for arr in [gt,ig,obs]:
                assert len({x['id'] for x in arr})==len(arr)
                assert all(np.isfinite(x['box']).all() and x['box'][2]>x['box'][0] and x['box'][3]>x['box'][1] for x in arr)
            dense=[d for d in obs if d['confidence']>=.4]
            dm,dmgt,dmp,dmi=compare(gt,dense,ig)
            for a,g,age in ARMS:
                tr=trk[a];tr.samples=[];measured=(i%g==0)
                if measured:tr.step(obs,tt[i])
                else:pred_only(tr,tt[i])
                pp=[dict(id=str(t.id),class_id=t.cls,box=image_box(t.image.x[:4]),age_s=float(tt[i]-t.last)) for t in tr.tracks if t.confirmed]
                gm,gmp,pmg,pig=compare(gt,pp,ig)
                xm,dx,xp,_=compare(dense,pp,[])
                gtc=Counter();pc=Counter()
                for k,z in enumerate(gt):
                    d=dmgt.get(k);p_=gmp.get(k)
                    label='both_gt_hit' if d is not None and p_ is not None else 'both_gt_miss' if d is None and p_ is None else 'only_dense_gt_hit' if d is not None else 'only_track_gt_hit'
                    gtc[label]+=1
                    gtlinks.append(dict(scene=n,log=ls,arm=a,frame=i,ref_instance=z['id'],class_id=z['class_id'],status=label,dense_id=dense[d]['id'] if d is not None else '',track_id=pp[p_]['id'] if p_ is not None else '',dense_iou=iou(z['box'],dense[d]['box']) if d is not None else '',track_iou=iou(z['box'],pp[p_]['box']) if p_ is not None else ''))
                for j,z in enumerate(pp):
                    k=pmg.get(j);d=xp.get(j)
                    label='pred_ignored_truth' if j in pig else 'pred_both_hit' if k is not None and d is not None else 'pred_only_proxy_hit' if d is not None else 'pred_only_gt_hit' if k is not None else 'pred_neither_hit'
                    pc[label]+=1
                    predlinks.append(dict(scene=n,log=ls,arm=a,frame=i,track_id=z['id'],class_id=z['class_id'],status=label,reference_id=gt[k]['id'] if k is not None else '',dense_id=dense[d]['id'] if d is not None else '',gt_iou=iou(z['box'],gt[k]['box']) if k is not None else '',dense_iou=iou(z['box'],dense[d]['box']) if d is not None else ''))
                    tracks.append(dict(scene=n,arm=a,frame=i,track_id=z['id'],class_id=z['class_id'],age_s=z['age_s'],measurement=int(measured),**dict(zip(['x1','y1','x2','y2'],map(float,z['box'])))))
                allrows.append(dict(scene=n,log=ls,arm=a,frame=i,frames=1,time_s=float(tt[i]),measured=int(measured),gt=len(gt),dense=len(dense),pred=len(pp),gt_tp=len(gm),dense_tp=len(xm),proxy_tp=len(xm),gt_ignored_pred=len(pig),dense_ignored_gt=len(dmi),gt_direct_dense_tp=len(dm),**{k:gtc[k] for k in ['both_gt_hit','both_gt_miss','only_dense_gt_hit','only_track_gt_hit']},**{k:pc[k] for k in ['pred_both_hit','pred_only_proxy_hit','pred_only_gt_hit','pred_neither_hit','pred_ignored_truth']}))
                evalargs[a].append((n,i,gt,pp,ig))
        for a,g,age in ARMS:
            val,events=evaluate(evalargs[a],thr=.5)
            ids.append(dict(scene=n,log=ls,arm=a,**val))
        if si==0 or (si+1)%5==0 or si+1==len(test):print('scenes',si+1,'/',len(test),'elapsed',round(time.monotonic()-start,1),flush=True)
        put(OUT/'progress.json',dict(completed_scenes=si+1,total_scenes=len(test),elapsed_s=round(time.monotonic()-start,2),frame_rows=len(allrows)))
    summaries=summary_for(allrows,[None,'scene','log'])
    write(OUT/'frame_metrics.csv',allrows);write(OUT/'track_predictions.csv',tracks);write(OUT/'truth_target_match_ledger.csv',gtlinks);write(OUT/'prediction_match_ledger.csv',predlinks)
    write(OUT/'per_scene_tracking_identity.csv',ids);write(OUT/'summary.csv',summaries)
    ia=[]
    for a,_,_ in ARMS:
        rr=[r for r in ids if r['arm']==a];z={k:sum(int(r[k]) for r in rr) for k in ['gt','pred','tp','fp','fn','ignored_predictions','id_switches','fragments','idtp','idfp','idfn']}
        ia.append(dict(arm=a,**z,idf1_pct=ratio(2*z['idtp'],2*z['idtp']+z['idfn']+z['idfp']),mota_pct=100*(1-(z['fp']+z['fn']+z['id_switches'])/z['gt']) if z['gt'] else None))
    write(OUT/'all_frame_tracking_identity.csv',ia)
    diag=[];rng=np.random.default_rng(42)
    for a,_,_ in ARMS[1:]:
        for cohort in ['all_frames','common_unobserved_odd']:
            base=next(r for r in summaries if r['cohort']==cohort and r['arm']==ARMS[0][0] and r['group_type']=='aggregate')
            curr=next(r for r in summaries if r['cohort']==cohort and r['arm']==a and r['group_type']=='aggregate')
            sceneb={r['group']:r for r in summaries if r['cohort']==cohort and r['arm']==ARMS[0][0] and r['group_type']=='scene'}
            scenec={r['group']:r for r in summaries if r['cohort']==cohort and r['arm']==a and r['group_type']=='scene'}
            delta=[]
            for n in sorted(test):
                v,w=sceneb[n],scenec[n]
                if all(r is not None for r in [v['gt_recall_pct'],w['gt_recall_pct'],v['proxy_agreement_pct'],w['proxy_agreement_pct']]):
                    delta.append((w['gt_recall_pct']-v['gt_recall_pct'],w['proxy_agreement_pct']-v['proxy_agreement_pct']))
            x=np.asarray(delta)
            rho=spearmanr(x[:,0],x[:,1]).statistic if len(x)>1 else np.nan
            flog=[]
            for log in sorted(testlogs):
                row1=next(r for r in summaries if r['cohort']==cohort and r['arm']==ARMS[0][0] and r['group_type']=='log' and r['group']==log)
                row2=next(r for r in summaries if r['cohort']==cohort and r['arm']==a and r['group_type']=='log' and r['group']==log)
                flog.append([row1[k] for k in ('gt','dense','gt_tp','proxy_tp')]+[row2[k] for k in ('gt','dense','gt_tp','proxy_tp')])
            fl=np.asarray(flog,float);sample=fl[rng.integers(0,len(fl),size=(10000,len(fl)))].sum(1)
            gd=100*(sample[:,6]/sample[:,4]-sample[:,2]/sample[:,0]);pd=100*(sample[:,7]/sample[:,5]-sample[:,3]/sample[:,1]);gap=pd-gd
            diag.append(dict(cohort=cohort,arm=a,baseline=ARMS[0][0],truth_recall_delta_pp=curr['gt_recall_pct']-base['gt_recall_pct'],proxy_agreement_delta_pp=curr['proxy_agreement_pct']-base['proxy_agreement_pct'],paired_scene_count=len(x),scene_delta_spearman=float(rho) if np.isfinite(rho) else None,scene_delta_direction_disagreement=int(np.sum(x[:,0]*x[:,1]<0.)),scene_delta_direction_ties=int(np.sum((x[:,0]==0.)|(x[:,1]==0.))),cluster_log_count=len(fl),proxy_minus_truth_change_bootstrap_p025=float(np.percentile(gap,2.5)),proxy_minus_truth_change_bootstrap_p975=float(np.percentile(gap,97.5))))
    put(OUT/'paired_proxy_truth_diagnostics.json',diag)
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    rows=[r for r in summaries if r['cohort']=='common_unobserved_odd' and r['group_type']=='aggregate']
    x=np.arange(len(rows));fig,ax=plt.subplots(1,2,figsize=(12,5.4),layout='constrained')
    ax[0].bar(x-.18,[r['proxy_agreement_pct'] for r in rows],.36,label='Dense-detector agreement')
    ax[0].bar(x+.18,[r['gt_recall_pct'] for r in rows],.36,label='Projected annotation recall')
    ax[0].set_xticks(x,[r['arm'].replace('_age','\nexpiry ') for r in rows]);ax[0].set_ylabel('%');ax[0].set_ylim(0,100);ax[0].legend(fontsize=8);ax[0].set_title('Different denominators / truth targets')
    labs=['Both detect','Both miss','Dense only','Track only']
    keys=['both_gt_hit','both_gt_miss','only_dense_gt_hit','only_track_gt_hit']
    bottom=np.zeros(len(rows))
    for lab,k in zip(labs,keys):
        y=np.array([100*r[k]/r['gt'] for r in rows]);ax[1].bar(x,y,bottom=bottom,label=lab);bottom+=y
    ax[1].set_xticks(x,[r['arm'].replace('_age','\nexpiry ') for r in rows]);ax[1].set_ylabel('% projected eligible GT objects');ax[1].set_ylim(0,100);ax[1].legend(fontsize=8);ax[1].set_title('Shared and discordant object misses')
    fig.suptitle('Historical nuScenes reference audit | common unobserved 2 Hz keyframes | no GMC',fontsize=11)
    fig.savefig(OUT/'proxy_vs_reference.png',dpi=180);plt.close(fig)
    files=['protocol.json','annotation_readiness_audit.json','frame_metrics.csv','track_predictions.csv','truth_target_match_ledger.csv','prediction_match_ledger.csv','per_scene_tracking_identity.csv','all_frame_tracking_identity.csv','summary.csv','paired_proxy_truth_diagnostics.json','proxy_vs_reference.png']
    put(OUT/'result.json',dict(status='COMPLETE_REFERENCE_PROXY_DIAGNOSTIC_TESLA_TRUTH_BLOCKED',scenes=len(test),log_groups=len(testlogs),keyframes=sum(m['keyframes'] for m in meta.values()),arms=len(ARMS),annotation_truth_available=False,frame_rows=len(allrows),hashes={f:sha(OUT/f) for f in files},limitations='Historical confirmation not new holdout; projected 3D annotations not manual Tesla/2D labels. No training or new data, no Tesla truth, no deployment, no metric safety claim.',elapsed_s=round(time.monotonic()-start,2)))
    print('COMPLETE',flush=True);print(json.dumps(rows,indent=2),flush=True);print(json.dumps(ia,indent=2),flush=True)
if __name__=='__main__':
    try:main()
    except Exception as e:
        if OUT.exists():put(OUT/'blocked.json',dict(status='BLOCKED_REQUIRES_DIAGNOSIS',error=repr(e)))
        raise
