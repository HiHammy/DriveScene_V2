from pathlib import Path
import hashlib,json
R=Path('/home/michael/DriveScene-phase6');p=R/'src/v2/phase6_closeout_ef.py';t=p.read_text()
t=t.replace("q=js(V/'phase6_final_audit/summary.json');f=js(C/'phase6_frozen_test_selection.json')","q=js(V/'phase6_final_audit/summary.json');f=js(C/'phase6_frozen_test_selection.json');ref=js(V/'phase6_reference_audit/summary.json');shutil.copy2(V/'phase6_reference_audit/summary.json',A/'reference_audit_summary.json')")
t=t.replace("'+json.dumps(disposition,separators=(',',':'))+'\\nAll test results fixed;","'+json.dumps(disposition,separators=(',',':'))+'\\nReference audit: '+json.dumps(ref,separators=(',',':'))+'\\nAll test results fixed;")
t=t.replace("'src/v2/phase6_audit_test.py','src/v2/phase6_freeze_test.py'","'src/v2/phase6_audit_test.py','src/v2/phase6_audit_reference.py','src/v2/phase6_freeze_test.py'")
p.write_text(t)
print('Audit reference retained in closeout.')
