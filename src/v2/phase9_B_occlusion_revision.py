from pathlib import Path
import json, hashlib, shutil
P=Path(__file__).parent
R=P.parent/'DriveScene_Phase9_Evidence'/'9B'/'collection_v1'
def read(p):return json.loads(p.read_text())
def dump(p,v):p.write_text(json.dumps(v,indent=2)+'\n')
assert not (R/'holdout').exists() and not (R/'protocol_rev2.json').exists()
old=read(R/'protocol.json')
survey=read(P/'phase9_B_multilane_survey.json')['Town04_Opt']['candidates']
notes=[]
for split in ('development','holdout'):
 source=R/(split+'_plan.json')
 assert hashlib.sha256(source.read_bytes()).hexdigest()==old['plan_hash'][split]
 plan=read(source)
 pairs={}
 for x in plan:
  if x['family']!='occlusion_reappearance':continue
  # Preserve seed, duration, actor choices and speed; relocate to a valid two-lane highway.
  idx=int(x['pair_id'].rsplit('_',1)[1])
  lane=([-4,-3,-2,-3] if split=='development' else [4,5,6,5])[idx%4]
  row=next(q for q in survey if q['route']==[40,0,lane] and q['side']=='left')
  x['map']='Town04_Opt';x['route']=row['route']
  x['adjacent_lane_offset_m']=row['neighbor_offset_m'];x['adjacent_lane_id']=row['neighbor_id']
  x['start_index']=min(x['start_index'],100)
  x['occluder_gap_m']=round(x['target_gap_m']-7.,3)
  x['occlusion_protocol']='v2_two_same_direction_lanes'
  pairs.setdefault(x['pair_id'],[]).append(x)
 for pair in pairs.values():
  a,b=pair
  assert all(a[k]==b[k] for k in a if k not in ('id','challenge'))
 dest=R/(split+'_plan_rev2.json');dump(dest,plan)
 notes.append(dict(split=split,changed=len(pairs)*2,hash=hashlib.sha256(dest.read_bytes()).hexdigest()))
protocol=dict(old)
protocol['plan_hash']={a['split']:a['hash'] for a in notes}
protocol['revision']=2
protocol['change']='Occlusion only: replace off-road Town01 offset with Town04 same-direction adjacent lane center, same pair map/route/start/seed/speed, truck-target gap 7 m. Development/holdout Town04 carriageways remain disjoint. All other rows unchanged. Previous Town01 occlusion challenge retained as superseded development evidence, not included in formal collection. No holdout capture or scoring started.'
protocol['previous_plan_hash']=old['plan_hash']
dump(R/'protocol_rev2.json',protocol)
src=R/'development'/'development_occlusion_reappearance_00_challenge'
dest=R/'superseded_revision1';dest.mkdir(exist_ok=False)
assert (src/'reference_gate.json').exists()
shutil.move(str(src),str(dest/src.name))
for name in ('development_progress.json','development_failure.json'):
 shutil.copy2(R/name,dest/name)
print('REVISED',notes,'retained valid episodes',len(list((R/'development').glob('*/reference_gate.json'))))
