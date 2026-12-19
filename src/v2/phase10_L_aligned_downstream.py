"""Source routing wrapper to rerun only four shifted clips with frozen H/I/J/K/L functions."""
import os
os.environ.update(OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1')
import pathlib,sys,csv,json,hashlib,collections
import cv2,numpy as np
import phase10_H_relative_temporal as H
import phase10_I_motion as I
import phase10_J_tracking as J
import phase10_K_causal_forecast as K
import phase10_L_robustness as L
B=pathlib.Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase10_Footage')
RUNS=('Phase10_Research_Run_v1','Phase10_Research_Supplement_v1')
BAD={'P10_007','P10_019','P10_023','P10_S002'}
def sha(p):
 h=hashlib.sha256()
 with pathlib.Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def read(p):return json.loads(p.read_text())
def rd(p):
 with p.open(newline='') as f:return list(csv.DictReader(f))
def put(p,v):t=p.with_suffix('.tmp');t.write_text(json.dumps(v,indent=2,allow_nan=False));t.replace(p)
def table(p,data,fields=None):
 assert data or fields
 t=p.with_suffix('.tmp')
 with t.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields or list(data[0]));w.writeheader();w.writerows(data)
 t.replace(p)
class View:
 def __init__(self,root,prefix):
  self.root=root;self.mapping={'10H_relative_depth_cache':root/'10L_corrected_depth_cache_v1','10J_perception_cache':root/'10L_corrected_perception_cache_v1','10H_relative_temporal_v1':prefix/'H','10I_motion_v1_iofix':prefix/'I','10J_tracking_v1':prefix/'J','10K_causal_forecast_v1':prefix/'K'}
 def __truediv__(self,name): return self.mapping.get(name,self.root/name)
def verify(d):
 m=read(d/'complete.json')
 for f,h in m['hashes'].items():assert sha(d/f)==h,(d,f)
 return sha(d/'complete.json')
def recache(c,run,d,root,cond,view):
 cid=c['clip_id'];old=root/'10L_robustness_v1'/cid;source=view/'10J_perception_cache'/cid;mark=d/'complete.json'
 if mark.exists():verify(d);return rd(d/'perturb_summary.csv'),rd(d/'observational.csv')[0]
 verify(old);verify(source)
 def objs(rows):
  out=collections.defaultdict(list)
  for x in rows:
   i=int(x['sample_idx'])
   if i%4==0:out[i].append(L.obj(x['detection_id'],x['class_id'],x['confidence'],[x[k] for k in ('x1','y1','x2','y2')]))
  return out
 cache=objs(rd(source/'detections.csv'));clean=objs([x for x in rd(old/'raw_detections.csv') if x['variant']=='clean'])
 prior=[x for x in rd(old/'frame_comparisons.csv') if x['comparison']=='cache_vs_clean'];rr=[];links=[]
 for r in prior:
  i=int(r['sample_idx']);s,l=L.compare(cache[i],clean[i],.99)
  z=dict(sample_idx=i,source_frame=int(r['source_frame']),raw_frame_sha256=r['raw_frame_sha256'],gray_mean=float(r['gray_mean']),bright_fraction=float(r['bright_fraction']),dark_fraction=float(r['dark_fraction']),comparison='cache_vs_clean',comparison_wall_s=float(r['comparison_wall_s']),**s)
  rr.append(z);links.extend(dict(sample_idx=i,comparison='cache_vs_clean',**x) for x in l)
 keys=('reference_count','comparison_count','reference_high','comparison_high','matched','reference_only','comparison_only','reference_high_matched_any','reference_high_matched_high','comparison_only_high')
 summary=dict(clip_id=cid,cohort=run,comparison='cache_vs_clean',frames=len(rr),**{k:sum(x[k] for x in rr) for k in keys},matched_iou_median=L.med([x['matched_iou_median'] for x in rr]),matched_conf_delta_median=L.med([x['matched_conf_delta_median'] for x in rr]),max_matched_coord_delta_px=max([x['max_matched_coord_delta_px'] for x in rr if x['max_matched_coord_delta_px'] is not None],default=None),max_matched_abs_conf_delta=max([x['max_matched_abs_conf_delta'] for x in rr if x['max_matched_abs_conf_delta'] is not None],default=None),median_comparison_wall_s=L.med([x['comparison_wall_s'] for x in rr]))
 summary.update(candidate_retention=L.ratio(summary['matched'],summary['reference_count']),high_matched_any_fraction=L.ratio(summary['reference_high_matched_any'],summary['reference_high']),high_retention=L.ratio(summary['reference_high_matched_high'],summary['reference_high']))
 ss=[summary]+[x for x in rd(old/'perturb_summary.csv') if x['comparison']!='cache_vs_clean']
 obs=L.observe(c,run,view,cond,rr)
 table(d/'corrected_cache_frame_comparisons.csv',rr);table(d/'corrected_cache_match_ledger.csv',links,['sample_idx','comparison','status','reference_id','comparison_id','reference_class','comparison_class','reference_conf','comparison_conf','iou','confidence_delta','max_coord_delta_px'])
 table(d/'perturb_summary.csv',ss);table(d/'observational.csv',[obs])
 put(mark,dict(source_sha=c['sha256'],original_perturb_marker_sha=sha(old/'complete.json'),hashes={x.name:sha(x) for x in d.iterdir() if x.is_file() and x!=mark}))
 return ss,obs
def test():
 r=pathlib.Path('/example/evidence');p=r/'correction';v=View(r,p)
 assert v/'10H_relative_depth_cache'==r/'10L_corrected_depth_cache_v1' and v/'10G_calibration_feasibility_v1'==r/'10G_calibration_feasibility_v1' and v/'10J_tracking_v1'==p/'J'
 assert all(callable(f) for f in (H.clip,I.clip,J.clip,K.clip,L.observe,H.summarise,I.summary,J.aggregate,K.aggregate,L.aggregate))
 print('routing and original frozen callable imports PASS')
def main():
 if len(sys.argv)==2 and sys.argv[1]=='--selftest':test();return
 cv2.setNumThreads(1);d=pathlib.Path(sys.argv[1]);job=sys.argv[2];p=read(d/'protocol.json');assert sha(__file__)==p['script_sha256']
 for f,h in p['frozen_files'].items():assert sha(f)==h,f
 root=d.parent;view=View(root,d)
 for sub in ('H','I','J','K','L','H_summary','I_summary','J_summary','K_summary','L_summary'):(d/sub).mkdir(exist_ok=True)
 mask,motion=I.primitive();allH=[];allF=[];allG=[];allC=[];allJ=[];allK=[];pairK=[];allL=[];obsL=[];mapping=[]
 for run in RUNS:
  cc=rd(B/run/'freeze/clip_manifest_private.csv');conds={x['clip_id']:x for x in rd(B/run/'privacy_reduced_visual_audit/blinded_clip_conditions_ai.csv')};sel={0,len(cc)//2,len(cc)-1}
  for i,c in enumerate(cc):
   cid=c['clip_id'];audit=read(root/'10L_decoder_alignment_v1'/cid/'complete.json')
   assert (audit['summary']['mismatch']>0)==(cid in BAD)
   stages={'H':'10H_relative_temporal_v1','I':'10I_motion_v1_iofix','J':'10J_tracking_v1','K':'10K_causal_forecast_v1','L':'10L_robustness_v1'}
   if cid in BAD:
    for k in stages:(d/k/cid).mkdir(exist_ok=True)
    H.clip(c,run,d/'H'/cid,view);I.clip(c,run,d/'I'/cid,view,mask,motion);J.clip(c,run,d/'J'/cid,view,i in sel);K.clip(c,run,d/'K'/cid,view,i in sel);recache(c,run,d/'L'/cid,root,conds[cid],view)
    loc={k:d/k/cid for k in stages}
   else:loc={k:root/v/cid for k,v in stages.items()}
   mm={}
   for k,x in loc.items():
    mm[k]=verify(x)
    mapping.append(dict(clip_id=cid,cohort=run,stage=k,corrected=int(cid in BAD),complete_marker_path=str(x/'complete.json'),marker_sha256=mm[k],decoder_audit_sha256=sha(root/'10L_decoder_alignment_v1'/cid/'complete.json')))
   allH+=rd(loc['H']/'pairs.csv');allF+=rd(loc['I']/'frozen_affine_steps.csv');allG+=rd(loc['I']/'geometry_steps.csv');allC+=rd(loc['I']/'matched_affine_chains.csv')
   allJ+=rd(loc['J']/'summary.csv');allK+=rd(loc['K']/'summary.csv');pairK+=rd(loc['K']/'paired_variants.csv');allL+=rd(loc['L']/'perturb_summary.csv');obsL+=rd(loc['L']/'observational.csv')
   print('verified integrated clip',cid,'corrected',cid in BAD,flush=True)
 assert len(allH)==10290 and len(allF)==10290 and len(allG)==7560 and len(allC)==1080 and len(allJ)==1080 and len(allK)==1620 and len(allL)==90 and len(obsL)==30
 table(d/'clip_stage_provenance.csv',mapping)
 table(d/'H_summary'/'all_pairs.csv',allH);hs=H.summarise(allH,d/'H_summary')
 is_=I.summary(allF,allG,allC,d/'I_summary')
 table(d/'J_summary'/'all_clip_variant_summary.csv',allJ);js=J.aggregate(allJ,d/'J_summary')
 table(d/'K_summary'/'all_clip_summary.csv',allK);table(d/'K_summary'/'paired_variant_details.csv',pairK);ks=K.aggregate(allK,pairK,d/'K_summary')
 ls=L.aggregate(allL,obsL,d/'L_summary')
 # Include K timing/movement cohort fields reproducibly, same predeclared per-clip aggregation.
 g=collections.defaultdict(list)
 for x in allK:g[(x['cohort'],x['variant'],x['hops'])].append(x)
 extra=[]
 for key,v in sorted(g.items()):
  def vals(k):return [float(x[k]) for x in v if x[k]!='']
  a,b,m=vals('actual_dt_min_s'),vals('actual_dt_max_s'),vals('target_movement_median_px')
  extra.append(dict(cohort=key[0],variant=key[1],hops=key[2],actual_dt_min_s=min(a) if a else None,actual_dt_max_s=max(b) if b else None,target_movement_equal_clip_median_px=float(np.median(m)) if m else None,target_movement_eligible_clips=len(m)))
 table(d/'K_summary'/'audit_timing_movement_summary.csv',extra)
 manifest={}
 for sub in ('H_summary','I_summary','J_summary','K_summary','L_summary'):
  for x in (d/sub).iterdir():
   if x.is_file():manifest[str(x.relative_to(d))]=sha(x)
 manifest['clip_stage_provenance.csv']=sha(d/'clip_stage_provenance.csv')
 put(d/'summary_manifest.json',manifest)
 put(d/'result.json',dict(status='PASS',job_id=job,clips=30,corrected_clips=sorted(BAD),reused_aligned_clips=26,summary_manifest_sha256=sha(d/'summary_manifest.json'),H_pairs=len(allH),I_steps=len(allF),J_variant_scopes=len(allJ),K_variant_horizon_scopes=len(allK),L_clip_comparisons=len(allL),scope='Corrected all-30 proxy summaries with exact source-aligned cache; original results preserved. No ground truth or promotion.'))
if __name__=='__main__':main()
