from pathlib import Path
import json,csv,hashlib,collections,subprocess
from nuscenes.utils.splits import train,val
R=Path('/home/michael/DriveScene-phase4');C=R/'configs/v2';V=R/'results/v2';N=Path('/home/michael/datasets/nuscenes_trainval/v1.0-trainval');D=R/'docs/V2'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
sc=json.loads((N/'scene.json').read_text());by={s['name']:s for s in sc};seen=set();oldtest=set();oldtrain=set();olddev=set();sources={}
for p in sorted(C.glob('phase4*.json')):
 if 'split' not in p.name and 'iteration3_final_selection' not in p.name:continue
 sources[p.name]=sha(p)
 for k,v in json.loads(p.read_text()).items():
  if not isinstance(v,list):continue
  ns={x['name'] for x in v if isinstance(x,dict) and x.get('name') in by};seen|=ns
  if 'holdout' in k:oldtest|=ns
  if k=='train':oldtrain|=ns
  if 'development' in k or k=='confirmation':olddev|=ns
p3=Path('/home/michael/DriveScene-phase3/docs/V2/artifacts/phase3/frozen_independent_validation_scenes.json');mini=Path('/home/michael/datasets/nuscenes/v1.0-mini/scene.json')
p3names={x['name'] for x in json.loads(p3.read_text())};mininames={x['name'] for x in json.loads(mini.read_text())}
cache=set()
for p in sorted(V.glob('phase4*/**/frames.csv'))+sorted(V.glob('phase4*/**/camera_frames.csv')):
 with p.open() as f:
  rd=csv.DictReader(f)
  if 'scene' in (rd.fieldnames or []):cache|={r['scene'] for r in rd if r['scene'] in by}
logs=lambda ns:{by[n]['log_token'] for n in ns if n in by}
logpool=logs(train);protected=logs(oldtest|mininames)|logs(val)
fresh=logpool-logs(seen|cache|p3names|mininames)
devpool=(logs(olddev)-logs(oldtrain))-protected-fresh
key=lambda x:hashlib.sha256(('DriveScene-4P-v1:'+x).encode()).hexdigest()
devlogs=set(sorted(devpool,key=key)[:4])
assert len(fresh)>=3 and len(devlogs)>=2
trainlogs=logpool-protected-fresh-devlogs
assert logs(oldtrain)<=trainlogs
cohorts={k:[s for s in sc if s['log_token'] in ls] for k,ls in [('train',trainlogs),('development',devlogs),('test',fresh)]}
for k,ls in cohorts.items():ls.sort(key=lambda s:key(s['name']))
assert not (trainlogs&devlogs or trainlogs&fresh or devlogs&fresh)
assert not any(s['name'] in oldtest or s['name'] in val for a in cohorts.values() for s in a)
assert not logs(seen|cache|p3names|mininames)&fresh
old=[s for s in cohorts['train'] if s['name'] in oldtrain];new=[s for s in cohorts['train'] if s['name'] not in seen|cache]
assert old and new
pilot=[old[0],new[0]]
cfg=dict(seed='DriveScene-4P-v1',scope='Frozen metadata-only split; official training scenes only, official validation and historical Phase4 holdout/mini recording logs protected. Test outside documented prior Phase4 allocations and frame caches, Phase3 independent benchmark, mini logs. No foundation pretraining independence claim.',source_hashes=sources,phase3_manifest_sha=sha(p3),mini_scene_sha=sha(mini),scene_metadata_sha=sha(N/'scene.json'),detector_config_sha=sha(C/'phase4_detector_smoke.json'),depth_sha='f628a4e5bd5edb033f7ca1c9649b0710015d45c7c4609122b193b058e177de83',appearance_sha='f37072fd47e89c5e827621c5baffa7500819f7896bbacec160b1a16c560e07ec',camera_channels=['CAM_FRONT','CAM_FRONT_RIGHT'],**cohorts,pilot=pilot,excluded=[s for s in sc if s['log_token'] in protected],historical_cache_scenes=sorted(cache),historical_holdout=sorted(oldtest),original_train=sorted(oldtrain),policy='No test inference until models and selection frozen; pilot uses two training scenes only. Permanent incremental target 3-5 GB; no dense map retention except selected representative samples. Compact resumable per-scene shards.')
p=C/'phase4p_frozen_split.json';assert not p.exists();p.write_text(json.dumps(cfg,indent=2)+'\n')
stats={k:dict(scenes=len(a),logs=len(logs(s['name'] for s in a)),frames=sum(s['nbr_samples'] for s in a)) for k,a in cohorts.items()};stats['excluded']=dict(scenes=len(cfg['excluded']),frames=sum(s['nbr_samples'] for s in cfg['excluded']))
assert sum(x['scenes'] for x in stats.values())==850
print('FROZEN SPLIT',json.dumps(stats),'pilot',[x['name'] for x in pilot], 'historical cache scenes',len(cache),flush=True)
p2=D/'phase4_dataset_scaleup_plan.md';p2.write_text(p2.read_text().rstrip()+'\n\n## Frozen 4P allocation and retention\n'+json.dumps(stats,indent=2)+'\nOriginal train scenes preserved; excluded logs include official validation, prior holdouts and mini. Pilot two training scenes only; no test access before model freeze. User approved 35 GB incremental permanent target and selective retention; existing evidence unchanged. Two external 1 TB SSDs available for later redundant backup, not currently connected or used. Compact per-scene caches, no dense map persistence; keep raw labels, features, predictions, configs and representative diagnostics.\n')
p3=D/'phase4_project_log.md';p3.write_text(p3.read_text().rstrip()+'\n\n2026-12-15: Phase 4P authorized; frozen split configs/v2/phase4p_frozen_split.json. '+json.dumps(stats)+'; pilot only training scenes; storage policy as in scaleup plan. No test inference.\n')
subprocess.run(['git','-C',str(R),'add',str(p),str(p2),str(p3)],check=True)
subprocess.run(['git','-C',str(R),'commit','-m','Freeze-Phase-4P-log-disjoint-split-and-storage-policy'],check=True)
