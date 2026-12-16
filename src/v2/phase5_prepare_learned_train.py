"""Phase5G training-only replay. Keep candidates and reference labels separately.
No test. Reuse the frozen development evaluator functions without its top-level run.
"""
import collections,json,csv,time,hashlib
from pathlib import Path
import cv2,numpy as np
from nuscenes.nuscenes import NuScenes
from pyquaternion import Quaternion
from phase5_actor_pilot import R,V,C,D,load,replay,Memory,read,write,dump,sha,obj,assign,measure,GRID
source=(R/'src/v2/phase5_actor_development.py').read_text()
exec(source[source.index('def present('):source.index('start=time.monotonic();summary=')])
split=json.loads((C/'phase5_frozen_split.json').read_text());sig=json.loads((V/'phase5_actor_pilot/radial_proxy.json').read_text())['sigma_per_axis_m']
assert sha(V/'phase5_actor_pilot/radial_proxy.json')==json.loads((C/'phase5_development_protocol.json').read_text())['radial_proxy_sha']
O=V/'phase5_learned_train';O.mkdir(exist_ok=True);cv2.setNumThreads(1);cv2.setRNGSeed(42)
assert not {r['name'] for r in split['train']}&{r['name'] for r in split['development']+split['test']}
p=O/'provenance.json';prov=dict(split_sha=sha(C/'phase5_frozen_split.json'),protocol_sha=sha(C/'phase5_learned_protocol.json'),source_sha=sha(Path(__file__)),evaluator_sha=sha(R/'src/v2/phase5_actor_development.py'))
if p.exists():assert json.loads(p.read_text())==prov
else:dump(p,prov)
print('Loading nuScenes metadata for train replay',flush=True);nusc=NuScenes(version='v1.0-trainval',dataroot=str(D),verbose=False);t0=time.monotonic()
for i,s in enumerate(split['train']):
 name=s['name'];out=O/name;tmp=O/(name+'.partial')
 if out.exists():
  q=json.loads((out/'summary.json').read_text())
  for k,h in q['sha256'].items():assert sha(out/k)==h
  continue
 assert not tmp.exists();tmp.mkdir();fr,dd,rr,ge,emb=load(name);ann=[present(f) for f in fr]
 for gap in [0,1,2,4,6]:
  rep,_=replay(fr,dd,ge,emb,gap);matched=match(fr,rr,rep)
  a,b,c=eval_variant(fr,rr,ge,rep,matched,ann,dict(name='ttl_20',mode='fixed',ttl=2.),gap)
  write(tmp/f'actors_gap{gap}.csv',a)
  write(tmp/f'events_gap{gap}.csv',b)
 dump(tmp/'summary.json',dict(scene=name,frames=len(fr),sha256={p.name:sha(p) for p in tmp.iterdir()}));tmp.rename(out)
 print('5G TRAIN REPLAY',i+1,'/',len(split['train']),name,'elapsed',round(time.monotonic()-t0,1),flush=True)
dump(O/'summary.json',dict(scenes=len(split['train']),wall_s=time.monotonic()-t0,scope='Train only, TTL2 candidate episodes with evaluation labels. Unknowns remain unknown.'))
print('5G TRAIN REPLAY COMPLETE',flush=True)
