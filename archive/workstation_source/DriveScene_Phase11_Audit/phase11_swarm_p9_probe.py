from pathlib import Path
P=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase9_Evidence')
for n in ['9C','9C-B','9D','9E','9F','9G','9H']:
 p=P/n
 print(n)
 for f in sorted(p.glob('**/summary.json')):
  if len(f.relative_to(p).parts)<=4:print('  ',f.relative_to(p),f.stat().st_size)
 for f in sorted(p.glob('**/*.csv')):
  if len(f.relative_to(p).parts)<=4:print('  ',f.relative_to(p),f.stat().st_size, f.open().readline().strip()[:220])
