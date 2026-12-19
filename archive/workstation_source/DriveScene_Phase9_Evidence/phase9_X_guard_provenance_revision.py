from pathlib import Path
import json,hashlib,py_compile,shutil
B=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase9_Evidence');X=B/'9X';G=X/'visibility_guard';C=X/'collection';R=Path('/home/michael/DriveScene-phase9/src/v2')
p=R/'phase9_X_visibility_guard.py';backup=C/'semantic_support_revision_original'/p.name
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
assert not (G/'lock').exists() and not (G/'fresh_per_frame.csv').exists()
assert read(G/'design.json')['source_sha256']==sha(backup)
assert read(G/'frozen.json')['design_sha256']==sha(G/'design.json')
s=p.read_text()
needle=" if path.exists():assert read(path)['source_sha256']==sha(Path(__file__));return"
assert s.count(needle)==1
s=s.replace(needle,""" if path.exists():
  z=read(X/'collection/guard_support_reporting_revision.json')
  assert read(path)['source_sha256']==z['original_source_sha256']
  assert z['original_source_sha256']==sha(X/'collection/semantic_support_revision_original/phase9_X_visibility_guard.py')
  assert z['revised_source_sha256']==sha(Path(__file__))
  assert z['original_design_sha256']==sha(path)
  return""")
p.write_text(s);py_compile.compile(str(p),doraise=True)
q=C/'guard_support_reporting_revision.json';q.write_text(json.dumps(dict(status='FROZEN_BEFORE_FRESH_EVALUATION',original_source_sha256=sha(backup),revised_source_sha256=sha(p),original_design_sha256=sha(G/'design.json'),source_support_revision_sha256=sha(C/'semantic_support_revision.json'),reason='Only provenance compatibility and promotion reporting changed. The original design, selected guard, frozen development results, geometry, metrics and gate thresholds remain identical. All scenarios evaluated, promotion suppressed if original scenario support fails.'),indent=2))
shutil.copy2(p,B/'phase9_X_visibility_guard_support.py')
print('guard reporting-only revision: original frozen source verified; fresh results absent')
