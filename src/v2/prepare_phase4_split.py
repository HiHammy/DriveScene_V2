from pathlib import Path
import json,hashlib,csv,collections
from nuscenes.utils import splits
R=Path('/home/michael/DriveScene-phase4'); D=R/'docs/V2'; C=R/'configs/v2'
p=C/'phase4_split.json'
assert not p.exists(),p
def read(root,n):return json.loads((root/(n+'.json')).read_text())
m=Path('/home/michael/datasets/nuscenes/v1.0-mini');t=Path('/home/michael/datasets/nuscenes_trainval/v1.0-trainval')
mini=read(m,'scene'); train=read(t,'scene'); mini_names={x['name'] for x in mini}
eligible=[x for x in train if x['name'] in set(splits.train)-mini_names]
# Split by recording log first, independent of labels/metrics.
def key(s):return hashlib.sha256(('DriveScene-phase4-v1:'+s).encode()).hexdigest()
logs=sorted({x['log_token'] for x in eligible},key=key)
cut=len(logs)*2//3
devlogs=set(logs[:cut]);testlogs=set(logs[cut:])
def pick(logset,n):
 return sorted([x for x in eligible if x['log_token'] in logset],key=lambda x:key(x['name']))[:n]
def pack(x):return {k:x[k] for k in ['name','token','log_token','nbr_samples','first_sample_token','last_sample_token']}
dev=pick(devlogs,20);test=pick(testlogs,20)
smoke=[x for x in mini if x['name'] in ['scene-0655','scene-0796']]
assert len(smoke)==2 and len(dev)==len(test)==20
assert not {x['log_token'] for x in dev}&{x['log_token'] for x in test}
assert not ({x['name'] for x in dev+test}&(mini_names|set(splits.val)))
cfg={'seed_string':'DriveScene-phase4-v1','selection':'SHA256 deterministic scene name order within disjoint recording log groups, split eligible official training log tokens by SHA256 order 2/3 development, 1/3 holdout; no image/annotation or model metric used. 20 scenes per cohort. All other eligible scenes unassigned. Official val excluded because Phase3 evaluated it. All mini excluded from trainval cohorts.','smoke_mini':[pack(x) for x in smoke],'development_trainval':[pack(x) for x in dev],'sealed_holdout_trainval':[pack(x) for x in test],'excluded_mini':sorted(mini_names),'eligible_trainval_scenes':len(eligible),'eligible_logs':len(logs),'dev_log_pool_count':len(devlogs),'holdout_log_pool_count':len(testlogs),'prior_use_caveat':'Fresh relative to documented DriveScene tuning and Phase3 benchmark; not proof independent of model pretraining. Mini smoke previously used. Holdout names frozen before Phase4 metrics; no holdout inference or labels in Phase4A.'}
p.write_text(json.dumps(cfg,indent=2)+'\n')
print('SPLIT',[(k,len(cfg[k]),sum(x['nbr_samples'] for x in cfg[k])) for k in ['smoke_mini','development_trainval','sealed_holdout_trainval']], 'log pools',len(devlogs),len(testlogs),'eligible',len(eligible))
print('development names', [x['name'] for x in dev])
print('split sha',hashlib.sha256(p.read_bytes()).hexdigest())
