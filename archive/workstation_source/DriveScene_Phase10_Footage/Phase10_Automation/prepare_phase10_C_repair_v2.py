from pathlib import Path
import json,csv,hashlib,subprocess,time,sys
R=Path('/home/michael/DriveScene-phase10')
O=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase10_Footage/Phase10_Campaign_20261218_1045')
D=O/'C_nuscenes_repair_v2'
old=R/'src/v2/phase10_campaign_cpu.py'
new=R/'src/v2/phase10_campaign_cpu_c_v2.py'
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(2**20),b''):h.update(b)
 return h.hexdigest()
p=json.loads((O/'protocol.json').read_text());assert sha(old)==p['hashes'][str(old)]
split=R/'configs/v2/phase67_scaling_split.json';assert sha(split)==p['hashes'][str(split)]
text=old.read_text()
src=" sizes=[32,194];rng=np.random.default_rng(42);ordered=sorted(set(tr['scenes']));assert len(ordered)==194"
dst=""" # Membership derives from the original frozen scene list, not the subset with trajectory windows.
 splitpath=R/'configs/v2/phase67_scaling_split.json'
 frozen=read(splitpath);ordered=sorted({r['name'] for r in frozen['train']})
 assert len(ordered)==194 and set(tr['scenes'])<=set(ordered)
 assert not set(ordered)&set(dv['scenes'])
 sizes=[32,194];rng=np.random.default_rng(42)
 put(S/'scene_support_audit.json',dict(split_sha256=sha(splitpath),frozen_scene_count=len(ordered),represented_scene_count=len(set(tr['scenes'])),reference_supported_scene_count=len(set(tr['scenes'][tr['known']])),zero_window_scenes=sorted(set(ordered)-set(tr['scenes'])),zero_labeled_scenes=sorted(set(ordered)-set(tr['scenes'][tr['known']])),scope='Use fixed 194-scene roster for seeded cohort assignment; zero-window/labeled scenes cannot contribute eligible rows. No reallocation or fill-in.'))"""
assert text.count(src)==1
text=text.replace(src,dst)
src2="fits.append(dict(size=size,rows=int(k.sum()),model_sha=sha(path),scenes=order[:size].tolist()))"
dst2="fits.append(dict(size=size,rows=int(k.sum()),reference_supported_scenes=len(set(tr['scenes'][k])),represented_scenes=len(set(tr['scenes'][np.isin(tr['scenes'],order[:size])])),model_sha=sha(path),scenes=order[:size].tolist()))"
assert text.count(src2)==1;text=text.replace(src2,dst2)
assert not new.exists() and not D.exists()
compile(text,str(new),'exec');new.write_text(text)
D.mkdir()
q=dict(status='PREPARED',source_old_sha=sha(old),source_new_sha=sha(new),split_sha=sha(split),deadline_unix=p['deadline_unix'],reason='Original job failed before fitting: 194 frozen roster, 192 represented, 189 with supported labels. Use original frozen roster for seeded 32/194 assignments; preserve missing-window exclusions. No new data, target, metric, model, hyperparameter or confirmation eligibility changes.')
(D/'protocol.json').write_text(json.dumps(q,indent=2))
doc=R/'docs/V2/phase10_project_log.md'
with doc.open('a') as f:f.write('\n### C nuScenes bookkeeping repair, 2026-12-18\nOriginal attempt blocked at scene-count assertion before any model fit. Frozen roster 194; complete trajectory-window index has 192 represented scenes, of which 189 contain eligible reference labels. Versioned C repair uses the identical frozen roster to select the deterministic nested cohorts, retains original eligible rows and reports empty-scene denominators. Outputs in campaign/C_nuscenes_repair_v2; original source, failed logs, split and other active jobs unmodified. No new confirmation or parameter change. Local watchdog healthy; independent hourly scheduled condition checks through campaign cutoff.\n')
subprocess.run(['git','-C',str(R),'add',str(new.relative_to(R)),str(doc.relative_to(R))],check=True)
subprocess.run(['git','-C',str(R),'commit','-m','Phase10_C_frozen_roster_bookkeeping_repair'],check=True)
print('Prepared repair',D,flush=True)
