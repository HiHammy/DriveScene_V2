
## 18. Publication idea - modular YouTube series (2026-12-15)
- User is brainstorming a DriveScene V2 series of approximately twelve shorter videos, potentially one per numbered phase, instead of a single ~30-minute walkthrough. Each episode would have its own informative title and thumbnail so viewers can browse the series and select topics they care about.
- Consider applying the same modular approach to the older V1 video. Preserve the existing V1 video/animation assets and scripts; no editing, splitting, recording, or publishing is authorized by this idea.
- Revisit during publication planning: compare standalone episodes, a playlist, and an optional consolidated overview; prioritize clear narrative and useful content rather than forcing equal runtimes or exactly twelve episodes.


## REQUIRED final presentation topic — Why BDD100K gave way to nuScenes (2026-12-16)

User explicitly requested that the final V2 report, README/presentation and eventual YouTube narrative explain this transition from first principles; do not assume the reader understands camera geometry or dataset selection.

- BDD100K supplied forward-facing vehicle-mounted camera imagery/video and road, lane, object and tracking labels appropriate for V1 and initial V2 Phase 1 semantic perception. It is not simply unlabeled webcam footage, but its standard annotations do not provide the synchronized calibrated multisensor metric 3D reference suite required by later V2 experiments.
- Explain the ambiguity: one RGB pixel gives a viewing ray, not a unique metric 3D point. Camera calibration plus a depth estimate permits metric backprojection, but the estimate has error and must be validated.
- nuScenes supplies six calibrated cameras, LiDAR, radar, timestamps, sensor calibration, ego poses and metric 3D object annotations with instance identities across samples. These enable metric-depth supervision/reference, geometry/occupancy evaluation, ego-motion compensation, cross-camera studies, velocity estimation and future trajectory labels.
- Separate what the dataset contains from what DriveScene actually uses at inference. V2 is primarily CAM_FRONT monocular RGB perception plus calibration and ego-state metadata; LiDAR and 3D annotations are principally supervision/reference for the relevant experiments, not a claim of full online sensor fusion. Phase 4 investigated cross-camera tracking; six cameras do not automatically imply a 3D reconstruction. Later motion/trajectory forecasts are mostly ground-plane 2D in metric coordinates derived from 3D geometry.
- Include a clear dataset comparison table and a conceptual diagram: 2D image -> depth + calibration -> metric 3D points -> BEV -> temporal state/forecast. Explain why this is a change in information and research requirements rather than BDD100K being inherently inferior. Identify the actual dataset used for each phase and distinguish historical results from later recovered-model nuScenes media replays. Cite official dataset publications and exact project protocols during final report preparation.
- Mandatory review item before final publication: verify this rationale appears in the main report and is explained in accessible language in the selected video/presentation outline. No earlier PDF changes or new experiments requested.
