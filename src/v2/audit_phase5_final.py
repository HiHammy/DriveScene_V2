"""Independent saved-output consistency audit for the frozen Phase5 test.
Reconstruct actor coverage, selection, BEV overlays and sparse-reference counts.
Not a reimplementation of detection, association, reference projection or training.
"""
from pathlib import Path
import csv,json,collections,hashlib
import numpy as np
from sklearn.metrics import roc_auc_score,average_precision_score
R=Path(__file__).resolve().parents[2];V=R/'results/v2';T=V/'phase5_actor_test';B=V/'phase5_bev_test';K=V/'phase5_test_cache';M=V/'phase5_learned_models';O=V/'phase5_final_audit';O.mkdir(exist_ok=False)
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,rows):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
cfg=json.loads((R/'configs/v2/phase5_frozen_split.json').read_text());sel=json.loads((R/'configs/v2/phase5_frozen_test_selection.json').read_text());q=json.loads((T/'summary.json').read_text())
for p,h in sel['source_sha'].items():assert sha(R/p)==h
for p,h in sel['model_sha'].items():assert sha(M/p)==h
assert sha(R/'configs/v2/phase5_frozen_split.json')==sel['split_sha']
keys=['supported_projected','supported_emitted','annotation_absent_emitted','unanchored_hypotheses','out_of_projection_emitted','hypotheses','observed']
variants=['observed_only','ttl_10','ttl_20','learned_selected'];gaps=[0,1,2,4,6]
scores=read(T/'learned_scores.csv');score={(r['scene'],int(r['gap_frames']),r['frame'],r['actor_id']):r for r in scores};assert len(score)==len(scores)
agg=[];grid=[];occ=[];classes=[];nfiles=0;seen=set();total_frames=0;parity=0
for scene in cfg['test']:
 name=scene['name'];n=scene['nbr_samples'];total_frames+=n
 for root in [T,B,K]:
  p=root/name;meta=json.loads((p/'summary.json').read_text())
  for fn,h in meta['sha256'].items():assert sha(p/fn)==h,(p,fn);nfiles+=1
 for gap in gaps:
  rows=read(T/name/f'actors_gap{gap}.csv');events=read(T/name/f'events_gap{gap}.csv')
  aa={v:{(r['frame'],r['id']):r for r in rows if r['variant']==v} for v in variants}
  assert sum(map(len,aa.values()))==len(rows)
  def obs(v):return {k:{kk:x for kk,x in r.items() if kk not in ['variant','gate_score']} for k,r in aa[v].items() if r['status']=='observed'}
  assert obs('ttl_20')==obs('learned_selected');parity+=len(obs('ttl_20'))
  for k,r in aa['ttl_20'].items():
   if r['status']=='observed':continue
   key=(name,gap,*k);z=score[key];seen.add(key);p=float(z['score']);accept=p>=sel['selected']['threshold']
   assert int(z['accepted'])==accept and (k in aa['learned_selected'])==accept
   assert z['reference_status']==r['reference_status']
   if accept:
    a=aa['learned_selected'][k];assert all(a[f]==r[f] for f in r if f not in ['variant','gate_score']);assert float(a['gate_score'])==p
  for v in variants:
   e=[r for r in events if r['variant']==v];hyp=[r for r in aa[v].values() if r['status']=='hypothesis']
   supported=[r for r in e if r['status'].startswith('projected_')]
   for r in e:assert int(r['emitted'])==((r['frame'],r['actor_id']) in aa[v])
   c=collections.Counter(r['reference_status'] for r in hyp)
   agg.append(dict(scene=name,log=scene['log_token'],gap_frames=gap,variant=v,supported_projected=len(supported),supported_emitted=sum(int(r['emitted']) for r in supported),annotation_absent_emitted=c['annotation_absent'],unanchored_hypotheses=c['unanchored'],out_of_projection_emitted=c['annotated_outside_projection'],hypotheses=len(hyp),observed=len(obs(v))))
  if gap==0:
   by=collections.defaultdict(list)
   for r in aa['learned_selected'].values():by[r['frame']].append(r)
   for i in range(n):
    with np.load(B/name/f'{i:03d}.npz') as z:
     st=z['state'];fr=z['free_evidence'];oc=z['occupied_surface_evidence'];rf=z['reference_free'];ro=z['reference_occupied']
     assert st.shape==(160,100) and not (rf&ro).any()
     assert np.array_equal(st==1,fr&~oc) and np.array_equal(st==2,oc&~fr) and np.array_equal(z['conflict'],fr&oc)
     for layer,arr in [('observed',z['observed_actor_point_count']),('hypothesis',z['hypothesis_point_count'])]:
      rec=np.zeros(st.shape,np.uint16)
      for r in by[str(i)]:
       if r['status']==layer and r['grid_row']:rec[int(r['grid_row']),int(r['grid_col'])]+=1
      assert np.array_equal(arr,rec)
      m=rec>0
      grid.append(dict(scene=name,frame=i,layer=layer,actor_points=int(rec.sum()),cells=int(m.sum()),observed_free=int((m&(st==1)).sum()),observed_occupied=int((m&(st==2)).sum()),observed_unknown=int((m&(st==0)).sum()),reference_free=int((m&rf).sum()),reference_occupied=int((m&ro).sum()),reference_unknown=int((m&~(rf|ro)).sum())))
     occ.append(dict(scene=name,frame=i,reference_free=int(rf.sum()),reference_occupied=int(ro.sum()),reference_unknown=int((~(rf|ro)).sum()),free_tp=int(((st==1)&rf).sum()),false_free=int(((st==1)&ro).sum()),occupied_tp=int(((st==2)&ro).sum()),false_occupied=int(((st==2)&rf).sum()),predicted_free=int((st==1).sum()),predicted_occupied=int((st==2).sum()),predicted_occupied_unknown=int(((st==2)&~(rf|ro)).sum())))
 print('AUDIT',name,n,'frames',flush=True)
assert seen==set(score) and total_frames==1000
def normalize(rows):return {tuple(str(r[k]) for k in ['scene','frame','layer']):tuple(int(r[k]) for k in ['actor_points','cells','observed_free','observed_occupied','observed_unknown','reference_free','reference_occupied','reference_unknown']) for r in rows}
assert normalize(grid)==normalize(read(B/'actor_grid_agreement.csv'))
original={(r['scene'],int(r['gap_frames']),r['variant']):r for r in read(T/'scene_metrics.csv')}
for r in agg:
 a=original[r['scene'],r['gap_frames'],r['variant']];assert all(r[k]==int(a[k]) for k in keys)
assert len(agg)==len(original)==500
comparison=[]
for gap in gaps+['all']:
 for v in variants:
  a={k:sum(r[k] for r in agg if r['variant']==v and (gap=='all' or r['gap_frames']==gap)) for k in keys}
  comparison.append(dict(gap_frames=gap,variant=v,**a,supported_coverage=a['supported_emitted']/a['supported_projected']))
base=next(r for r in comparison if r['gap_frames']=='all' and r['variant']=='ttl_20');learn=next(r for r in comparison if r['gap_frames']=='all' and r['variant']=='learned_selected')
ret=learn['supported_emitted']/base['supported_emitted'];red=1-(learn['annotation_absent_emitted']+learn['unanchored_hypotheses'])/(base['annotation_absent_emitted']+base['unanchored_hypotheses'])
y=np.array([int(r['label']) for r in scores]);p=np.array([float(r['score']) for r in scores]);valid=y>=0;auc=float(roc_auc_score(y[valid],p[valid]));ap=float(average_precision_score(y[valid],p[valid]))
assert np.allclose([ret,red,auc,ap],[q['test_retention'],q['test_unsupported_reduction'],q['test_auc'],q['test_ap']],rtol=0,atol=1e-12)
rec=[]
for gap in [1,2,4,6]:
 a=[r for r in read(T/'delayed_reacquisition.csv') if int(r['gap_frames'])==gap and int(r['followup_frames'])==4]
 for delay in range(4):rec.append(dict(gap_frames=gap,delay_frames=delay,n=len(a),matched=sum(r['first_matched_delay']!='' and int(r['first_matched_delay'])<=delay for r in a),same_id=sum(r['first_same_id_delay']!='' and int(r['first_same_id_delay'])<=delay for r in a)))
g={l:{k:sum(r[k] for r in grid if r['layer']==l) for k in grid[0] if k not in ['scene','frame','layer']} for l in ['observed','hypothesis']}
o={k:sum(r[k] for r in occ) for k in occ[0] if k not in ['scene','frame']}
write(O/'verified_actor_scene_metrics.csv',agg);write(O/'verified_comparison.csv',comparison);write(O/'verified_grid_agreement.csv',grid);write(O/'sparse_grid_counts.csv',occ);write(O/'delayed_recovery.csv',rec)
report=dict(frames=total_frames,scenes=25,log_count=5,verified_shard_files=nfiles,actor_packets=len(agg),gate_scores=len(score),observed_exact_parity=parity,duplicates=0,retention=ret,unsupported_reduction=red,auc=auc,ap=ap,gate_pass=ret>=.9 and red>=.2,grid_layers=g,sparse_grid_counts=o,retention_ci95=q['retention_ci95'],unsupported_reduction_ci95=q['unsupported_reduction_ci95'],scope='Saved-output consistency audit. Does not independently regenerate detections, reference geometry, DS-A association, learned scores or reference anchors; previously verified development scorer parity. Test scenes new per documented allocation but prior log exposure. Sparse unknowns not negatives. No tuning.')
dump(O/'summary.json',report);print('AUDIT COMPLETE',json.dumps(report),flush=True)
