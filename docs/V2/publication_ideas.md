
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


## Standalone educational video candidate — From 2D cameras to 3D driving perception (2026-12-16)

User identified the BDD100K-to-nuScenes dataset transition as a potential independent ~5-minute technical video, not merely a section of the DriveScene V2 overview. Teach the general computer-vision problem first; use actual DriveScene experiments and archived media as evidence/examples rather than requiring viewers to know the project.

Working title: "How Can a Self-Driving Car See in 3D With a 2D Camera?"
Possible structure: 0:00–0:35 single RGB image and ambiguity; 0:35–1:25 BDD100K and 2D detection/segmentation; 1:25–2:25 monocular depth and calibrated backprojection; 2:25–3:30 why nuScenes provides the metric reference, calibration, ego poses and synchronized sensor data required for later research; 3:30–4:35 actual DriveScene segmentation, depth, occupancy and actor-motion footage; 4:35–5:00 limitations and takeaway. Explain that six cameras do not automatically produce 3D, and LiDAR references do not imply LiDAR inference. Distinguish recovered Phase 1 replay from original benchmark and annotation-box scaffolding in Phase 2.

Ongoing publication workflow: while dissecting V2 after all 12 phases, capture promising standalone educational video ideas in this file, independently of the project overview. Do not commit to one video per phase or produce scripts/videos yet. At closeout, curate topics based on technical substance, audience value, available verified footage, and overlap. Review official dataset sources and media licenses before publication.
