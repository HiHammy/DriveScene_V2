from pathlib import Path
import json,shutil,subprocess
B=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase11_Audit');E=B.parent/'DriveScene_Phase9_Evidence';R=Path('/home/michael/DriveScene-phase9')
P=R/'docs/V2/phase12_frozen_reproduction';Q=R/'docs/V2/phase11_phase9_integration';P.mkdir(exist_ok=True);Q.mkdir(exist_ok=True);paths=[]
def cp(a,b):
 b.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(a,b);paths.append(str(b.relative_to(R)))
for n in ['phase12_frozen_reproduction.py','phase11_E_phase9_integration.py']:
 cp(B/n,R/'src/v2'/n)
for n in ['protocol.json','verification.json','status.json','velocity_metrics.csv','trajectory_metrics.csv','paired_log_bootstrap.csv']:
 cp(B/'phase12_frozen_reproduction'/n,P/n)
cp(B/'phase9_integration/protocol.json',Q/'protocol.json')
note=P/'README.md';note.write_text("""# First Phase 12 frozen evaluator reproduction
The exact original Phase 7 scaling evaluator was run in an isolated sibling directory, with read-only-by-convention linked frozen inputs and checkpoints and new output paths. All 58 original confirmation scenes evaluated using CPU 1-thread inference, no training. All prediction arrays exactly match archived finite values, all 1,122 numeric output fields match exactly (16 velocity metric rows, 144 trajectory rows, 10 log-bootstrap rows), all selection gates match, and all source archive file hashes remain unchanged. Full replay results including NPZ and log stored locally in C:/Users/Michael/Downloads/DriveScene_Phase11_Audit/phase12_frozen_reproduction. This is exact same-host feature-to-forecast evaluation reproduction. It is not independent machine, clean-environment, raw RGB, or complete V2 perception stack reproduction. Phase 12 packaging and final report remain open.
""");paths.append(str(note.relative_to(R)))
note=Q/'README.md';note.write_text("""# Phase 11 queued Phase 9 audit
Frozen before any fresh scored outcomes. Independent CPU-only audit waits for successful terminal numerical completion of 9X, stress and visibility guard; stops if any fails or 12-hour deadline expires. Primary frozen full cohort and supported-pair sensitivity retained separately. Metric arithmetic, per-frame matched keys, guard invariants, stress ADE/history attrition verified against raw ledgers. No new fitting, thresholds, or scenario selection. Output will appear in C:/Users/Michael/Downloads/DriveScene_Phase11_Audit/phase9_integration; this is a queued protocol, not completed evidence.
""");paths.append(str(note.relative_to(R)))
# Preserve the additional reporting-only guard hash transition, without touching running model/plan.
cp(E/'9X/collection/guard_support_reporting_revision.json',Q/'guard_support_reporting_revision.json')
paths.append('src/v2/phase9_X_visibility_guard.py')
subprocess.run(['git','-C',str(R),'add','--',*paths],check=True)
subprocess.run(['git','-C',str(R),'commit','-m','Freeze Phase 11 post-CARLA audit and reproduce original Phase 7 evaluation','--',*paths],check=True)
subprocess.run(['git','-C',str(R),'status','--short'],check=True)
