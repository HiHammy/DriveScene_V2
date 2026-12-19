# Historical project log (public path-normalized copy)

The log preserves original milestone statements, including then-pending PDFs. The phase README records current publication status.

# DriveScene V2 — Phase 3 Project Log

## Phase 3 — Occupancy and Free Space

### Objective

Convert frozen Phase 1/2 scene evidence into an ego-centric ground-plane
representation that explicitly distinguishes:

- **FREE** space: observed space supported as traversable/empty under the current measurement model,
- **OCCUPIED** space: observed space supported as containing an obstacle/object,
- **UNKNOWN** space: space for which the current camera/depth evidence does not justify either label.

A top-down image is only a visualization.  The scientific object is the spatial
state and its validation.

### Inputs inherited from earlier phases

- Phase 1 semantic road/lane evidence (SegFormer-B2 frozen baseline).
- Phase 2 calibrated camera geometry and metric monocular depth.
- Phase 2 object-associated visible-surface metric measurements.
- nuScenes calibration / ego pose / LiDAR only where explicitly used as
  supervision or validation truth.

### Coordinate contract

The persistent Phase 3 grid uses the **nuScenes ego frame**:

- +x = forward
- +y = left
- +z = up

Initial local grid:

- forward range: [0, 80) m
- lateral range: [-25, +25) m
- resolution: 0.5 m/cell
- array row = forward index
- array column = lateral index

State encoding:

- 0 = UNKNOWN
- 1 = FREE
- 2 = OCCUPIED

This resolution is a representation choice, not an accuracy claim.  Phase 2
meter-level errors are much larger than one 0.5 m cell at many ranges.

## 2026-12-14 — Gate 1: Grid Geometry Contract

Phase 3 starts with a geometry-only validation before any occupancy fusion.

Required checks:

1. synthetic coordinate-to-grid boundary tests,
2. exact cell-center round-trip tests,
3. real nuScenes annotation centers transformed GLOBAL -> EGO@CAM_FRONT,
4. quantization error bounded by one half cell per axis,
5. no final/consumed Phase 2 holdout used,
6. representative BEV diagnostic generated from exact nuScenes annotations.

The purpose is to eliminate axis, sign, origin, bounds, and off-by-one errors
before road/depth/actor evidence is fused.

### Phase 3 gate sequence

1. **Gate 1 — Geometry contract**
2. **Gate 2 — Single-frame FREE/OCCUPIED/UNKNOWN baseline**
3. **Gate 3 — Quantitative occupancy validation**
4. **Gate 4 — Temporal occupancy update/stability**

Do not start temporal fusion until the single-frame representation is
quantitatively defensible.

### Gate 1 Result

Gate 1 passed on the two Phase 2 internal-validation scenes (`scene-0655`, `scene-0796`) without using the consumed Phase 2 final holdout.

- CAM_FRONT frames: 81
- exact nuScenes annotation centers mapped into grid: 1,235
- max x-axis cell quantization error: 0.249600 m
- max y-axis cell quantization error: 0.249512 m
- max planar cell-center quantization error: 0.350840 m
- theoretical half-cell diagonal bound: 0.353553 m
- camera-right versus ego-left/right sign checks: 893/893 correct (100%)
- synthetic boundary and round-trip tests: PASS
- visual BEV sanity check: PASS

**Claim boundary:** this validates coordinate/grid bookkeeping using exact nuScenes geometry. It is not an occupancy-accuracy result and does not use monocular predictions.

Gate 1 is frozen unless a downstream bug exposes a geometry-contract error.


## 2026-12-14 — Gate 2A: Sparse Development Reference

A conservative FREE/OCCUPIED/UNKNOWN reference was constructed on the same two
Phase 2 internal-validation scenes. The consumed Phase 2 final holdout was not
reused.

Reference semantics:

- **FREE:** at least one CAM_FRONT-visible LiDAR return falls within
  `|z_ego| <= 0.25 m` in the cell,
- **OCCUPIED:** a CAM_FRONT-visible nuScenes 3D annotation footprint covers the
  cell,
- **UNKNOWN:** neither condition is supported.

Across 81 CAM_FRONT frames on the 160 x 100 grid:

- mean known fraction: **0.04790**,
- mean FREE cells/frame: **299.05**,
- mean OCCUPIED cells/frame: **467.28**,
- mean UNKNOWN cells/frame: **15,233.67**,
- mean FREE/OCCUPIED reference conflicts before OCCUPIED override: **14.83 cells/frame**,
- total near-ground LiDAR support points: **145,334**.

**Claim boundary:** this is sparse development evidence, not dense ground truth.
UNKNOWN remains a first-class state. Dense exact occupancy validation is still
reserved for CARLA.

Local evidence:

- `results/v2/phase3_sparse_reference/reference_summary.json`
- `results/v2/phase3_sparse_reference/per_frame_reference_summary.csv`
- `results/v2/phase3_sparse_reference/reference_review.png`

## 2026-12-14 — Gate 2B: Depth-Only FREE-Space Baseline

### Motivation

The intended Phase 3 fusion uses road/lane semantics plus metric depth and actor
locations. The frozen Phase 1 SegFormer checkpoint is not currently present on
the Windows/WSL machine, so the first deployable measurement baseline isolates
metric depth instead of silently substituting a different segmentation model.

For each sampled CAM_FRONT pixel:

1. frozen Phase 2 metric depth supplies camera-forward Z,
2. camera intrinsics backproject the pixel to camera XYZ,
3. calibrated CAM_FRONT extrinsics transform camera XYZ to the nuScenes ego frame,
4. points near the ego ground plane vote FREE in the 0.5 m occupancy grid.

Exact visible nuScenes actor footprints are retained only as controlled
OCCUPIED reference/scaffolding for this isolated free-space experiment.

### Ground-height sensitivity

A development-only sweep compared `|z_ego| <= 0.25, 0.50, 1.00 m` at fixed
pixel stride 4. The same frozen depth inference was reused for all thresholds.

| Ground tolerance | Sparse FREE recall | Known-space FREE precision | Known-space FREE F1 | False-FREE rate on occupied reference |
|---:|---:|---:|---:|---:|
| 0.25 m | **0.8555** | **0.8118** | **0.8236** | **0.1518** |
| 0.50 m | 0.9048 | 0.7595 | 0.8160 | 0.2307 |
| 1.00 m | 0.9167 | 0.6843 | 0.7680 | 0.3418 |

The looser gates mainly buy FREE recall by converting known occupied space into
FREE space. The **0.25 m** gate is therefore frozen as the depth-only
development baseline.

### Range behavior for the frozen 0.25 m baseline

| Forward range | Sparse FREE recall | Known-space FREE precision | Known-space FREE F1 |
|---:|---:|---:|---:|
| 0–10 m | 0.9858 | 0.9792 | 0.9816 |
| 10–20 m | 0.9547 | 0.8831 | 0.9083 |
| 20–40 m | 0.5488 | 0.6922 | 0.5638 |
| 40–60 m | 0.2470 | 0.2454 | 0.1919 |
| 60–80 m | 0.0062 | 0.0377 | 0.0144 |

This is a major Phase 3 finding: single-frame depth-only FREE-space reasoning is
strong nearby, degrades sharply after 20 m, and is effectively unsupported by
60–80 m under the frozen metric-depth model.

Across all 81 development frames, the frozen 0.25 m baseline produced:

- mean sparse FREE recall: **0.8555**,
- mean false-FREE rate on exact occupied cells: **0.1518**,
- mean known-space FREE precision: **0.8118**,
- mean predicted FREE cells/frame: **1,680.79**,
- mean fraction of predicted FREE cells landing in sparse-reference UNKNOWN:
  **0.8033**.

The UNKNOWN number is not an 80% error rate: the reference is intentionally
sparse, so unsupported cells cannot be labeled false without additional truth.

### False-FREE failure analysis

A class/range diagnostic evaluated 810 CAM_FRONT-visible nuScenes object
footprints.

Highest cell-weighted false-FREE fractions:

- traffic cones: **0.638** across 104 boxes,
- adult pedestrians: **0.224** across 50 boxes,
- bendy buses: **0.184** across 31 boxes,
- cars: **0.152** across 513 boxes.

By object range:

- 0–10 m: **0.240**,
- 10–20 m: **0.321**,
- 20–40 m: **0.179**,
- 40–60 m: **0.078**,
- 60–80 m: **0.053**.

This failure pattern is physically interpretable. A depth-only ground-height
test cannot distinguish actual road surface from lower object surfaces and
object/road contact regions. Therefore the next correction should be
**semantic/object-aware gating**, not a looser vertical threshold.

### Local evidence

- `results/v2/phase3_depth_only_free_space/summary_stride4_z0.25.json`
- `results/v2/phase3_depth_only_free_space/per_frame_stride4_z0.25.csv`
- `results/v2/phase3_depth_only_free_space/review_stride4_z0.25.jpg`
- `results/v2/phase3_depth_only_ground_sweep/ground_threshold_sweep_summary.json`
- `results/v2/phase3_depth_only_conflicts/conflict_summary.json`

### Current asset dependencies

The following assets are not currently present on this Windows/WSL machine:

- frozen Phase 1 `segformer_b2_8k_best.pt` / lane checkpoint,
- V1 YOLO detector weight files,
- nuScenes map-expansion JSON such as `boston-seaport.json`.

These are local asset-availability constraints, not permission to substitute a
different model or claim an experiment was run. Gate 2B is intentionally
defined so it remains valid without them.

### Gate 2B conclusion

**Depth-only FREE-space inference is frozen as a measured baseline, not the
final Phase 3 representation.** It provides a useful near-range corridor but
fails on object-contact regions and at longer range. The next integrated
experiment should add road/drivable semantic gating and then replace exact
actor occupancy scaffolding with detector-driven actor measurements.


## 2026-12-14 — Phase 1 Semantic-Checkpoint Recovery for Gate 2C

### Why recovery was necessary

Gate 2C requires the frozen Phase 1 SegFormer-B2 semantic road/lane model to
test whether semantic road evidence reduces the false-FREE errors observed in
the depth-only Phase 3 baseline.

The historical Phase 1 project log, training script, split manifest, and
evaluation recipe were available, but the original local checkpoint bytes
`models/v2/segformer_b2_8k_best.pt` and
`models/v2/segformer_b2_8k_best_lane.pt` were not present on the connected
Windows/WSL machine and were never committed to Git.

This is therefore treated as **artifact recovery/reproduction**, not Phase 1
hyperparameter tuning.

### Recovered authoritative protocol

From the frozen Phase 1 log and code:

- architecture: SegFormer-B2,
- pretrained source: `nvidia/segformer-b2-finetuned-ade-512-512`,
- Transformers version: 4.49.0,
- 8,000 train / 1,000 development images from the frozen V2 manifest,
- image size: 288 x 512,
- classes: background / main drivable / alternative drivable / lane,
- lane target width: 6 pixels,
- loss: class-weighted cross entropy + foreground Dice,
- stage 1: 4 decode-head-only epochs at LR 1e-3,
- stage 2: 8 full-finetuning epochs at LR 1e-4 with the existing
  ReduceLROnPlateau scheduler,
- batch size: 1,
- seed: 42,
- no holdout access.

Historical target metrics:

- best foreground checkpoint:
  - foreground mIoU 0.5995,
  - drivable IoU 0.779,
  - alternative IoU 0.672,
  - lane IoU 0.348,
- best lane checkpoint:
  - foreground mIoU 0.5981,
  - lane IoU 0.3524.

### Windows recovery environment

The frozen Phase 2 Python environment was left unchanged. Missing Hugging Face
packages were installed into a separate local dependency directory:

`[LOCAL_ARCHIVE]/.cache/drivescene-segformer-py`

Observed runtime stack:

- Python 3.10.12,
- PyTorch 2.5.0+cu121,
- CUDA available,
- GPU: NVIDIA GeForce RTX 2080 SUPER,
- Transformers 4.49.0.

The ignored BDD100K source-data directory is symlinked from the main DriveScene
working tree into the Phase 3 worktree so only one dataset copy is used.

### Recovery preflight

A 16-train / 8-dev smoke test completed end to end:

- pretrained model load,
- mask construction,
- forward/backward pass,
- development evaluation,
- best-foreground and best-lane checkpoint writes.

A 256-train / 100-dev benchmark with one decode-head epoch and one
full-finetuning epoch completed in 49.64 s total:

- decode-head train time: 0.24 min,
- decode-head dev time: 0.07 min,
- full-finetune train time: 0.37 min,
- full-finetune dev time: 0.07 min.

Based on measured CUDA scaling, the exact 8k recovery run was launched under
dated filenames rather than overwriting historical checkpoint names:

`models/v2/segformer_b2_8k_recovered_20261214_best.pt`

`models/v2/segformer_b2_8k_recovered_20261214_best_lane.pt`

Recovery history and console log:

`results/v2/segformer_b2_8k_recovery_20261214_history.csv`

`results/v2/segformer_b2_8k_recovery_20261214_console.log`

Recovery launcher:

`scripts/recover_phase1_segformer_checkpoint.sh`

### Acceptance rule

The recovered model is **not automatically accepted as the frozen Phase 1
semantic baseline merely because training completes**. It must first be
re-evaluated on the full 1,000-image Phase 1 development set and compared
against the historical metrics above.

If recovery materially diverges, Gate 2C will report that divergence explicitly
rather than pretending the new checkpoint is identical to the lost original.

### Gate 2C semantic-gating plan

The predeclared Phase 3 ablation is:

1. depth-only FREE baseline,
2. strict semantic gate = main drivable (class 1) OR lane (class 3),
3. broad semantic gate = main drivable (1) OR alternative drivable (2) OR
   lane (3).

Lane pixels are included because the Phase 1 target draws lane markings on top
of drivable polygons; they remain road-surface evidence even though their class
ID is 3.

The strict gate is primary. The broad gate is an ablation, not an assumption
that all alternative-drivable pixels should automatically be considered safe
FREE space.


## 2026-12-14 — Gate 3A Predeclared OCCUPIED-Measurement Baseline

Phase 3 also needs actor-associated OCCUPIED evidence. The frozen Phase 2
contract is intentionally respected: Phase 2 produces an
**object-associated visible-surface metric measurement**, not a trustworthy
physical actor center or full footprint.

Therefore the first OCCUPIED representation will **not** paint a guessed
car-sized rectangle around the measurement.

Gate 3A representation:

1. use an actor's 2D image region,
2. sample the frozen metric-depth map with the Phase 2 robust central-patch
   estimator,
3. backproject the measurement through camera intrinsics,
4. transform camera XYZ into the ego frame,
5. mark one BEV cell as **OCCUPIED EVIDENCE** at the measured location.

Gate 3A deliberately uses exact nuScenes projected 2D actor boxes only as
measurement-region scaffolding. This isolates depth + geometry from detector
error.

The predicted continuous ego XY point is evaluated against the exact oriented
nuScenes actor ground footprint.

Primary Gate 3A metrics:

- valid actor measurement rate,
- fraction of predicted points landing inside the true actor footprint,
- metric distance from the predicted point to the true footprint when outside,
- precision of predicted occupied-evidence cells against exact occupied cells,
- class and distance breakdowns.

This is a representation/evaluation experiment, not detector evaluation.

Gate 3B will replace the exact 2D region source with the reproducible V1
detector:

- Ultralytics version: 8.4.69,
- standard model: `yolov8m.pt`,
- V1 raw-sequence inference size: 1280,
- selected V1 aggregate confidence operating point: 0.20.

The standard YOLOv8m checkpoint is recoverable from the official Ultralytics
model family; no custom V1 detector fine-tuning is required.

Gate 3A implementation:

`src/v2/evaluate_phase3_actor_occupied_measurements.py`

**Claim boundary:** a single occupied-evidence cell is not the actor's full
physical extent. Physical center/extent and persistent actor state remain later
world-model responsibilities.


## 2026-12-14 — Temporal Occupancy Design Constraint: Ego Motion

Before implementing Phase 3 temporal smoothing, the two development scenes were
audited for actual keyframe spacing and ego motion using CAM_FRONT timestamps
and nuScenes ego poses.

Observed scene statistics:

### scene-0655

- frames: 41,
- mean frame interval: ~0.495 s,
- mean ego translation per frame: **4.07 m**,
- median ego translation per frame: **4.21 m**,
- maximum ego translation per frame: **4.79 m**,
- mean absolute yaw change per frame: ~0.28 deg.

### scene-0796

- frames: 40,
- mean frame interval: ~0.503 s,
- mean ego translation per frame: **6.08 m**,
- median ego translation per frame: **6.00 m**,
- maximum ego translation per frame: **7.65 m**,
- mean absolute yaw change per frame: ~0.21 deg.

### Design consequence

Naively averaging or exponentially smoothing consecutive ego-frame occupancy
arrays would be geometrically wrong. At 0.5 m/cell, the ego vehicle moves
roughly 8–15 grid cells between consecutive keyframes in these scenes.

Therefore temporal Phase 3 updates must explicitly compensate ego motion.

Planned split:

- **static/free-space evidence:** may be transformed through ego poses into a
  world-aligned representation, decayed over a bounded horizon, then
  reprojected into the current ego grid;
- **dynamic actor occupied evidence:** must not be accumulated as if it were
  static, because that would create ghost trails behind moving objects;
- current actor measurements may override FREE evidence in the current frame;
- persistent dynamic actor state is reserved for Phase 4 tracking / Phase 5
  world modeling.

This separation is deliberate: temporal free-space stabilization and temporal
actor tracking are different estimation problems and should not be conflated.


### V1 YOLOv8m Asset Recovery for Gate 3B

The standard V1 detector asset was recovered using the pinned V1 software
version rather than substituting a different detector.

- Ultralytics package: 8.4.69,
- requested model: `yolov8m.pt`,
- official asset source selected by Ultralytics:
  `ultralytics/assets/releases/download/v8.4.0/yolov8m.pt`,
- local path:
  `models/v1/yolov8m.pt`,
- file size: 52,136,884 bytes,
- SHA-256:
  `5d4a90cdc7a21786cc59cd19778e9eafff836df9e2da32524737c7ee6efe4fe5`.

This is the standard pretrained YOLOv8m model used by the V1 raw detector
pipeline; V1 did not train a custom YOLO detector checkpoint.

Gate 3B will use the V1 operating protocol as its starting point:

- inference image size: 1280,
- COCO actor classes used by the V1 sequence detector:
  person, bicycle, car, motorcycle, bus, train, truck,
- selected V1 aggregate confidence operating point: 0.20.

Any Phase 3-specific deviation from that operating point must be justified and
reported as a new ablation rather than silently changing the V1 detector.


## 2026-12-14 — Gate 3B Predeclared YOLOv8m Actor-Occupancy Test

Gate 3B replaces Gate 3A's exact 2D actor-region scaffolding with the recovered
standard V1 YOLOv8m detector while leaving the metric-depth and camera-to-ego
measurement path unchanged.

Pipeline:

`CAM_FRONT -> YOLOv8m box -> frozen metric depth -> camera XYZ -> ego XYZ -> occupied-evidence cell`

Frozen detector starting point:

- Ultralytics 8.4.69,
- standard `yolov8m.pt`,
- confidence 0.20,
- NMS IoU 0.50,
- image size 1280,
- actor classes: person, bicycle, car, motorcycle, bus, train, truck.

For evaluation only, YOLO detections are associated to compatible nuScenes
actors using 2D box IoU with a 0.50 threshold and one-to-one assignment.

Primary Gate 3B metrics:

- detector match rate on measurement-eligible visible actors,
- valid 3D actor-measurement coverage,
- matched predicted point inside exact actor-footprint rate,
- distance to matched actor footprint,
- precision of occupied-evidence cells against the union of exact visible
  actor footprints,
- class and distance breakdowns.

Known detector coverage limitation:

- standard COCO YOLOv8m has no traffic-cone class.

This matters because the Gate 2B failure analysis showed traffic cones were one
of the strongest sources of false-FREE ground-contact leakage. The missing cone
class will therefore remain an explicit Phase 3 limitation rather than being
hidden by evaluation filtering.

Implementation:

`src/v2/evaluate_phase3_yolo_actor_occupancy.py`

## 2026-12-14 - SegFormer Recovery Verified; Gate 2C and Gate 3A/3B Results

Recovered model trained with the documented Phase 1 4+8 epoch recipe on RTX 2080 SUPER in 130.78 min. Original checkpoint remains unlocated; this is a metric reproduction, not an identical-weight claim.

Recovered foreground checkpoint: [LOCAL_ARCHIVE]/DriveScene/models/v2/segformer_b2_8k_recovered_20261214_best.pt
SHA-256: 6d83858a79d58052ee045165d0308faa69cf6c50517fa4579a1ebdbdc99f9f79.

Independent evaluation (1,000 original BDD100K dev images): pixel accuracy 0.951940, overall mIoU 0.691074, foreground mIoU 0.601028, background/drivable/alternative/lane IoU 0.961211/0.776722/0.676247/0.350115. Historical best foreground mIoU 0.5995; differences do not establish meaningful improvement. Twelve representative images and summary/per-image CSVs saved under results/v2/segformer_b2_8k_recovery_verified_dev/.

Gate 2C on 81 development frames, no Phase 2 holdout reuse:

| Variant | Sparse FREE recall | Known precision | F1 | False-FREE on occupied |
|---|---:|---:|---:|---:|
| Depth only | .8555 | .8118 | .8236 | .1518 |
| Strict main+lane | .4774 | .9305 | .6264 | .0432 |
| Broad main+alternative+lane | .6158 | .9252 | .7335 | .0544 |

Semantic gating reduces false-FREE substantially but sacrifices sparse FREE recall. Broad gate is a candidate, not yet frozen. Results and six-panel review: results/v2/phase3_semantic_gated_free_space/.

Gate 3A exact 2D box scaffolding: 790 eligible actors, 785 valid measurements (99.37%); 137/785 inside true footprint (17.45%); median distance to footprint 3.670 m, P90 19.526 m; mean per-frame occupied-cell precision .2775. Gate 3B actual YOLO: 785 eligible actors, 409 matched with valid 3D measurements (52.10% coverage); 104/409 inside matched footprint (25.43%); median distance 1.756 m, P90 12.064 m; mean per-frame occupied-cell precision .2439. These populations differ, so the matched-subset result cannot be interpreted as evidence that YOLO boxes improve metric localization. Pedestrians: zero footprint hits in both tests. Depth-patch occupied-cell baseline is not adequate to freeze unqualified occupied labels.

Next diagnostic: on the same development frames and exact 2D regions, compare central-patch depth, lower-center patch depth, and calibrated bottom-center ray intersection with assumed ego ground plane. Record coverage and errors on common valid subsets, by range/category; flag clipping and invalid rays. Flat-ground hypothesis is not guaranteed by camera geometry and must be tested. No holdout tuning.

User operating constraint: obtain explicit permission before launching any new run estimated at 30 minutes or longer. Preserve generated figures and videos for final report and visualization; distinguish conceptual renderings from actual measured outputs.

## 2026-12-14 - Actor ground-contact diagnostic

Compared three predeclared localization methods using exact projected 2D boxes on the same 81 dev frames. Restricted to measurable actors whose exact footprint intersects the configured grid (701); 582 actors valid for all three methods. No holdout reuse.

| Method (common 582) | Inside footprint | Within 0.5m | Within 1m | Median distance (m) | P90 (m) |
|---|---:|---:|---:|---:|---:|
| Central depth | .1942 | .2784 | .3540 | 2.473 | 13.388 |
| Lower depth (80% box height) | .1340 | .2062 | .2715 | 3.435 | 14.535 |
| Flat-ground bottom-center ray | .2148 | .2595 | .3299 | 2.993 | 14.632 |

Flat-ground ray valid for only 582/701 (.8302), and its small increase in exact footprint hits is accompanied by worse median/P90 and lower within-1m coverage on the same subset. Lower patch is worse across metrics. Do not adopt either alternative as a replacement. Flat-ground assumptions, occlusion, box geometry, and long-range monocular depth remain limitations. The next integrated prototype must explicitly distinguish low-confidence actor measurement evidence from confirmed occupancy; temporal accumulation of dynamic actor points is not justified by these results.

Script: src/v2/diagnose_phase3_actor_ground_contact.py. Outputs: results/v2/phase3_actor_ground_contact_diagnostic/{summary.json,measurements.csv}.

## 2026-12-14 - Integrated occupancy evidence and one-step temporal ablation

Ran 81 development frames using the verified SegFormer recovery, frozen metric depth, and cached Gate 3B YOLO detections. The detection cache is used only for inference box coordinates and predicted metric actor points; annotation-derived fields are not used for prediction. The sparse reference is used for scoring only. No consumed Phase 2 holdout reuse.

The first implementation applied a current projected detection veto to both current and historical FREE evidence. The corrected v2 comparison applies that veto to the historical carry only, preserving current evidence, and adds a repeated-evidence intersection arm. The original outputs remain in phase3_integrated_evidence; corrected outputs in phase3_integrated_evidence_v2.

| Method | Mean sparse FREE recall | Mean known precision | Mean F1 | Mean false-FREE on occupied |
|---|---:|---:|---:|---:|
| Broad semantic | .6158 | .9252 | .7335 | .0544 |
| YOLO box pixel veto | .6130 | .9392 | .7364 | .0464 |
| Box + actor point veto (current) | .6128 | .9394 | .7363 | .0463 |
| One-frame carry, unaligned | .6634 | .9071 | .7604 | .0775 |
| One-frame carry, ego aligned | .6491 | .9190 | .7558 | .0643 |
| Current AND aligned previous | .4923 | .9804 | .6584 | .0084 |

Box veto reduces false-FREE with small recall loss; point veto has negligible incremental effect. Ego alignment reduces false-FREE compared to unaligned carry but carry still worsens false-FREE versus the current-frame policy. Two-frame agreement is a conservative repeated-evidence layer, not a claim of confirmed physical free space. Sequence starts have no prior evidence. Do not promote historical-only evidence to FREE by default. Do not accumulate actor points as static obstacles.

Actor point evidence: 725 predicted cells across 81 frames; 202 overlap reference occupied, 14 overlap reference free, 509 reference unknown. Unknown does not constitute either a hit or a false positive. State 2 in candidate_state is an uncalibrated actor point hypothesis, NOT a verified obstacle footprint. Current-frame candidate state, actor evidence and temporal layers are stored separately.

Outputs: per-frame metrics CSV, actor evidence CSV, summary JSON, per-frame JPG and NPZ, and 2 fps camera/BEV MP4. Video writing completed; independent playback-readback command was refused by Desktop Commander command checker and has not been verified. The visual uses real measured outputs. Not frozen as a final Phase 3 system; outstanding work includes geometry tests, range/class localization diagnostics, conservative evidence interface and final artifact review.

Script: src/v2/evaluate_phase3_integrated_evidence.py.

## 2026-12-14 - Cross-scene actor uncertainty and temporal transform tests

Synthetic ego-warp tests PASS identity, pure translation, 90-degree yaw and out-of-grid rejection. These test bookkeeping, not motion/occupancy quality.

Cross-scene diagnostic: fit empirical radii from matched actor point-to-footprint distances in one development scene, bin by predicted forward range (0-20, 20-40, 40-80 m), test on the other scene, reverse. Bands with fewer than 15 samples fall back to pooled calibration. All valid in-grid detections contribute to predicted region masks. Exact labels only for calibration on the other dev scene and evaluation. The two scenes are not independent final holdouts; adjacent observations are correlated.

| Empirical calibration quantile | Matched footprint intersection (409) | Mean grid area | Mean reference occupied covered | Mean reference FREE conflict |
|---|---:|---:|---:|---:|
| .50 | .5110 | .1048 | .3309 | .1197 |
| .80 | .8264 | .2928 | .7341 | .3082 |
| .90 | .9071 | .4094 | .8485 | .3949 |

Radii vary markedly between scene folds (e.g. nominal .80 for predicted 0-20 m is .807 m in one fold and 9.133 m in the other with pooled fallback). High intersection is achieved partly by huge area inflation, not better localization. The regions are uncalibrated spatial hypotheses, not occupied footprints or per-cell probability; do not promote to hard OCCUPIED or globally veto FREE. Keep current point evidence separate and preserve historical-only FREE evidence as advisory. Two-frame FREE agreement is a stricter optional evidence layer, not a safety guarantee.

Script: src/v2/audit_phase3_actor_uncertainty.py. Outputs: results/v2/phase3_actor_uncertainty/{summary.json,per_frame_regions.csv}.

## 2026-12-14 - Integrated evidence artifact audit

All 81 stored NPZ grids and JPG panels decoded and passed shape, encoding, FREE/actor exclusivity, reference exclusivity, temporal subset/superset, per-frame metric reconciliation and scene reset invariants (2 scenes). Total current FREE evidence cells 73,743, repeated FREE evidence 37,305, actor point hypotheses 725. Nine reproducibly selected review images: three high-F1, three high false-FREE and three low-recall (selection categories can overlap). Artifacts under results/v2/phase3_evidence_artifact_audit/{summary.json,review_manifest.csv,review/}. MP4 write completed in preceding run; playback remains unverified because the readback command was refused. Audit verifies output consistency, not dense occupancy or safety. 

Current candidate: broad road semantics + YOLO box/point veto; current FREE evidence is primary; repeated ego-aligned FREE evidence is stricter advisory support; history-only evidence and spatial actor uncertainty proposals are advisory, not confirmed occupied or free. Retain UNKNOWN where evidence is absent. State 2 is explicitly an actor-point hypothesis pending better localization. Do not call Phase 3 final until scope and evidence limitations are reviewed.

Script: src/v2/audit_phase3_evidence_artifacts.py.

## 2026-12-14 - Multi-pixel occupied evidence and expanded mini diagnostic

Dataset decision confirmed against Phase 2 log: BDD100K remains the semantic/detection/2D generalization source. nuScenes was added, not substituted, for calibrated metric geometry and sparse occupancy validation. LiDAR and 3D annotations are reference-only.

Multi-pixel actor evidence: within each YOLO box, use the inner 60% in both axes, stride 4, semantic class 0, valid metric depth [1,80) m, ego height (0.25,4) m. Rasterize observed surface evidence, not a filled actor extent. Compared point, >=1 pixel, >=3 pixels, and depth-coherent >=3 pixels. The >=1 candidate raised mean occupied recall from .00462 to .21129 before conflict arbitration. FREE/occupied conflicts abstain to UNKNOWN. Current evidence is primary; repeated FREE and history-only evidence are retained as distinct advisory layers. Integrated surface candidate on 81 frames: FREE recall .61019, false-FREE .04262, known FREE precision .94491, occupied recall .20761, false-occupied .00864, known occupied precision .97620. Video successfully decoded all 81 frames; nine review selections saved. Outputs: results/v2/phase3_actor_surface_evidence and results/v2/phase3_candidate_interface.

Expanded diagnostic (fixed parameters, new inference, 76.54 s process runtime): 8 scenes, 323 keyframes, 5,168,000 cells; 84,732 reference FREE, 117,865 occupied, 4,965,403 unknown. The original 81 candidate grids reproduced exactly, zero differing cells. Cohorts: original Phase 3 development (0655,0796); six prior Phase 2 calibration scenes (0061,0757,0916,1077,1094,1100). Excluded consumed Phase 2 final holdout 0103,0553. No untouched end-to-end holdout exists locally.

| Cohort | FREE recall | Known FREE precision | False-FREE | Occupied recall | Known occupied precision | False-occupied |
|---|---:|---:|---:|---:|---:|---:|
| Original 81 | .61019 | .94491 | .04262 | .20761 | .97620 | .00864 |
| Added 242 | .68830 | .91724 | .06045 | .24328 | .94150 | .01190 |
| All 323 | .66871 | .92418 | .05596 | .23431 | .94947 | .01108 |

These are frame-macro means, not IID confidence intervals. Pooled micro FREE recall .66252, false-FREE .04101, known FREE precision .92072, occupied recall .24923, false-occupied .01019, known occupied precision .97146. Predicted occupied cells total 143,585, of which 113,347 (78.94% pooled; mean per-frame fraction 82.17%) land in reference UNKNOWN. Known precision is not overall occupancy precision.

Distance-bin macro FREE recall: 0-10 .8454; 10-20 .6816; 20-40 .2752; 40-60 .0729; 60-80 .0000. Occupied recall .2053/.3043/.2779/.1222/.0485 respectively. Sparse FREE support beyond 40 m is extremely limited. Scene occupied recall range .1121-.3484; false-FREE range .0266-.0901. Near-range false-FREE (0-10 m) .1359, a significant limitation. Two-frame agreement: FREE recall .55884, false-FREE .02190; aligned carry .70761/.07394; unaligned carry .71724/.07815. Historical-only evidence not promoted to FREE.

Artifacts: results/v2/phase3_expanded_mini_diagnostic/{summary.json,per_frame_range_metrics.csv,frames/,reviews/}. Scripts: evaluate_phase3_actor_surface_evidence.py, export_phase3_candidate_interface.py, evaluate_phase3_expanded_mini.py. Expanded diagnostic is not a final generalization test because the added scenes contributed to prior depth calibration. Additional non-mini scenes needed for independent final evaluation; freeze thresholds before accessing them. Do not launch any new run estimated >=30 minutes without user approval. Keep original data and artifacts.

## 2026-12-14 — Independent trainval benchmark and Phase 3 closeout

User approved the full keyframe-only download (45,364,368,802 bytes in 11 archives), and explicitly authorized automatic evaluation after successful extraction/verification. Full trainval installed at [LOCAL_ARCHIVE]/datasets/nuscenes_trainval; mini preserved separately. Verified 850 trainval scenes, 34,149 keyframes per sensor channel, 150 official validation scenes (6,019 keyframes). Excluded all previously used mini scenes; four overlap official validation: 0103, 0553, 0796, 0916. Independent set: 146 scenes, 5,857 keyframes. Zero missing required keyframe files. No model retraining or threshold changes; candidate a8764db and SHA-256 provenance frozen. Extraction/verification took 1,352.7 s, evaluation loop and summary 1,254.2 s (~20.9 min), excluding initialization. Not a controlled real-time latency benchmark.

| Policy | FREE recall | False-FREE | Known FREE precision | OCC recall | False-OCC | Known OCC precision |
|---|---:|---:|---:|---:|---:|---:|
| Point | .61376 | .06691 | .90271 | .00526 | .00035 | .94365 |
| Surface >=1 (selected) | .61144 | .05656 | .91559 | .22354 | .00762 | .94738 |
| Surface >=3 | .61173 | .05765 | .91428 | .12624 | .00560 | .93987 |
| Repeated FREE + surface | .51609 | .02818 | .94335 | .22894 | .00849 | .94468 |
| Aligned carry | .64393 | .06896 | .90509 | .22209 | .00742 | .94756 |
| Unaligned carry | .65391 | .07180 | .90416 | .21958 | .00728 | .94778 |

Frame-macro means; undefined frame denominators omitted. Independent selected micro FREE recall .61267, false-FREE .04709, known FREE precision .91153, occupied recall .23096, false-OCC .00678, known OCC precision .97727. 93,712,000 observations: 1,464,864 reference FREE, 1,849,940 occupied, 90,397,196 UNKNOWN. 1,589,830/2,027,025 predicted occupied cells lie in reference UNKNOWN (78.43%); known-space precision is not global precision. Scene-macro bootstrap 2,000 resamples: FREE recall .61138 [.59046,.63282], false-FREE .05562 [.04853,.06264], OCC recall .22010 [.20342,.23717], false-OCC .00762 [.00657,.00892]. No IID cell inference. No claim of independence from foundation-model pretraining.

Range (0-10/10-20/20-40/40-60/60-80 m) FREE recall .82820/.61896/.23636/.05343/.00220; false-FREE .19471/.15378/.05384/.02009/.00466; OCC recall .15855/.32547/.27033/.14307/.06726. At 0-10 m, 2,153 supported frames and pooled 10,818/74,637 occupied cells falsely FREE (14.49%); at 60-80 m, only 29/14,224 FREE cells recovered. These are severe limitations. Low long-range false-FREE does not imply safety. Geographic FREE recall Boston Seaport .65563 vs Singapore Holland Village .36995; no causal attribution to scene characteristics.

Closeout audit checked every stored NPZ grid (5,857), state reconstruction, mask exclusivity, temporal subset and per-frame count reconciliation. Of 1,422,681 missed reference occupied cells, 1,405,515 lack occupied-surface evidence and 17,166 are conflict abstentions. This partitions errors, not causal attribution to depth vs detection vs semantics. Scene-0274 (construction, 99/183 near occupied cells falsely FREE), scene-0927 (76/5,749 occupied cells recovered), scene-1073 (night, 23.08% micro occupied recall, near overall micro) selected post hoc with minimum support. Worst eligible individual near-field frame scene-0563 sample 5bbb8e5b260a4a13870b0239bbd764b4: 25/25 near occupied cells falsely FREE. These are diagnostic selections, not representative random samples.

Visualization: 120 actual keyframes across three selected sequences, camera+YOLO, SegFormer, fixed-scale metric depth, candidate BEV, sparse reference and error panels; legend above video control overlay. Re-inferred state reproduced all 120 saved grids exactly (zero differing cells); independent video readback decoded 120/120 at 2 fps. File results/v2/phase3_closeout/phase3_final_measured_sequences.mp4. Visualization is illustrative only. Full evidence ZIP (106,355,718 bytes, CRC check passed) preserves original benchmark NPZ grids, per-scene CSVs, review images and metadata locally. Reportable summaries/manifest/provenance/audit and measured range figure copied to docs/V2/artifacts/phase3 and final_report/figures. Original downloaded archives, model weights, and local media are not backed up by Git; do not confuse repository checkpoint with full asset backup. No new tuning on the independent set. Phase 3 is a research interface, not safe physical occupancy. Carry forward to Phase 4 tracking with explicit uncertainty; improvements require development data and a new sealed test.

Scripts: prepare_phase3_trainval_keyframes.py, evaluate_phase3_independent_validation.py, run_phase3_after_verification.py, closeout_phase3_independent.py. Full Phase 3 report section: docs/V2/final_report/phase3.tex.

## 2026-12-14 - Conversation continuity and review handoff

The timed-out V2_Phase2_Part2 chat was partially recovered and reconciled against the live phase3-work repository. Phase 3 engineering closeout remains complete at 2b207dd; no additional training, tuning or Phase 4 coding was started during the documentation reconciliation. See user_requirements_and_continuity.md for recovered user requests, approval rules, dataset and visualization questions, and open technical-defense deliverables. The explicit next milestone is Phase 3 review/study (elevator pitch, 5-minute, 10-minute and full technical versions), then Phase 4 scope/design. The register is curated from retrievable conversation excerpts, not an exhaustive transcript; append any newly recovered user requests before proceeding.

## 2026-12-14 - Phase 3 supplemental occupied-evidence root-cause diagnostic

User approved one bounded development-only investigation before Phase 4. No new training or downloads; original 81 frames, scene-0655 and scene-0796. Frozen models; independent 146-scene/5,857-frame benchmark not accessed, changed or used for tuning. The initial invocation lacked the separate Ultralytics dependency path; reran using existing SegFormer and YOLO dependency caches without modifying the Phase 2 environment. Runtime 17.60 s after initialization (26.65 s process runtime). Reproduced all 81 saved selected state grids and reference occupied unions exactly; reconstructed unarbitrated surface masks also matched. Synthetic axis-aligned ray-cuboid hit/miss check passed. No rotated-cuboid synthetic test was performed in this supplement.

| Diagnostic arm (frame-macro occupied recall) | Recall | Hits / 37,850 reference cells |
|---|---:|---:|
| Frozen selected after arbitration | 20.76% | 10,985 |
| Same detections, before arbitration | 21.13% | 11,091 |
| Remove semantic gate only | 21.13% | 11,093 |
| Remove height gate only | 22.33% | 11,663 |
| Remove both gates | 22.33% | 11,665 |
| Privileged projected annotation boxes, normal gates | 26.90% | 14,102 |
| Privileged boxes, no gates | 29.11% | 15,047 |
| Predicted depth on same rays intersecting annotated cuboids, no gates | 29.06% | 15,030 |
| Oracle nearest ray-cuboid intersection, same rays, no gates | 6.36% | 2,513 |
| Camera-frustum LiDAR points inside annotated boxes | 6.82% | 2,626 |

Micro occupied recall for frozen state is 29.02%; pre-arbitration 29.30%; privileged boxes with normal gates 37.26%; same-ray learned depth 39.71%; ray-cuboid oracle 6.64%; sparse object-associated LiDAR 6.94%. Oracle ray intersections are privileged idealized cuboid front surfaces, not measured camera depth; they ignore occlusions, approximate object shape by boxes and use camera-time interpolated annotation geometry, whereas the historical reference uses sample-time annotation footprints transformed into camera ego coordinates. LiDAR is sparse and camera-frustum inclusion is not a visibility proof. The oracle branches are diagnostics, not deployable systems, not theoretical upper bounds, and do not imply depth accuracy is unimportant. Metric-depth errors can spread predicted surfaces into more footprint cells, artificially increasing this recall. Surface vs full footprint, temporal alignment, discretization and sparse sensing all affect the comparison. Do not sum ablation differences into causal error percentages.

810 reference actor observations with nonempty in-grid footprints; 802 met projected box eligibility, 373/802 matched class-compatible YOLO detection at IoU >= .5 using existing Hungarian association (46.51%). 545/810 had object-associated LiDAR points. This eligibility and association cohort differs from prior Gate 3B, which used its own actor population; do not directly compare rates. Examples: passenger cars 294/510 matched, adult pedestrians 15/50, trucks 8/36, traffic cones 0/101 (no compatible COCO class), trailers 0/16, motorcycles 0/9. Small class samples and repeated frames limit inference. Per-actor occupied overlap can include another object's detection, especially for unmatched classes; it is not object detection recall. Full details in per_actor.csv and per_frame.csv. Semantic-gate removal added 2 reference hits and 64 predicted cells, height-gate removal added 572 reference hits and 2,901 predicted cells; no recommendation to remove gates because precision/support tradeoffs and interactions remain. The supplemental diagnostic measures occupied evidence, not a complete causal analysis of near-field false-FREE.

Decision recommendation: leave Phase 3 frozen; retain occupied-surface semantics, do not fill object footprints or assume centroid accuracy. Phase 4 should explicitly measure detector coverage, localization/association quality and uncertainty; Phase 5 may model estimated physical extent separately. Phase 9 dense CARLA ground truth and separate visible-surface vs footprint metrics will be valuable. No additional broad dataset collection justified from these results alone; user decides whether to authorize further investigation. Results: results/v2/phase3_root_cause_dev/{summary.json,per_frame.csv,per_actor.csv}; archived copies in docs/V2/artifacts/phase3/root_cause_dev/. Reproduction: PYTHONPATH=[LOCAL_ARCHIVE]/.cache/drivescene-segformer-py:[LOCAL_ARCHIVE]/.cache/drivescene-yolo-py [LOCAL_ARCHIVE]/DriveScene/.venv-phase2/bin/python -u src/v2/diagnose_phase3_root_cause.py (requires new output directory; refuses overwrite).

## 2026-12-14 - Technical-review graphics export

User requested all inline technical-review illustrations and plots saved together for reuse. Direct export of inline chat graphics was unavailable, so the figures were recreated as 20 conceptual diagrams and 16 rounded-data plots, each as SVG and 200 dpi PNG, and five original measured benchmark images were copied unchanged. Original hashes verified; all raster figures decoded. Three preview contact sheets, a manifest with provenance/limitations, README and source script are included. The interactive position-to-grid figure is static at the default values. Output: results/v2/phase3_review_graphics/; Windows copy: [LOCAL_ARCHIVE]/Downloads/DriveScene_Phase3_Review_Graphics/. Generator: src/v2/export_phase3_review_graphics.py. The user did not request a PDF. No model changes or additional experiments. Original measured video remains in phase3_closeout. Large generated files are local rather than Git-tracked; the generator and this record are tracked.

## 2026-12-15 - Expanded visual evidence and representative video archive

User requested both conceptual diagrams and actual camera/model output imagery, not just five selected images. Verified existing 146-scene benchmark saved 438 review JPEGs (3 per scene), not 146 MP4s; full 5,857 grid outputs remain preserved independently. Copied 891 original visual files (626.44 MB, SHA256 verified in both folders) into review graphics folders 04-07, including 734 Phase 3 stills, 4 Phase 3 MP4s, 76 Phase 1/2 images, and 48 classical exploration images plus 29 classical MP4s. Folder 08 contains separate better/typical/poor/near-field failure videos with 39/40/40/40 frames at 2 fps. Scene-0104 newly rendered from frozen models, exact stored grid parity; selected post hoc by highest occupied recall among scenes with >=1000 reference occupied cells, >=100 near occupied cells, and <=5% near false-free. Other clips split and re-encoded from original closeout video, all decoded successfully. No tuning or changes to independent metrics. Selection details: docs/V2/artifacts/phase3/representative_visual_selection.json. User approved revised sparse-reference diagram with clear grid borders and legend; both archived PNG/SVG replaced with a vector redraw matching the approved layout, not the exact image-generation PNG (no direct file transfer from chat image environment). Preview regenerated. All other conceptual artwork unchanged; no exhaustive visual QA.

## 2026-12-15 - Technical study deferred by user

Phase 3 implementation, experimental evaluation, and visual evidence archive are complete as a research milestone. User explicitly stated that most Phase 3 technical material is not yet understood and elected to return to study at a later date. Do not treat completion of experiments as completion of learning or technical defense. Preserve the technical review, equations and conceptual illustrations, and revisit geometry/backprojection, ego coordinates and discretization, semantic/depth evidence fusion, surface versus full footprint, sparse reference and metrics, temporal compensation and failure analysis. Elevator pitch, 5-minute, 10-minute and full technical defense remain outstanding. User has not authorized Phase 4 implementation in this message.

## 2026-12-15 - Standalone Phase 3 visual technical study guide

User requested a PDF incorporating the saved technical diagrams and real measured evidence, written for readers unfamiliar with DriveScene. Include the complete twelve-phase roadmap (Phase 0 as a separate preparatory freeze), highlight Phase 3, and explain other phases only briefly. Produced a 29-page standalone guide with 42 archived figures: conceptual diagrams, quantitative plots and real measured good/typical/poor/near-field examples. Includes reading map, definitions, geometry and equations, experiments, independent protocol, root-cause analysis, failure caveats and technical study checklist. The revised vector sparse-reference diagram is embedded. Original footage remains in folder 08, not embedded in PDF. Verified all 29 PDF pages with PDFium, corrected a clipped title during QA, extracted searchable text, and verified matching Windows/repository PDF hashes. PDF: results/v2/phase3_review_graphics/09_technical_study_guide/DriveScene_V2_Phase3_Technical_Study_Guide.pdf; Windows Downloads mirror. Generator: src/v2/export_phase3_study_guide.py; manifest: docs/V2/artifacts/phase3/study_guide_manifest.json. PDF and images local, source and manifest tracked. Phase 1 and 2 standalone guides explicitly deferred, with additional conceptual artwork and evidence recovery as necessary. No new model evaluation or Phase 4 work.

## 2026-12-15 - Raw evidence preservation and visual review

Verified raw archive of 8,167 original files across three worktrees, classical investigation and nuScenes metadata (5,353,194,316 bytes); all 5,857 independent validation NPZ grids copied, plus original per-scene CSVs, evidence ZIP, available logs and model checkpoints. Added 298 exact source-value rows for Phase 3 plot provenance with JSON key/formula and unmodified summaries. Raw data retained, never replaced by rounded chart values. Original datasets remain in place; archive is local, not independent backup. See raw_evidence_retention_standard.md and artifacts/raw_evidence_20261215/.

## 2026-12-15 - Raw data re-audit and reader access

User asked to inspect raw evidence and storage per phase. Re-audited 7,541 surviving Phase 3 original files across active and audit worktrees: zero missing archive paths or size mismatches; initial archival hashes were verified at copy time, not rehashed in this re-audit. All 146 scene CSVs (210,852 records, 25 columns), all 5,857 selected grid NPZ files and diagnostic CSVs remain preserved. Recomputed headline free/occupied recall and false-free/false-occupied frame-macro and micro from raw selected CSV counts; agree with stored summary. Verified first selected grid counts against its CSV row. Reader copies in Windows Downloads/DriveScene_V2_Raw_Evidence/05_phase3_raw_data_inspection; combined CSVs retain original field values. Audit JSON: docs/V2/artifacts/raw_evidence_20261215/phase3_raw_data_reaudit.json. Full dense intermediate tensor preservation not established; do not claim otherwise. No new experiment.

## 2026-12-15 - Grid-to-metric and chart provenance proof

# Phase 3 numerical provenance verification

The user requested proof that measured charts were not fabricated. Two new independent verification scripts read existing saved data (no neural-network inference, no parameter changes). The grid verifier checks all 5,857 saved selected grids against their corresponding CSV counts, reconstructs conflict/state masks, sums 93,712,000 cell observations and recomputes all six frame-macro headline metrics. No mismatch; all 15 model/code/config/split file SHA256 hashes match the pre-run provenance. The chart verifier compares 92 displayed numerical inputs for figures 21-35 against original full-precision JSON sources (including the Phase 2 holdout depth errors used in figure 31). All 92 match to the displayed precision. Figure 36 is earlier Phase 1 context, not included in this chart audit; its recorded development and classical comparison values are retained separately.

Data flow: evaluate_phase3_independent_validation.py reads CAM_FRONT JPEGs, camera intrinsics/extrinsics and ego poses; invokes frozen depth, segmentation and YOLO models; computes current/temporal free and occupied evidence. build_phase3_sparse_occupancy_reference.py reads LIDAR_TOP point clouds, calibration, ego poses and camera-frustum-visible 3D annotations; builds sparse near-ground free support and annotation footprint occupied masks. export_phase3_candidate_interface.py supplies state conflict arbitration and exact metric denominators. evaluate_phase3_expanded_mini.py supplies detection, surface projection, and aggregation helpers. Independent evaluation writes 146 per-scene CSVs (210,852 records = 5,857 frames x 6 policies x 6 range categories) and 5,857 selected NPZ grids (7 arrays each); summary.json is calculated from the CSVs. Depth and semantic intermediate dense arrays are computed in memory but not saved per frame by this evaluator. Only the selected grid/evidence/reference masks are saved; comparison policies have numerical counts, not necessarily complete grids.

Critical distinction: export_phase3_review_graphics.py used manually transcribed rounded experimental values, not direct file reads. Verified against original source values today, but future measured plotting scripts must read original CSV/JSON directly and retain exact inputs and assertions. Do not silently overwrite archived approved figures or PDFs. The current audit verifies numerical consistency and frozen inputs, not a fresh sensor-to-inference rerun or independent verification of the physical truth of sparse references. Re-run frozen pipeline on selected raw frames if desired to test source-to-grid reproducibility separately. No new experiment performed.

Reports: phase3_grid_to_metric_proof.json, phase3_chart_value_verification.csv. Scripts: src/v2/verify_phase3_grid_to_metric.py and verify_phase3_review_chart_values.py. Copies in Windows Downloads/DriveScene_V2_Raw_Evidence/05_phase3_raw_data_inspection.

## 2026-12-15 - Phase 1-3 documentation closeout

# Phases 1-3 research and documentation closeout (2026-12-15)

User authorized Phase 2 PDF and asked to close Phases 1-3 unless explicitly reopened. Phase 2 PDF completed using the same template as Phases 1 and 3: 45 pages, all 52 numbered figures, 19 equation cards, 15 original measured images (86 distinct visual assets). Phase 1: 31 pages, 50 figures; Phase 3: 29 pages, 42 figures. Total 105 pages and 178 distinct embedded assets across the three guides. All 105 pages independently rendered and text extraction passed; both WSL and Windows copies hash-match. Phase 1 final corrected equation spacing rechecked visually. Phase 2 full contact sheet and selected full-size pages visually checked.

All 31 surviving original Phase 2 numerical files (including 11 CSVs) hash-match live source and both review mirrors. All 244 original CSV file entries in the shared raw evidence archive hash-match the original snapshot inventory. Phase 2 review plot inputs (376 entries), source data and formulas preserved. This verifies surviving files in scope; it does not assert recovery of missing historical data. No inference/training/tuning performed.

Closeout disposition: Phases 1-3 are closed as research development and documentation milestones, not as production or safety-qualified perception. Phase 1 unresolved structured lane topology/ego lane assignment and missing historical SegFormer weights/evaluation data; recovered weights separate. Phase 2 long-range errors and regression in 40-60 m holdout range; complete historical per-pixel holdout residuals not established as saved. Phase 3 occupied recall and false-FREE limitations; full dense intermediate outputs per frame not retained. Targeted frozen replays may be useful later with approval, never silently replacing original results or tuning consumed holdout data. Independent off-device backup still needed. Technical study and interview defense can occur after closeout. No Phase 4 work authorized by this closeout.

Publication reminder: consider 12 short modular V2 videos, individual thumbnails/titles, a playlist and optional V1 split; brainstorming only, no video edits authorized. See publication_ideas.md.

PDFs are saved inside each phase's existing Windows Downloads review graphics folder in its technical_study_guide subfolder. See phase1_2_3_document_closeout_qa.json for exact paths/hashes.
