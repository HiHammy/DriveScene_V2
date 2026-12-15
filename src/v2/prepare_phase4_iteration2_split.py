from pathlib import Path
import json,hashlib,csv,collections
from nuscenes.utils import splits
R=Path('/home/michael/DriveScene-phase4');C=R/'configs/v2'
old=json.loads((C/'phase4_split.json').read_text())
scenes=json.loads(Path('/home/michael/datasets/nuscenes_trainval/v1.0-trainval/scene.json').read_text())
mini=json.loads(Path('/home/michael/datasets/nuscenes/v1.0-mini/scene.json').read_text())
def key(x):return hashlib.sha256(('DS-Track-v2-20261215:'+x).encode()).hexdigest()
dev=old['development_trainval'];logs=sorted({x['log_token'] for x in dev},key=key)
vl=set(logs[:max(1,len(logs)//3)])
train=[x for x in dev if x['log_token'] not in vl];val=[x for x in dev if x['log_token'] in vl]
usedlogs={x['log_token'] for x in dev+old['sealed_holdout_trainval']+mini}
eligible=[x for x in scenes if x['name'] in splits.train and x['log_token'] not in usedlogs and x['name'] not in old['excluded_mini']]
fresh=sorted(eligible,key=lambda x:key(x['name']))[:20]
assert len(fresh)==20 and train and val
pack=lambda x:{k:x[k] for k in ['name','token','log_token','nbr_samples','first_sample_token','last_sample_token']}
j=dict(train=train,development=val,fresh_holdout=[pack(x) for x in fresh],prior_holdout=old['sealed_holdout_trainval'],note='Existing 20 development scenes subdivided by recording log for pilot training and validation; both previously evaluated in iteration 1, so validation is not independent architecture evaluation. Fresh holdout from unused recording logs within official train, not opened. No old holdout used for training or selection. Selection before new pair labels/metrics.')
assert not {x['log_token'] for x in train}&{x['log_token'] for x in val}
assert not {x['log_token'] for x in fresh}&usedlogs
p=C/'phase4_iteration2_split.json';assert not p.exists();p.write_text(json.dumps(j,indent=2)+'\n')
print('Frozen',[(k,len(j[k]),sum(x['nbr_samples'] for x in j[k])) for k in ['train','development','fresh_holdout']])
