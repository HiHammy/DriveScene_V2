from pathlib import Path
import csv,json,hashlib,shutil,collections
R=Path('/home/michael/DriveScene-phase7');S=R/'results/v2/phase7_chat_review_20261216';W=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase7_Review_Graphics');D=R/'docs/V2/artifacts/phase7/chat_review_20261216'
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
rows=list(csv.DictReader((S/'inventory.csv').open()));assert len(rows)==645
for z in rows:assert sha(S/z['path'])==sha(W/z['path'])==z['sha256']
assets=list(csv.DictReader((S/'review_asset_manifest.csv').open()));assert len(assets)==105
video=list(csv.DictReader((S/'real_scene_videos/video_manifest.csv').open()));assert len(video)==8
assert not list(W.rglob('*.pdf'))
for n in ['README.md','review_status.json','review_asset_manifest.csv','inventory.csv','additional_review_audit.json','real_scene_videos/video_manifest.csv','real_scene_videos/frame_manifest.csv','real_scene_videos/trajectory_points.csv','real_scene_videos/multi_actor_trajectory_points.csv','real_scene_videos/README.md','plot_sources/confirmation_metric_reproduction.csv','plot_sources/original_metric_reproduction.csv',*[f'plot_sources/F{i}.csv' for i in range(33,40)]]:
 p=D/n;p.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(S/n,p)
q=json.loads((S/'additional_review_audit.json').read_text());note=f'\n2026-12-16: User requested real-life video evidence and complete review asset retention before PDF. Saved 8 full-scene nominal 2 FPS MP4s (4 raw camera keyframe sequences and 4 matching annotated sequences), 160 original SHA-verified CAM_FRONT JPEGs, 160 rendered PNG frames, per-frame timestamps and track/forecast coverage, actual frozen trajectory CSVs; three individual improved/near-parity/regressed cases and an all-actor scene {q["multi_actor_scene"]} with {q["multi_actor_windows"]} eligible actor windows. All videos decoded and verified frame count. Forecast paths are not camera-plane projections. 105 registered visuals, 645 inventory entries, 223205794 bytes, Windows and WSL hashes match. Original raw evidence 377 files and joint scaling 1520 files independently hash-verified both local copies. 384 original metric aggregations and 576 expanded confirmation metrics reproduced (max abs difference {q["original_max_abs_diff_m"]:.3g} m original, 0 expanded). Additional coverage/range/history/class/log/tail/paired error plots preserved. 36 numbered formulas previously compiled in isolated QA. Dataset imagery/video remains local; source scripts, CSVs, provenance and inventories committed; no new inference/training, no Phase7 study guide PDF, no Phase8. Await PDF discussion/authorization. No external raw-data backup verified.\n'
for f in ['phase7_project_log.md','user_requirements_and_continuity.md']:
 with (R/'docs/V2'/f).open('a') as o:o.write(note)
print('FINAL QA',len(assets),len(rows),len(video),dict(collections.Counter(x['kind'] for x in assets)),flush=True)
