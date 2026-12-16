"""Replay frozen DS-A and TTL2 on Phase8G cross-phase transfer scenes; no model fitting."""
from pathlib import Path
import collections,json,csv,math,time
import numpy as np,cv2
from pyquaternion import Quaternion
from nuscenes.nuscenes import NuScenes
import phase5_actor_pilot as pilot
from phase5_actor_pilot import R,V,C,D,load,replay,Memory,read,write,dump,sha,obj,assign,measure,GRID
f=json.loads((C/'phase8G_transfer_selection.json').read_text())
assert f['source_sha']['src/v2/phase8G_transfer_replay.py']==sha(Path(__file__))
split=json.loads((C/'phase8G_transfer_split.json').read_text())
assert f['split_sha']==sha(C/'phase8G_transfer_split.json')
pilot.CACHE=V/'phase8G_transfer_test_cache';O=V/'phase8G_transfer_actor_test';O.mkdir(exist_ok=False)
assert json.loads((pilot.CACHE/'test_summary.json').read_text())['scenes']==len(split['test'])
sigp=Path('/home/michael/DriveScene-phase5/results/v2/phase5_actor_pilot/radial_proxy.json');assert sha(sigp)==f['radial_proxy_sha'];sig=json.loads(sigp.read_text())['sigma_per_axis_m']
cv2.setNumThreads(1);cv2.setRNGSeed(42)
nusc=NuScenes(version='v1.0-trainval',dataroot=str(D),verbose=False)
dev=(R/'src/v2/phase5_actor_development.py').read_text()
exec(dev[dev.index('def present('):dev.index('start=time.monotonic();summary=')])
start=time.monotonic();counts=[]
for s in split['test']:
 name=s['name'];fr,dd,rr,ge,emb=load(name);ann=[present(x) for x in fr];tmp=O/(name+'.partial');tmp.mkdir()
 for gap in [0]:
  rep,motion=replay(fr,dd,ge,emb,gap);matched=match(fr,rr,rep)
  a,b,c=eval_variant(fr,rr,ge,rep,matched,ann,dict(name='ttl_20',mode='fixed',ttl=2.),gap)
  assert len({(r['frame'],r['id']) for r in a})==len(a)
  write(tmp/f'actors_gap{gap}.csv',a);write(tmp/f'events_gap{gap}.csv',b)
  if gap==0:write(tmp/'motion.csv',motion)
  counts.append(dict(scene=name,gap=gap,**c))
 dump(tmp/'summary.json',dict(scene=name,frames=len(fr),sha256={p.name:sha(p) for p in tmp.iterdir()}));tmp.rename(O/name)
 print('SEALED REPLAY',name,'elapsed',round(time.monotonic()-start,1),flush=True)
write(O/'scene_counts.csv',counts);dump(O/'summary.json',dict(scenes=len(split['test']),frames=sum(s['nbr_samples'] for s in split['test']),scope='Frozen DS-A and TTL2 candidate pool; observed motion rows unchanged by Phase5 learned relevance gate. Natural observations only, no artificial gaps. No test tuning.',sha256={'scene_counts.csv':sha(O/'scene_counts.csv')}))
