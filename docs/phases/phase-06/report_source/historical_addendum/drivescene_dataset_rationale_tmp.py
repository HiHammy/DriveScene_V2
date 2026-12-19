from pathlib import Path
R=Path('/home/michael/DriveScene-phase7/docs/V2')
entry="""
## REQUIRED final presentation topic — Why BDD100K gave way to nuScenes (2026-12-16)

User explicitly requested that the final V2 report, README/presentation and eventual YouTube narrative explain this transition from first principles; do not assume the reader understands camera geometry or dataset selection.

- BDD100K supplied forward-facing vehicle-mounted camera imagery/video and road, lane, object and tracking labels appropriate for V1 and initial V2 Phase 1 semantic perception. It is not simply unlabeled webcam footage, but its standard annotations do not provide the synchronized calibrated multisensor metric 3D reference suite required by later V2 experiments.
- Explain the ambiguity: one RGB pixel gives a viewing ray, not a unique metric 3D point. Camera calibration plus a depth estimate permits metric backprojection, but the estimate has error and must be validated.
- nuScenes supplies six calibrated cameras, LiDAR, radar, timestamps, sensor calibration, ego poses and metric 3D object annotations with instance identities across samples. These enable metric-depth supervision/reference, geometry/occupancy evaluation, ego-motion compensation, cross-camera studies, velocity estimation and future trajectory labels.
- Separate what the dataset contains from what DriveScene actually uses at inference. V2 is primarily CAM_FRONT monocular RGB perception plus calibration and ego-state metadata; LiDAR and 3D annotations are principally supervision/reference for the relevant experiments, not a claim of full online sensor fusion. Phase 4 investigated cross-camera tracking; six cameras do not automatically imply a 3D reconstruction. Later motion/trajectory forecasts are mostly ground-plane 2D in metric coordinates derived from 3D geometry.
- Include a clear dataset comparison table and a conceptual diagram: 2D image -> depth + calibration -> metric 3D points -> BEV -> temporal state/forecast. Explain why this is a change in information and research requirements rather than BDD100K being inherently inferior. Identify the actual dataset used for each phase and distinguish historical results from later recovered-model nuScenes media replays. Cite official dataset publications and exact project protocols during final report preparation.
- Mandatory review item before final publication: verify this rationale appears in the main report and is explained in accessible language in the selected video/presentation outline. No earlier PDF changes or new experiments requested.
"""
for n in ['final_report_context_notes.md','user_requirements_and_continuity.md','publication_ideas.md']:
 p=R/n
 assert p.exists(),p
 if 'REQUIRED final presentation topic — Why BDD100K gave way to nuScenes (2026-12-16)' not in p.read_text():
  with p.open('a') as f:f.write('\n'+entry)
 print('verified:',n, 'dataset rationale recorded' if entry.strip() in p.read_text() else 'ERROR')
