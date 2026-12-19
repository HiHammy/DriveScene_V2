"""Validate and combine separately frozen personal clip cohorts. All data remain private/local."""
from pathlib import Path
import csv,json,hashlib,collections,math,os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import cv2
base=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase10_Footage')
repo=Path('/home/michael/DriveScene-phase10')
out=base/'Phase10_10B_E_Evidence';out.mkdir(exist_ok=True)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for x in iter(lambda:f.read(1048576),b''):h.update(x)
 return h.hexdigest()
def read(p):
 with p.open(newline='',encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def write(p,rs):
 assert rs
 keys=list(dict.fromkeys(k for r in rs for k in r))
 with p.open('w',newline='',encoding='utf-8') as f:
  wr=csv.DictWriter(f,fieldnames=keys);wr.writeheader();wr.writerows(rs)
def dump(p,r):p.write_text(json.dumps(r,indent=2,allow_nan=False)+'\n')
def avg(x):
 x=[float(y) for y in x if y not in ('',None)]
 return float(np.mean(x)) if x else None
clips=[];frames=[];tracks=[];review=[];flags=[];runinfo=[];input_hashes=set();clip_ids=set();sample_keys=set();review_keys=set();conditions=[]
for cohort,r,n in [('primary',base/'Phase10_Research_Run_v1',24),('supplement',base/'Phase10_Research_Supplement_v1',6)]:
 froot=r/'freeze';inf=r/'inference';ana=r/'analysis';audit=r/'privacy_reduced_visual_audit'
 freeze=json.loads((froot/'protocol.json').read_text())
 for name,h in freeze['hashes'].items():assert sha(froot/name)==h
 mf=read(froot/'clip_manifest_private.csv');assert len(mf)==n
 sch=read(froot/'frame_schedule.csv');rv=read(froot/'review_frames.csv')
 assert len(sch)==n*50 and len(rv)==n*5
 cnd={x['clip_id']:x for x in read(audit/'blinded_clip_conditions_ai.csv')}
 rev=read(audit/'ai_assisted_frame_review.csv')
 assert len(cnd)==n and len(rev)==5*n and {x['review_id'] for x in rev}=={x['review_id'] for x in rv}
 diag=read(ana/'frame_diagnostics.csv');tr=read(ana/'track_rows.csv');cl=read(ana/'clip_summary.csv');fl=read(ana/'diagnostic_flags.csv')
 assert len(diag)==len(sch)
 for p in mf:
  cid=p['clip_id'];assert cid not in clip_ids and p['sha256'] not in input_hashes
  clip_ids.add(cid);input_hashes.add(p['sha256'])
  c=inf/cid;done=json.loads((c/'complete.json').read_text())
  for name,h in done['sha256'].items():assert sha(c/name)==h
  assert done['frames']==50 and done['review_frames']==5
  v=cv2.VideoCapture(str(c/'overlay.mp4'));assert v.isOpened() and int(v.get(cv2.CAP_PROP_FRAME_COUNT))==50
  ok,im=v.read();v.release();assert ok and im is not None
  local_rv=[z for z in rv if z['clip_id']==cid]
  for z in local_rv:
   rid=z['review_id'];assert (c/'review_overlays'/(rid+'.png')).is_file() and (froot/z['raw_frame']).is_file()
  d={**p,**cnd[cid],**next(y for y in cl if y['clip_id']==cid),'cohort':cohort}
  clips.append(d);conditions.append(dict(cohort=cohort,**cnd[cid]))
 for x in diag:
  key=x['clip_id'],x['sample_idx'];assert key not in sample_keys;sample_keys.add(key)
  frames.append(dict(cohort=cohort,context_stratum=cnd[x['clip_id']]['context_stratum'],illumination=cnd[x['clip_id']]['illumination'],**x))
 for x in rev:
  assert x['review_id'] not in review_keys;review_keys.add(x['review_id']);review.append(dict(cohort=cohort,**x))
 tracks.extend(dict(cohort=cohort,**x) for x in tr);flags.extend(dict(cohort=cohort,**x) for x in fl)
 runinfo.append(dict(cohort=cohort,clips=n,frames=len(sch),review_frames=len(rv),track_rows=len(tr),diagnostic_flags=len(fl),protocol_sha256=sha(froot/'protocol.json'),model_provenance_sha256=sha(inf/'model_provenance.json'),supervisor=json.loads((r/'supervisor_status.json').read_text())))
assert len(clips)==30 and len(frames)==1500 and len(review)==150 and len(sample_keys)==1500
assert len(review_keys)==150
assert {x['review_id'] for x in frames if x['review_id']}==review_keys
assert all(x['review_status']=='AI_ASSISTED_VISUAL_REVIEW_COMPLETE_NOT_HUMAN_VERIFIED' for x in review)
write(out/'combined_clip_summary_private.csv',clips);write(out/'combined_frame_diagnostics.csv',frames);write(out/'combined_track_rows.csv',tracks);write(out/'combined_diagnostic_flags.csv',flags);write(out/'combined_blinded_conditions_ai.csv',conditions);write(out/'combined_ai_assisted_visual_review.csv',review)
coverage=[];detail=[]
for cohort in ['primary','supplement','combined_descriptive_only']:
 pool=[x for x in clips if cohort=='combined_descriptive_only' or x['cohort']==cohort]
 for st in sorted({x['context_stratum'] for x in pool}):
  for illum in sorted({x['illumination'] for x in pool if x['context_stratum']==st}):
   cc=[x for x in pool if x['context_stratum']==st and x['illumination']==illum];ids={x['clip_id'] for x in cc};ff=[x for x in frames if x['clip_id'] in ids];rr=[x for x in review if x['clip_id'] in ids]
   coverage.append(dict(cohort=cohort,stratum=st,illumination=illum,clips=len(cc),sampled_frames=len(ff),ai_reviewed_frames=len(rr),provisional_groups=len({x['drive_group'] for x in cc})))
   detail.append(dict(cohort=cohort,stratum=st,illumination=illum,clips=len(cc),frames=len(ff),mean_actor_detection_count=avg([x['det_count'] for x in ff]),mean_gmc_valid_clip_fraction=avg([x['gmc_valid_rate'] for x in cc]),mean_predicted_lane_fraction=avg([x['class3_fraction'] for x in ff]),mean_compensated_lane_overlap_clip=avg([x['class3_mean_warp_iou'] for x in cc]),mean_DS_Track_A_distinct_ids_per_window=avg([x['DS_Track_A_unique_ids'] for x in cc]),mean_classical_distinct_ids_per_window=avg([x['classical_raw_unique_ids'] for x in cc]),visual_review_candidate_issue_count=sum(x['candidate_issue']!='no_obvious_coarse_discrepancy' for x in rr),visual_review_frames=len(rr)))
write(out/'condition_coverage.csv',coverage);write(out/'condition_diagnostics.csv',detail)
h=collections.Counter(x['candidate_issue'] for x in review)
write(out/'visual_review_issue_leads.csv',[dict(candidate_issue=k,frames=v,scope='Coarse AI-assisted observations; not confirmed failure rate') for k,v in h.most_common()])
# Separate road and controls; no pooling disguised as i.i.d. independent drives.
combined=[x for x in coverage if x['cohort']=='combined_descriptive_only']
labels=[x['stratum']+' / '+x['illumination'] for x in combined]
plt.figure(figsize=(11,5));plt.barh(labels,[x['clips'] for x in combined],color='#3677a3');plt.xlabel('Frozen source windows');plt.title('Coverage by coarse visually reviewed condition');plt.tight_layout();plt.savefig(out/'condition_coverage.png',dpi=180);plt.close()
d=[x for x in detail if x['cohort']=='combined_descriptive_only'];plt.figure(figsize=(11,5));plt.barh([x['stratum']+' / '+x['illumination'] for x in d],[x['mean_gmc_valid_clip_fraction'] for x in d],color='#598b73');plt.xlim(0,1);plt.xlabel('Mean within-window GMC acceptance (diagnostic, not accuracy)');plt.tight_layout();plt.savefig(out/'gmc_by_condition.png',dpi=180);plt.close()
plt.figure(figsize=(11,6));cs=[(k,v) for k,v in h.most_common() if k!='no_obvious_coarse_discrepancy'];plt.barh([k.replace('_',' ') for k,v in reversed(cs)],[v for k,v in reversed(cs)],color='#ba713c');plt.xlabel('AI-audited frames with candidate issue (not verified failures)');plt.tight_layout();plt.savefig(out/'visual_issue_leads.png',dpi=180);plt.close()
road=sum(x['context_stratum']=='roadway' for x in clips)
summary=dict(status='10B_10C_10D_COMPLETE_10E_AI_ASSISTED_VISUAL_REVIEW_COMPLETE_HUMAN_GT_PENDING',clips=len(clips),roadway_windows=road,other_control_windows=len(clips)-road,sampled_frames=len(frames),roadway_frames=sum(x['context_stratum']=='roadway' for x in frames),ai_reviewed_frames=len(review),human_verified_gt_frames=0,overlay_videos=len(clips),track_rows=len(tracks),diagnostic_flags=len(flags),provisional_groups=len({x['drive_group'] for x in clips}),runs=runinfo,coverage=combined,issue_leads=dict(h),limitations=['30 temporally separated source windows, not 30 independent drives; three provisional chronology groups, two selection cohorts. Supplement selected using only raw thumbnails after nonroad controls discovered and before viewing predictions.','Five primary frames per window visually assessed using privacy-reduced image derivatives; reviewer was AI, not human. Actual human independent manual labels and verification remain pending. No precision/recall, ID switches, HOTA or true failure rate.','2Hz sampled image-level processing. No metric depth, occupancy, TTC, calibration or closed-loop driving safety.','Frozen detector + appearance/GMC tracker and SegFormer; image-space transfer only. No V1 ByteTrack comparison was run in this pass; classical raw is a same-detector comparator.','Visual QA is diagnostic: possible lane edge/paint confusion, alternate area/shoulder extension, glare actor dropout, intersection mask fragmentation. Avoid claims of confirmed failures without full-resolution human review.'])
dump(out/'summary.json',summary)
# Human review packet remains clearly independent from AI observations.
write(out/'human_verification_remaining.csv',[dict(review_id=x['review_id'],clip_id=x['clip_id'],cohort=x['cohort'],ai_candidate_issue=x['candidate_issue'],human_annotation_status='PENDING',human_reviewer='',human_observation='',human_severity='',human_ground_truth_reference='') for x in review])
log=repo/'docs/V2/phase10_project_log.md'
log.write_text('# Phase 10 B–E execution — 2026-12-17\n\n'
'## Status\n10B dataset freeze; 10C frozen inference; 10D unlabeled diagnostics; and 10E AI-assisted coarse visual review completed. Independent human ground truth/verification remains pending. No production or metric safety qualification.\n\n'
f'## Verified results\n- Primary: 24 windows / 1,200 2Hz inference frames / 120 visually reviewed frames.\n- Roadway supplement: 6 separately frozen windows / 300 2Hz frames / 30 visual reviews. Primary was not overwritten. Supplement was raw-only screened when controls were discovered; no model outputs were consulted before selecting it.\n- Combined (descriptive): {road} roadway windows and {30-road} non-road/parking/access controls, 3 provisional chronology groups, {len(frames)} frames, {len(review)} AI-reviewed frames, {len(clips)} annotated overlay videos. No verified independent drive count.\n'
f'- {len(tracks)} emitted track observation rows across two variants; {len(flags)} diagnostic-flag frame rows. Not ID switches, unique physical actors, or proven errors.\n\n'
'## Method\nRaw-only maximin scan of 103 eligible candidates, chronology separation and frozen file/frame hashes; 24 primary central source windows, plus six separate roadway supplementary windows. Image-space SegFormer-B2, YOLOv8m using frozen Phase 4 detector configuration, frozen ResNet18 ImageNet appearance, DS-Track-A (frozen GMC and appearance, raw boxes) vs same detector classical raw. No training or threshold tuning. 2Hz nominal frame-index schedule; no synchronized ego state or camera calibration. No metric depth/BEV/TTC. Preserve all original footage and archive member names privately.\n\n'
'## Findings and caveats\nHighway and clear road corridors often looked spatially plausible, including underpasses and night. Potential issue leads include glare-related missing boxes, lane edge vs actual paint ambiguity, alternative-area extension toward shoulders, intersection and parking fragmentation, and near-foreground mask holes. Stationary garage windows generally lacked broad road output in the coarse visuals. Parking scenes show near actors boxed but are not road-performance evidence. All statements are AI-assisted coarse qualitative observations only; no ground truth labels or human confirmation. Full-resolution human review queue stays local; automated output flags must not be treated as failures.\n\n'
'## Local evidence\nWindows Downloads/DriveScene_Phase10_Footage: Phase10_Research_Run_v1, Phase10_Research_Supplement_v1, Phase10_10B_E_Evidence, Phase10_Automation. Both runs retain frozen manifests, hashes, raw frames, full masks/embeddings, tracks and detections CSV, state and GMC CSV, MP4 overlays, reviewer packets, and supervisor logs. Combined summary, condition tables, visual review CSV, figures and remaining human-verification queue in Phase10_10B_E_Evidence. All evidence is private; no raw media committed or published.\n\n'
'## Reliability\nEach phase checkpointed; Linux systemd service independent of chat, 3 attempts/heartbeat timeout per stage, per-clip atomic completion, Windows Task Scheduler outer recovery every five minutes for up to 24 hours, terminal auto-disable, retries never alter scientific invariants. Results verified from run markers, hashes, exact keys and readable videos. Separate worktree based on phase9-work commit 7d7a257; Phase 9 worktree untouched.\n')
print(json.dumps({k:v for k,v in summary.items() if k not in ('runs','limitations')},indent=2))
