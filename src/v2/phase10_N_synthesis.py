"""Source-aligned paired propagation, cross-domain gate synthesis and evidence integrity."""
import os
os.environ.update(OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1')
import pathlib,sys,collections,hashlib,subprocess
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from phase10_K_causal_forecast import B,RUNS,sha,rd,read,put,table,med,METHODS
R=pathlib.Path('/home/michael/DriveScene-phase10')
CONTRASTS=(('motion_on','appearance_D2_M0','appearance_D2_M2'),('motion_cadence','appearance_D2_M2','appearance_D2_M8'),('tracking_cadence','appearance_D2_M8','appearance_D8_M8'),('association','classical_D8_M8','appearance_D8_M8'))
HOPS=(1,2,4)
KEY=lambda r:(int(r['anchor_idx']),int(r['anchor_det']),int(r['hops']))
def frac(n,d):return n/d if d else None
def num(v):return float(v) if v not in ('',None) else None
def delta(a,b):return float(b)-float(a) if a not in ('',None) and b not in ('',None) else None
def assert_sha(p,h):assert p.is_file() and sha(p)==h,('hash mismatch',str(p))
def record(p,h):return dict(path=str(p),sha256=h,bytes=p.stat().st_size)
def manifest_audit(root,manifest):
 out=[]
 for f,h in manifest.items():
  p=root/f;assert_sha(p,h);out.append(record(p,h))
 return out
def archive_audit(d):
 F=B/'Phase10_10F_Evidence';old=read(F/'final_archive_summary.json');p=F/'final_archive_snapshot.csv';assert_sha(p,old['snapshot_sha256'])
 rows=rd(p);out=[]
 for r in rows:
  f=B/r['root']/r['relative_path'];n=int(r['bytes']);assert f.is_file(),f
  h=sha(f);actual=f.stat().st_size;status='EXACT'
  if h!=r['sha256'] or actual!=n:
   with f.open('rb') as fp:prefix=hashlib.sha256(fp.read(n)).hexdigest()
   status='APPEND_ONLY_WATCHDOG_LOG' if f.name=='windows_watchdog.log' and actual>=n and prefix==r['sha256'] else 'MISMATCH'
  out.append(dict(**r,current_bytes=actual,current_sha256=h,status=status))
 table(d/'preserved_10A_F_snapshot_audit.csv',out)
 assert len(rows)==old['snapshot_files'] and sum(int(r['bytes']) for r in rows)==old['snapshot_bytes']
 assert not [r for r in out if r['status']=='MISMATCH'],[r for r in out if r['status']=='MISMATCH']
 return collections.Counter(r['status'] for r in out)
def audit_hashes(c,E,route):
 cid=c['clip_id'];a=[];source=B/'Phase10_Intake'/c['relative_path'];assert_sha(source,c['sha256']);a.append(record(source,c['sha256']))
 dirs=[E/j/cid for j in ('10H_relative_depth_cache','10J_perception_cache','10H_relative_temporal_v1','10I_motion_v1_iofix','10J_tracking_v1','10K_causal_forecast_v1','10L_robustness_v1','10N_detector_propagation_v1')]
 dirs += [E/'10L_aligned_downstream_v1'/k/cid for k in 'HIJKL' if route[k]['corrected']=='1']
 if route['H']['corrected']=='1':dirs += [E/j/cid for j in ('10L_corrected_depth_cache_v1','10L_corrected_perception_cache_v1')]
 for p in dirs:
  m=read(p/'complete.json')
  if 'source_sha' in m:assert m['source_sha']==c['sha256']
  a+=manifest_audit(p,m['hashes']);a.append(record(p/'complete.json',sha(p/'complete.json')))
 for job,fn,k in [('10G_calibration_feasibility_v1','timestamps.csv','timestamp_sha'),('10L_decoder_alignment_v1','alignment.csv','csv_sha')]:
  p=E/job/cid;m=read(p/'complete.json');assert m['source_sha']==c['sha256'];assert_sha(p/fn,m[k]);a.extend(record(f,sha(f)) for f in (p/fn,p/'complete.json'))
 assert len({x['path'] for x in a})==len(a)
 return a
def fullgate(rows,rate,start,end):
 stride=8//rate;return int(all(int(rows[rate,i,i+stride]['valid']) for i in range(start,end,stride)))
def jgate(up,variant,end):
 if end==0:return 'first'
 _,dt,mt=variant.split('_');step=8//int(dt[1:]);m=int(mt[1:])
 q=[up[variant,j] for j in range(end-4+step,end+1,step)]
 if m==0:return 'off'
 return 'accepted' if all(r['motion_status']=='accepted' for r in q) else 'rejected'
def replay(c,cohort,E,dirs,route,by):
 cid=c['clip_id'];N=E/'10N_detector_propagation_v1'/cid;nr=rd(N/'forecasts.csv')
 Nby={(r['arm'],int(r['anchor_idx']),int(r['clean_anchor_det']),int(r['hops'])):r for r in nr};assert len(Nby)==len(nr)
 maxres=0.;joint=0
 with np.load(N/'forecast_paths.npz') as z:
  pred=z['predicted_boxes'];tar=z['target_boxes'];dt=z['dt_s'];assert len(pred)==len(tar)==len(dt)==len(nr)
  for r in nr:
   j=int(r['array_row']);h=int(r['hops']);assert abs(dt[j,h-1]-float(r['actual_dt_s']))<1e-9
   assert np.isfinite(pred[j,:,:h]).all() if r['history_eligible']=='1' else np.isnan(pred[j]).all()
   assert int(r['match_high'])>=int(r['emitted_high'])>=int(r['history_eligible'])>=int(r['joint_eligible'])
   if r['joint_eligible']=='1':
    joint+=1;center=lambda p:(p[...,:2]+p[...,2:])/2
    err=np.linalg.norm(center(pred[j,:,h-1])-center(tar[j,h-1]),axis=1)
    expected=np.array([float(r[m+'_abs_error_px']) for m in METHODS]);maxres=max(maxres,float(np.max(np.abs(err-expected))));assert np.allclose(err,expected,atol=.01,rtol=1e-6)
 L=dirs['L']/('corrected_cache_match_ledger.csv' if route['L']['corrected']=='1' else 'match_ledger.csv')
 mp={}
 for r in rd(L):
  if r['comparison']=='cache_vs_clean':
   assert r['status']=='matched' and float(r['iou'])>=.99
   mp[int(r['sample_idx']),int(r['reference_id'])]=int(r['comparison_id'])
 old=by['classical_D2_M0'];assert len(old)==sum(r['arm']=='clean' for r in nr)
 mismatch=0;maxdelta=0.;checked=0;elig_mismatch=0
 for (i,k,h),x in old.items():
  y=Nby['clean',i,mp[i,k],h];checked+=1
  target=';'.join(str(mp[i+4*(j+1),int(q)]) for j,q in enumerate(x['target_det_ids'].split(';')) if q!='')
  flags=(x['anchor_emitted']==y['emitted_high'] and x['history_eligible']==y['history_eligible'] and x['chain_survived']==y['chain_survived'] and x['joint_eligible']==y['joint_eligible'] and target==y['target_det_ids'])
  if not flags:elig_mismatch+=1
  if x['joint_eligible']=='1' and y['joint_eligible']=='1':
   v=max(abs(float(x[m+'_abs_error_px'])-float(y[m+'_abs_error_px'])) for m in METHODS);maxdelta=max(maxdelta,v);mismatch+=v>1e-5
 return [dict(clip_id=cid,cohort=cohort,anchor_horizon_keys=checked,clean_key_or_eligibility_mismatches=elig_mismatch,clean_joint_residual_mismatches_gt_1e_5=mismatch,clean_joint_max_abs_delta_px=maxdelta,all_perturb_joint_rows=joint,npz_residual_max_abs_delta_px=maxres)]
def clip(c,cohort,d,E,route):
 cid=c['clip_id'];d.mkdir(exist_ok=True);marker=d/'complete.json'
 names=('tracking_summary.csv','forecast_summary.csv','depth_summary.csv','motion_summary.csv','clean_replay_parity.csv','artifact_audit.csv')
 if marker.exists():
  m=read(marker);assert m['source_sha']==c['sha256'];manifest_audit(d,m['hashes']);return [rd(d/f) for f in names]
 dirs={}
 for stage,r in route.items():
  f=pathlib.Path(r['complete_marker_path']);assert_sha(f,r['marker_sha256']);dirs[stage]=f.parent
  assert_sha(E/'10L_decoder_alignment_v1'/cid/'alignment.csv',r['decoder_audit_sha256'])
 audits=audit_hashes(c,E,route);table(d/'artifact_audit.csv',audits)
 hrows=rd(dirs['H']/'pairs.csv');ds=[]
 for rate in (2,4,8):
  rr=[r for r in hrows if int(r['rate'])==rate]
  for group in ('background','actor'):
   pair=[(float(r[group+'_raw_mae']),float(r[group+'_aligned_mae'])) for r in rr if r[group+'_raw_mae']!='' and r[group+'_aligned_mae']!='']
   ds.append(dict(clip_id=cid,cohort=cohort,rate=rate,group=group,pairs=len(rr),paired=len(pair),aligned_lower=sum(b<a for a,b in pair),raw_median=med([a for a,b in pair]),aligned_median=med([b for a,b in pair]),paired_delta_median=med([b-a for a,b in pair])))
 table(d/'depth_summary.csv',ds)
 ir=rd(dirs['I']/'frozen_affine_steps.csv');aff={(int(r['rate']),int(r['i']),int(r['j'])):r for r in ir};assert len(aff)==343
 motion=[dict(clip_id=cid,cohort=cohort,start=i,end=i+4,**{f'gate_M{m}':fullgate(aff,m,i,i+4) for m in (2,4,8)}) for i in range(0,196,4)]
 for r in rd(dirs['I']/'matched_affine_chains.csv'):assert fullgate(aff,int(r['rate']),int(r['start']),int(r['end']))==int(r['chain_valid'])
 table(d/'motion_intervals.csv',motion)
 ms=[dict(clip_id=cid,cohort=cohort,intervals=49,accepted_M2=sum(r['gate_M2'] for r in motion),accepted_M4=sum(r['gate_M4'] for r in motion),accepted_M8=sum(r['gate_M8'] for r in motion),rescued_M8=sum(not r['gate_M2'] and r['gate_M8'] for r in motion),lost_M8=sum(r['gate_M2'] and not r['gate_M8'] for r in motion))]
 table(d/'motion_summary.csv',ms)
 up={(r['variant'],int(r['sample_idx'])):r for r in rd(dirs['J']/'updates.csv')}
 tracks={(r['variant'],int(r['sample_idx']),int(r['detection_id'])):int(r['track_id']) for r in rd(dirs['J']/'tracks.csv')}
 intervals=[];ts=[];fs=[];fl=[];by=collections.defaultdict(dict)
 for r in rd(dirs['K']/'forecasts.csv'):
  assert KEY(r) not in by[r['variant']];by[r['variant']][KEY(r)]=r
  tid=tracks.get((r['variant'],int(r['anchor_idx']),int(r['anchor_det'])))
  assert int(r['anchor_emitted'])==int(tid is not None) and (tid is None or tid==int(r['track_id']))
 for kind,base,comparison in CONTRASTS:
  rowlist=[]
  for i in range(0,197,4):
   x=up[base,i];y=up[comparison,i];a=jgate(up,base,i);b=jgate(up,comparison,i)
   assert x['source_frame']==y['source_frame'] and x['high_detections']==y['high_detections'] and x['detections']==y['detections']
   for g,v in [(a,base),(b,comparison)]:
    m=int(v.split('_')[-1][1:])
    if i and m:assert (g=='accepted')==bool(fullgate(aff,m,i-4,i))
   r=dict(clip_id=cid,cohort=cohort,contrast=kind,base=base,comparison=comparison,end=i,source_frame=int(x['source_frame']),base_gate=a,comparison_gate=b,high_detections=int(x['high_detections']),base_high_emitted=int(x['high_emitted']),comparison_high_emitted=int(y['high_emitted']),high_emitted_delta=int(y['high_emitted'])-int(x['high_emitted']))
   intervals.append(r);rowlist.append(r)
  den=sum(r['high_detections'] for r in rowlist)
  ts.append(dict(clip_id=cid,cohort=cohort,contrast=kind,base=base,comparison=comparison,endpoints=50,high_detections=den,base_high_emitted=sum(r['base_high_emitted'] for r in rowlist),comparison_high_emitted=sum(r['comparison_high_emitted'] for r in rowlist),coverage_delta=frac(sum(r['high_emitted_delta'] for r in rowlist),den),base_gate_accepted=sum(r['base_gate']=='accepted' for r in rowlist),comparison_gate_accepted=sum(r['comparison_gate']=='accepted' for r in rowlist),gate_rescued=sum(r['base_gate']=='rejected' and r['comparison_gate']=='accepted' for r in rowlist),gate_lost=sum(r['base_gate']=='accepted' and r['comparison_gate']=='rejected' for r in rowlist)))
  assert set(by[base])==set(by[comparison])
  for h in HOPS:
   rr=[]
   for key,x in by[base].items():
    if key[2]!=h:continue
    y=by[comparison][key];i=key[0];assert x['target_det_ids']==y['target_det_ids'] and x['chain_survived']==y['chain_survived'] and x['actual_dt_s']==y['actual_dt_s']
    r=dict(clip_id=cid,cohort=cohort,contrast=kind,hops=h,anchor_idx=i,anchor_det=key[1],actual_dt_s=float(x['actual_dt_s']),base_gate=jgate(up,base,i),comparison_gate=jgate(up,comparison,i),chain_survived=int(x['chain_survived']),base_emitted=int(x['anchor_emitted']),comparison_emitted=int(y['anchor_emitted']),base_history=int(x['history_eligible']),comparison_history=int(y['history_eligible']),base_joint=int(x['joint_eligible']),comparison_joint=int(y['joint_eligible']),joint_pair=int(x['joint_eligible']=='1' and y['joint_eligible']=='1'))
    for m in METHODS:r[m+'_abs_delta_px']=delta(x[m+'_abs_error_px'],y[m+'_abs_error_px']) if r['joint_pair'] else None
    rr.append(r);fl.append(r)
   s=dict(clip_id=cid,cohort=cohort,contrast=kind,hops=h,anchors=len(rr),**{k:sum(r[k] for r in rr) for k in ('chain_survived','base_emitted','comparison_emitted','base_history','comparison_history','base_joint','comparison_joint','joint_pair')})
   for k in ('emitted','history','joint'):s[k+'_delta_fraction']=frac(s['comparison_'+k]-s['base_'+k],len(rr))
   for m in METHODS:s[m+'_paired_abs_delta_median']=med([r[m+'_abs_delta_px'] for r in rr])
   fs.append(s)
 table(d/'tracking_intervals.csv',intervals);table(d/'tracking_summary.csv',ts);table(d/'forecast_summary.csv',fs)
 table(d/'forecast_linked.csv',fl,['clip_id','cohort','contrast','hops','anchor_idx','anchor_det','actual_dt_s','base_gate','comparison_gate','chain_survived','base_emitted','comparison_emitted','base_history','comparison_history','base_joint','comparison_joint','joint_pair']+[m+'_abs_delta_px' for m in METHODS])
 par=replay(c,cohort,E,dirs,route,by);table(d/'clean_replay_parity.csv',par)
 put(marker,dict(source_sha=c['sha256'],hashes={p.name:sha(p) for p in d.iterdir() if p.is_file() and p!=marker}));print('checkpoint',cid,'hashed',len(audits),'files; linked',len(fl),'rows',flush=True)
 return ts,fs,ds,ms,par,audits
def aggregate(t,f,dep,motion,d):
 tc=[];fc=[];dc=[];mc=[]
 for co in RUNS:
  for kind,base,comparison in CONTRASTS:
   rr=[r for r in t if r['cohort']==co and r['contrast']==kind]
   tc.append(dict(cohort=co,contrast=kind,base=base,comparison=comparison,clips=len(rr),eligible_clips=sum(num(r['coverage_delta']) is not None for r in rr),**{k:sum(int(r[k]) for r in rr) for k in ('endpoints','high_detections','base_high_emitted','comparison_high_emitted','base_gate_accepted','comparison_gate_accepted','gate_rescued','gate_lost')},coverage_delta_equal_clip_median=med([r['coverage_delta'] for r in rr])))
   for h in HOPS:
    rr=[r for r in f if r['cohort']==co and r['contrast']==kind and int(r['hops'])==h]
    out=dict(cohort=co,contrast=kind,hops=h,clips=len(rr),eligible_clips=sum(int(r['anchors'])>0 for r in rr),joint_pair_clips=sum(int(r['joint_pair'])>0 for r in rr),**{k:sum(int(r[k]) for r in rr) for k in ('anchors','chain_survived','base_emitted','comparison_emitted','base_history','comparison_history','base_joint','comparison_joint','joint_pair')})
    for k in ('emitted_delta_fraction','history_delta_fraction','joint_delta_fraction',*[m+'_paired_abs_delta_median' for m in METHODS]):out[k+'_equal_clip_median']=med([r[k] for r in rr])
    fc.append(out)
  for rate in (2,4,8):
   for group in ('background','actor'):
    rr=[r for r in dep if r['cohort']==co and int(r['rate'])==rate and r['group']==group]
    dc.append(dict(cohort=co,rate=rate,group=group,clips=len(rr),paired_clips=sum(int(r['paired'])>0 for r in rr),paired=sum(int(r['paired']) for r in rr),aligned_lower=sum(int(r['aligned_lower']) for r in rr),**{k+'_equal_clip_median':med([r[k] for r in rr]) for k in ('raw_median','aligned_median','paired_delta_median')}))
  rr=[r for r in motion if r['cohort']==co];mc.append(dict(cohort=co,**{k:sum(int(r[k]) for r in rr) for k in ('intervals','accepted_M2','accepted_M4','accepted_M8','rescued_M8','lost_M8')}))
 for name,rows in [('cohort_tracking_propagation.csv',tc),('cohort_forecast_propagation.csv',fc),('cohort_depth_alignment.csv',dc),('cohort_motion_chain.csv',mc)]:table(d/name,rows)
 fig,ax=plt.subplots(2,2,figsize=(12,8));labels=[x[0] for x in CONTRASTS]
 for i,co in enumerate(RUNS):
  rr=[r for r in tc if r['cohort']==co];ax[i,0].bar(labels,[100*r['coverage_delta_equal_clip_median'] for r in rr]);ax[i,0].axhline(0,color='k',lw=.7);ax[i,0].set_ylabel('Endpoint coverage change (pp)');ax[i,0].tick_params(axis='x',rotation=15);ax[i,0].set_title('Primary' if i==0 else 'Supplement')
  rr=[r for r in fc if r['cohort']==co and r['hops']==4]
  for j,m in enumerate(METHODS):ax[i,1].bar(np.arange(4)+(j-1)*.23,[np.nan if r[m+'_paired_abs_delta_median_equal_clip_median'] is None else r[m+'_paired_abs_delta_median_equal_clip_median'] for r in rr],.23,label=m)
  ax[i,1].set_xticks(range(4),labels,rotation=15);ax[i,1].axhline(0,color='k',lw=.7);ax[i,1].set_ylabel('Paired future-detector residual delta (px)');ax[i,1].legend();ax[i,1].set_title('2s joint survivors, not truth')
 fig.tight_layout();fig.savefig(d/'matched_component_propagation.png',dpi=150);plt.close(fig)
 return tc,fc,dc,mc
def cross_domain(d,mc):
 F=B/'Phase10_10F_Evidence';z=[]
 for name in ('carla_development','carla_original_holdout','carla_fresh_original'):
  rr=[r for r in rd(F/'phase9_archived_gmc_transitions.csv') if r['cohort']==name];assert rr and all(r['manifest_hash_verified']=='1' for r in rr)
  z.append(dict(domain='CARLA',cohort=name,run='Phase9 original archived',metric='frozen_affine_gate_acceptance',transitions=len(rr),accepted=sum(int(r['valid']) for r in rr),scope='archive gate, different image/mask/scene domain'))
 for name in ('primary','supplement'):
  rr=[r for r in rd(F/'masked_gmc_replay.csv') if r['cohort']==name];assert rr and all(r['archive_gate_parity']=='1' for r in rr)
  z.append(dict(domain='Tesla',cohort=name,run='Original 10F archive replay (preserved)',metric='frozen_affine_gate_acceptance',transitions=len(rr),accepted=sum(int(r['valid']) for r in rr),scope='historical archive-internal parity; exact-source alignment not assumed'))
 for r in mc:z.append(dict(domain='Tesla',cohort=r['cohort'],run='Exact-source corrected expanded I',metric='frozen_affine_gate_acceptance',transitions=r['intervals'],accepted=r['accepted_M2'],scope='masked direct nominal 2Hz gates; different image/mask/scene mix from CARLA'))
 for r in z:r['fraction']=frac(r['accepted'],r['transitions'])
 table(d/'cross_domain_gate_only.csv',z);return z
def test():
 a={(2,0,4):{'valid':'0'},**{(8,i,i+1):{'valid':'1'} for i in range(4)}}
 assert fullgate(a,2,0,4)==0 and fullgate(a,8,0,4)==1 and frac(1,0) is None and delta('',2) is None and delta(2,3)==1
 print('paired chain and undefined-denominator tests PASS')
def main():
 d=pathlib.Path(sys.argv[1]);jid=sys.argv[2];E=d.parent;p=read(d/'protocol.json');assert sha(__file__)==p['script_sha256']
 for f,h in p['frozen_files'].items():assert_sha(pathlib.Path(f),h)
 assert subprocess.run(['git','merge-base','--is-ancestor','bc29d0d','HEAD'],cwd=R).returncode==0
 A=E/'10L_aligned_downstream_v1';manifest_audit(A,read(A/'summary_manifest.json'))
 M=E/'10M_blind_benchmark_v1';manifest_audit(M,read(M/'package_manifest.json'))
 N=E/'10N_detector_propagation_v1';manifest_audit(N,read(N/'result.json')['summary_hashes'])
 archive=archive_audit(d);print('10A-F snapshot',dict(archive),flush=True)
 route=collections.defaultdict(dict)
 for r in rd(A/'clip_stage_provenance.csv'):assert r['stage'] not in route[r['clip_id']];route[r['clip_id']][r['stage']]=r
 t=[];f=[];dep=[];motion=[];par=[];audit=[]
 for co in RUNS:
  for c in rd(B/co/'freeze/clip_manifest_private.csv'):
   cid=c['clip_id'];assert set(route[cid])==set('HIJKL');a,b,g,h,j,k=clip(c,co,d/cid,E,route[cid]);t+=a;f+=b;dep+=g;motion+=h;par+=j;audit+=k
 assert len(t)==120 and len(f)==360 and len(dep)==180 and len(motion)==30 and len(par)==30
 for name,rows in [('all_clip_tracking_propagation.csv',t),('all_clip_forecast_propagation.csv',f),('all_clip_depth_alignment.csv',dep),('all_clip_motion_chain.csv',motion),('clean_replay_parity.csv',par),('verified_artifact_manifest.csv',audit)]:table(d/name,rows)
 tc,fc,dc,mc=aggregate(t,f,dep,motion,d);cross_domain(d,mc)
 claim=[dict(stage=s,observable=o,unavailable=u) for s,o,u in [('G','source hashes, container intervals, hypothetical flat-ground sensitivity','calibration/exposure synchronization/metric geometry'),('H','paired relative-depth residual on sparse surviving correspondences','metric depth or independently verified static/actor truth'),('I','same-mask affine gate/chain and hypothetical essential motion diagnostics','metric pose, scale, valid physical motion'),('J','same detector candidate support and local IDs under controlled tracker variants','human IDF1/MOTA/ID switches'),('K','causal future clean detector overlap-chain agreement with joint survival','true trajectory/identity, world position or TTC'),('L','paired synthetic dim/blur detector agreement and coarse unverified condition strata','natural weather or true detection robustness'),('M','raw blind package; zero verified independent annotation','human truth, actual interrater QC and metrics'),('N','controlled detector-output and tracker variant changes on matched keys, cross-domain internal gate','metric error propagation, safety or road readiness')]]
 table(d/'scientific_claim_boundaries.csv',claim)
 mf={p.name:sha(p) for p in d.iterdir() if p.is_file() and p.suffix in ('.csv','.png')};put(d/'summary_manifest.json',mf)
 put(d/'result.json',dict(status='PASS',job_id=jid,clips=30,verified_clip_artifact_files=len(audit),original_10A_F_snapshot=dict(archive),matched_component_forecast_rows=sum(int(r['anchors']) for r in f),clean_replay_keys=sum(int(r['anchor_horizon_keys']) for r in par),clean_replay_eligibility_mismatches=sum(int(r['clean_key_or_eligibility_mismatches']) for r in par),clean_replay_residual_mismatches=sum(int(r['clean_joint_residual_mismatches_gt_1e_5']) for r in par),perturb_joint_rows=sum(int(r['all_perturb_joint_rows']) for r in par),npz_residual_max_abs_delta_px=max(float(r['npz_residual_max_abs_delta_px']) for r in par),summary_manifest_sha256=sha(d/'summary_manifest.json'),scope='Source-aligned observable propagation and internal gate synthesis, original evidence preserved, independent truth unavailable, NO_PROMOTION'))
if __name__=='__main__':
 if sys.argv[1:]==['--selftest']:test()
 else:main()
