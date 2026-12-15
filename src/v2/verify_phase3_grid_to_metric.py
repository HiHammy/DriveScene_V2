from pathlib import Path
import csv,json,hashlib,numpy as np,collections
R=Path('/home/michael/DriveScene-phase3');B=R/'results/v2/phase3_independent_validation'
rows={}
for p in sorted((B/'scenes').glob('*.csv')):
 with p.open() as f:
  for a in csv.DictReader(f):
   if a['variant']=='surface_1' and a['range']=='all':rows[a['token']]=a
metrics={'free_recall':('free_tp','reference_free'),'occupied_recall':('occupied_tp','reference_occupied'),'false_free':('false_free_cells','reference_occupied'),'false_occupied':('false_occupied_cells','reference_free')}
vals=collections.defaultdict(list); totals=collections.Counter();n=0
for p in sorted((B/'frames').glob('*.npz')):
 tok=p.stem.rsplit('_',1)[-1];a=rows[tok]
 with np.load(p,allow_pickle=False) as z:
  s=z['state'];rf=z['reference_free'];ro=z['reference_occupied'];ru=~(rf|ro);pf=s==1;po=s==2
  free=z['free_evidence'];occ=z['occupied_surface_evidence'];c=free&occ
  assert np.array_equal(c,z['conflict']) and np.array_equal(pf,free&~c) and np.array_equal(po,occ&~c) and not (rf&ro).any()
  v={'reference_free':int(rf.sum()),'reference_occupied':int(ro.sum()),'reference_unknown':int(ru.sum()),'free_tp':int((pf&rf).sum()),'false_free_cells':int((pf&ro).sum()),'occupied_tp':int((po&ro).sum()),'false_occupied_cells':int((po&rf).sum()),'predicted_free':int(pf.sum()),'predicted_occupied':int(po.sum()),'predicted_occupied_unknown':int((po&ru).sum()),'conflict_cells':int(c.sum())}
  assert all(x==int(float(a[k])) for k,x in v.items()),(tok,v)
  totals.update(v)
  for k,(x,y) in metrics.items():
   if v[y]:vals[k].append(v[x]/v[y])
  if v['free_tp']+v['false_free_cells']:vals['free_known_precision'].append(v['free_tp']/(v['free_tp']+v['false_free_cells']))
  if v['occupied_tp']+v['false_occupied_cells']:vals['occupied_known_precision'].append(v['occupied_tp']/(v['occupied_tp']+v['false_occupied_cells']))
 n+=1
 if n%1000==0:print('Grids independently checked',n,flush=True)
assert n==len(rows)==5857
summary=json.loads((B/'summary.json').read_text())['variants']['surface_1']
macro={k:float(np.mean(v)) for k,v in vals.items()}
for k,v in macro.items():assert abs(v-summary[k]['mean'])<1e-12
print('PASS all grids, counts and six macro metrics',n,macro,dict(totals),flush=True)
# Verify all frozen inputs against pre-run provenance.
prov=json.loads((B/'provenance.json').read_text());hashes={}
for name,expected in prov['sha256'].items():
 p=Path(name)
 if not p.exists():hashes[name]='missing';continue
 h=hashlib.sha256()
 with p.open('rb') as f:
  for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
 hashes[name]='match' if h.hexdigest()==expected else 'changed'
print('PROVENANCE',hashes,flush=True)
out={'frames_checked':n,'csv_count_mismatches':0,'state_invariant_failures':0,'macro_recomputed_from_grid_arrays':macro,'support':{k:len(v) for k,v in vals.items()},'cell_counts':dict(totals),'frozen_input_hashes':hashes,'scope':'Independent recomputation from saved selected grids, not rerunning neural networks from raw sensors. Comparison policies are saved as CSV counts, not all per-policy grids.'}
p=R/'results/v2/phase3_grid_to_metric_proof.json';p.write_text(json.dumps(out,indent=2)+'\n')
