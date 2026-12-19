from pathlib import Path
import hashlib,json,shutil,subprocess
from PIL import Image
B=Path('/mnt/c/Users/Michael/Downloads');A=B/'DriveScene_Phase11_Audit';E=B/'DriveScene_Phase9_Evidence';R=Path('/home/michael/DriveScene-phase9')
P=R/'docs/V2/phase11_A_preliminary'
paths=[]
def copy(src,dst):
 dst.parent.mkdir(parents=True,exist_ok=True)
 assert not dst.exists() or dst.read_bytes()==src.read_bytes(),dst
 shutil.copy2(src,dst);paths.append(str(dst.relative_to(R)))
for name in ['phase11_A_evidence_audit.py','phase11_package.py']:
 copy(E/name,R/'src/v2'/name)
for name in ['phase10_prepare_manifest.py','phase11_B_failure_triage.py','phase11_C_visual_evidence.py']:
 copy(A/name,R/'src/v2'/name)
copy(A/'phase10_protocol_draft.md',R/'docs/V2/phase10_protocol_draft.md')
for f in sorted((A/'portable_metric_reproduction').iterdir()):
 if f.is_file():copy(f,P/'portable_metric_reproduction'/f.name)
for name in ['summary.json','status.json','triage_summary.json','failure_review_shortlist.csv','input_provenance.csv']:
 copy(A/'11A'/name,P/name)
for name in ['summary.json','visual_provenance.csv']:
 copy(A/'11A/failure_visual_review'/name,P/'visual_review'/name)
images=[]
for p in sorted((A/'11A/failure_visual_review').rglob('*.png')):
 with Image.open(p) as im:
  dims=im.size;im.verify()
 images.append(dict(name=str(p.relative_to(A)),width=dims[0],height=dims[1],sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
assert len(images)>=24
q=P/'visual_file_integrity.json';q.write_text(json.dumps(images,indent=2));paths.append(str(q.relative_to(R)))
note=P/'README.md'
note.write_text("""# Phase 11 preliminary evidence audit (Phases 3–8 only)
Status: numerical execution and arithmetic verification complete; qualitative and scientific review open.

This work is independent of CARLA and uses retained evaluation ledgers, not new training: 45 paired metric contrasts with 3,000 paired cluster bootstrap samples each, 62 archived parity checks without discrepancy, 160 input files hashed, and 3,603 threshold-flagged records (not distinct failures or causal conclusions). Clusters are scenes or logs according to the original experiment, not IID frames. Some scenes share logs; intervals are exploratory. Metrics with different denominators are not pooled across phases.

The 38-case deterministic triage shortlist is for review, not frequency estimation. 24 visual panels were produced from exact retained records and 18 hash-verified original camera keyframes; 14 cases with no exact resolvable visual remain unresolved. Pixel-file integrity and provenance checks are not human visual or causal verification. Raw camera files and extensive local generated output remain on the authorized workstation, not in Git. Local root: C:/Users/Michael/Downloads/DriveScene_Phase11_Audit/11A.

The portable metric reproduction package independently checks arithmetic from sufficient statistics: 315 scalar checks, exact equality. This does not reproduce raw inference or constitute Phase 12 acceptance. See its README for execution instructions. Phase 1/2 and Phase 9/10 input integration and controlled ablation review remain pending. No claims of independent external generalization, novel training, or phase closure.

Phase 10 draft is intentionally separate; actual personal clips are not selected or processed. Manifest code was smoke-tested only on synthetic fixtures (20 clips and 100 deterministically indexed review frames); explicit footage selection is required before any processing.

This preliminary record is additive and does not replace original phase reports or modify frozen Phase 9 test criteria.
""")
paths.append(str(note.relative_to(R)))
# Check explicit paths only, no unrelated staged modifications.
print('verified PNGs:',len(images),'explicit paths:',len(paths),flush=True)
subprocess.run(['git','-C',str(R),'add','--',*paths],check=True)
subprocess.run(['git','-C',str(R),'commit','-m','Phase 11 preliminary paired evidence audit and Phase 10 intake protocol','--',*paths],check=True)
subprocess.run(['git','-C',str(R),'status','--short'],check=True)
