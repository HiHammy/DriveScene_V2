from pathlib import Path
import csv,json,hashlib,shutil,collections
R=Path('/home/michael/DriveScene-phase7'); O=R/'results/v2/phase1_2_A6_media_replay_20261216'; W=Path('/mnt/c/Users/Michael/Downloads'); I=W/'DriveScene_Retrospective_Media_Index'; G=R/'docs/V2/artifacts/retrospective_media_20261216';I.mkdir(exist_ok=True);G.mkdir(exist_ok=True)
def read(p):
 with p.open(newline='') as f:return list(csv.DictReader(f))
def write(p,rows):
 with p.open('w',newline='') as f:
  keys=list(dict.fromkeys(k for z in rows for k in z));w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(rows)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
existing=read(O/'existing_video_index.csv');assert len(existing)==72 and all(x['status']=='sample_pass' for x in existing)
rows=existing[:]; summaries={}
for p,folder in [('Phase1','DriveScene_Phase1_Review_Graphics'),('Phase2','DriveScene_Phase2_Review_Graphics'),('A6','DriveScene_Phase6_Scaling_Review')]:
 f=O/p;w=W/folder/'real_scene_media_20261216';inv=read(f/'inventory.csv');v=read(f/'video_manifest.csv');assert len(v)==6
 for z in inv:assert (w/z['path']).is_file() and sha(w/z['path'])==z['sha256']
 for z in v:
  rel=z['path'].removeprefix('A6/') if p=='A6' else z['path'];assert sha(w/rel)==z['sha256']
  rows.append(dict(phase={'Phase1':'1','Phase2':'2','A6':'6-A6'}[p],folder=folder,path='real_scene_media_20261216/'+rel,bytes=z['bytes'],sha256=z['sha256'],frames=z['frames'],fps=z['fps'],width=1280,height=720,duration_s=z['duration_s'],status='full_decode_pass',scene=z['scene'],context=z.get('context',z.get('case',''))))
 summaries[p]=dict(files=len(inv),bytes=sum(int(z['bytes']) for z in inv),videos=len(v),video_seconds=sum(float(z['duration_s']) for z in v),windows=str(w))
 gd=G/p;gd.mkdir(exist_ok=True)
 for n in ['README.md','inventory.csv','video_manifest.csv','frame_manifest.csv','checkpoint_provenance.json','object_geometry_samples.csv','sparse_lidar_frame_metrics.csv','frame_velocity_values.csv']:
  if (f/n).is_file():shutil.copy2(f/n,gd/n)
 # Keep master replay source beside each local archive without altering existing inventory.
 shutil.copy2(R/'src/v2/export_retrospective_scene_media.py',w/'replay_source.py')
assert len(rows)==90
summary=dict(existing_sample_checked=72,new_full_decode_verified=18,total_video_files=90,unique_video_sha256=len({z['sha256'] for z in rows}),new_archive_files=sum(z['files'] for z in summaries.values()),new_archive_bytes=sum(z['bytes'] for z in summaries.values()),phases=summaries,scope='Post-freeze media only. No training, tuning, report modification or Phase8. P1 recovered checkpoint on nuScenes; P2 frozen depth replay, annotation box scaffolding; A6 frozen arrays. New 10 FPS timestamp-aware held keyframes, no interpolation.')
for dst in [I,G]:
 write(dst/'video_master_index.csv',rows);(dst/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
 (dst/'README.md').write_text('Master real-scene media index for Phases 1–7. Paths are relative to Windows Downloads and the folder column. 72 existing files sampled at start/middle/end; 18 new videos fully decoded, all archived source files SHA-verified. Duplicate camera footage can appear in multiple phases. Phase 1 and Phase 2 use the same three scenes for consistent demonstration. A6 uses three frozen velocity case scenes. These are separate media assets, not changes to the original PDF reports or experiments. Review dataset licensing before external publication. Full independent off-device backup remains outstanding.\n')
shutil.copy2(R/'src/v2/export_retrospective_scene_media.py',I/'export_retrospective_scene_media.py')
note='\n2026-12-16: Retrospective media gaps addressed after Phase 7 completion. 18 new videos (6 each Phase 1, Phase 2 and A6), fully decoded, 90 total indexed MP4 files including 72 earlier sample-checked files. Three shared day/rain/night nuScenes scenes for Phase1 recovered SegFormer and Phase2 frozen adapted metric-depth replay; A6 uses three frozen velocity case scenes with exact saved error parity. Original keyframes, integer semantic masks, dense metric depth arrays, sparse LiDAR references, object geometry samples, timestamps and overlay stills retained. Phase 1 historical original weights remain missing; recovered model is explicitly labeled. Phase 2 annotation boxes are scaffolding rather than detector predictions; neither replay replaces original evaluation. New exports use timestamp-aware 10 FPS held camera keyframes. Windows per-phase real_scene_media_20261216 folders and master Downloads/DriveScene_Retrospective_Media_Index. Source and manifests in docs/V2/artifacts/retrospective_media_20261216. No training/tuning, no PDF modifications, no Phase 8. External backup and publication licensing remain outstanding.\n'
for n in ['phase1_7_real_scene_media_audit.md','phase1_project_log.md','phase2_project_log.md','phase6_project_log.md','user_requirements_and_continuity.md']:
 with (R/'docs/V2'/n).open('a') as f:f.write(note)
print(json.dumps(summary,indent=2),flush=True)
