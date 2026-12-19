"""Phase10F: read-only cross-phase GMC audit and fixed cadence diagnostics.
No model inference or tuning; private derived outputs only. Run from WSL."""
import os,sys,time,signal,subprocess,fcntl,ast,hashlib,json,csv,collections,math,traceback
from pathlib import Path
os.environ.update(OMP_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2',MKL_NUM_THREADS='2',MPLBACKEND='Agg')
BASE=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase10_Footage')
OUT=BASE/'Phase10_10F_Evidence';OUT.mkdir(exist_ok=True)
REPO=Path('/home/michael/DriveScene-phase10')
P9=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase9_Evidence')
PY=Path('/home/michael/DriveScene/.venv-phase2/bin/python')
RUNS={'primary':BASE/'Phase10_Research_Run_v1','supplement':BASE/'Phase10_Research_Supplement_v1'}
SOURCE=REPO/'src/v2/run_phase4_iteration3_final_holdout.py'
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def rd(p):
 with Path(p).open(newline='',encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def wr(p,rs,fields=None):
 p=Path(p);p.parent.mkdir(exist_ok=True,parents=True)
 fields=fields or list(dict.fromkeys(k for r in rs for k in r))
 t=p.with_name(p.name+'.tmp')
 with t.open('w',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rs)
 t.replace(p)
def j(p,x):
 p=Path(p);p.parent.mkdir(exist_ok=True,parents=True);t=p.with_name(p.name+'.tmp');t.write_text(json.dumps(x,indent=2,allow_nan=False,default=str)+'\n');t.replace(p)
def load(p):return json.loads(Path(p).read_text())
def beat(stage,**kw):j(OUT/'heartbeat.json',dict(stage=stage,unix=time.time(),**kw))
def log(*a):print(*a,flush=True)
def setup():
 import cv2,numpy as np
 cv2.setNumThreads(1)
 tree=ast.parse(SOURCE.read_text())
 nodes=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name in ('mask','motion')]
 assert len(nodes)==2
 g={'cv2':cv2,'np':np};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(SOURCE),'exec'),g)
 return cv2,np,g['mask'],g['motion']
def protocol():
 files={f'{k}/{n}':sha(r/'freeze'/n) for k,r in RUNS.items() for n in ('protocol.json','clip_manifest_private.csv','frame_schedule.csv','review_frames.csv')}
 plan=dict(status='FIXED_BEFORE_DIAGNOSTIC_REPLAY',frozen_sources=files,gmc_source_sha=sha(SOURCE),script_sha=sha(Path(__file__)),scope='Descriptive post-primary investigation; not a new unseen holdout, no model promotion.',archived='All 30 Tesla windows and all Phase9 original development, original holdout and fresh original episode GMC records; exclude first frame; verify available hashes; adapted fresh duplicated image-space observations not treated independent.',instrumented_replay='All 49 transitions/window; frozen YOLO boxes at endpoints; exact half-scale frozen gate. Seed each pair 42; archive parity is checked and discrepancies explicitly retained. Detailed ratio, scale, angle and gate predicates; overlapping reason counts non-exclusive.',cadence='Every clip: transitions target sample indices 4,8,...,48 (12 per clip). Nested direct 0.5s, 2 x ~0.25s, 4 x ~0.125s; use all-pixel masks for ALL comparator paths, not original detector-masked estimate. Match same endpoints. Chain passes only if EVERY constituent gate accepts. Record per-step and chain acceptance, not pose accuracy. Full-image mask can include dynamic actors; no claim cadence alone fixes tracking or that a chain is accurate.',case_selection='Post-hoc diagnostic plates with separate keys: high inlier accepted, low inlier rejected, rejected recovered with 8Hz chain, failed at all cadences. Select deterministic cases with valid ledger keys; no cherry-picked performance metric.',privacy='All raw video paths, frames and local diagnostic plates remain in approved local project directory; no publication.',no_go='No accuracy claim from GMC acceptance, no GT, no identity switch estimate, no metric occupancy, no calibration, no TTC.')
 p=OUT/'protocol.json'
 if p.exists():assert load(p)==plan,'Frozen analysis protocol drift'
 else:j(p,plan)
 return plan
def motion_detail(prev,cur,pm,cm,detail_vectors=False):
 """Original exact mathematical gates with diagnostic fields, no change to decisions."""
 import numpy as np,cv2
 identity=np.array([[1.,0.,0.],[0.,1.,0.]])
 d=dict(valid=0,reason='',points=0,inliers=0,residual_px=0.,inlier_ratio='',scale='',angle_deg='',n_initial=0,n_forward_backward=0,fail_inliers=0,fail_ratio=0,fail_scale=0,fail_angle=0,background_mask_prev_fraction=float((pm>0).mean()),background_mask_cur_fraction=float((cm>0).mean()))
 vectors=None
 def ret(reason,H=identity):
  d['reason']=reason
  return H,d,vectors
 p=cv2.goodFeaturesToTrack(prev,maxCorners=600,qualityLevel=.015,minDistance=6,mask=pm)
 if p is None or len(p)<15:
  d['n_initial']=0 if p is None else len(p);return ret('few_features')
 d['n_initial']=len(p)
 q,ok,_=cv2.calcOpticalFlowPyrLK(prev,cur,p,None)
 if q is None:return ret('flow_failed')
 back,ok2,_=cv2.calcOpticalFlowPyrLK(cur,prev,q,None)
 if back is None:return ret('backflow_failed')
 xy=q.reshape(-1,2);h,w=cur.shape
 safe=(xy[:,0]>=0)&(xy[:,0]<w)&(xy[:,1]>=0)&(xy[:,1]<h)
 ids=np.flatnonzero(safe);bg=np.zeros(len(xy),bool);bg[ids]=cm[xy[ids,1].astype(int),xy[ids,0].astype(int)]>0
 good=(ok.ravel()>0)&(ok2.ravel()>0)&bg&(np.linalg.norm(p.reshape(-1,2)-back.reshape(-1,2),axis=1)<=1.5)
 a=p.reshape(-1,2)[good];b=xy[good];n=len(a);d['points']=n;d['n_forward_backward']=n
 if n<15:return ret('few_valid_tracks')
 H,inl=cv2.estimateAffinePartial2D(a,b,method=cv2.RANSAC,ransacReprojThreshold=2.,maxIters=2000,confidence=.99,refineIters=10)
 if H is None or inl is None:return ret('ransac_failed')
 ii=inl.ravel()>0;k=int(ii.sum());sc=float(np.linalg.norm(H[:,0]));ang=float(np.degrees(np.arctan2(H[1,0],H[0,0])));ratio=k/n
 d.update(inliers=k,inlier_ratio=ratio,scale=sc,angle_deg=ang,fail_inliers=int(k<15),fail_ratio=int(ratio<.5),fail_scale=int(not .8<=sc<=1.25),fail_angle=int(abs(ang)>15))
 if detail_vectors:vectors=(a,b,ii,H.copy())
 if k<15 or ratio<.5 or not .8<=sc<=1.25 or abs(ang)>15:return ret('quality_gate')
 d['residual_px']=float(2*np.median(np.linalg.norm(a[ii]@H[:,:2].T+H[:,2]-b[ii],axis=1)));d['valid']=1;H[:,2]*=2
 return ret('accepted',H)
def dec(cap,idx,cv2,np):
 cap.set(cv2.CAP_PROP_POS_FRAMES,int(idx));ok,im=cap.read();assert ok and im is not None,idx
 pos=int(round(cap.get(cv2.CAP_PROP_POS_FRAMES)));assert not pos or pos==idx+1,(idx,pos)
 return cv2.cvtColor(cv2.resize(im,None,fx=.5,fy=.5),cv2.COLOR_BGR2GRAY)
def inputs():
 for cohort,r in RUNS.items():
  f=r/'freeze'
  for n,h in load(f/'protocol.json')['hashes'].items():assert sha(f/n)==h
  clips=rd(f/'clip_manifest_private.csv')
  schedule=collections.defaultdict(list)
  for x in rd(f/'frame_schedule.csv'):schedule[x['clip_id']].append(x)
  conditions={x['clip_id']:x for x in rd(r/'privacy_reduced_visual_audit/blinded_clip_conditions_ai.csv')}
  for c in clips:yield cohort,r,c,schedule[c['clip_id']],conditions[c['clip_id']]
def replay():
 cv2,np,mask,frozen=setup();protocol()
 dest=OUT/'per_clip';dest.mkdir(exist_ok=True)
 for i,(cohort,base,c,sched,cond) in enumerate(inputs(),1):
  cid=c['clip_id'];d=dest/cid
  if (d/'complete.json').exists():
   a=load(d/'complete.json')
   for f,h in a['hashes'].items():assert sha(d/f)==h
   continue
  d.mkdir(exist_ok=True);beat('cadence',clip=i,total=30,status='start')
  path=BASE/'Phase10_Intake'/c['relative_path'];assert sha(path)==c['sha256']
  inf=base/'inference'/cid;gmc=rd(inf/'gmc.csv');assert len(gmc)==50
  dets=collections.defaultdict(list)
  for z in rd(inf/'detections.csv'):dets[int(z['sample_idx'])].append(dict(box=[float(z[q]) for q in ['x1','y1','x2','y2']]))
  cap=cv2.VideoCapture(str(path));assert cap.isOpened()
  r=[];step=[];chains=[]
  prior=0;prev=dec(cap,int(sched[0]['source_frame']),cv2,np);pm=mask(prev,dets[0])
  for n in range(1,len(sched)):
   beat('cadence',clip=i,total=30,transition=n,clip_id=cid)
   aidx=int(sched[n-1]['source_frame']);bidx=int(sched[n]['source_frame'])
   cur=dec(cap,bidx,cv2,np);cm=mask(cur,dets[n])
   archived=gmc[n];assert int(archived['sample_idx'])==n
   cv2.setRNGSeed(42);H,di,_=motion_detail(prev,cur,pm,cm)
   cv2.setRNGSeed(42);refH,ref=frozen(prev,cur,pm,cm)
   assert all(di[k]==ref[k] for k in ['valid','reason','points','inliers']) and np.allclose(H,refH) and abs(di['residual_px']-ref['residual_px'])<1e-8,('instrumentation parity',cid,n)
   parity=all(str(di[k])==str(archived[k]) for k in ['valid','reason','points','inliers'])
   transform_diff=max(abs(float(H[a,b])-float(archived[f'h{a}{b}'])) for a in range(2) for b in range(3))
   key=dict(cohort=cohort,clip_id=cid,context=cond['context_stratum'],illumination=cond['illumination'],scene=cond['coarse_scene'],sample_idx=n,prev_source_frame=aidx,source_frame=bidx,delta_source_s=(bidx-aidx)/float(c['source_fps']))
   r.append(dict(**key,archive_valid=int(archived['valid']),archive_reason=archived['reason'],archive_points=int(archived['points']),archive_inliers=int(archived['inliers']),archive_gate_parity=int(parity),archive_transform_max_abs_diff=transform_diff,**di))
   if n%4==0:
    # Same endpoints, nested quarter subdivisions and identical full masks.
    ix=[int(round(aidx+(bidx-aidx)*k/4)) for k in range(5)];assert len(set(ix))==5
    ims={0:prev,4:cur}
    for k in [1,2,3]:ims[k]=dec(cap,ix[k],cv2,np)
    cache={}
    for splits in [1,2,4]:
     segments=[int(k*4/splits) for k in range(splits+1)];ok=[];HH=np.eye(3);res=[]
     for a,b in zip(segments,segments[1:]):
      x,y=ims[a],ims[b];full=np.full(x.shape,255,np.uint8)
      cv2.setRNGSeed(42);h,e,_=motion_detail(x,y,full,full)
      ok.append(e['valid']);res.append(e['residual_px'] if e['valid'] else None)
      T=np.eye(3);T[:2]=h;HH=T@HH
      step.append(dict(**key,substeps=splits,step_index=len(ok),step_start_frame=ix[a],step_end_frame=ix[b],step_dt_s=(ix[b]-ix[a])/float(c['source_fps']),**e))
     chains.append(dict(**key,substeps=splits,chain_valid=int(all(ok)),accepted_steps=sum(ok),total_steps=splits,composed_h00=float(HH[0,0]),composed_h01=float(HH[0,1]),composed_h02=float(HH[0,2]),composed_h10=float(HH[1,0]),composed_h11=float(HH[1,1]),composed_h12=float(HH[1,2]),composition_valid=int(all(ok))))
   prev,pm=cur,cm
  cap.release()
  assert len(r)==49 and len(chains)==36 and len(step)==84
  wr(d/'masked_replay.csv',r);wr(d/'cadence_steps.csv',step);wr(d/'cadence_chains.csv',chains)
  j(d/'complete.json',dict(clip_id=cid,archive_parity=sum(x['archive_gate_parity'] for x in r),transitions=len(r),chains=len(chains),steps=len(step),hashes={f:sha(d/f) for f in ['masked_replay.csv','cadence_steps.csv','cadence_chains.csv']}))
  log('10F GMC replay',i,'/30',cid,'archive parity',sum(x['archive_gate_parity'] for x in r),'/49')
def summarize():
 import numpy as np,matplotlib
 matplotlib.use('Agg')
 import matplotlib.pyplot as plt
 protocol();dest=OUT/'per_clip'
 meta={c['clip_id']:(cohort,base,c,sched,cond) for cohort,base,c,sched,cond in inputs()}
 assert len(meta)==30
 replay=[];step=[];chains=[]
 for cid in sorted(meta):
  d=dest/cid;done=load(d/'complete.json')
  for f,h in done['hashes'].items():assert sha(d/f)==h
  replay+=rd(d/'masked_replay.csv');step+=rd(d/'cadence_steps.csv');chains+=rd(d/'cadence_chains.csv')
 assert len(replay)==1470 and len(step)==2520 and len(chains)==1080
 wr(OUT/'masked_gmc_replay.csv',replay);wr(OUT/'cadence_steps.csv',step);wr(OUT/'cadence_chains.csv',chains)
 p9=[]
 for cohort,root,n in [('carla_development',P9/'9D/development/predictions',40),('carla_original_holdout',P9/'9D/holdout/predictions',80),('carla_fresh_original',P9/'9X/original/9D/holdout/predictions',80)]:
  ps=sorted(root.glob('*/gmc.csv'));assert len(ps)==n,(cohort,len(ps))
  for p in ps:
   m=p.parent/'manifest.json'
   if m.exists():
    manifest=load(m);assert manifest['gmc.csv']==sha(p),str(p)
   rs=rd(p);assert len(rs)==40 and rs[0]['reason']=='first'
   for x in rs[1:]:
    p9.append(dict(cohort=cohort,episode=p.parent.name,manifest_hash_verified=int(m.exists()),**x))
 wr(OUT/'phase9_archived_gmc_transitions.csv',p9)
 def rate(rr,k):return sum(int(r[k]) for r in rr)/len(rr) if rr else None
 def median(vals):
  a=[float(v) for v in vals if v not in ('',None)];return float(np.median(a)) if a else None
 def basic(label,rr,valid='valid',reason='reason',group=''):
  cnt=collections.Counter(x[reason] for x in rr)
  return dict(cohort=label,group=group,transitions=len(rr),accepted=sum(int(x[valid]) for x in rr),acceptance=rate(rr,valid),quality_gate=cnt.get('quality_gate',0),few_features=cnt.get('few_features',0),few_valid_tracks=cnt.get('few_valid_tracks',0),ransac_failed=cnt.get('ransac_failed',0),flow_failed=cnt.get('flow_failed',0),backflow_failed=cnt.get('backflow_failed',0),median_points=median([x.get('archive_points',x.get('points')) for x in rr]))
 cross=[]
 for cohort in sorted({x['cohort'] for x in p9}):cross.append(basic(cohort,[x for x in p9 if x['cohort']==cohort]))
 for cohort in ['primary','supplement','combined_descriptive']:
  rr=[x for x in replay if cohort=='combined_descriptive' or x['cohort']==cohort]
  cross.append(basic('tesla_'+cohort,rr,'archive_valid','archive_reason','all'))
  for context in sorted({x['context'] for x in rr}):
   for illum in sorted({x['illumination'] for x in rr if x['context']==context}):
    zz=[x for x in rr if x['context']==context and x['illumination']==illum];cross.append(basic('tesla_'+cohort,zz,'archive_valid','archive_reason',context+'/'+illum))
 wr(OUT/'cross_phase_gmc_summary.csv',cross)
 gates=[]
 for label,rr in [('all',replay),('roadway', [x for x in replay if x['context']=='roadway']),('roadway/daylight',[x for x in replay if x['context']=='roadway' and x['illumination']=='daylight']),('roadway/night',[x for x in replay if x['context']=='roadway' and x['illumination']=='night']),('other_controls',[x for x in replay if x['context']!='roadway'])]:
  bad=[x for x in rr if x['reason']=='quality_gate'];qualified=[x for x in rr if x['reason'] in ('accepted','quality_gate')]
  gates.append(dict(group=label,transitions=len(rr),replay_accepted=sum(int(x['valid']) for x in rr),archive_parity_count=sum(int(x['archive_gate_parity']) for x in rr),quality_gate_rejected=len(bad),insufficient_inliers=sum(int(x['fail_inliers']) for x in bad),low_inlier_ratio=sum(int(x['fail_ratio']) for x in bad),outside_scale=sum(int(x['fail_scale']) for x in bad),outside_angle=sum(int(x['fail_angle']) for x in bad),median_ratio_accepted=median([x['inlier_ratio'] for x in qualified if x['valid']=='1']),median_ratio_quality_rejected=median([x['inlier_ratio'] for x in bad]),median_initial_features=median([x['n_initial'] for x in rr])))
 wr(OUT/'gmc_gate_predicates.csv',gates)
 cad=[]
 # All strata kept separate from mixed control, and same 0.5s interval endpoints.
 for label,pred in [('all',lambda x:True),('roadway',lambda x:x['context']=='roadway'),('roadway/daylight',lambda x:x['context']=='roadway' and x['illumination']=='daylight'),('roadway/night',lambda x:x['context']=='roadway' and x['illumination']=='night'),('other_controls',lambda x:x['context']!='roadway')]:
  for n in [1,2,4]:
   cc=[x for x in chains if pred(x) and int(x['substeps'])==n];sp=[x for x in step if pred(x) and int(x['substeps'])==n];keys={(x['clip_id'],x['sample_idx']) for x in cc}
   original=[x for x in replay if (x['clip_id'],x['sample_idx']) in keys]
   assert len(original)==len(cc)
   cad.append(dict(group=label,nominal_hz=2*n,intervals=len(cc),individual_steps=len(sp),step_accepted=sum(int(x['valid']) for x in sp),step_acceptance=rate(sp,'valid'),all_steps_accepted=sum(int(x['chain_valid']) for x in cc),interval_chain_acceptance=rate(cc,'chain_valid'),archived_masked_2hz_accepted=sum(int(x['archive_valid']) for x in original),archived_masked_2hz_acceptance=rate(original,'archive_valid'),median_step_dt_s=median([x['step_dt_s'] for x in sp])))
 wr(OUT/'cadence_summary.csv',cad)
 # Paired transition matrix on the road subset.
 grouped=collections.defaultdict(dict)
 for x in chains:grouped[x['clip_id'],x['sample_idx']][int(x['substeps'])]=x
 paired=[]
 for key,v in sorted(grouped.items()):
  assert set(v)=={1,2,4}
  x=v[1];paired.append(dict(clip_id=key[0],sample_idx=key[1],context=x['context'],illumination=x['illumination'],fullmask_2hz_chain=int(v[1]['chain_valid']),fullmask_4hz_chain=int(v[2]['chain_valid']),fullmask_8hz_chain=int(v[4]['chain_valid'])))
 wr(OUT/'cadence_paired_intervals.csv',paired)
 # Track count and lifetimes as descriptive only. Same detector and differing tracker settings, no GT.
 clipstats=rd(BASE/'Phase10_10B_E_Evidence/combined_clip_summary_private.csv')
 wr(OUT/'tracking_diagnostics_per_window.csv',[{k:x[k] for k in ['clip_id','cohort','context_stratum','illumination','group','DS_Track_A_unique_ids','classical_raw_unique_ids','DS_Track_A_observed_frames_per_id','classical_raw_observed_frames_per_id','DS_Track_A_short_tracks','classical_raw_short_tracks','DS_Track_A_reappearance_gaps','classical_raw_reappearance_gaps']} for x in clipstats])
 # Visualization: no pooling as independent drives or accuracy.
 z=[x for x in cross if x['cohort'].startswith('carla') or (x['cohort']=='tesla_combined_descriptive' and x['group'] in ('roadway/daylight','roadway/night','all'))]
 labels=[x['cohort'].replace('carla_','CARLA ').replace('tesla_combined_descriptive','Tesla')+(' '+x['group'] if x['group'] else '') for x in z]
 plt.figure(figsize=(11,5));plt.barh(labels,[100*x['acceptance'] for x in z],color=['#67849c' if x['cohort'].startswith('carla') else '#d18c48' for x in z]);plt.xlim(0,100);plt.xlabel('Archived GMC gate acceptance (%) — not pose accuracy');plt.tight_layout();plt.savefig(OUT/'cross_phase_gmc_acceptance.png',dpi=180);plt.close()
 z=[x for x in cad if x['group']=='roadway'];xx=np.arange(3)
 plt.figure(figsize=(9,5));plt.bar(xx-.2,[100*x['step_acceptance'] for x in z],.4,label='Per step');plt.bar(xx+.2,[100*x['interval_chain_acceptance'] for x in z],.4,label='All steps in matched interval');plt.xticks(xx,['2 Hz','4 Hz','8 Hz']);plt.ylabel('Full-image gate acceptance (%)');plt.ylim(0,100);plt.legend();plt.title('Cadence diagnostic on identical frozen roadway endpoints');plt.tight_layout();plt.savefig(OUT/'gmc_cadence_roadway.png',dpi=180);plt.close()
 z=[x for x in replay if x['context']=='roadway' and x['inlier_ratio']!=''];plt.figure(figsize=(9,5));plt.hist([float(x['inlier_ratio']) for x in z if x['valid']=='1'],bins=np.linspace(0,1,21),alpha=.6,label='Accepted');plt.hist([float(x['inlier_ratio']) for x in z if x['valid']=='0'],bins=np.linspace(0,1,21),alpha=.6,label='Rejected');plt.axvline(.5,color='black',linestyle='--',label='Frozen ratio gate');plt.xlabel('RANSAC inlier fraction');plt.ylabel('Roadway transitions');plt.legend();plt.tight_layout();plt.savefig(OUT/'roadway_inlier_ratio_histogram.png',dpi=180);plt.close()
 outcome=collections.Counter((p['fullmask_2hz_chain'],p['fullmask_4hz_chain'],p['fullmask_8hz_chain']) for p in paired if p['context']=='roadway')
 cases=[]
 rr=[x for x in replay if x['context']=='roadway' and x['inlier_ratio']!='']
 accept=[x for x in rr if x['valid']=='1'];reject=[x for x in rr if x['valid']=='0']
 if accept:cases.append(('high_consensus_accepted',max(accept,key=lambda x:float(x['inlier_ratio']))))
 if reject:cases.append(('low_consensus_rejected',min(reject,key=lambda x:float(x['inlier_ratio']))))
 pm={(x['clip_id'],x['sample_idx']):x for x in paired}
 recovered=[x for x in rr if (x['clip_id'],x['sample_idx']) in pm and pm[x['clip_id'],x['sample_idx']]['fullmask_2hz_chain']==0 and pm[x['clip_id'],x['sample_idx']]['fullmask_8hz_chain']==1]
 if recovered:cases.append(('shorter_cadence_chain_recovery',min(recovered,key=lambda x:(x['clip_id'],int(x['sample_idx'])))))
 failed=[x for x in rr if (x['clip_id'],x['sample_idx']) in pm and all(pm[x['clip_id'],x['sample_idx']][k]==0 for k in ['fullmask_2hz_chain','fullmask_4hz_chain','fullmask_8hz_chain'])]
 if failed:cases.append(('all_cadences_rejected',min(failed,key=lambda x:(x['clip_id'],int(x['sample_idx'])))))
 wr(OUT/'case_keys.csv',[dict(case=name,**x) for name,x in cases])
 s=dict(status='PASS',phase9_transition_rows=len(p9),phase10_transition_rows=len(replay),instrumentation_exact_parity_rows=len(replay),archive_gate_parity_rows=sum(int(x['archive_gate_parity']) for x in replay),archive_transform_equal_tol_1e_6_rows=sum(float(x['archive_transform_max_abs_diff'])<1e-6 for x in replay),cadence_matched_intervals=len(paired),cadence_roadway_intervals=sum(x['context']=='roadway' for x in paired),cadence_step_rows=len(step),cross_phase=cross,gate_predicates=gates,cadence=cad,paired_roadway_chain_outcomes={str(k):v for k,v in outcome.items()},limitations=['No reference pose, tracking identity, or true ego-motion accuracy.','Phase9 vs Tesla uses same frozen GMC primitives and 2Hz nominal cadence but different camera aspect/resolution, scenes, domain, and object-detector masks; comparison descriptive not causal.','The cadence test uses all pixels in every comparator to control mask policy; dynamic actors can contribute. Composed transform is not proven correct. No tracker reran at faster cadence.','This is post-hoc diagnostic on accessed windows; no hyperparameter changes or promotion.'])
 j(OUT/'diagnostics_summary.json',s);log('10F summaries:',json.dumps({k:v for k,v in s.items() if k not in ('cross_phase','gate_predicates','cadence','limitations')},indent=2))
def plates():
 cv2,np,mask,_=setup();mapping={c['clip_id']:(cohort,r,c,sched,cond) for cohort,r,c,sched,cond in inputs()};cases=rd(OUT/'case_keys.csv');out=OUT/'case_plates';out.mkdir(exist_ok=True)
 ledger=[]
 for z in cases:
  cid=z['clip_id'];cohort,r,c,sched,cond=mapping[cid];idx=int(z['sample_idx']);p=BASE/'Phase10_Intake'/c['relative_path']
  cap=cv2.VideoCapture(str(p));a=dec(cap,int(z['prev_source_frame']),cv2,np);b=dec(cap,int(z['source_frame']),cv2,np);cap.release()
  ds=collections.defaultdict(list)
  for t in rd(r/'inference'/cid/'detections.csv'):ds[int(t['sample_idx'])].append(dict(box=[float(t[k]) for k in ['x1','y1','x2','y2']]))
  am,bm=mask(a,ds[idx-1]),mask(b,ds[idx]);cv2.setRNGSeed(42);H,d,v=motion_detail(a,b,am,bm,True)
  assert str(d['valid'])==z['valid'] and str(d['inliers'])==z['inliers']
  # Privacy-reduced source texture; correspondence coordinates stay exact in the half-size grid.
  def background(im):
   tiny=cv2.resize(im,(112,84),interpolation=cv2.INTER_AREA);tiny=cv2.GaussianBlur(tiny,(3,3),.65)
   return cv2.cvtColor(cv2.resize(tiny,(im.shape[1],im.shape[0]),interpolation=cv2.INTER_NEAREST),cv2.COLOR_GRAY2BGR)
  left=background(a);right=background(b);w=a.shape[1]
  canvas=np.hstack([left,right])
  if v:
   aa,bb,ii,_=v
   for x,y,ok in zip(aa,bb,ii):
    p0=tuple(map(int,x));p1=(int(y[0])+w,int(y[1]));color=(80,225,120) if ok else (80,100,235)
    cv2.line(canvas,p0,p1,color,1,cv2.LINE_AA);cv2.circle(canvas,p0,2,color,-1);cv2.circle(canvas,p1,2,color,-1)
  canvas=cv2.copyMakeBorder(canvas,62,45,0,0,cv2.BORDER_CONSTANT,value=(24,24,24))
  cv2.putText(canvas,f"{z['case']} | {cid} sample {idx} | masked 2 Hz replay",(12,25),cv2.FONT_HERSHEY_SIMPLEX,.65,(240,240,240),1)
  cv2.putText(canvas,f"gate={d['reason']} | inliers={d['inliers']}/{d['points']} | ratio={d['inlier_ratio']} | green accepted inlier, red outlier",(12,50),cv2.FONT_HERSHEY_SIMPLEX,.45,(240,240,240),1)
  cv2.putText(canvas,'Privacy-reduced image textures; points and lines in native half-resolution coordinates. Diagnostic only.',(12,canvas.shape[0]-15),cv2.FONT_HERSHEY_SIMPLEX,.48,(230,230,230),1)
  f=out/(z['case']+'.png');assert cv2.imwrite(str(f),canvas)
  ledger.append(dict(case=z['case'],clip_id=cid,sample_idx=idx,prev_source_frame=z['prev_source_frame'],source_frame=z['source_frame'],replay_gate=d['reason'],inliers=d['inliers'],points=d['points'],file=f.name,sha256=sha(f)))
 wr(out/'inventory.csv',ledger);j(OUT/'case_plates_status.json',dict(status='PASS',cases=len(ledger)))
def verify():
 import numpy as np,cv2
 beat('final_audit',status='begin');records=[];checked=[];counts=collections.Counter()
 for cohort,root,c,sched,cond in inputs():
  cid=c['clip_id'];beat('final_audit',clip=cid)
  p=BASE/'Phase10_Intake'/c['relative_path'];assert sha(p)==c['sha256'];checked.append(dict(cohort=cohort,clip_id=cid,source_bytes=p.stat().st_size,source_sha256=c['sha256'],source_frames=c['source_frames']))
  d=root/'inference'/cid;done=load(d/'complete.json')
  for n,h in done['sha256'].items():assert sha(d/n)==h
  det=rd(d/'detections.csv');tr=rd(d/'tracks.csv');frames=rd(d/'frames.csv');state=rd(d/'tracker_states.csv');em=rd(d/'embedding_index.csv')
  assert len(frames)==50 and len(em)==len(det)
  emb=np.load(d/'appearance_embeddings.npy',allow_pickle=False);assert emb.shape==(len(det),512) and np.isfinite(emb).all()
  assert sorted(int(z['index']) for z in em)==list(range(len(det)))
  keys={(x['sample_idx'],x['detection_id']):x for x in det};assert len(keys)==len(det)
  assert {(x['sample_idx'],x['detection_id']) for x in em}==set(keys)
  seen=set()
  for x in tr:
   k=x['variant'],x['sample_idx'],x['track_id'];assert k not in seen;seen.add(k)
   z=keys[x['sample_idx'],x['detection_id']]
   assert int(z['class_id'])==int(x['class_id']) and all(abs(float(z[a])-float(x[a]))<1e-4 for a in ('x1','y1','x2','y2'))
  with np.load(d/'semantic_masks.npz',allow_pickle=False) as f:
   ar=f['masks'];assert ar.shape==(50,int(c['height']),int(c['width'])) and ar.dtype==np.uint8 and ar.max()<=3
  v=cv2.VideoCapture(str(d/'overlay.mp4'));n=0
  while True:
   ok,im=v.read()
   if not ok:break
   assert im is not None and im.shape[:2]==(480,960);n+=1
  v.release();assert n==50
  counts.update(clips=1,frames=len(frames),video_decoded_frames=n,det_rows=len(det),track_rows=len(tr),embedding_vectors=len(em),semantic_mask_frames=50)
  log('audit',cid,n,'video frames')
 wr(OUT/'selected_raw_source_integrity.csv',checked)
 # Full byte-level snapshot of current output directories; mutable watchdog fields included as current snapshot only.
 folders=list(RUNS.values())+[BASE/'Phase10_10B_E_Evidence',OUT,BASE/'Phase10_Automation']
 for root in folders:
  for p in sorted(root.rglob('*')):
   if not p.is_file() or p.name in ('final_archive_snapshot.csv','final_archive_summary.json','heartbeat.json','supervisor_status.json','supervisor.lock') or p.name.startswith('final_audit_attempt_'):continue
   st=p.stat();h=sha(p);after=p.stat();assert st.st_size==after.st_size and st.st_mtime_ns==after.st_mtime_ns,('changed during hash',str(p))
   records.append(dict(root=root.name,relative_path=p.relative_to(root).as_posix(),bytes=st.st_size,sha256=h))
  beat('final_audit',folder=root.name,files=len(records))
 wr(OUT/'final_archive_snapshot.csv',records)
 j(OUT/'final_archive_summary.json',dict(status='PASS',snapshot_files=len(records),snapshot_bytes=sum(x['bytes'] for x in records),snapshot_sha256=sha(OUT/'final_archive_snapshot.csv'),selected_sources_rehashed=len(checked),verified=counts,scope='Snapshot of Phase10 generated run/evidence/scripts, not full 420-file decrypted archives. Selected original front sources independently SHA256 matched. All 30 overlay videos decoded, all masks/embeddings and track-to-detection keys checked. Mutable heartbeat and current audit logs excluded. Not an off-device backup or evidence of accuracy.'))
def supervise():
 lock=open(OUT/'supervisor.lock','a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 protocol();history=[];status=OUT/'supervisor_status.json'
 if status.exists():history=load(status).get('history',[])
 def state(s,**kw):j(status,dict(status=s,unix=time.time(),history=history,**kw))
 for name,marker,timeout in [('replay',None,360),('summarize',OUT/'diagnostics_summary.json',360),('plates',OUT/'case_plates_status.json',180),('verify',OUT/'final_archive_summary.json',600)]:
  if marker and marker.exists():continue
  if name=='replay' and len(list((OUT/'per_clip').glob('*/complete.json')))==30:continue
  for n in range(1,4):
   beat(name,attempt=n);state('RUNNING',stage=name,attempt=n)
   logp=OUT/(('final_audit' if name=='verify' else name)+f'_attempt_{int(time.time())}.log')
   with logp.open('w') as f:
    p=subprocess.Popen([str(PY),'-u',str(Path(__file__).resolve()),name],stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
    why=''
    while p.poll() is None:
     time.sleep(5);age=time.time()-load(OUT/'heartbeat.json')['unix']
     if age>timeout:
      why=f'heartbeat timeout {age}';os.killpg(p.pid,signal.SIGTERM)
      try:p.wait(timeout=15)
      except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);p.wait()
      break
   ok=p.returncode==0 and (marker is None or marker.exists())
   history.append(dict(stage=name,attempt=n,returncode=p.returncode,success=ok,reason=why,log=logp.name))
   if ok:state('CHECKPOINTED',stage=name);break
   tail=logp.read_text(errors='replace')[-2500:];state('RECOVERING',stage=name,last_error=tail)
   if 'Frozen analysis protocol drift' in tail or n==3:state('BLOCKED_REQUIRES_DIAGNOSIS',stage=name,last_error=tail);return 2
   time.sleep(15*n)
 state('COMPLETE',stage='10F');return 0
if __name__=='__main__':
 cmd=sys.argv[1] if len(sys.argv)>1 else 'supervise'
 if cmd=='supervise':sys.exit(supervise())
 protocol();{'replay':replay,'summarize':summarize,'plates':plates,'verify':verify}[cmd]()
