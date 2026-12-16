"""Audit initial kinematic baseline outputs, preserve raw evidence, and record milestone."""
from pathlib import Path
import csv,json,hashlib,collections,shutil,subprocess,math
import numpy as np
R=Path(__file__).resolve().parents[2];V=R/'results/v2';A=R/'docs/V2/artifacts/phase7';A.mkdir(parents=True,exist_ok=True)
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def js(p):return json.loads(p.read_text())
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def write(p,a):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(a[0]),lineterminator='\n');w.writeheader();w.writerows(a)
def dump(p,q):p.write_text(json.dumps(q,indent=2)+'\n')
O=V/'phase7_kinematic_audit';O.mkdir(exist_ok=False)
reports=[]
for co in ['pilot','train']:
 p=V/('phase7_kinematic_'+co);q=js(p/'summary.json')
 for n,h in q['sha256'].items():assert sha(p/n)==h
 windows=collections.defaultdict(list);points=0
 for r in read(p/'trajectory_points.csv'):
  x,y=float(r['pred_x']),float(r['pred_y']);a,b=float(r['anchor_x']),float(r['anchor_y']);vx,vy=float(r['vx']),float(r['vy']);dt=float(r['elapsed_s'])
  assert math.hypot(x-a-vx*dt,y-b-vy*dt)<1e-10
  points+=1
  if r['reference_valid']!='1':continue
  rx,ry=float(r['ref_x']),float(r['ref_y']);ra,rb=float(r['reference_anchor_x']),float(r['reference_anchor_y'])
  ae=math.hypot(x-rx,y-ry);de=math.hypot((x-a)-(rx-ra),(y-b)-(ry-rb))
  assert abs(ae-float(r['absolute_error_m']))<1e-10 and abs(de-float(r['displacement_error_m']))<1e-10
  windows[r['scene'],r['frame'],r['id'],r['method']].append((int(r['step']),ae,de))
 n=0
 for r in read(p/'window_metrics.csv'):
  w=sorted(windows[r['scene'],r['frame'],r['id'],r['method']]);assert [x[0] for x in w]==list(range(1,7));h=int(float(r['horizon_nominal_s'])*2);w=w[:h]
  for k,v in [('absolute_ade_m',sum(x[1] for x in w)/h),('absolute_fde_m',w[-1][1]),('displacement_ade_m',sum(x[2] for x in w)/h),('displacement_fde_m',w[-1][2])]:assert abs(v-float(r[k]))<1e-10
  n+=1
 assert n==len(windows)*3
 reports.append(dict(cohort=co,verified_points=points,verified_window_metric_rows=n,counts=q['counts']))
 for name in ['summary.json','comparison.csv','source_manifest.csv']:shutil.copy2(p/name,A/(co+'_'+name))
 for r in read(p/'comparison.csv'):
  if r['horizon_s']=='3.0' and r['method'] in ['hold','cv_kf','cv_hgb']:print(co,r,flush=True)
dump(O/'summary.json',dict(scope='Independent recomputation of saved kinematic point equations and per-window ADE/FDE, not upstream tracking, reference associations or HGB feature extraction.',cohorts=reports))
shutil.copy2(O/'summary.json',A/'kinematic_audit_summary.json')
p=R/'docs/V2/phase7_project_log.md'
with p.open('a') as f:f.write('\n\n7A/B completed initial training-only kinematic baseline: pilot 80 frames / 221 common complete 3s windows; train 1,281 frames / 6,378 metric rows / 5,620 history-valid / 4,587 complete query windows / 2,733 complete reference-supported windows. Remaining 1,739 lack current reference and 115 incomplete future reference within complete time windows. Six estimators share measured raw-surface anchor. HGB velocities from Phase6 training log-OOF predictions. At nominal 3s, train absolute ADE/FDE hold 7.9751/9.8472 m, CVKF 9.1176/12.1350, CVHGB 7.4571/8.8572. Displacement ADE/FDE hold 3.4449/5.8836, CVKF 5.8902/10.1118, CVHGB 3.2734/5.6079. Mean current anchor error 6.3200 m. Forecast query timestamps are offline evaluation times, not future actor features; camera/sample reference anchor times differ. Common cohort requires complete 6 future same-instance labels, excludes unsupported references rather than treating them as errors. No temporal predictor fitted, no Phase7 development/test scoring. All raw predictions, eligibility and metrics retained; saved-output formula audit passed. Next 7C learned temporal predictor; no test promotion.\\n'.replace('\\n','\n'))
# Compact local evidence mirror; no duplicate upstream caches or large data in git.
W=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase7_Evidence');assert not W.exists();W.mkdir()
inv=[]
for root in [V/'phase7_kinematic_pilot',V/'phase7_kinematic_train',O]:
 for p in sorted(root.rglob('*')):
  if p.is_file():
   rel=p.relative_to(R);t=W/rel;t.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,t);h=sha(p);assert sha(t)==h;inv.append(dict(path=str(rel),bytes=p.stat().st_size,sha256=h))
write(W/'initial_inventory.csv',inv);dump(A/'initial_archive_summary.json',dict(files=len(inv),bytes=sum(r['bytes'] for r in inv),inventory_sha256=sha(W/'initial_inventory.csv'),scope='WSL/Windows copies; no independent external backup. Upstream source hashes retained.'))
cmd=['git','-C',str(R)];subprocess.run(cmd+['add','src/v2/phase7_audit_initial.py','docs/V2/phase7_project_log.md','docs/V2/artifacts/phase7'],check=True);subprocess.run(cmd+['diff','--cached','--check'],check=True);subprocess.run(cmd+['commit','-m','Verify-and-preserve-Phase-7-training-kinematic-baselines'],check=True)
print('ARCHIVE',len(inv),sum(r['bytes'] for r in inv),reports,flush=True)
subprocess.run(cmd+['push','-u','origin','phase7-work'],check=True)
local=subprocess.check_output(cmd+['rev-parse','HEAD'],text=True).strip();remote=subprocess.check_output(cmd+['ls-remote','--heads','origin','phase7-work'],text=True).split()[0];assert local==remote
print('REMOTE VERIFIED',local,subprocess.check_output(cmd+['status','--short','--branch'],text=True),flush=True)
