from pathlib import Path
import subprocess
R=Path('/home/michael/DriveScene-phase9')
p=R/'docs/V2/phase12_text_first_documentation_requirements.md'
s="""# DriveScene V2 final deliverables — text-first documentation
Owner-requested requirement, recorded 2026-12-17. Before final project closeout, deliver one self-contained Markdown technical report for each phase (1–12) in addition to the full visual PDF for each phase. The Markdown is not an abbreviated substitute for the PDF: it must retain the engineering narrative and technical substance without requiring the reader to parse large embedded images.

Each Markdown report must include:
- Phase objective, architecture and rationale (why selected); dependencies and interfaces.
- Datasets, split/cohort sizes, sample units, training and evaluation protocols, model/checkpoint identities, controlled comparisons, and reproducibility commands.
- Mathematical definitions and equations in LaTeX-compatible Markdown; metric values/units, tables, denominators, confidence intervals when justified.
- Successes, regressions, rejected approaches, failure modes, threats to validity, and open questions.
- Figure/video captions and relative artifact links or verified local path references; no large binary images embedded inline. Preserve original PNGs, videos, raw CSV/NPZ, manifests, and scripts separately.
- Explicit stage status and evidence provenance; distinguish executed results from plans and synthetic smoke checks.

At final delivery: ensure every Markdown/PDF pair agrees numerically; include a project-level README/index and a short context handoff mapping phase reports to evidence. Validate all relative links and preserve version/commit identifiers. Prefer Markdown for AI-context transfer; PDFs for detailed visual human review. Do not claim token savings of a specific size, or complete reports before all underlying evidence is dispositioned.
"""
# No overwrite of a different existing owner requirement.
if p.exists():assert p.read_text()==s
else:p.write_text(s)
rel=str(p.relative_to(R))
subprocess.run(['git','-C',str(R),'add','--',rel],check=True)
if subprocess.run(['git','-C',str(R),'diff','--cached','--quiet','--',rel]).returncode:
 subprocess.run(['git','-C',str(R),'commit','-m','Record per-phase Markdown and PDF final deliverable requirement','--',rel],check=True)
print('Verified:',p, 'bytes',p.stat().st_size)
