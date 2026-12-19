from pathlib import Path
import csv,json,hashlib
R=Path('/home/michael/DriveScene-phase7');S=R/'results/v2/phase7_chat_review_20261216';W=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase7_Review_Graphics')
for p in sorted((S/'real_scene_videos').glob('*')):
 print(p.name, 'directory' if p.is_dir() else p.stat().st_size)
 if p.is_file() and p.suffix in ['.json','.csv']:print(p.read_text()[:5500])
print('review status',json.loads((S/'review_status.json').read_text()))
print('asset manifest last', (S/'review_asset_manifest.csv').read_text().splitlines()[-14:])
print('logs tail', (R/'docs/V2/phase7_project_log.md').read_text()[-2200:])
print('windows',len(list(W.rglob('*.mp4'))),'wsl',len(list(S.rglob('*.mp4'))))
