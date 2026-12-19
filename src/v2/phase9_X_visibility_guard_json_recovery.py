"""Execution-only recovery for frozen Phase 9X visibility guard.
Original source, design, selection, thresholds and frozen evidence are unchanged.
The only change in execution is making the standard-library json module available
in the guard's module namespace. Resume the existing independent Phase 11 audit
only after the guard produces its original successful terminal status.
"""
import datetime
import json
import pathlib
import shutil
import subprocess
import sys
import phase9_X_visibility_guard as guard

def main():
    g = guard.G
    x = guard.X
    phase11 = x.parent.parent / 'DriveScene_Phase11_Audit' / 'phase9_integration'
    # Preserve and verify the previous design and exact executable source.
    guard.preregister()
    original_hash = guard.sha(pathlib.Path(guard.__file__))
    assert original_hash == '601f8df75d2788a7f76b7d2359b1cbc005e928099b946fd195f4f78c022cd4a6'
    assert guard.read(g / 'status.json')['status'] == 'STOPPED_WITH_ERROR'
    assert "name 'json' is not defined" in guard.read(g / 'status.json')['error']
    assert not (g / 'lock').exists()
    assert not (g / 'fresh_per_frame.csv').exists()
    assert not (g / 'summary.json').exists()
    assert guard.read(phase11 / 'status.json')['status'] == 'BLOCKED_UPSTREAM'
    assert not (phase11 / 'lock').exists()
    for k in ('supervisor', 'stress'):
        assert guard.read(x / k / 'status.json')['status'] == 'NUMERICAL_AND_EXPORTS_COMPLETE_REVIEW_PENDING'
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    evidence = g / ('json_import_recovery_' + stamp)
    evidence.mkdir()
    shutil.copy2(g / 'status.json', evidence / 'visibility_guard_failure.json')
    shutil.copy2(phase11 / 'status.json', evidence / 'phase11_blocked.json')
    manifest = {
        'utc': stamp, 'cause': "missing standard-library json import in fresh() pose decoding",
        'repair': 'import json in this runner and bind it into the unchanged frozen module',
        'frozen_guard_source_sha256': original_hash,
        'runner_source_sha256': guard.sha(pathlib.Path(__file__)),
        'design_sha256': guard.sha(g / 'design.json'),
        'selection_sha256': guard.sha(g / 'selection.json'),
        'frozen_sha256': guard.sha(g / 'frozen.json'),
        'plan_sha256': guard.sha(x / 'collection' / 'fresh_plan.json'),
        'scope': 'No changed scenarios, data, models, guard margins, metric definitions, validation or selection criteria. No capture or fit rerun.'
    }
    (evidence / 'manifest.json').write_text(json.dumps(manifest, indent=2))
    print('Verified frozen source and upstream completion; resuming guard with json import.', flush=True)
    guard.json = json
    guard.main()
    assert guard.read(g / 'status.json')['status'] == 'NUMERICAL_AND_EXPORTS_COMPLETE_REVIEW_PENDING'
    assert guard.sha(pathlib.Path(guard.__file__)) == original_hash
    audit = pathlib.Path(__file__).with_name('phase11_E_phase9_integration.py')
    print('Guard complete; restarting frozen Phase 11 numerical audit.', flush=True)
    subprocess.run([sys.executable, '-u', str(audit)], check=True)
    print('Phase 11 final status:', guard.read(phase11 / 'status.json'), flush=True)

if __name__ == '__main__':
    main()
