from pathlib import Path
r=Path('/home/michael')
print('worktrees:',[p.name for p in r.glob('DriveScene*')])
for p in r.glob('DriveScene*'):
 if p.is_dir():
  q=p/'results/v2'
  if q.exists():print(p.name,':',[x.name for x in q.iterdir()])
print('docs:',[p.name for p in (r/'DriveScene-phase9/docs/V2').iterdir()])
