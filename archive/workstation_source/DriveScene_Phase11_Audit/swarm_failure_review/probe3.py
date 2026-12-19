from pathlib import Path
p=Path('/home/michael/DriveScene-phase8/src/v2')
for f in p.glob('*phase8*'):
 s=f.read_text()
 if ('ellipse_shape' in s or 'conditioned_propagated_ellipse' in s) and 'test' not in f.name:
  print(f.name)
  for i,l in enumerate(s.splitlines()):
   if 'ellipse_shape' in l or 'covered' in l and ('einsum' in l or 'joint' in l or '<=' in l):
    print(i+1,l[:350])
p=Path('/home/michael/DriveScene-phase3/src/v2')
for f in p.glob('*phase3*'):
 s=f.read_text()
 if 'repeat_surface_1' in s:
  print(f.name)
  for i,l in enumerate(s.splitlines()):
   if any(x in l for x in ['repeat_surface_1','occupied_surface_evidence','repeated_free_evidence','surface_1','np.savez_compressed']):
    print(i+1,l[:450])