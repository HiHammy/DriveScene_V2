from pathlib import Path
import csv,json,hashlib,shutil
R=Path('/home/michael/DriveScene-phase7');S=R/'results/v2/phase7_chat_review_20261216';W=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase7_Review_Graphics');A=R/'docs/V2/artifacts/phase7/chat_review_20261216'
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,rows):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
new=read(S/'videos/video_manifest.csv');old=read(S/'real_scene_videos/video_manifest.csv')
assert len(new)==9 and len(old)==8
for r in new+old:assert sha(S/r['path'])==sha(W/r['path'])==r['sha256']
assets=read(S/'review_asset_manifest.csv')
for i,p in enumerate(sorted((S/'videos/stills').glob('*')),1):
 if p.is_file():assets.append(dict(id=f'VID_STILL_{i:02d}',title=p.stem.replace('_',' '),kind='measured_overlay',path=str(p.relative_to(S)),source='videos/sources/frame_timeline_and_errors.csv + forecast_points_local.csv + scene_wide_forecast_points.csv'))
assert len({r['id'] for r in assets})==len(assets)
write(S/'review_asset_manifest.csv',assets)
index=[]
for r in new:index.append(dict(scene=r['scene'],kind=r['kind'],render='timestamp-aware 10 fps held keyframes',duration_s=r['duration_s'],path=r['path'],recommended='yes',sha256=r['sha256']))
for r in old:index.append(dict(scene=r['scene'],kind=r['kind'],render='nominal 2 fps keyframes',duration_s=r['playback_duration_s'],path=r['path'],recommended='yes' if r['scene']=='scene-0360' else 'alternate',sha256=r['sha256']))
write(S/'video_review_index.csv',index)
guide="""# Recommended Phase 7 real-scene clips

Start with real_scene_videos/04_scene-0360_all_actors/camera_and_forecasts.mp4 for a scene-wide comparison with high forecast coverage. Then use the timestamp-aware focused videos in videos/annotated/ for improved, near-parity and regressed individual actors. The corresponding videos/raw_camera/ clips provide clean reference footage. videos/scene_overview/ shows all currently observed, eligible expanded-CV-HGB actor forecasts for the same three scenes.

There are 17 rendered MP4 files but only four unique source scenes. The 2 fps and 10 fps versions are alternative renderings, not independent evidence. Ten fps playback repeats source keyframes to preserve recorded elapsed timing rounded to 0.1 s. It does not invent intermediate frames or increase measurement cadence. Full-resolution stills are in videos/stills/; earlier stills are in figures/. Original 160 JPEGs and 160 annotated frames are retained in real_scene_videos/. Source CSVs preserve exact timestamps, track IDs, forecast points and eligibility. Gray boxes indicate observations with no available forecast. Reference paths appear only in offline comparison views. No actual safety or planning output is implied. Busy scenes can have overlapping track labels; static report selections should favor readable frames. No new model training or inference. Dataset media remain local.
"""
(S/'VIDEO_REVIEW_START_HERE.md').write_text(guide)
for name in ['export_phase7_scene_videos.py','export_phase7_scene_overviews.py']:shutil.copy2(R/'src/v2'/name,S/name)
q=json.loads((S/'review_status.json').read_text())
q.update(assets=len(assets),real_scene_videos=17,unique_real_scenes=4,raw_camera_frames=160,video_scope='Four unique source CAM_FRONT scenes, 8 nominal 2 fps renderings plus 9 timestamp-aware 10 fps renderings (held original keyframes, not interpolation). Includes raw, focused and multi-actor forecast views. No new inference. No PDF. See video_review_index.csv.')
(S/'review_status.json').write_text(json.dumps(q,indent=2)+'\n')
with (S/'README.md').open('a') as f:f.write('\nAdditional timestamp-aware real-scene clips: see VIDEO_REVIEW_START_HERE.md and video_review_index.csv. 17 MP4 renderings total across 4 distinct scenes; no new experimental results.\n')
for n in ['review_asset_manifest.csv','video_review_index.csv','VIDEO_REVIEW_START_HERE.md','review_status.json','README.md','export_phase7_scene_videos.py','export_phase7_scene_overviews.py']:shutil.copy2(S/n,W/n)
inv=[dict(path=str(p.relative_to(S)),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(S.rglob('*')) if p.is_file() and p.relative_to(S)!=Path('inventory.csv')]
write(S/'inventory.csv',inv);shutil.copy2(S/'inventory.csv',W/'inventory.csv')
for r in inv:assert sha(W/r['path'])==r['sha256'],r['path']
for n in ['review_asset_manifest.csv','inventory.csv','video_review_index.csv','VIDEO_REVIEW_START_HERE.md','review_status.json','README.md','videos/video_manifest.csv','videos/inventory.csv','videos/README.md','videos/sources/frame_timeline_and_errors.csv','videos/sources/forecast_points_local.csv','videos/sources/scene_wide_frame_counts.csv','videos/sources/scene_wide_forecast_points.csv']:
 p=A/n;p.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(S/n,p)
note=f'\n2026-12-16 — Additional timestamp-aware videos after user requested real-scene visuals. Preserved both prior 8 nominal-2-FPS clips and new 9 timestamp-aware 10-FPS keyframe-hold clips, 17 MP4 renderings across 4 unique CAM_FRONT scenes. All new videos fully decoded; all video hashes and complete {len(inv)}-file review inventory checked across Windows and WSL. New 1080p focused cases and scene-wide expanded CV-HGB ground-plane overlays, 7 still/contact images; {len(assets)} registered visuals (some alternate designs). Source scripts, CSVs, video indices, hashes and viewing guide committed, media remain local. No new training, inference, PDF, Phase8 or independent external backup. Recommended viewing: VIDEO_REVIEW_START_HERE.md.\n'
with (R/'docs/V2/phase7_project_log.md').open('a') as f:f.write(note)
print('VERIFIED',len(inv),'FILES',sum(z['bytes'] for z in inv),'BYTES',len(assets),'VISUALS',len(index),'VIDEOS',sum((S/z['path']).stat().st_size for z in index),'VIDEO BYTES',flush=True)
