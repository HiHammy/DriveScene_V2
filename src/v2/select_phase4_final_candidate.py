from pathlib import Path
import json,csv,hashlib,numpy as np
R=Path('/home/michael/DriveScene-phase4')
O=R/'results/v2/phase4_development_comparison';C=R/'configs/v2'
j=json.loads((O/'summary.json').read_text());c=json.loads((C/'phase4_development_experiment.json').read_text())
assert len(j['custom_2d_high040']['scenes'])==20
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
a=j['custom_2d_high040']['filtered'];b=j['bytetrack_4_high040']['filtered']
assert a['HOTA']>b['HOTA'] and a['mota']>=b['mota']-.05 and a['idf1']>=b['idf1']
assert all(j[k]['filtered']['HOTA']<a['HOTA'] for k in j if k!='custom_2d_high040')
qual=[]
for v in c['candidates']:
 name,mode,alpha,ctx,high,strict,out=v
 d=j[name]['filtered'];base=j['bytetrack_4_high040' if high==.4 else 'bytetrack_4']['filtered']
 if high==.25:base=max([base,j['bytetrack_30']['filtered']],key=lambda x:x['mota'])
 match2=j['custom_2d_high040' if high==.4 else 'custom_2d']['filtered']
 ok=d['mota']>=base['mota']-.05 and d['idf1']>=base['idf1'] and (mode=='2d' or d['HOTA']>match2['HOTA'])
 qual.append(dict(name=name,qualifies=ok,HOTA=d['HOTA'],IDF1=d['idf1'],MOTA=d['mota'],matched_threshold_baseline_mota=base['mota']))
print('Eligibility',qual)
assert [x['name'] for x in qual if x['qualifies']]==['custom_2d_high040']
frozen=dict(selection='custom_2d_high040',mode='2d',high=.4,low=.1,max_age_seconds=2,alpha=.6,context=False,strict=False,output_min=0,output_geometry='filtered',reason='Highest development HOTA; sole qualifying candidate under predeclared criteria. Current metric/hybrid/context variants rejected. Freeze before holdout. No further tuning using these scenes.',comparators=['bytetrack_4_high040','bytetrack_4','bytetrack_30'],development_summary_sha=sha(O/'summary.json'),split_sha=sha(C/'phase4_split.json'),detector_config_sha=sha(C/'phase4_detector_smoke.json'),tracker_sha=sha(R/'src/v2/drivescene_tracker.py'),eligibility=qual)
(C/'phase4_final_selection.json').write_text(json.dumps(frozen,indent=2)+'\n')
# Paired scene macro HOTA and identity diagnostics; bootstrap clusters not independent frames.
names=list(j['custom_2d_high040']['scenes'])
diff=np.array([j['custom_2d_high040']['scenes'][s]['HOTA']-j['bytetrack_4_high040']['scenes'][s]['HOTA'] for s in names])
rng=np.random.default_rng(42);boot=diff[rng.integers(0,len(diff),size=(5000,len(diff)))].mean(axis=1)
print('Development paired scene HOTA mean diff',diff.mean(),np.quantile(boot,[.025,.975]),'wins',sum(diff>0),'ties',sum(diff==0),'losses',sum(diff<0))
print('SELECTED',a,'MATCHED-THRESHOLD BYTETRACK',b)
(O/'selection_diagnostics.json').write_text(json.dumps(dict(eligibility=qual,paired_scene_hota=dict(mean=float(diff.mean()),ci95=np.quantile(boot,[.025,.975]).tolist(),wins=int(sum(diff>0)),ties=int(sum(diff==0)),losses=int(sum(diff<0)),bootstrap_seed=42,draws=5000)),indent=2)+'\n')
# Confirm no duplicate global IDs in simultaneous same-camera outputs (audits online linker).
p=R/'results/v2/phase4g_front_right_pilot/global_id_observations.csv';rows=list(csv.DictReader(p.open()))
from collections import Counter
cnt=Counter((r['variant'],r['scene'],r['frame'],r['camera'],r['global_id']) for r in rows)
duplicate=sum(v-1 for v in cnt.values() if v>1)
print('Cross-camera same-view duplicate ID observations',duplicate)
(R/'results/v2/phase4g_front_right_pilot/identity_collision_audit.json').write_text(json.dumps(dict(duplicate_same_view_observations=duplicate,rows=len(rows),note='Only emitted observations; not proof of no future reactivation collision.'),indent=2)+'\n')
