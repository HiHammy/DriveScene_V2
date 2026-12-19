from pathlib import Path
root=Path('/home/michael')
for phase in range(3,9):
 p=root/f'DriveScene-phase{phase}'/'results/v2'
 print(f'PHASE {phase}:')
 for q in sorted(p.iterdir()):
  if q.is_dir():print(' ',q.name)
