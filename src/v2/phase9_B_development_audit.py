from pathlib import Path
import csv,json,hashlib,collections,time,shutil
P=Path(__file__).parent
E=P.parent/'DriveScene_Phase9_Evidence'/'9B';R=E/'collection_v1';D=R/'development'
def rd(p):return json.loads(p.read_text())
def rows(p):
 with p.open(newline='') as f:return list(csv.DictReader(f))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
proto=rd(R/'protocol_rev2.json')
plan=rd(R/'development_plan_rev2.json')
holdout=rd(R/'holdout_plan_rev2.json')
assert sha(R/'development_plan_rev2.json')==proto['plan_hash']['development']
assert sha(R/'holdout_plan_rev2.json')==proto['plan_hash']['holdout']
assert len(plan)==40 and len(holdout)==80 and not (R/'holdout').exists()
assert rd(R/'development_summary_rev2.json')['status']=='PASS'
def group(xs):
 return {(x['map'],x['route'][0] if x['map']=='Town01_Opt' else ('positive' if x['route'][2]>0 else 'negative')) for x in xs}
assert not (group(plan)&group(holdout))
assert not ({x['seed'] for x in plan}&{x['seed'] for x in holdout})
for specs in (plan,holdout):
 pairs=collections.defaultdict(list)
 for x in specs:pairs[x['pair_id']].append(x)
 for k,v in pairs.items():
  assert len(v)==2 and {x['challenge'] for x in v}=={True,False}
  a,b=v;assert all(a[k]==b[k] for k in a if k not in ('id','challenge'))
assert {p.name for p in D.iterdir() if p.is_dir()}=={x['id'] for x in plan}
start=time.monotonic();out=[];hash_count=0
for i,spec in enumerate(plan):
 p=D/spec['id'];s=rd(p/'summary.json');gate=rd(p/'reference_gate.json')
 assert s['spec']==spec and gate['status']=='PASS'
 assert s['ticks']==400 and s['rgb_frames']==200 and s['primary_rgb_depth_pairs']==40
 for f,h in s['sha256'].items():
  assert sha(p/f)==h,(spec['id'],f)
  hash_count+=1
 a=rows(p/'input/sensor_frames.csv');b=rows(p/'reference/reference_sensor_index.csv');events=rows(p/'reference/events.csv');actors=rows(p/'reference/actor_states.csv')
 assert len(a)==len(b)==200 and len(events)==400 and len(actors)==s['reference_actor_rows']
 assert [int(x['frame']) for x in a]==[int(x['frame']) for x in b]
 assert all(int(y['frame'])-int(x['frame'])==2 for x,y in zip(a,a[1:]))
 assert sum(int(x['primary_2hz']) for x in a)==40
 assert all((p/x['rgb_path']).is_file() for x in a)
 assert all((p/y['depth_path']).is_file() for x,y in zip(a,b) if int(x['primary_2hz']))
 assert max(float(x['timestamp_error_s']) for x in a)<1e-4
 assert max(float(x['rgb_depth_pose_error']) for x in a)<1e-4
 assert max(float(x['camera_mount_matrix_error']) for x in a)<1e-3
 n=sum(int(x['ego_target_footprint_overlap']) for x in events)
 occ=sum(int(x['scripted_actor_point_occlusion_proxy']) for x in b)
 assert n==s['footprint_overlap_ticks'] and occ==s['occlusion_proxy_rgb_frames']
 f=spec['family'];challenge=spec['challenge']
 if f in ('lead_braking','pedestrian_crossing','merge_cut_in'):assert (n>0)==challenge
 if f=='occlusion_reappearance':assert (0<occ<200) if challenge else occ==0
 if f=='weather':
  assert n==0
  if not challenge:assert rd(p/'weather_pair_gate.json')['status']=='PASS' and rd(p/'weather_pair_gate.json')['max_position_diff_m']<1e-3
 out.append(dict(id=spec['id'],family=f,challenge=challenge,bytes=s['bytes'],rgb=s['rgb_frames'],keyframes=s['primary_rgb_depth_pairs'],ticks=s['ticks'],actor_rows=len(actors),overlap=n,hidden_center_ray=occ))
 if (i+1)%10==0:print('DEV AUDIT',i+1,'/40',hash_count,'hashes',flush=True)
used=sum(p.stat().st_size for p in E.rglob('*') if p.is_file());data=sum(x['bytes'] for x in out);projection=used+2*data
report=dict(status='PASS',scope='development integrity and generation gates only, no model scoring; no holdout footage accessed',episodes=40,rgb=sum(x['rgb'] for x in out),keyframes=sum(x['keyframes'] for x in out),ticks=sum(x['ticks'] for x in out),actor_rows=sum(x['actor_rows'] for x in out),all_sha256_verified=hash_count,total_9B_bytes=used,development_data_bytes=data,projected_120_total_bytes=projection,cap_bytes=20*1024**3,free_bytes=shutil.disk_usage(E).free,storage_note='Projection uses measured dev average, not guarantee; holdout controller retains 512 MiB reserve and stops before cap',plan_hash=proto['plan_hash'],results=out,elapsed_seconds=time.monotonic()-start)
assert projection<20*1024**3 and report['free_bytes']>80*1024**3
(R/'development_audit_rev2.json').write_text(json.dumps(report,indent=2))
print('DEVELOPMENT AUDIT PASS',json.dumps({k:v for k,v in report.items() if k!='results'}),flush=True)
