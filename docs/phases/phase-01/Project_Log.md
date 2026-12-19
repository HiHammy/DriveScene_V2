# Historical project log (public path-normalized copy)

The log preserves original milestone statements, including then-pending PDFs. The phase README records current publication status.

# DriveScene V2 Project Log

## 2026-08-10 — V2 Initialization

### V1 Freeze

Completed the transition from DriveScene V1 to V2.

V1 was frozen on the `main` branch and tagged:

```text
v1.0-final

```

Phase 0 — Freeze V1
Phase 1 — Lane/road perception
Phase 2 — Calibration and metric geometry
Phase 3 — Occupancy/free space
Phase 4 — Custom temporal tracking
Phase 5 — Persistent world model
Phase 6 — Motion-state estimation
Phase 7 — Trajectory prediction
Phase 8 — Uncertainty and path conflict
Phase 9 — CARLA validation
Phase 10 — Personal generalization
Phase 11 — Ablations/failure database
Phase 12 — Final report, demo, and defense

## 2026-08-11 — Phase 1 Start

Started V2 lane/road perception work.

Initial investigation found that V1 collapsed BDD100K structured lane annotations into one semantic `lane` class.

The existing 200-image sample contains:

- 193 images with lane annotations
- 1,625 individual lane objects
- lane category, direction, style, and polyline information

### Next Step

Inventory the full BDD100K data available locally before selecting the V2 lane model or dataset size.

## 2026-08-11 — Full BDD100K Lane Inventory

Verified the full locally available BDD100K validation source.

```text
Images: 10000
Labels: 10000
Matched image/label pairs: 10000
Images without labels: 0
Labels without images: 0

Images containing lanes: 9526
Total lane objects: 75730

35452  lane/single white
15821  lane/road curb
15342  lane/crosswalk
5426   lane/double yellow
2817   lane/single yellow
831    lane/double white
40     lane/single other
1      lane/double other

Direction:
56462 parallel
19268 vertical

Style:
42801 solid
32929 dashed

## 2026-08-11 — Frozen V1 Baseline on New V2 Development Set

Evaluated the unchanged V1 DeepLabV3-MobileNetV3 checkpoint on the new 1,000-image V2 development split.

The development set contains no images from the original 200-image V1 segmentation sample.

Results:

```text
Pixel accuracy:       0.8935
Mean IoU:             0.4770
Foreground mean IoU:  0.3298

Background IoU:       0.9186
Drivable IoU:         0.5493
Alternative IoU:      0.3014
Lane IoU:             0.1387

cat >> docs/V2/project_log.md <<'MD'

## 2026-08-11 — DeepLabV3 Data-Scale Experiment Complete

### Objective

Test whether the weak V1 lane-segmentation result was primarily caused by the very small V1 training set.

The experiment intentionally preserved the V1 segmentation formulation while substantially increasing training data.

### Controlled Setup

Model:
- DeepLabV3 with pretrained MobileNetV3-Large backbone

Target classes:
- background
- main drivable area
- alternative drivable area
- lane / road boundary

Configuration:
- Image size: 288 x 512
- Batch size: 8
- Loss: class-weighted cross entropy + foreground Dice
- Training strategy: 8 frozen-backbone classifier-head epochs followed by 20 full-network fine-tuning epochs
- Training set: 8,000 BDD100K images
- Development set: 1,000 BDD100K images
- Holdout set: 1,000 images remains untouched
- Device: Apple MPS

The main experimental change relative to V1 was dataset scale. The model architecture, four-class semantic target, image resolution, and general training strategy were intentionally kept close to V1.

### Runtime Engineering Finding

Initial development-set evaluation was unexpectedly slow on Apple MPS.

Profiling showed that the metric path using `torch.bincount()` on MPS was dramatically slower than CPU execution for the small confusion-matrix calculation.

Metric computation was therefore moved to CPU while model inference remained on MPS.

After the change:
- 1,000-image development evaluation: approximately 0.46-0.51 minutes
- Frozen-backbone training epoch: approximately 3.8 minutes
- Full fine-tuning epoch: approximately 8.4-8.9 minutes

Total completed training runtime:
- 213.80 minutes (~3.56 hours)

### Final Development Results

Best saved checkpoint occurred at global epoch 28.

| Metric | Result |
|---|---:|
| Pixel accuracy | 0.9309 |
| Overall mIoU | 0.6041 |
| Foreground mIoU | 0.4904 |
| Background IoU | 0.945 |
| Drivable IoU | 0.709 |
| Alternative-area IoU | 0.550 |
| Lane IoU | 0.212 |

Saved model:

`models/v2/deeplabv3_data_scale_best.pt`

Training history:

`results/v2/deeplabv3_data_scale_history.csv`

### Comparison With Controlled V1 Baseline

The frozen V1 DeepLabV3 checkpoint was previously evaluated on the new 1,000-image V2 development set:

- V1 lane IoU: 0.1387
- 8,000-image retrained DeepLabV3 lane IoU: 0.212

Increasing the training set from approximately 160 images to 8,000 images therefore produced a clear improvement in lane segmentation.

However, lane performance remained substantially weaker than broad-region segmentation:

- Drivable IoU: 0.709
- Lane IoU: 0.212

### Engineering Interpretation

The experiment demonstrates that V1 was data-limited, but data scarcity was not the only important bottleneck.

DeepLabV3 improved substantially with additional data, particularly for broad road regions, but the lane class plateaued near 0.21 IoU despite:
- 8,000 training images
- full-network fine-tuning
- repeated learning-rate reductions
- completion of the full 28-epoch schedule

The remaining weakness is consistent with a representation mismatch: thin, sparse, structured lane markings are being reduced to one generic semantic pixel class.

Further attempts to rescue this exact DeepLabV3 lane formulation are not currently justified.

### Decision

Treat this experiment as the completed V2 data-scale baseline.

Do not continue tuning DeepLabV3 solely by adding more epochs.

The next Phase 1 work should investigate dedicated lane-structure models that predict explicit lane geometry rather than only a generic lane-pixel mask.

First candidate for feasibility/adaptation review:

- Ultra-Fast Lane Detection V2 (UFLD V2)

The immediate next step is to understand how BDD100K lane polylines can be mapped into the representation expected by UFLD V2 before writing the training integration.

The 1,000-image V2 holdout set remains sealed and should not be used for model-selection decisions.


cat >> docs/V2/project_log.md <<'MD'

## 2026-08-13 — UFLD V2 Feasibility and BDD100K Lane-Representation Audit

### Motivation

The completed DeepLabV3 data-scale experiment improved lane IoU from the controlled V1 baseline of 0.1387 to 0.212, but lane performance remained substantially weaker than broad drivable-area segmentation.

The next Phase 1 investigation therefore moved from generic semantic lane segmentation toward a dedicated structured lane detector.

The first candidate investigated was:

- Ultra-Fast Lane Detection V2 (UFLD V2)

No UFLD model training was performed during this work. This stage focused entirely on understanding the model representation and determining whether BDD100K annotations can be adapted correctly.

### UFLD Repository Inspection

The official UFLD V2 repository was cloned locally under:

`third_party/ultra-fast-lane-detection-v2`

The original implementation contains several NVIDIA-specific dependencies and assumptions, including:

- NVIDIA DALI data loading
- hard-coded `.cuda()` calls
- NCCL/distributed CUDA setup
- a custom CUDA interpolation extension
- TensorRT/CUDA deployment utilities

The core neural-network architecture itself is PyTorch and should be adaptable to Apple MPS.

Current plan:

- leave the third-party repository largely unchanged
- reuse/adapt the useful UFLD model components
- build a DriveScene-native BDD100K dataset/target pipeline
- use standard PyTorch DataLoader
- use device-agnostic PyTorch (`mps`, `cuda`, or CPU)
- avoid depending on NVIDIA DALI or the custom CUDA interpolation extension

A CUDA machine remains an option for later full-scale training if MPS performance becomes limiting.

### UFLD Target Representation

Inspection of the CULane UFLD V2 configuration showed:

- default lane slots: 4
- row anchors: 72
- column anchors: 81
- row-position classification cells: 200
- column-position classification cells: 100
- CULane training input: 1600 x 320

UFLD does not learn a dense lane-pixel mask like DeepLabV3.

Instead, each lane is represented by sampled coordinates at predefined anchors.

Conceptually:

- row anchor: given a fixed image y-coordinate, predict the lane x-coordinate
- column anchor: given a fixed image x-coordinate, predict the lane y-coordinate

This representation preserves explicit lane geometry instead of converting lane annotations into thick semantic masks.

### BDD100K Polyline Format Confirmed

The BDD100K labels used by DriveScene store lane geometry directly as polyline vertices in the form:

`[x, y, point_type]`

Example conceptual structure:

`[[x1, y1, "L"], [x2, y2, "L"], ...]`

This differs from an initially assumed nested `poly2d` dictionary representation and required correction of the inspection parser.

### Ground-Truth Inspection

A visualization tool was created:

`src/v2/inspect_bdd_lane_slots.py`

The script overlays BDD100K ground-truth lane polylines on original images.

Initial lane candidates were defined as:

- category begins with `lane/`
- direction is `parallel`
- crosswalk annotations are excluded

The inspection showed:

- simple scenes can contain only two relevant road boundaries
- highway scenes frequently contain multiple lane markings
- dense city scenes can contain many lane-related annotations
- BDD often annotates both sides of a painted marking, producing near-duplicate polylines
- curbs and other road boundaries are also present
- some frames legitimately contain no BDD lane annotations

The visualized lines at this stage were ground truth, not model predictions.

### Initial Four-Slot Experiment

A preliminary UFLD-style slot visualizer was created:

`src/v2/visualize_ufld_slots.py`

The first experiment attempted to:

1. keep parallel non-crosswalk lane annotations
2. merge nearby duplicate boundaries
3. determine lane position near the lower image
4. select two boundaries left of image center and two right
5. assign:
   - slot 0 = left outer
   - slot 1 = left inner
   - slot 2 = right inner
   - slot 3 = right outer

This worked reasonably well on simple highway scenes but failed in several complex city/intersection scenes.

A second geometric filtering attempt rejected lanes based on orientation and vertical span. This became too aggressive and removed legitimate BDD lane geometry.

Decision:

Do not use arbitrary orientation thresholds as the final lane-selection rule.

### Row/Column Anchor Conversion

A separate visualization tool was created:

`src/v2/visualize_ufld_anchor_targets.py`

Instead of prematurely solving the four-slot problem, this script tested whether raw BDD100K ground-truth polylines could be converted into UFLD-style anchor coordinates.

For the feasibility preview, CULane-style normalized anchor locations were used:

- 72 row anchors spanning approximately 0.42 to 1.0 of image height
- 81 column anchors spanning 0.0 to 1.0 of image width

For each BDD polyline:

- intersections with row anchors were interpolated as x-coordinates
- intersections with column anchors were interpolated as y-coordinates

Visual inspection confirmed that the sampled anchor points follow the BDD100K ground-truth lane geometry well.

The hybrid representation was particularly useful for geometry that produced relatively few row-anchor intersections but many column-anchor intersections.

This establishes that BDD100K polylines are technically compatible with the core row/column anchor representation used by UFLD V2.

These anchor settings are currently a feasibility configuration borrowed from CULane and are not yet finalized as the optimal BDD100K configuration.

### Four-Slot Compatibility Audit

Before implementing a full UFLD training pipeline, the number of candidate BDD lane polylines was audited across the 8,000-image training set plus 1,000-image development set.

The 1,000-image holdout set remained untouched.

Raw parallel, non-crosswalk candidate results:

- images audited: 9,000
- images with more than 4 candidate polylines: 5,178
- percentage with more than 4: 57.53%
- maximum raw candidate count in one image: 29

This demonstrated that raw BDD100K annotations do not naturally fit UFLD's default four-lane output assumption.

### Duplicate-Boundary Group Audit

A duplicate-boundary grouping audit was then created:

`src/v2/audit_ufld_boundary_groups.py`

The provisional grouping method compares candidate polylines at several common image rows and groups annotations whose average horizontal separation is less than 45 pixels.

This heuristic is exploratory and is not yet considered final ground-truth preprocessing.

Results after grouping:

- images audited: 9,000
- raw images with >4 candidates: 5,178 (57.53%)
- images with >4 grouped boundaries: 3,790 (42.11%)
- maximum grouped-boundary count: 25

Merged-boundary distribution:

- 0 boundaries: 560 images (6.22%)
- 1 boundary: 833 (9.26%)
- 2 boundaries: 1,234 (13.71%)
- 3 boundaries: 1,262 (14.02%)
- 4 boundaries: 1,321 (14.68%)
- 5 boundaries: 1,091 (12.12%)
- 6 boundaries: 852 (9.47%)
- 7 boundaries: 616 (6.84%)
- 8 boundaries: 403 (4.48%)
- larger counts occur progressively less often, with a maximum of 25

A worst-case raw example containing 29 candidate annotations was also visualized.

Inspection showed that many annotations are near-duplicate representations of painted markings or road boundaries, but the scene still contains considerably more structured road geometry than a fixed four-slot representation can preserve.

### Current Interpretation

The investigation produced two separate conclusions.

First, UFLD's row/column anchor representation is a viable and substantially more appropriate representation of BDD100K lane geometry than the dense semantic lane mask used by DeepLabV3.

Second, UFLD V2's standard fixed four-lane formulation is not a natural match for the full BDD100K lane-annotation problem.

Even after provisional duplicate grouping, 42.11% of train+dev images retain more than four candidate boundary groups.

Therefore, the full BDD lane problem should not simply be forced into four slots without a clearly defined task restriction.

### Current Decision

Do not begin full UFLD training yet.

UFLD remains a useful candidate as a structured baseline, potentially for a deliberately ego-centric task such as predicting the four most relevant nearby lane boundaries.

However, the main V2 lane representation should also investigate a detector capable of handling a variable number of explicit lane instances.

The next architecture feasibility study should inspect CLRNet and/or CLRerNet, specifically:

- how lane instances are represented
- whether the number of predicted lanes is flexible
- how ground-truth polylines are assigned to predictions
- whether BDD100K polylines can be used without discarding substantial geometry
- compatibility with DriveScene's eventual lane-instance, ego-lane, temporal, and 3D scene-state requirements

No UFLD weights have been trained or modified at this point.

The V2 holdout set remains sealed.


cat >> docs/V2/project_log.md <<'MD'

## 2026-08-14 — CLRerNet Feasibility Study and Phase 1 Direction

### CLRerNet Investigation

CLRerNet was investigated as a structured lane-detection alternative after the UFLD V2 study showed that BDD100K does not naturally fit a fixed four-lane-slot representation.

The official CLRerNet implementation was cloned under:

`third_party/CLRerNet`

Source-code inspection showed:

- CLRerNet uses 192 candidate lane priors in its standard configuration.
- The main detector is not fundamentally restricted to four semantic lane slots.
- Ground-truth lane instances are stored in a padded tensor and nonexistent rows are removed before matching.
- The remaining real lane instances are dynamically matched against model priors.
- Images containing zero lanes are explicitly supported.
- The CULane-specific auxiliary segmentation branch is optional and can be disabled by setting its segmentation loss weight to zero.
- CULane-specific settings such as `max_lanes=4` and `nms_topk=4` can therefore be treated separately from the core lane-instance detector.

### CLRerNet Lane Representation

Each lane is represented approximately by:

- lane / non-lane classification
- starting y
- starting x
- angle
- length
- x coordinates sampled at 72 fixed image rows

Therefore, CLRerNet assumes a lane can largely be represented as:

`x = f(y)`

This is substantially different from the dense lane masks used by DeepLabV3.

### BDD100K Geometry Compatibility Audit

A DriveScene audit script was created:

`src/v2/audit_clrernet_bdd_geometry.py`

The audit examined the 8,000-image train split plus the 1,000-image development split. The 1,000-image holdout set remained untouched.

Results:

- images audited: 9,000
- candidate parallel non-crosswalk lane polylines: 50,539
- directly compatible: 14,306 (28.31%)
- compatible after reversing point order: 33,454 (66.19%)
- non-monotonic: 2,100 (4.16%)
- duplicate-y: 679 (1.34%)
- total CLRerNet-compatible after optional reversal: 47,760 / 50,539 (94.50%)

At the image level:

- images containing candidate lanes: 8,440
- all lanes compatible: 6,469 (76.65%)
- at least one incompatible lane: 1,971 (23.35%)

### Compatibility by BDD Category

The remaining incompatibility was strongly concentrated in road-curb annotations.

Results:

- single white: 1.86% incompatible
- double yellow: 1.63%
- single yellow: 1.67%
- double white: 1.96%
- road curb: 14.94%

Approximately 98% of painted white/yellow lane-marking polylines are compatible with CLRerNet's row-sampled representation.

Current interpretation:

CLRerNet appears well suited to painted lane markings but is less appropriate as a universal representation for curbs and arbitrary road boundaries.

Road curbs should therefore remain available for the broader road-boundary / scene-geometry portion of V2 rather than being forced into the CLRerNet lane detector.

### CLRerNet Target Preview

A target visualization script was created:

`src/v2/visualize_clrernet_targets.py`

The preview converts BDD painted-lane polylines into a CLRerNet-style 72-row representation and overlays the reconstructed target on the original ground truth.

In the inspected examples:

- painted lanes examined: 28
- successfully encoded: 25
- skipped: 3

Most reconstructed targets visually followed their BDD ground-truth polylines well.

However, at least one example (`bb9071ac-9f4af9b1`) produced an obviously poor green reconstructed curve.

This establishes an important distinction:

Successful numerical encoding does not guarantee high-quality geometric reconstruction.

Before full CLRerNet training, this specific failure should be traced to determine whether it comes from the visualization/conversion implementation or from a genuine limitation of CLRerNet's row-sampled representation.

A large reconstruction-error audit should not be performed until that distinction is resolved.

### Phase 1 Direction

The CLRerNet work does not replace the original V2 Phase 1 segmentation objective.

The controlled semantic-segmentation results remain:

- frozen V1 DeepLabV3 lane IoU: approximately 0.139
- 8k-data DeepLabV3 lane IoU: approximately 0.212
- 8k-data DeepLabV3 foreground mIoU: approximately 0.490

The larger dataset substantially improved the DeepLab baseline, but lane segmentation remains weak.

Phase 1 will therefore proceed along two complementary tracks:

1. **Stronger semantic segmentation**
   - keep the same 8k train / 1k dev split
   - keep the same four-class formulation
   - keep the same initial resolution for controlled comparison
   - evaluate a substantially stronger pretrained segmentation architecture
   - SegFormer-B2 is the next planned major experiment
   - primary comparison metrics remain lane IoU and foreground mIoU

2. **Structured lane detection**
   - continue CLRerNet investigation
   - debug the identified bad target reconstruction
   - build a BDD-to-CLRerNet adapter if the representation remains viable
   - evaluate explicit lane-instance geometry separately from semantic IoU

Longer-term V2 road perception is expected to combine:

- semantic drivable-area / road evidence
- explicit lane-instance geometry
- ego-lane and adjacent-lane reasoning
- road boundaries
- later metric / BEV / 3D scene geometry

The immediate next major implementation step is the controlled SegFormer-B2 semantic-segmentation experiment while preserving CLRerNet as the structured-lane track.

## 2026-08-14 — SegFormer-B2 Setup and MPS Feasibility

A stronger semantic-segmentation architecture was introduced for the next
controlled Phase 1 experiment:

- SegFormer-B2
- pretrained checkpoint: nvidia/segformer-b2-finetuned-ade-512-512
- Transformers version: 4.49.0
- DriveScene classes: background, drivable, alternative, lane
- input resolution retained at 288 x 512 for controlled comparison
- same V2 8k train / 1k dev split
- same four-class masks
- same weighted cross-entropy + foreground Dice formulation
- same IoU evaluation metrics

The pretrained 150-class ADE20K classifier was replaced with a new
four-class DriveScene segmentation classifier.

SegFormer-B2 inference and training were verified on Apple MPS.

A PyTorch MPS backward limitation was observed:

- physical batch size 1: training succeeds
- physical batch size 2 or greater: backward fails with a tensor/view
  stride RuntimeError
- the failure also occurs with a minimal raw SegFormer loss, indicating
  that the issue is not caused by DriveScene's cross-entropy, Dice loss,
  or metric implementation

Full-backbone fine-tuning was successfully smoke-tested at batch size 1,
including forward pass, loss, backward propagation through all approximately
27.35M parameters, optimizer update, development evaluation, and checkpoint
saving.

Smoke-test IoU values are not treated as experimental results because only
a handful of samples were used.

Current plan:

- use Mac/MPS for development and smoke testing
- use CUDA hardware for the full SegFormer-B2 experiment if practical,
  because the MPS batch-size limitation makes sustained training inefficient


## 2026-08-15 — SegFormer-B2 Full 8k Semantic-Segmentation Experiment

The V2 semantic-segmentation track was scaled to the complete internal
BDD100K training split after successful 256-image and 1,000-image
feasibility experiments.

### Configuration

- Architecture: SegFormer-B2
- Pretrained checkpoint: `nvidia/segformer-b2-finetuned-ade-512-512`
- Training images: 8,000
- Development images: 1,000
- Input resolution: 288x512
- Classes:
  - 0: background
  - 1: drivable
  - 2: alternative
  - 3: lane
- Lane target width: 6 pixels
- Physical batch size: 1 due to the observed PyTorch MPS backward limitation
  at batch sizes >=2
- Loss: weighted cross entropy + foreground Dice
- Stage 1: 4 decode-head-only epochs at LR=1e-3
- Stage 2: 8 full-finetuning epochs at LR=1e-4, later reduced to 5e-5
- Device: Apple MPS

Training used compact 20/40/60/80/100% progress reporting and saved
separate checkpoints for the best foreground mean IoU and best lane IoU.

### Best Foreground Checkpoint

The best foreground mean IoU occurred at global epoch 11:

- Pixel accuracy: 0.9508
- Overall mIoU: 0.6895
- Foreground mIoU: 0.5995
- Background IoU: 0.959
- Drivable IoU: 0.779
- Alternative IoU: 0.672
- Lane IoU: 0.348
- Development loss: 0.8601

Checkpoint:

`models/v2/segformer_b2_8k_best.pt`

### Best Lane Checkpoint

The highest lane IoU occurred at global epoch 12:

- Pixel accuracy: 0.9513
- Overall mIoU: 0.6887
- Foreground mIoU: 0.5981
- Background IoU: 0.9606
- Drivable IoU: 0.7733
- Alternative IoU: 0.6686
- Lane IoU: 0.3524

Checkpoint:

`models/v2/segformer_b2_8k_best_lane.pt`

The best-lane checkpoint was independently re-evaluated over all 1,000
development images and reproduced the epoch-12 metrics above.

### Data-Scale Progression

SegFormer-B2 showed consistent improvement as training data increased:

- 256-image training experiment:
  - lane IoU = 0.266
  - foreground mIoU = 0.4950
- 1,000-image training experiment:
  - maximum lane IoU = approximately 0.304
  - best foreground mIoU = 0.5482
- 8,000-image training experiment:
  - maximum lane IoU = 0.3524
  - best foreground mIoU = 0.5995

For comparison, the earlier 8,000-image DeepLabV3 data-scale experiment
achieved:

- lane IoU = 0.212
- foreground mIoU = 0.4904

Therefore, at the same 8,000-image training scale, SegFormer-B2 improved
lane IoU from 0.212 to 0.3524, an absolute increase of 0.1404 and an
approximately 66% relative increase.

Foreground mean IoU improved from 0.4904 to 0.5995.

### Runtime

Total SegFormer-B2 8k training time:

- 441.06 minutes
- approximately 7.35 hours

The full run completed substantially faster than the earlier conservative
runtime estimate based on smaller experiments.

### Qualitative Evaluation

The best-lane checkpoint was evaluated over the complete 1,000-image
development set.

The evaluator saved:

- aggregate evaluation metrics
- per-image lane IoU
- four worst lane-IoU examples
- four middle examples
- four best examples
- original image / ground truth / prediction / semantic overlay /
  lane-overlap visualizations

Outputs:

`results/v2/segformer_b2_8k_full_dev/summary.csv`

`results/v2/segformer_b2_8k_full_dev/per_image_lane_iou.csv`

`results/v2/segformer_b2_8k_full_dev/visualizations/`

### Conclusion

The SegFormer-B2 experiment successfully addressed the weak semantic
lane performance observed in the V1 DeepLabV3 baseline.

Scaling from 256 to 1,000 to 8,000 training images produced continued
improvement, with the final 8k experiment reaching a lane IoU of 0.3524
and foreground mIoU of 0.5995.

Performance was beginning to plateau near the end of full fine-tuning:
foreground mIoU peaked at epoch 11, while lane IoU increased only slightly
from 0.348 at epoch 11 to 0.352 at epoch 12.

No additional SegFormer training is currently planned. SegFormer-B2 is
adopted as the stronger V2 semantic road/lane baseline, and Phase 1 work
moves to structured lane-instance and lane-geometry perception.

### Status and Future Revisit

Status: complete for the current V2 Phase 1 semantic-segmentation milestone.

SegFormer-B2 is the current selected semantic road/lane baseline. No further
SegFormer training or hyperparameter tuning is planned before moving to the
structured lane-perception portion of Phase 1.

This experiment may be revisited later if downstream lane geometry, ego-lane
assignment, BEV construction, or temporal scene modeling reveals that semantic
segmentation accuracy is a limiting factor.

Potential future investigations include:

- higher input resolution, particularly for thin lane markings
- lane-specific loss or boundary-aware loss formulations
- alternative SegFormer model sizes
- additional semantic-segmentation architectures such as Mask2Former
- targeted augmentation or hard-example training for night, intersections,
  occlusion, snow, and other observed failure conditions
- evaluation using lane-specific tolerant/geometric metrics in addition to
  exact pixel IoU

The current results should therefore be treated as the frozen V2 semantic
baseline rather than the final possible performance ceiling.

Authoritative artifacts:

- Training history:
  `results/v2/segformer_b2_8k_history.csv`
- Full console log:
  `results/v2/segformer_b2_8k_console.log`
- Best foreground checkpoint:
  `models/v2/segformer_b2_8k_best.pt`
- Best lane checkpoint:
  `models/v2/segformer_b2_8k_best_lane.pt`
- Final full-dev summary:
  `results/v2/segformer_b2_8k_full_dev/summary.csv`
- Per-image lane IoU:
  `results/v2/segformer_b2_8k_full_dev/per_image_lane_iou.csv`
- Qualitative visualizations:
  `results/v2/segformer_b2_8k_full_dev/visualizations/`

  ### Reproducibility Locations

Primary V2 lane split manifest:

`data/manifests/v2/bdd100k_lane_split.csv`

BDD100K source images:

`data/bdd100k_source/images/100k/val/`

Dataset / mask implementation:

`src/v2/lane_segmentation_dataset.py`

SegFormer training script:

`src/v2/train_segformer_b2.py`

SegFormer full-development evaluator:

`src/v2/evaluate_segformer_b2.py`

The BDD100K source `val` split is intentionally repurposed internally into
the V2 train/dev/holdout split defined by the manifest above. The manifest,
not the original BDD split designation, is authoritative for V2 experiments.

The holdout split remains sealed and was not used for the SegFormer
development results documented here.

2026-08-15 — CLRerNet BDD Target Adapter and Training Feasibility

Objective

Evaluate whether CLRerNet can serve as DriveScene V2's structured lane detector on BDD100K, and determine whether the existing BDD lane annotations can be converted into CLRerNet-compatible training targets without corrupting lane geometry.

BDD → CLRerNet Target Investigation

CLRerNet represents each lane using fixed row anchors and sampled x-coordinates. Its official preprocessing uses cubic spline interpolation through the source lane points.

During target visualization, one BDD sample (bb9071ac-9f4af9b1) produced an obviously malformed reconstructed lane with a large hook that was not present in the original annotation.

A targeted diagnostic showed:

The malformed white lanes did not contain out-of-image samples in the middle of the sampled lane.

Therefore, the failure was not caused by CLRerNet's outside/inside x-value partition changing row correspondence.

The two problematic white lanes contained four BDD points each and therefore used cubic interpolation.

The two yellow lanes contained only two points and reduced to linear interpolation.

A direct cubic-vs-linear comparison measured:

White lane 1: maximum cubic-vs-linear x deviation = 82.43 px, mean = 18.38 px

White lane 2: maximum deviation = 60.36 px, mean = 13.41 px

Both two-point yellow lanes: 0 px deviation

Visual inspection confirmed that the cubic spline introduced large artificial curvature, while piecewise-linear interpolation remained close to the original BDD polyline.

DriveScene Linear CLRerNet Adapter

DriveScene now uses a project-owned BDD → CLRerNet sampling adapter rather than modifying the third-party CLRerNet repository.

The adapter:

preserves CLRerNet's fixed 72-row target representation;

uses piecewise-linear interpolation inside the annotated BDD lane domain;

retains CLRerNet's original straight-line extrapolation below the bottom annotated point;

excludes crosswalks and road curbs from the painted-lane target set;

requires strictly monotonic lane-point ordering in y;

leaves third_party/CLRerNet unchanged.

This is an intentional dataset adaptation motivated by verified geometric distortion from cubic interpolation on sparse BDD polylines.

Linear Adapter Validation

The adapter was validated on 101 images from the internal BDD training split, including the known failure case.

Results:

Images examined: 101

Images with painted lanes: 80

Painted lanes examined: 437

Successfully encoded: 409

Skipped for non-monotonic y: 15

Skipped for <=1 valid in-image sample: 13

Outside-after-inside row-ordering violations: 0

Representative target previews were visually inspected. The linear targets followed the original BDD annotations without the large spline hooks seen with CLRerNet's cubic interpolation.

Conclusion: the DriveScene linear target adapter is sufficiently validated for training integration. No additional large preprocessing audit is required unless downstream training/evaluation reveals another target-quality issue.

CLRerNet Training Integration

A DriveScene packing transform was created to produce CLRerNet's expected training target tensor while using the validated linear sampler.

A one-image training smoke test was constructed to prove the complete training path:

BDD image → DriveScene linear lane adapter → CLRerNet target tensor → forward loss → backward pass → optimizer step

Smoke-test sample:
bb9071ac-9f4af9b1

Input/target details:

Raw painted-lane candidates: 4

Non-monotonic lanes skipped: 0

Encoded CLRerNet lanes: 3

Input tensor: (3, 320, 800)

Lane target tensor: (32, 78)

Trainable parameters: 15,826,014

The optional CLRerNet auxiliary segmentation loss was disabled for this smoke test by setting its configured loss weight to zero. The structured lane classification, regression, and LaneIoU losses remained active.

CPU Smoke-Test Result

The complete training step succeeded on CPU.

Losses:

Total loss: 32.854996

Classification loss: 5.534173

Regression loss (loss_reg_xytl): 20.494495

LaneIoU loss: 6.826328

Runtime:

Forward: 0.60 s

Backward + optimizer: 0.52 s

Total model step: 1.12 s

Gradient check:

Parameters with finite gradients: 167

Non-finite gradient failure: none

Result: end-to-end CLRerNet training on DriveScene BDD targets is functionally proven.

Mac / MPS Feasibility

CLRerNet was tested in a separate isolated environment so the existing DriveScene environment remained untouched.

Core CLRerNet/OpenMMLab environment:

Python 3.9.6

PyTorch 2.1.0

torchvision 0.16.0

NumPy 1.26.4

OpenCV 4.10.0

MMEngine 0.10.5

MMCV 2.1.0

MMDetection 3.3.0

MMCV 2.1.0 was successfully built from source on Apple Silicon, including compiled MMCV ops.

CLRerNet's upstream custom NMS extension is CUDA-only (CUDAExtension, nms_kernel.cu). Inspection showed that this NMS is used in test-time prediction/post-processing rather than the training loss path. A DriveScene compatibility shim was therefore used only to allow non-CUDA training imports; it raises an error if the CUDA-only NMS function is actually called.

Native MPS

CLRerNet forward loss computation succeeded on MPS, but backward failed because PyTorch 2.1.0 does not implement:

aten::grid_sampler_2d_backward

for the MPS backend.

MPS with CPU Fallback

With:

PYTORCH_ENABLE_MPS_FALLBACK=1

the full MPS smoke test completed successfully, but unsupported operations fell back to CPU.

Runtime:

Forward: 1.01 s

Backward + optimizer: 6.65 s

Total model step: 7.68 s

This was substantially slower than the 1.12 s CPU-only smoke test.

Decision

The Mac remains suitable for:

BDD target generation and inspection;

preprocessing/debugging;

CLRerNet CPU smoke tests;

development of DriveScene integration code.

However, native MPS is not a practical CLRerNet training backend in the pinned upstream environment, and MPS+CPU fallback is inefficient.

Full CLRerNet training should therefore move to the NVIDIA RTX 2080 Super / CUDA machine.

The next step is to reproduce the validated DriveScene CLRerNet environment and adapter on CUDA hardware, run a small CUDA training experiment, verify loss behavior and throughput, and only then launch the full structured-lane training experiment.

Reproducibility Locations

Project-owned DriveScene files:

src/v2/clrernet_bdd_adapter.py

src/v2/validate_clrernet_bdd_adapter.py

src/v2/compare_clrernet_cubic_linear.py

src/v2/diagnose_clrernet_target.py

src/v2/clrernet_bdd_linear_pack.py

src/v2/smoke_test_clrernet_bdd.py

src/v2/nms.py

Validation outputs:

results/v2/clrernet_linear_adapter_validation/

results/v2/clrernet_target_preview/

Third-party reference:

third_party/CLRerNet/

pinned upstream commit: dae038f67da57e292e5293a68c9c1c2922de13c2

Environment:

.venv-clrernet/ — isolated CLRerNet/OpenMMLab environment; generated locally and not intended as a tracked project artifact.





## 2026-08-15 — CLRerNet BDD Target Adapter and Training Feasibility

### Objective
Evaluate whether CLRerNet can serve as DriveScene V2's structured lane detector on BDD100K, and determine whether the existing BDD lane annotations can be converted into CLRerNet-compatible training targets without corrupting lane geometry.

### BDD → CLRerNet Target Investigation
CLRerNet represents each lane using fixed row anchors and sampled x-coordinates. Its official preprocessing uses cubic spline interpolation through the source lane points.

During target visualization, one BDD sample (`bb9071ac-9f4af9b1`) produced an obviously malformed reconstructed lane with a large hook that was not present in the original annotation.

A targeted diagnostic showed:

- The malformed white lanes did **not** contain out-of-image samples in the middle of the sampled lane.
- Therefore, the failure was not caused by CLRerNet's outside/inside x-value partition changing row correspondence.
- The two problematic white lanes contained four BDD points each and therefore used cubic interpolation.
- The two yellow lanes contained only two points and reduced to linear interpolation.

A direct cubic-vs-linear comparison measured:

- White lane 1: maximum cubic-vs-linear x deviation = **82.43 px**, mean = **18.38 px**
- White lane 2: maximum deviation = **60.36 px**, mean = **13.41 px**
- Both two-point yellow lanes: **0 px** deviation

Visual inspection confirmed that the cubic spline introduced large artificial curvature, while piecewise-linear interpolation remained close to the original BDD polyline.

### DriveScene Linear CLRerNet Adapter
DriveScene now uses a project-owned BDD → CLRerNet sampling adapter rather than modifying the third-party CLRerNet repository.

The adapter:

- preserves CLRerNet's fixed 72-row target representation;
- uses **piecewise-linear interpolation** inside the annotated BDD lane domain;
- retains CLRerNet's original straight-line extrapolation below the bottom annotated point;
- excludes crosswalks and road curbs from the painted-lane target set;
- requires strictly monotonic lane-point ordering in y;
- leaves `third_party/CLRerNet` unchanged.

This is an intentional dataset adaptation motivated by verified geometric distortion from cubic interpolation on sparse BDD polylines.

### Linear Adapter Validation
The adapter was validated on **101 images** from the internal BDD training split, including the known failure case.

Results:

- Images examined: **101**
- Images with painted lanes: **80**
- Painted lanes examined: **437**
- Successfully encoded: **409**
- Skipped for non-monotonic y: **15**
- Skipped for <=1 valid in-image sample: **13**
- Outside-after-inside row-ordering violations: **0**

Representative target previews were visually inspected. The linear targets followed the original BDD annotations without the large spline hooks seen with CLRerNet's cubic interpolation.

**Conclusion:** the DriveScene linear target adapter is sufficiently validated for training integration. No additional large preprocessing audit is required unless downstream training/evaluation reveals another target-quality issue.

### CLRerNet Training Integration
A DriveScene packing transform was created to produce CLRerNet's expected training target tensor while using the validated linear sampler.

A one-image training smoke test was constructed to prove the complete training path:

`BDD image → DriveScene linear lane adapter → CLRerNet target tensor → forward loss → backward pass → optimizer step`

Smoke-test sample:
`bb9071ac-9f4af9b1`

Input/target details:

- Raw painted-lane candidates: **4**
- Non-monotonic lanes skipped: **0**
- Encoded CLRerNet lanes: **3**
- Input tensor: **(3, 320, 800)**
- Lane target tensor: **(32, 78)**
- Trainable parameters: **15,826,014**

The optional CLRerNet auxiliary segmentation loss was disabled for this smoke test by setting its configured loss weight to zero. The structured lane classification, regression, and LaneIoU losses remained active.

### CPU Smoke-Test Result
The complete training step succeeded on CPU.

Losses:

- Total loss: **32.854996**
- Classification loss: **5.534173**
- Regression loss (`loss_reg_xytl`): **20.494495**
- LaneIoU loss: **6.826328**

Runtime:

- Forward: **0.60 s**
- Backward + optimizer: **0.52 s**
- Total model step: **1.12 s**

Gradient check:

- Parameters with finite gradients: **167**
- Non-finite gradient failure: **none**

**Result:** end-to-end CLRerNet training on DriveScene BDD targets is functionally proven.

### Mac / MPS Feasibility
CLRerNet was tested in a separate isolated environment so the existing DriveScene environment remained untouched.

Core CLRerNet/OpenMMLab environment:

- Python **3.9.6**
- PyTorch **2.1.0**
- torchvision **0.16.0**
- NumPy **1.26.4**
- OpenCV **4.10.0**
- MMEngine **0.10.5**
- MMCV **2.1.0**
- MMDetection **3.3.0**

MMCV 2.1.0 was successfully built from source on Apple Silicon, including compiled MMCV ops.

CLRerNet's upstream custom NMS extension is CUDA-only (`CUDAExtension`, `nms_kernel.cu`). Inspection showed that this NMS is used in test-time prediction/post-processing rather than the training loss path. A DriveScene compatibility shim was therefore used only to allow non-CUDA training imports; it raises an error if the CUDA-only NMS function is actually called.

#### Native MPS
CLRerNet forward loss computation succeeded on MPS, but backward failed because PyTorch 2.1.0 does not implement:

`aten::grid_sampler_2d_backward`

for the MPS backend.

#### MPS with CPU Fallback
With:

`PYTORCH_ENABLE_MPS_FALLBACK=1`

the full MPS smoke test completed successfully, but unsupported operations fell back to CPU.

Runtime:

- Forward: **1.01 s**
- Backward + optimizer: **6.65 s**
- Total model step: **7.68 s**

This was substantially slower than the **1.12 s CPU-only** smoke test.

### Decision
The Mac remains suitable for:

- BDD target generation and inspection;
- preprocessing/debugging;
- CLRerNet CPU smoke tests;
- development of DriveScene integration code.

However, **native MPS is not a practical CLRerNet training backend in the pinned upstream environment**, and MPS+CPU fallback is inefficient.

**Full CLRerNet training should therefore move to the NVIDIA RTX 2080 Super / CUDA machine.**

The next step is to reproduce the validated DriveScene CLRerNet environment and adapter on CUDA hardware, run a small CUDA training experiment, verify loss behavior and throughput, and only then launch the full structured-lane training experiment.

### Reproducibility Locations
Project-owned DriveScene files:

- `src/v2/clrernet_bdd_adapter.py`
- `src/v2/validate_clrernet_bdd_adapter.py`
- `src/v2/compare_clrernet_cubic_linear.py`
- `src/v2/diagnose_clrernet_target.py`
- `src/v2/clrernet_bdd_linear_pack.py`
- `src/v2/smoke_test_clrernet_bdd.py`

Validation outputs:

- `results/v2/clrernet_linear_adapter_validation/`
- `results/v2/clrernet_target_preview/`

Third-party reference:

- `third_party/CLRerNet/`
- pinned upstream commit: `dae038f67da57e292e5293a68c9c1c2922de13c2`

Environment:

- `.venv-clrernet/` — isolated CLRerNet/OpenMMLab environment; generated locally and not intended as a tracked project artifact.


## 2026-08-16 — CUDA Workstation Migration and CLRerNet End-to-End GPU Validation

### Objective

Move the CLRerNet structured lane-detection work from the Apple Silicon development environment to a dedicated NVIDIA CUDA workstation so that the full native CLRerNet training path can run without the MPS limitations encountered on macOS.

The Mac remains the primary DriveScene development/documentation machine, while the Windows workstation is now configured as the CUDA training machine for compute-heavy V2 experiments.

### Workstation

Host system:

- Windows 10
- Intel Core i7-9700K
- 32 GB system RAM
- NVIDIA GeForce RTX 2080 SUPER
- 8 GB VRAM

WSL environment:

- WSL2
- Ubuntu 22.04 LTS
- DriveScene repository located at:
  `[LOCAL_ARCHIVE]/DriveScene`
- Git branch:
  `v2`

The RTX 2080 SUPER was successfully exposed to WSL2 through the Windows NVIDIA driver.

Initial `nvidia-smi` verification showed:

- GPU: NVIDIA GeForce RTX 2080 SUPER
- 8192 MiB VRAM
- CUDA driver compatibility: 12.6
- idle temperature after setup/smoke testing: approximately 45 C
- idle power: approximately 23 W

No Linux NVIDIA display driver was installed inside WSL. GPU access is provided through the Windows WSL2 NVIDIA integration.

### BDD100K Dataset Migration

The existing V2 BDD100K source data was transferred directly from the Mac over the local network rather than rebuilding the dataset from a fresh download.

Transferred:

- 10,000 BDD100K validation images
- 10,000 corresponding per-image JSON annotations

Destination:

- `data/bdd100k_source/images/100k/val/`
- `data/bdd100k_source/labels/100k/val/`

Verified counts:

- images: 10,000
- labels: 10,000

This preserves the exact source data used to generate the existing V2 lane manifest and frozen 8,000 / 1,000 / 1,000 train-dev-holdout split.

### CLRerNet Source Reproduction

The official CLRerNet repository was cloned into the ignored third-party directory:

`third_party/CLRerNet/`

Pinned upstream commit:

`dae038f67da57e292e5293a68c9c1c2922de13c2`

This matches the CLRerNet source revision previously inspected and used while developing the DriveScene BDD adapter on macOS.

### CUDA Development Environment

A dedicated local environment was created:

`.venv-clrernet/`

Core environment:

- Python 3.10.12
- CUDA Toolkit 12.1
- nvcc 12.1.105
- PyTorch 2.1.0+cu121
- torchvision 0.16.0+cu121
- torchaudio 2.1.0+cu121
- NumPy 1.26.4
- OpenCV 4.10.0
- MMEngine 0.10.5
- MMCV 2.1.0
- MMDetection 3.3.0
- OpenMIM 0.3.9
- Albumentations 0.4.6
- p_tqdm 1.4.2

PyTorch CUDA verification succeeded:

- `torch.cuda.is_available() == True`
- CUDA build: 12.1
- detected GPU: NVIDIA GeForce RTX 2080 SUPER
- CUDA tensor allocation succeeded on `cuda:0`

### OpenMMLab CUDA Verification

MMCV native CUDA operations were explicitly tested on the RTX GPU.

Successful test:

- imported `mmcv.ops.nms`
- imported `mmcv.ops.roi_align`
- executed NMS using CUDA tensors
- expected NMS result returned successfully

This verified that MMCV was not merely importable; its compiled CUDA operators were operational.

### CLRerNet Native CUDA NMS

CLRerNet contains its own custom lane-NMS CUDA extension under:

`third_party/CLRerNet/libs/models/layers/nms/`

The extension was compiled locally using CUDA 12.1 with the RTX 2080 SUPER architecture explicitly targeted:

`TORCH_CUDA_ARCH_LIST="7.5"`

Compilation completed successfully.

The resulting native `nms` package was installed into `.venv-clrernet`.

Import verification succeeded after PyTorch loaded its shared libraries:

`import torch; import nms`

This removes the temporary NMS compatibility limitation that existed during the macOS feasibility work and provides the real upstream CUDA NMS implementation required for normal CLRerNet inference/evaluation.

### DriveScene CUDA Smoke-Test Update

`src/v2/smoke_test_clrernet_bdd.py` was extended to accept:

`--device cuda`

The existing CPU and MPS behavior remains available.

The full one-image DriveScene CLRerNet training path was then executed on the RTX 2080 SUPER:

`BDD image -> DriveScene linear target adapter -> CLRerNet -> structured losses -> backward -> optimizer step`

Input:

- sample: `bb9071ac-9f4af9b1`
- raw painted-lane candidates: 4
- skipped non-monotonic lanes: 0
- successfully encoded CLRerNet lanes: 3
- input tensor: `(1, 3, 320, 800)`
- target tensor: `(32, 78)`
- trainable parameters: 15,826,014

Losses:

- total loss: 32.855000
- classification loss: 5.534173
- regression loss: 20.494497
- LaneIoU loss: 6.826328

CUDA execution:

- forward: 0.51 s
- backward + optimizer: 0.22 s
- total model step: 0.74 s
- parameters with finite gradients: 167

Result:

**SMOKE TEST PASSED**

This is the first verified end-to-end CLRerNet training step for DriveScene running natively on NVIDIA CUDA.

### Significance

The earlier macOS CLRerNet work established that the BDD adapter, structured targets, loss computation, and optimizer path were logically correct, but MPS could not execute the full training path efficiently because `grid_sampler_2d_backward` required CPU fallback.

The CUDA workstation removes that limitation.

DriveScene now has a reproducible environment capable of running:

- native CLRerNet CUDA training
- native CLRerNet CUDA NMS
- MMDetection/MMCV CUDA operators
- the custom BDD linear lane-target adapter
- forward and backward structured lane-learning passes

This converts CLRerNet from a feasibility experiment into a trainable V2 lane-model candidate.

### Immediate Next Steps

1. Perform a short controlled GPU load/temperature test because the RTX 2080 SUPER has a historically noisy fan/bearing.
2. Build the full BDD CLRerNet training configuration around the existing frozen V2 train/dev/holdout split.
3. Run a small CUDA training subset before committing to the full 8,000-image experiment.
4. Validate prediction decoding and native CLRerNet NMS.
5. Launch the controlled full-data CLRerNet experiment if thermals and the subset run are stable.
6. Compare CLRerNet structured lane geometry against the frozen DeepLabV3 and SegFormer semantic baselines.


2026-08-16 — CLRerNet CUDA Training Results and BDD Geometry Reassessment

Objective

Continue the structured-lane branch of DriveScene V2 Phase 1 by moving CLRerNet from Mac feasibility work to native NVIDIA/CUDA training, then determine whether decreasing training loss corresponds to meaningful BDD100K lane geometry.

CUDA Workstation Validation

CLRerNet training was successfully migrated to the Windows workstation through Ubuntu 22.04 under WSL2 with the NVIDIA GeForce RTX 2080 SUPER.

The CUDA environment was validated end to end:

PyTorch 2.1.0 + CUDA 12.1

MMCV 2.1.0 native CUDA operations

MMDetection 3.3.0

CLRerNet custom CUDA NMS extension

official CLRerNet source pinned at commit dae038f67da57e292e5293a68c9c1c2922de13c2

A CUDA smoke test completed the full DriveScene path:

BDD image -> DriveScene lane target -> CLRerNet forward loss -> backward pass -> optimizer step

The smoke test reproduced the expected structured losses and finite gradients on the RTX 2080 SUPER.

First Multi-Image BDD Training Experiment

A first multi-image training run used:

256 BDD training images

2 epochs

batch size 4

128 optimizer steps

AdamW, initial learning rate 6e-4

CLRerNet structured classification, regression, and LaneIoU losses

CULane-specific auxiliary segmentation loss disabled

Training completed successfully and the average loss decreased substantially between epochs.

However, qualitative inference on unseen development images was extremely poor. Predictions repeatedly resembled weak diagonal lane priors rather than the visible lane markings.

This established an important result:

decreasing CLRerNet training loss was not sufficient evidence that the adapted BDD lane geometry was being learned correctly.

Smoke-Test Configuration Error Found

The first subset trainer reused build_model() from the one-step integration smoke test.

That smoke-test builder intentionally contained:

model_cfg.backbone.pretrained = False

Therefore the first 256-image experiment had unintentionally trained DLA-34 from random initialization rather than following the official CLRerNet recipe.

The training code was subsequently separated into:

smoke-test model construction: pretrained=False

real BDD training model construction: pretrained=True

The official CLRerNet DLA-34 ImageNet weights were successfully downloaded and loaded on CUDA.

Positive-Only Pretrained Memorization Diagnostic

A stricter diagnostic was then run using:

8 BDD training images

every selected image required at least one encoded lane

41 encoded lane targets total

ImageNet-pretrained DLA-34

100 epochs

batch size 4

constant learning rate 6e-4

no cosine scheduler

no development or holdout access

The training loss decreased substantially.

Near the end of training:

Epoch 99:
  avg total loss:   2.589900
  classification:   0.414112
  regression:       0.839293
  LaneIoU:          1.336495

Epoch 100:
  avg total loss:   2.687173
  classification:   0.401947
  regression:       0.870735
  LaneIoU:          1.414491

Despite this improvement, predictions on the exact same eight training images remained geometrically poor and often appeared close to distorted or weak lane-prior curves.

This is a failed memorization sanity check.

Interpretation

The current failure should not be treated primarily as a need for more epochs or more BDD images.

The evidence now points toward a mismatch somewhere in the interface between:

BDD annotation geometry -> DriveScene conversion -> CLRerNet training target -> assignment/loss -> decoded lane

The CUDA environment, native NMS, backward pass, pretrained backbone loading, optimizer path, checkpointing, and inference execution have all been independently shown to function.

The unresolved problem is therefore increasingly concentrated in the lane representation / adaptation path.

Reassessment of the Existing Linear Adapter

The previous project-log entry concluded that the piecewise-linear BDD adapter was sufficiently validated after a 101-image target preview.

That conclusion is now reopened.

Downstream learned-geometry sanity checks failed even after the official pretrained DLA-34 backbone was restored. Therefore the earlier visualization-only validation is not sufficient evidence that the training targets faithfully represent the annotation semantics expected by BDD100K and CLRerNet.

A new annotation-semantics review identified a specific leading hypothesis:

BDD poly2d entries contain point-type information in addition to x/y coordinates.

Existing DriveScene CLRerNet parsing discards that third value.

The current adapter may therefore be treating control-point information as ordinary polyline vertices.

If true, both the earlier cubic-spline diagnosis and the later piecewise-linear replacement may be operating on an incorrect interpretation of the source geometry.

This is currently a hypothesis, not yet a confirmed root cause.

New Debugging Rule

No larger CLRerNet training run will be launched until the target representation passes explicit geometry checks.

The required sequence is now:

Preserve and inspect the full BDD poly2d point representation rather than reducing every point immediately to (x, y).

Verify the official annotation semantics for line/path versus control points.

Reconstruct the annotated lane using the correct source geometry.

Render the reconstructed source lane against the raw BDD image.

Convert that validated source curve into CLRerNet's 72 fixed-y samples.

Decode the CLRerNet target back into image coordinates.

Require the source curve and CLRerNet round-trip curve to agree visually and numerically.

Only after the representation passes this test, rerun a tiny positive-image memorization experiment.

Only after memorization succeeds should training scale beyond the diagnostic subset.

Dataset Decision

BDD100K remains the primary DriveScene dataset.

CULane or CurveLanes may be used later only as a control experiment to reproduce CLRerNet in its native lane-detection setting if needed.

The purpose of the structured-lane branch remains to make explicit lane geometry work on the same diverse BDD100K driving data used throughout DriveScene, rather than replacing the project with a reproduction of CLRerNet on its preferred benchmark.

Phase 1 Status

The semantic branch remains successful and frozen for comparison:

V1 DeepLabV3 lane IoU: approximately 0.139

8k DeepLabV3 lane IoU: approximately 0.212

8k SegFormer-B2 best lane IoU: approximately 0.3524

8k SegFormer-B2 best foreground mIoU: approximately 0.5995

The structured lane branch remains open.

CLRerNet has not been rejected. Its integration and CUDA training path are functioning, but BDD annotation/representation correctness must now be proven before additional model training.

Final-Report Requirement

This adaptation difficulty should be preserved for the final V2 LaTeX report.

The report should explicitly discuss that applying a successful lane detector to BDD100K required more than architecture selection: annotation semantics, geometric representation, lane sampling, assignment, loss behavior, and inference decoding all had to agree.

The failed memorization test is an important engineering finding because it demonstrated that apparently healthy optimization curves can coexist with unusable geometric predictions when the data-model representation interface is wrong or insufficiently validated.

2026-08-10 — V2 Initialization

V1 Freeze

Completed the transition from DriveScene V1 to V2.

V1 was frozen on the main branch and tagged:

v1.0-final


2026-08-11 — Phase 1 Start

Started V2 lane/road perception work.

Initial investigation found that V1 collapsed BDD100K structured lane annotations into one semantic lane class.

The existing 200-image sample contains:

193 images with lane annotations

1,625 individual lane objects

lane category, direction, style, and polyline information

Next Step

Inventory the full BDD100K data available locally before selecting the V2 lane model or dataset size.

2026-08-11 — Full BDD100K Lane Inventory

Verified the full locally available BDD100K validation source.

Images: 10000
Labels: 10000
Matched image/label pairs: 10000
Images without labels: 0
Labels without images: 0

Images containing lanes: 9526
Total lane objects: 75730

35452  lane/single white
15821  lane/road curb
15342  lane/crosswalk
5426   lane/double yellow
2817   lane/single yellow
831    lane/double white
40     lane/single other
1      lane/double other

Direction:
56462 parallel
19268 vertical

Style:
42801 solid
32929 dashed

## 2026-08-11 — Frozen V1 Baseline on New V2 Development Set

Evaluated the unchanged V1 DeepLabV3-MobileNetV3 checkpoint on the new 1,000-image V2 development split.

The development set contains no images from the original 200-image V1 segmentation sample.

Results:

```text
Pixel accuracy:       0.8935
Mean IoU:             0.4770
Foreground mean IoU:  0.3298

Background IoU:       0.9186
Drivable IoU:         0.5493
Alternative IoU:      0.3014
Lane IoU:             0.1387

cat >> docs/V2/project_log.md <<'MD'

## 2026-08-11 — DeepLabV3 Data-Scale Experiment Complete

### Objective

Test whether the weak V1 lane-segmentation result was primarily caused by the very small V1 training set.

The experiment intentionally preserved the V1 segmentation formulation while substantially increasing training data.

### Controlled Setup

Model:
- DeepLabV3 with pretrained MobileNetV3-Large backbone

Target classes:
- background
- main drivable area
- alternative drivable area
- lane / road boundary

Configuration:
- Image size: 288 x 512
- Batch size: 8
- Loss: class-weighted cross entropy + foreground Dice
- Training strategy: 8 frozen-backbone classifier-head epochs followed by 20 full-network fine-tuning epochs
- Training set: 8,000 BDD100K images
- Development set: 1,000 BDD100K images
- Holdout set: 1,000 images remains untouched
- Device: Apple MPS

The main experimental change relative to V1 was dataset scale. The model architecture, four-class semantic target, image resolution, and general training strategy were intentionally kept close to V1.

### Runtime Engineering Finding

Initial development-set evaluation was unexpectedly slow on Apple MPS.

Profiling showed that the metric path using `torch.bincount()` on MPS was dramatically slower than CPU execution for the small confusion-matrix calculation.

Metric computation was therefore moved to CPU while model inference remained on MPS.

After the change:
- 1,000-image development evaluation: approximately 0.46-0.51 minutes
- Frozen-backbone training epoch: approximately 3.8 minutes
- Full fine-tuning epoch: approximately 8.4-8.9 minutes

Total completed training runtime:
- 213.80 minutes (~3.56 hours)

### Final Development Results

Best saved checkpoint occurred at global epoch 28.

| Metric | Result |
|---|---:|
| Pixel accuracy | 0.9309 |
| Overall mIoU | 0.6041 |
| Foreground mIoU | 0.4904 |
| Background IoU | 0.945 |
| Drivable IoU | 0.709 |
| Alternative-area IoU | 0.550 |
| Lane IoU | 0.212 |

Saved model:

`models/v2/deeplabv3_data_scale_best.pt`

Training history:

`results/v2/deeplabv3_data_scale_history.csv`

### Comparison With Controlled V1 Baseline

The frozen V1 DeepLabV3 checkpoint was previously evaluated on the new 1,000-image V2 development set:

- V1 lane IoU: 0.1387
- 8,000-image retrained DeepLabV3 lane IoU: 0.212

Increasing the training set from approximately 160 images to 8,000 images therefore produced a clear improvement in lane segmentation.

However, lane performance remained substantially weaker than broad-region segmentation:

- Drivable IoU: 0.709
- Lane IoU: 0.212

### Engineering Interpretation

The experiment demonstrates that V1 was data-limited, but data scarcity was not the only important bottleneck.

DeepLabV3 improved substantially with additional data, particularly for broad road regions, but the lane class plateaued near 0.21 IoU despite:
- 8,000 training images
- full-network fine-tuning
- repeated learning-rate reductions
- completion of the full 28-epoch schedule

The remaining weakness is consistent with a representation mismatch: thin, sparse, structured lane markings are being reduced to one generic semantic pixel class.

Further attempts to rescue this exact DeepLabV3 lane formulation are not currently justified.

### Decision

Treat this experiment as the completed V2 data-scale baseline.

Do not continue tuning DeepLabV3 solely by adding more epochs.

The next Phase 1 work should investigate dedicated lane-structure models that predict explicit lane geometry rather than only a generic lane-pixel mask.

First candidate for feasibility/adaptation review:

- Ultra-Fast Lane Detection V2 (UFLD V2)

The immediate next step is to understand how BDD100K lane polylines can be mapped into the representation expected by UFLD V2 before writing the training integration.

The 1,000-image V2 holdout set remains sealed and should not be used for model-selection decisions.


cat >> docs/V2/project_log.md <<'MD'

## 2026-08-13 — UFLD V2 Feasibility and BDD100K Lane-Representation Audit

### Motivation

The completed DeepLabV3 data-scale experiment improved lane IoU from the controlled V1 baseline of 0.1387 to 0.212, but lane performance remained substantially weaker than broad drivable-area segmentation.

The next Phase 1 investigation therefore moved from generic semantic lane segmentation toward a dedicated structured lane detector.

The first candidate investigated was:

- Ultra-Fast Lane Detection V2 (UFLD V2)

No UFLD model training was performed during this work. This stage focused entirely on understanding the model representation and determining whether BDD100K annotations can be adapted correctly.

### UFLD Repository Inspection

The official UFLD V2 repository was cloned locally under:

`third_party/ultra-fast-lane-detection-v2`

The original implementation contains several NVIDIA-specific dependencies and assumptions, including:

- NVIDIA DALI data loading
- hard-coded `.cuda()` calls
- NCCL/distributed CUDA setup
- a custom CUDA interpolation extension
- TensorRT/CUDA deployment utilities

The core neural-network architecture itself is PyTorch and should be adaptable to Apple MPS.

Current plan:

- leave the third-party repository largely unchanged
- reuse/adapt the useful UFLD model components
- build a DriveScene-native BDD100K dataset/target pipeline
- use standard PyTorch DataLoader
- use device-agnostic PyTorch (`mps`, `cuda`, or CPU)
- avoid depending on NVIDIA DALI or the custom CUDA interpolation extension

A CUDA machine remains an option for later full-scale training if MPS performance becomes limiting.

### UFLD Target Representation

Inspection of the CULane UFLD V2 configuration showed:

- default lane slots: 4
- row anchors: 72
- column anchors: 81
- row-position classification cells: 200
- column-position classification cells: 100
- CULane training input: 1600 x 320

UFLD does not learn a dense lane-pixel mask like DeepLabV3.

Instead, each lane is represented by sampled coordinates at predefined anchors.

Conceptually:

- row anchor: given a fixed image y-coordinate, predict the lane x-coordinate
- column anchor: given a fixed image x-coordinate, predict the lane y-coordinate

This representation preserves explicit lane geometry instead of converting lane annotations into thick semantic masks.

### BDD100K Polyline Format Confirmed

The BDD100K labels used by DriveScene store lane geometry directly as polyline vertices in the form:

`[x, y, point_type]`

Example conceptual structure:

`[[x1, y1, "L"], [x2, y2, "L"], ...]`

This differs from an initially assumed nested `poly2d` dictionary representation and required correction of the inspection parser.

### Ground-Truth Inspection

A visualization tool was created:

`src/v2/inspect_bdd_lane_slots.py`

The script overlays BDD100K ground-truth lane polylines on original images.

Initial lane candidates were defined as:

- category begins with `lane/`
- direction is `parallel`
- crosswalk annotations are excluded

The inspection showed:

- simple scenes can contain only two relevant road boundaries
- highway scenes frequently contain multiple lane markings
- dense city scenes can contain many lane-related annotations
- BDD often annotates both sides of a painted marking, producing near-duplicate polylines
- curbs and other road boundaries are also present
- some frames legitimately contain no BDD lane annotations

The visualized lines at this stage were ground truth, not model predictions.

### Initial Four-Slot Experiment

A preliminary UFLD-style slot visualizer was created:

`src/v2/visualize_ufld_slots.py`

The first experiment attempted to:

1. keep parallel non-crosswalk lane annotations
2. merge nearby duplicate boundaries
3. determine lane position near the lower image
4. select two boundaries left of image center and two right
5. assign:
   - slot 0 = left outer
   - slot 1 = left inner
   - slot 2 = right inner
   - slot 3 = right outer

This worked reasonably well on simple highway scenes but failed in several complex city/intersection scenes.

A second geometric filtering attempt rejected lanes based on orientation and vertical span. This became too aggressive and removed legitimate BDD lane geometry.

Decision:

Do not use arbitrary orientation thresholds as the final lane-selection rule.

### Row/Column Anchor Conversion

A separate visualization tool was created:

`src/v2/visualize_ufld_anchor_targets.py`

Instead of prematurely solving the four-slot problem, this script tested whether raw BDD100K ground-truth polylines could be converted into UFLD-style anchor coordinates.

For the feasibility preview, CULane-style normalized anchor locations were used:

- 72 row anchors spanning approximately 0.42 to 1.0 of image height
- 81 column anchors spanning 0.0 to 1.0 of image width

For each BDD polyline:

- intersections with row anchors were interpolated as x-coordinates
- intersections with column anchors were interpolated as y-coordinates

Visual inspection confirmed that the sampled anchor points follow the BDD100K ground-truth lane geometry well.

The hybrid representation was particularly useful for geometry that produced relatively few row-anchor intersections but many column-anchor intersections.

This establishes that BDD100K polylines are technically compatible with the core row/column anchor representation used by UFLD V2.

These anchor settings are currently a feasibility configuration borrowed from CULane and are not yet finalized as the optimal BDD100K configuration.

### Four-Slot Compatibility Audit

Before implementing a full UFLD training pipeline, the number of candidate BDD lane polylines was audited across the 8,000-image training set plus 1,000-image development set.

The 1,000-image holdout set remained untouched.

Raw parallel, non-crosswalk candidate results:

- images audited: 9,000
- images with more than 4 candidate polylines: 5,178
- percentage with more than 4: 57.53%
- maximum raw candidate count in one image: 29

This demonstrated that raw BDD100K annotations do not naturally fit UFLD's default four-lane output assumption.

### Duplicate-Boundary Group Audit

A duplicate-boundary grouping audit was then created:

`src/v2/audit_ufld_boundary_groups.py`

The provisional grouping method compares candidate polylines at several common image rows and groups annotations whose average horizontal separation is less than 45 pixels.

This heuristic is exploratory and is not yet considered final ground-truth preprocessing.

Results after grouping:

- images audited: 9,000
- raw images with >4 candidates: 5,178 (57.53%)
- images with >4 grouped boundaries: 3,790 (42.11%)
- maximum grouped-boundary count: 25

Merged-boundary distribution:

- 0 boundaries: 560 images (6.22%)
- 1 boundary: 833 (9.26%)
- 2 boundaries: 1,234 (13.71%)
- 3 boundaries: 1,262 (14.02%)
- 4 boundaries: 1,321 (14.68%)
- 5 boundaries: 1,091 (12.12%)
- 6 boundaries: 852 (9.47%)
- 7 boundaries: 616 (6.84%)
- 8 boundaries: 403 (4.48%)
- larger counts occur progressively less often, with a maximum of 25

A worst-case raw example containing 29 candidate annotations was also visualized.

Inspection showed that many annotations are near-duplicate representations of painted markings or road boundaries, but the scene still contains considerably more structured road geometry than a fixed four-slot representation can preserve.

### Current Interpretation

The investigation produced two separate conclusions.

First, UFLD's row/column anchor representation is a viable and substantially more appropriate representation of BDD100K lane geometry than the dense semantic lane mask used by DeepLabV3.

Second, UFLD V2's standard fixed four-lane formulation is not a natural match for the full BDD100K lane-annotation problem.

Even after provisional duplicate grouping, 42.11% of train+dev images retain more than four candidate boundary groups.

Therefore, the full BDD lane problem should not simply be forced into four slots without a clearly defined task restriction.

### Current Decision

Do not begin full UFLD training yet.

UFLD remains a useful candidate as a structured baseline, potentially for a deliberately ego-centric task such as predicting the four most relevant nearby lane boundaries.

However, the main V2 lane representation should also investigate a detector capable of handling a variable number of explicit lane instances.

The next architecture feasibility study should inspect CLRNet and/or CLRerNet, specifically:

- how lane instances are represented
- whether the number of predicted lanes is flexible
- how ground-truth polylines are assigned to predictions
- whether BDD100K polylines can be used without discarding substantial geometry
- compatibility with DriveScene's eventual lane-instance, ego-lane, temporal, and 3D scene-state requirements

No UFLD weights have been trained or modified at this point.

The V2 holdout set remains sealed.


cat >> docs/V2/project_log.md <<'MD'

## 2026-08-14 — CLRerNet Feasibility Study and Phase 1 Direction

### CLRerNet Investigation

CLRerNet was investigated as a structured lane-detection alternative after the UFLD V2 study showed that BDD100K does not naturally fit a fixed four-lane-slot representation.

The official CLRerNet implementation was cloned under:

`third_party/CLRerNet`

Source-code inspection showed:

- CLRerNet uses 192 candidate lane priors in its standard configuration.
- The main detector is not fundamentally restricted to four semantic lane slots.
- Ground-truth lane instances are stored in a padded tensor and nonexistent rows are removed before matching.
- The remaining real lane instances are dynamically matched against model priors.
- Images containing zero lanes are explicitly supported.
- The CULane-specific auxiliary segmentation branch is optional and can be disabled by setting its segmentation loss weight to zero.
- CULane-specific settings such as `max_lanes=4` and `nms_topk=4` can therefore be treated separately from the core lane-instance detector.

### CLRerNet Lane Representation

Each lane is represented approximately by:

- lane / non-lane classification
- starting y
- starting x
- angle
- length
- x coordinates sampled at 72 fixed image rows

Therefore, CLRerNet assumes a lane can largely be represented as:

`x = f(y)`

This is substantially different from the dense lane masks used by DeepLabV3.

### BDD100K Geometry Compatibility Audit

A DriveScene audit script was created:

`src/v2/audit_clrernet_bdd_geometry.py`

The audit examined the 8,000-image train split plus the 1,000-image development split. The 1,000-image holdout set remained untouched.

Results:

- images audited: 9,000
- candidate parallel non-crosswalk lane polylines: 50,539
- directly compatible: 14,306 (28.31%)
- compatible after reversing point order: 33,454 (66.19%)
- non-monotonic: 2,100 (4.16%)
- duplicate-y: 679 (1.34%)
- total CLRerNet-compatible after optional reversal: 47,760 / 50,539 (94.50%)

At the image level:

- images containing candidate lanes: 8,440
- all lanes compatible: 6,469 (76.65%)
- at least one incompatible lane: 1,971 (23.35%)

### Compatibility by BDD Category

The remaining incompatibility was strongly concentrated in road-curb annotations.

Results:

- single white: 1.86% incompatible
- double yellow: 1.63%
- single yellow: 1.67%
- double white: 1.96%
- road curb: 14.94%

Approximately 98% of painted white/yellow lane-marking polylines are compatible with CLRerNet's row-sampled representation.

Current interpretation:

CLRerNet appears well suited to painted lane markings but is less appropriate as a universal representation for curbs and arbitrary road boundaries.

Road curbs should therefore remain available for the broader road-boundary / scene-geometry portion of V2 rather than being forced into the CLRerNet lane detector.

### CLRerNet Target Preview

A target visualization script was created:

`src/v2/visualize_clrernet_targets.py`

The preview converts BDD painted-lane polylines into a CLRerNet-style 72-row representation and overlays the reconstructed target on the original ground truth.

In the inspected examples:

- painted lanes examined: 28
- successfully encoded: 25
- skipped: 3

Most reconstructed targets visually followed their BDD ground-truth polylines well.

However, at least one example (`bb9071ac-9f4af9b1`) produced an obviously poor green reconstructed curve.

This establishes an important distinction:

Successful numerical encoding does not guarantee high-quality geometric reconstruction.

Before full CLRerNet training, this specific failure should be traced to determine whether it comes from the visualization/conversion implementation or from a genuine limitation of CLRerNet's row-sampled representation.

A large reconstruction-error audit should not be performed until that distinction is resolved.

### Phase 1 Direction

The CLRerNet work does not replace the original V2 Phase 1 segmentation objective.

The controlled semantic-segmentation results remain:

- frozen V1 DeepLabV3 lane IoU: approximately 0.139
- 8k-data DeepLabV3 lane IoU: approximately 0.212
- 8k-data DeepLabV3 foreground mIoU: approximately 0.490

The larger dataset substantially improved the DeepLab baseline, but lane segmentation remains weak.

Phase 1 will therefore proceed along two complementary tracks:

1. **Stronger semantic segmentation**
   - keep the same 8k train / 1k dev split
   - keep the same four-class formulation
   - keep the same initial resolution for controlled comparison
   - evaluate a substantially stronger pretrained segmentation architecture
   - SegFormer-B2 is the next planned major experiment
   - primary comparison metrics remain lane IoU and foreground mIoU

2. **Structured lane detection**
   - continue CLRerNet investigation
   - debug the identified bad target reconstruction
   - build a BDD-to-CLRerNet adapter if the representation remains viable
   - evaluate explicit lane-instance geometry separately from semantic IoU

Longer-term V2 road perception is expected to combine:

- semantic drivable-area / road evidence
- explicit lane-instance geometry
- ego-lane and adjacent-lane reasoning
- road boundaries
- later metric / BEV / 3D scene geometry

The immediate next major implementation step is the controlled SegFormer-B2 semantic-segmentation experiment while preserving CLRerNet as the structured-lane track.

## 2026-08-14 — SegFormer-B2 Setup and MPS Feasibility

A stronger semantic-segmentation architecture was introduced for the next
controlled Phase 1 experiment:

- SegFormer-B2
- pretrained checkpoint: nvidia/segformer-b2-finetuned-ade-512-512
- Transformers version: 4.49.0
- DriveScene classes: background, drivable, alternative, lane
- input resolution retained at 288 x 512 for controlled comparison
- same V2 8k train / 1k dev split
- same four-class masks
- same weighted cross-entropy + foreground Dice formulation
- same IoU evaluation metrics

The pretrained 150-class ADE20K classifier was replaced with a new
four-class DriveScene segmentation classifier.

SegFormer-B2 inference and training were verified on Apple MPS.

A PyTorch MPS backward limitation was observed:

- physical batch size 1: training succeeds
- physical batch size 2 or greater: backward fails with a tensor/view
  stride RuntimeError
- the failure also occurs with a minimal raw SegFormer loss, indicating
  that the issue is not caused by DriveScene's cross-entropy, Dice loss,
  or metric implementation

Full-backbone fine-tuning was successfully smoke-tested at batch size 1,
including forward pass, loss, backward propagation through all approximately
27.35M parameters, optimizer update, development evaluation, and checkpoint
saving.

Smoke-test IoU values are not treated as experimental results because only
a handful of samples were used.

Current plan:

- use Mac/MPS for development and smoke testing
- use CUDA hardware for the full SegFormer-B2 experiment if practical,
  because the MPS batch-size limitation makes sustained training inefficient


## 2026-08-15 — SegFormer-B2 Full 8k Semantic-Segmentation Experiment

The V2 semantic-segmentation track was scaled to the complete internal
BDD100K training split after successful 256-image and 1,000-image
feasibility experiments.

### Configuration

- Architecture: SegFormer-B2
- Pretrained checkpoint: `nvidia/segformer-b2-finetuned-ade-512-512`
- Training images: 8,000
- Development images: 1,000
- Input resolution: 288x512
- Classes:
  - 0: background
  - 1: drivable
  - 2: alternative
  - 3: lane
- Lane target width: 6 pixels
- Physical batch size: 1 due to the observed PyTorch MPS backward limitation
  at batch sizes >=2
- Loss: weighted cross entropy + foreground Dice
- Stage 1: 4 decode-head-only epochs at LR=1e-3
- Stage 2: 8 full-finetuning epochs at LR=1e-4, later reduced to 5e-5
- Device: Apple MPS

Training used compact 20/40/60/80/100% progress reporting and saved
separate checkpoints for the best foreground mean IoU and best lane IoU.

### Best Foreground Checkpoint

The best foreground mean IoU occurred at global epoch 11:

- Pixel accuracy: 0.9508
- Overall mIoU: 0.6895
- Foreground mIoU: 0.5995
- Background IoU: 0.959
- Drivable IoU: 0.779
- Alternative IoU: 0.672
- Lane IoU: 0.348
- Development loss: 0.8601

Checkpoint:

`models/v2/segformer_b2_8k_best.pt`

### Best Lane Checkpoint

The highest lane IoU occurred at global epoch 12:

- Pixel accuracy: 0.9513
- Overall mIoU: 0.6887
- Foreground mIoU: 0.5981
- Background IoU: 0.9606
- Drivable IoU: 0.7733
- Alternative IoU: 0.6686
- Lane IoU: 0.3524

Checkpoint:

`models/v2/segformer_b2_8k_best_lane.pt`

The best-lane checkpoint was independently re-evaluated over all 1,000
development images and reproduced the epoch-12 metrics above.

### Data-Scale Progression

SegFormer-B2 showed consistent improvement as training data increased:

- 256-image training experiment:
  - lane IoU = 0.266
  - foreground mIoU = 0.4950
- 1,000-image training experiment:
  - maximum lane IoU = approximately 0.304
  - best foreground mIoU = 0.5482
- 8,000-image training experiment:
  - maximum lane IoU = 0.3524
  - best foreground mIoU = 0.5995

For comparison, the earlier 8,000-image DeepLabV3 data-scale experiment
achieved:

- lane IoU = 0.212
- foreground mIoU = 0.4904

Therefore, at the same 8,000-image training scale, SegFormer-B2 improved
lane IoU from 0.212 to 0.3524, an absolute increase of 0.1404 and an
approximately 66% relative increase.

Foreground mean IoU improved from 0.4904 to 0.5995.

### Runtime

Total SegFormer-B2 8k training time:

- 441.06 minutes
- approximately 7.35 hours

The full run completed substantially faster than the earlier conservative
runtime estimate based on smaller experiments.

### Qualitative Evaluation

The best-lane checkpoint was evaluated over the complete 1,000-image
development set.

The evaluator saved:

- aggregate evaluation metrics
- per-image lane IoU
- four worst lane-IoU examples
- four middle examples
- four best examples
- original image / ground truth / prediction / semantic overlay /
  lane-overlap visualizations

Outputs:

`results/v2/segformer_b2_8k_full_dev/summary.csv`

`results/v2/segformer_b2_8k_full_dev/per_image_lane_iou.csv`

`results/v2/segformer_b2_8k_full_dev/visualizations/`

### Conclusion

The SegFormer-B2 experiment successfully addressed the weak semantic
lane performance observed in the V1 DeepLabV3 baseline.

Scaling from 256 to 1,000 to 8,000 training images produced continued
improvement, with the final 8k experiment reaching a lane IoU of 0.3524
and foreground mIoU of 0.5995.

Performance was beginning to plateau near the end of full fine-tuning:
foreground mIoU peaked at epoch 11, while lane IoU increased only slightly
from 0.348 at epoch 11 to 0.352 at epoch 12.

No additional SegFormer training is currently planned. SegFormer-B2 is
adopted as the stronger V2 semantic road/lane baseline, and Phase 1 work
moves to structured lane-instance and lane-geometry perception.

### Status and Future Revisit

Status: complete for the current V2 Phase 1 semantic-segmentation milestone.

SegFormer-B2 is the current selected semantic road/lane baseline. No further
SegFormer training or hyperparameter tuning is planned before moving to the
structured lane-perception portion of Phase 1.

This experiment may be revisited later if downstream lane geometry, ego-lane
assignment, BEV construction, or temporal scene modeling reveals that semantic
segmentation accuracy is a limiting factor.

Potential future investigations include:

- higher input resolution, particularly for thin lane markings
- lane-specific loss or boundary-aware loss formulations
- alternative SegFormer model sizes
- additional semantic-segmentation architectures such as Mask2Former
- targeted augmentation or hard-example training for night, intersections,
  occlusion, snow, and other observed failure conditions
- evaluation using lane-specific tolerant/geometric metrics in addition to
  exact pixel IoU

The current results should therefore be treated as the frozen V2 semantic
baseline rather than the final possible performance ceiling.

Authoritative artifacts:

- Training history:
  `results/v2/segformer_b2_8k_history.csv`
- Full console log:
  `results/v2/segformer_b2_8k_console.log`
- Best foreground checkpoint:
  `models/v2/segformer_b2_8k_best.pt`
- Best lane checkpoint:
  `models/v2/segformer_b2_8k_best_lane.pt`
- Final full-dev summary:
  `results/v2/segformer_b2_8k_full_dev/summary.csv`
- Per-image lane IoU:
  `results/v2/segformer_b2_8k_full_dev/per_image_lane_iou.csv`
- Qualitative visualizations:
  `results/v2/segformer_b2_8k_full_dev/visualizations/`

  ### Reproducibility Locations

Primary V2 lane split manifest:

`data/manifests/v2/bdd100k_lane_split.csv`

BDD100K source images:

`data/bdd100k_source/images/100k/val/`

Dataset / mask implementation:

`src/v2/lane_segmentation_dataset.py`

SegFormer training script:

`src/v2/train_segformer_b2.py`

SegFormer full-development evaluator:

`src/v2/evaluate_segformer_b2.py`

The BDD100K source `val` split is intentionally repurposed internally into
the V2 train/dev/holdout split defined by the manifest above. The manifest,
not the original BDD split designation, is authoritative for V2 experiments.

The holdout split remains sealed and was not used for the SegFormer
development results documented here.

2026-08-15 — CLRerNet BDD Target Adapter and Training Feasibility

Objective

Evaluate whether CLRerNet can serve as DriveScene V2's structured lane detector on BDD100K, and determine whether the existing BDD lane annotations can be converted into CLRerNet-compatible training targets without corrupting lane geometry.

BDD → CLRerNet Target Investigation

CLRerNet represents each lane using fixed row anchors and sampled x-coordinates. Its official preprocessing uses cubic spline interpolation through the source lane points.

During target visualization, one BDD sample (bb9071ac-9f4af9b1) produced an obviously malformed reconstructed lane with a large hook that was not present in the original annotation.

A targeted diagnostic showed:

The malformed white lanes did not contain out-of-image samples in the middle of the sampled lane.

Therefore, the failure was not caused by CLRerNet's outside/inside x-value partition changing row correspondence.

The two problematic white lanes contained four BDD points each and therefore used cubic interpolation.

The two yellow lanes contained only two points and reduced to linear interpolation.

A direct cubic-vs-linear comparison measured:

White lane 1: maximum cubic-vs-linear x deviation = 82.43 px, mean = 18.38 px

White lane 2: maximum deviation = 60.36 px, mean = 13.41 px

Both two-point yellow lanes: 0 px deviation

Visual inspection confirmed that the cubic spline introduced large artificial curvature, while piecewise-linear interpolation remained close to the original BDD polyline.

DriveScene Linear CLRerNet Adapter

DriveScene now uses a project-owned BDD → CLRerNet sampling adapter rather than modifying the third-party CLRerNet repository.

The adapter:

preserves CLRerNet's fixed 72-row target representation;

uses piecewise-linear interpolation inside the annotated BDD lane domain;

retains CLRerNet's original straight-line extrapolation below the bottom annotated point;

excludes crosswalks and road curbs from the painted-lane target set;

requires strictly monotonic lane-point ordering in y;

leaves third_party/CLRerNet unchanged.

This is an intentional dataset adaptation motivated by verified geometric distortion from cubic interpolation on sparse BDD polylines.

Linear Adapter Validation

The adapter was validated on 101 images from the internal BDD training split, including the known failure case.

Results:

Images examined: 101

Images with painted lanes: 80

Painted lanes examined: 437

Successfully encoded: 409

Skipped for non-monotonic y: 15

Skipped for <=1 valid in-image sample: 13

Outside-after-inside row-ordering violations: 0

Representative target previews were visually inspected. The linear targets followed the original BDD annotations without the large spline hooks seen with CLRerNet's cubic interpolation.

Conclusion: the DriveScene linear target adapter is sufficiently validated for training integration. No additional large preprocessing audit is required unless downstream training/evaluation reveals another target-quality issue.

CLRerNet Training Integration

A DriveScene packing transform was created to produce CLRerNet's expected training target tensor while using the validated linear sampler.

A one-image training smoke test was constructed to prove the complete training path:

BDD image → DriveScene linear lane adapter → CLRerNet target tensor → forward loss → backward pass → optimizer step

Smoke-test sample:
bb9071ac-9f4af9b1

Input/target details:

Raw painted-lane candidates: 4

Non-monotonic lanes skipped: 0

Encoded CLRerNet lanes: 3

Input tensor: (3, 320, 800)

Lane target tensor: (32, 78)

Trainable parameters: 15,826,014

The optional CLRerNet auxiliary segmentation loss was disabled for this smoke test by setting its configured loss weight to zero. The structured lane classification, regression, and LaneIoU losses remained active.

CPU Smoke-Test Result

The complete training step succeeded on CPU.

Losses:

Total loss: 32.854996

Classification loss: 5.534173

Regression loss (loss_reg_xytl): 20.494495

LaneIoU loss: 6.826328

Runtime:

Forward: 0.60 s

Backward + optimizer: 0.52 s

Total model step: 1.12 s

Gradient check:

Parameters with finite gradients: 167

Non-finite gradient failure: none

Result: end-to-end CLRerNet training on DriveScene BDD targets is functionally proven.

Mac / MPS Feasibility

CLRerNet was tested in a separate isolated environment so the existing DriveScene environment remained untouched.

Core CLRerNet/OpenMMLab environment:

Python 3.9.6

PyTorch 2.1.0

torchvision 0.16.0

NumPy 1.26.4

OpenCV 4.10.0

MMEngine 0.10.5

MMCV 2.1.0

MMDetection 3.3.0

MMCV 2.1.0 was successfully built from source on Apple Silicon, including compiled MMCV ops.

CLRerNet's upstream custom NMS extension is CUDA-only (CUDAExtension, nms_kernel.cu). Inspection showed that this NMS is used in test-time prediction/post-processing rather than the training loss path. A DriveScene compatibility shim was therefore used only to allow non-CUDA training imports; it raises an error if the CUDA-only NMS function is actually called.

Native MPS

CLRerNet forward loss computation succeeded on MPS, but backward failed because PyTorch 2.1.0 does not implement:

aten::grid_sampler_2d_backward

for the MPS backend.

MPS with CPU Fallback

With:

PYTORCH_ENABLE_MPS_FALLBACK=1

the full MPS smoke test completed successfully, but unsupported operations fell back to CPU.

Runtime:

Forward: 1.01 s

Backward + optimizer: 6.65 s

Total model step: 7.68 s

This was substantially slower than the 1.12 s CPU-only smoke test.

Decision

The Mac remains suitable for:

BDD target generation and inspection;

preprocessing/debugging;

CLRerNet CPU smoke tests;

development of DriveScene integration code.

However, native MPS is not a practical CLRerNet training backend in the pinned upstream environment, and MPS+CPU fallback is inefficient.

Full CLRerNet training should therefore move to the NVIDIA RTX 2080 Super / CUDA machine.

The next step is to reproduce the validated DriveScene CLRerNet environment and adapter on CUDA hardware, run a small CUDA training experiment, verify loss behavior and throughput, and only then launch the full structured-lane training experiment.

Reproducibility Locations

Project-owned DriveScene files:

src/v2/clrernet_bdd_adapter.py

src/v2/validate_clrernet_bdd_adapter.py

src/v2/compare_clrernet_cubic_linear.py

src/v2/diagnose_clrernet_target.py

src/v2/clrernet_bdd_linear_pack.py

src/v2/smoke_test_clrernet_bdd.py

src/v2/nms.py

Validation outputs:

results/v2/clrernet_linear_adapter_validation/

results/v2/clrernet_target_preview/

Third-party reference:

third_party/CLRerNet/

pinned upstream commit: dae038f67da57e292e5293a68c9c1c2922de13c2

Environment:

.venv-clrernet/ — isolated CLRerNet/OpenMMLab environment; generated locally and not intended as a tracked project artifact.





## 2026-08-15 — CLRerNet BDD Target Adapter and Training Feasibility

### Objective
Evaluate whether CLRerNet can serve as DriveScene V2's structured lane detector on BDD100K, and determine whether the existing BDD lane annotations can be converted into CLRerNet-compatible training targets without corrupting lane geometry.

### BDD → CLRerNet Target Investigation
CLRerNet represents each lane using fixed row anchors and sampled x-coordinates. Its official preprocessing uses cubic spline interpolation through the source lane points.

During target visualization, one BDD sample (`bb9071ac-9f4af9b1`) produced an obviously malformed reconstructed lane with a large hook that was not present in the original annotation.

A targeted diagnostic showed:

- The malformed white lanes did **not** contain out-of-image samples in the middle of the sampled lane.
- Therefore, the failure was not caused by CLRerNet's outside/inside x-value partition changing row correspondence.
- The two problematic white lanes contained four BDD points each and therefore used cubic interpolation.
- The two yellow lanes contained only two points and reduced to linear interpolation.

A direct cubic-vs-linear comparison measured:

- White lane 1: maximum cubic-vs-linear x deviation = **82.43 px**, mean = **18.38 px**
- White lane 2: maximum deviation = **60.36 px**, mean = **13.41 px**
- Both two-point yellow lanes: **0 px** deviation

Visual inspection confirmed that the cubic spline introduced large artificial curvature, while piecewise-linear interpolation remained close to the original BDD polyline.

### DriveScene Linear CLRerNet Adapter
DriveScene now uses a project-owned BDD → CLRerNet sampling adapter rather than modifying the third-party CLRerNet repository.

The adapter:

- preserves CLRerNet's fixed 72-row target representation;
- uses **piecewise-linear interpolation** inside the annotated BDD lane domain;
- retains CLRerNet's original straight-line extrapolation below the bottom annotated point;
- excludes crosswalks and road curbs from the painted-lane target set;
- requires strictly monotonic lane-point ordering in y;
- leaves `third_party/CLRerNet` unchanged.

This is an intentional dataset adaptation motivated by verified geometric distortion from cubic interpolation on sparse BDD polylines.

### Linear Adapter Validation
The adapter was validated on **101 images** from the internal BDD training split, including the known failure case.

Results:

- Images examined: **101**
- Images with painted lanes: **80**
- Painted lanes examined: **437**
- Successfully encoded: **409**
- Skipped for non-monotonic y: **15**
- Skipped for <=1 valid in-image sample: **13**
- Outside-after-inside row-ordering violations: **0**

Representative target previews were visually inspected. The linear targets followed the original BDD annotations without the large spline hooks seen with CLRerNet's cubic interpolation.

**Conclusion:** the DriveScene linear target adapter is sufficiently validated for training integration. No additional large preprocessing audit is required unless downstream training/evaluation reveals another target-quality issue.

### CLRerNet Training Integration
A DriveScene packing transform was created to produce CLRerNet's expected training target tensor while using the validated linear sampler.

A one-image training smoke test was constructed to prove the complete training path:

`BDD image → DriveScene linear lane adapter → CLRerNet target tensor → forward loss → backward pass → optimizer step`

Smoke-test sample:
`bb9071ac-9f4af9b1`

Input/target details:

- Raw painted-lane candidates: **4**
- Non-monotonic lanes skipped: **0**
- Encoded CLRerNet lanes: **3**
- Input tensor: **(3, 320, 800)**
- Lane target tensor: **(32, 78)**
- Trainable parameters: **15,826,014**

The optional CLRerNet auxiliary segmentation loss was disabled for this smoke test by setting its configured loss weight to zero. The structured lane classification, regression, and LaneIoU losses remained active.

### CPU Smoke-Test Result
The complete training step succeeded on CPU.

Losses:

- Total loss: **32.854996**
- Classification loss: **5.534173**
- Regression loss (`loss_reg_xytl`): **20.494495**
- LaneIoU loss: **6.826328**

Runtime:

- Forward: **0.60 s**
- Backward + optimizer: **0.52 s**
- Total model step: **1.12 s**

Gradient check:

- Parameters with finite gradients: **167**
- Non-finite gradient failure: **none**

**Result:** end-to-end CLRerNet training on DriveScene BDD targets is functionally proven.

### Mac / MPS Feasibility
CLRerNet was tested in a separate isolated environment so the existing DriveScene environment remained untouched.

Core CLRerNet/OpenMMLab environment:

- Python **3.9.6**
- PyTorch **2.1.0**
- torchvision **0.16.0**
- NumPy **1.26.4**
- OpenCV **4.10.0**
- MMEngine **0.10.5**
- MMCV **2.1.0**
- MMDetection **3.3.0**

MMCV 2.1.0 was successfully built from source on Apple Silicon, including compiled MMCV ops.

CLRerNet's upstream custom NMS extension is CUDA-only (`CUDAExtension`, `nms_kernel.cu`). Inspection showed that this NMS is used in test-time prediction/post-processing rather than the training loss path. A DriveScene compatibility shim was therefore used only to allow non-CUDA training imports; it raises an error if the CUDA-only NMS function is actually called.

#### Native MPS
CLRerNet forward loss computation succeeded on MPS, but backward failed because PyTorch 2.1.0 does not implement:

`aten::grid_sampler_2d_backward`

for the MPS backend.

#### MPS with CPU Fallback
With:

`PYTORCH_ENABLE_MPS_FALLBACK=1`

the full MPS smoke test completed successfully, but unsupported operations fell back to CPU.

Runtime:

- Forward: **1.01 s**
- Backward + optimizer: **6.65 s**
- Total model step: **7.68 s**

This was substantially slower than the **1.12 s CPU-only** smoke test.

### Decision
The Mac remains suitable for:

- BDD target generation and inspection;
- preprocessing/debugging;
- CLRerNet CPU smoke tests;
- development of DriveScene integration code.

However, **native MPS is not a practical CLRerNet training backend in the pinned upstream environment**, and MPS+CPU fallback is inefficient.

**Full CLRerNet training should therefore move to the NVIDIA RTX 2080 Super / CUDA machine.**

The next step is to reproduce the validated DriveScene CLRerNet environment and adapter on CUDA hardware, run a small CUDA training experiment, verify loss behavior and throughput, and only then launch the full structured-lane training experiment.

### Reproducibility Locations
Project-owned DriveScene files:

- `src/v2/clrernet_bdd_adapter.py`
- `src/v2/validate_clrernet_bdd_adapter.py`
- `src/v2/compare_clrernet_cubic_linear.py`
- `src/v2/diagnose_clrernet_target.py`
- `src/v2/clrernet_bdd_linear_pack.py`
- `src/v2/smoke_test_clrernet_bdd.py`

Validation outputs:

- `results/v2/clrernet_linear_adapter_validation/`
- `results/v2/clrernet_target_preview/`

Third-party reference:

- `third_party/CLRerNet/`
- pinned upstream commit: `dae038f67da57e292e5293a68c9c1c2922de13c2`

Environment:

- `.venv-clrernet/` — isolated CLRerNet/OpenMMLab environment; generated locally and not intended as a tracked project artifact.


## 2026-08-16 — CUDA Workstation Migration and CLRerNet End-to-End GPU Validation

### Objective

Move the CLRerNet structured lane-detection work from the Apple Silicon development environment to a dedicated NVIDIA CUDA workstation so that the full native CLRerNet training path can run without the MPS limitations encountered on macOS.

The Mac remains the primary DriveScene development/documentation machine, while the Windows workstation is now configured as the CUDA training machine for compute-heavy V2 experiments.

### Workstation

Host system:

- Windows 10
- Intel Core i7-9700K
- 32 GB system RAM
- NVIDIA GeForce RTX 2080 SUPER
- 8 GB VRAM

WSL environment:

- WSL2
- Ubuntu 22.04 LTS
- DriveScene repository located at:
  `[LOCAL_ARCHIVE]/DriveScene`
- Git branch:
  `v2`

The RTX 2080 SUPER was successfully exposed to WSL2 through the Windows NVIDIA driver.

Initial `nvidia-smi` verification showed:

- GPU: NVIDIA GeForce RTX 2080 SUPER
- 8192 MiB VRAM
- CUDA driver compatibility: 12.6
- idle temperature after setup/smoke testing: approximately 45 C
- idle power: approximately 23 W

No Linux NVIDIA display driver was installed inside WSL. GPU access is provided through the Windows WSL2 NVIDIA integration.

### BDD100K Dataset Migration

The existing V2 BDD100K source data was transferred directly from the Mac over the local network rather than rebuilding the dataset from a fresh download.

Transferred:

- 10,000 BDD100K validation images
- 10,000 corresponding per-image JSON annotations

Destination:

- `data/bdd100k_source/images/100k/val/`
- `data/bdd100k_source/labels/100k/val/`

Verified counts:

- images: 10,000
- labels: 10,000

This preserves the exact source data used to generate the existing V2 lane manifest and frozen 8,000 / 1,000 / 1,000 train-dev-holdout split.

### CLRerNet Source Reproduction

The official CLRerNet repository was cloned into the ignored third-party directory:

`third_party/CLRerNet/`

Pinned upstream commit:

`dae038f67da57e292e5293a68c9c1c2922de13c2`

This matches the CLRerNet source revision previously inspected and used while developing the DriveScene BDD adapter on macOS.

### CUDA Development Environment

A dedicated local environment was created:

`.venv-clrernet/`

Core environment:

- Python 3.10.12
- CUDA Toolkit 12.1
- nvcc 12.1.105
- PyTorch 2.1.0+cu121
- torchvision 0.16.0+cu121
- torchaudio 2.1.0+cu121
- NumPy 1.26.4
- OpenCV 4.10.0
- MMEngine 0.10.5
- MMCV 2.1.0
- MMDetection 3.3.0
- OpenMIM 0.3.9
- Albumentations 0.4.6
- p_tqdm 1.4.2

PyTorch CUDA verification succeeded:

- `torch.cuda.is_available() == True`
- CUDA build: 12.1
- detected GPU: NVIDIA GeForce RTX 2080 SUPER
- CUDA tensor allocation succeeded on `cuda:0`

### OpenMMLab CUDA Verification

MMCV native CUDA operations were explicitly tested on the RTX GPU.

Successful test:

- imported `mmcv.ops.nms`
- imported `mmcv.ops.roi_align`
- executed NMS using CUDA tensors
- expected NMS result returned successfully

This verified that MMCV was not merely importable; its compiled CUDA operators were operational.

### CLRerNet Native CUDA NMS

CLRerNet contains its own custom lane-NMS CUDA extension under:

`third_party/CLRerNet/libs/models/layers/nms/`

The extension was compiled locally using CUDA 12.1 with the RTX 2080 SUPER architecture explicitly targeted:

`TORCH_CUDA_ARCH_LIST="7.5"`

Compilation completed successfully.

The resulting native `nms` package was installed into `.venv-clrernet`.

Import verification succeeded after PyTorch loaded its shared libraries:

`import torch; import nms`

This removes the temporary NMS compatibility limitation that existed during the macOS feasibility work and provides the real upstream CUDA NMS implementation required for normal CLRerNet inference/evaluation.

### DriveScene CUDA Smoke-Test Update

`src/v2/smoke_test_clrernet_bdd.py` was extended to accept:

`--device cuda`

The existing CPU and MPS behavior remains available.

The full one-image DriveScene CLRerNet training path was then executed on the RTX 2080 SUPER:

`BDD image -> DriveScene linear target adapter -> CLRerNet -> structured losses -> backward -> optimizer step`

Input:

- sample: `bb9071ac-9f4af9b1`
- raw painted-lane candidates: 4
- skipped non-monotonic lanes: 0
- successfully encoded CLRerNet lanes: 3
- input tensor: `(1, 3, 320, 800)`
- target tensor: `(32, 78)`
- trainable parameters: 15,826,014

Losses:

- total loss: 32.855000
- classification loss: 5.534173
- regression loss: 20.494497
- LaneIoU loss: 6.826328

CUDA execution:

- forward: 0.51 s
- backward + optimizer: 0.22 s
- total model step: 0.74 s
- parameters with finite gradients: 167

Result:

**SMOKE TEST PASSED**

This is the first verified end-to-end CLRerNet training step for DriveScene running natively on NVIDIA CUDA.

### Significance

The earlier macOS CLRerNet work established that the BDD adapter, structured targets, loss computation, and optimizer path were logically correct, but MPS could not execute the full training path efficiently because `grid_sampler_2d_backward` required CPU fallback.

The CUDA workstation removes that limitation.

DriveScene now has a reproducible environment capable of running:

- native CLRerNet CUDA training
- native CLRerNet CUDA NMS
- MMDetection/MMCV CUDA operators
- the custom BDD linear lane-target adapter
- forward and backward structured lane-learning passes

This converts CLRerNet from a feasibility experiment into a trainable V2 lane-model candidate.

### Immediate Next Steps

1. Perform a short controlled GPU load/temperature test because the RTX 2080 SUPER has a historically noisy fan/bearing.
2. Build the full BDD CLRerNet training configuration around the existing frozen V2 train/dev/holdout split.
3. Run a small CUDA training subset before committing to the full 8,000-image experiment.
4. Validate prediction decoding and native CLRerNet NMS.
5. Launch the controlled full-data CLRerNet experiment if thermals and the subset run are stable.
6. Compare CLRerNet structured lane geometry against the frozen DeepLabV3 and SegFormer semantic baselines.


2026-08-16 — CLRerNet CUDA Training Results and BDD Geometry Reassessment

Objective

Continue the structured-lane branch of DriveScene V2 Phase 1 by moving CLRerNet from Mac feasibility work to native NVIDIA/CUDA training, then determine whether decreasing training loss corresponds to meaningful BDD100K lane geometry.

CUDA Workstation Validation

CLRerNet training was successfully migrated to the Windows workstation through Ubuntu 22.04 under WSL2 with the NVIDIA GeForce RTX 2080 SUPER.

The CUDA environment was validated end to end:

PyTorch 2.1.0 + CUDA 12.1

MMCV 2.1.0 native CUDA operations

MMDetection 3.3.0

CLRerNet custom CUDA NMS extension

official CLRerNet source pinned at commit dae038f67da57e292e5293a68c9c1c2922de13c2

A CUDA smoke test completed the full DriveScene path:

BDD image -> DriveScene lane target -> CLRerNet forward loss -> backward pass -> optimizer step

The smoke test reproduced the expected structured losses and finite gradients on the RTX 2080 SUPER.

First Multi-Image BDD Training Experiment

A first multi-image training run used:

256 BDD training images

2 epochs

batch size 4

128 optimizer steps

AdamW, initial learning rate 6e-4

CLRerNet structured classification, regression, and LaneIoU losses

CULane-specific auxiliary segmentation loss disabled

Training completed successfully and the average loss decreased substantially between epochs.

However, qualitative inference on unseen development images was extremely poor. Predictions repeatedly resembled weak diagonal lane priors rather than the visible lane markings.

This established an important result:

decreasing CLRerNet training loss was not sufficient evidence that the adapted BDD lane geometry was being learned correctly.

Smoke-Test Configuration Error Found

The first subset trainer reused build_model() from the one-step integration smoke test.

That smoke-test builder intentionally contained:

model_cfg.backbone.pretrained = False

Therefore the first 256-image experiment had unintentionally trained DLA-34 from random initialization rather than following the official CLRerNet recipe.

The training code was subsequently separated into:

smoke-test model construction: pretrained=False

real BDD training model construction: pretrained=True

The official CLRerNet DLA-34 ImageNet weights were successfully downloaded and loaded on CUDA.

Positive-Only Pretrained Memorization Diagnostic

A stricter diagnostic was then run using:

8 BDD training images

every selected image required at least one encoded lane

41 encoded lane targets total

ImageNet-pretrained DLA-34

100 epochs

batch size 4

constant learning rate 6e-4

no cosine scheduler

no development or holdout access

The training loss decreased substantially.

Near the end of training:

Epoch 99:
  avg total loss:   2.589900
  classification:   0.414112
  regression:       0.839293
  LaneIoU:          1.336495

Epoch 100:
  avg total loss:   2.687173
  classification:   0.401947
  regression:       0.870735
  LaneIoU:          1.414491

Despite this improvement, predictions on the exact same eight training images remained geometrically poor and often appeared close to distorted or weak lane-prior curves.

This is a failed memorization sanity check.

Interpretation

The current failure should not be treated primarily as a need for more epochs or more BDD images.

The evidence now points toward a mismatch somewhere in the interface between:

BDD annotation geometry -> DriveScene conversion -> CLRerNet training target -> assignment/loss -> decoded lane

The CUDA environment, native NMS, backward pass, pretrained backbone loading, optimizer path, checkpointing, and inference execution have all been independently shown to function.

The unresolved problem is therefore increasingly concentrated in the lane representation / adaptation path.

Reassessment of the Existing Linear Adapter

The previous project-log entry concluded that the piecewise-linear BDD adapter was sufficiently validated after a 101-image target preview.

That conclusion is now reopened.

Downstream learned-geometry sanity checks failed even after the official pretrained DLA-34 backbone was restored. Therefore the earlier visualization-only validation is not sufficient evidence that the training targets faithfully represent the annotation semantics expected by BDD100K and CLRerNet.

A new annotation-semantics review identified a specific leading hypothesis:

BDD poly2d entries contain point-type information in addition to x/y coordinates.

Existing DriveScene CLRerNet parsing discards that third value.

The current adapter may therefore be treating control-point information as ordinary polyline vertices.

If true, both the earlier cubic-spline diagnosis and the later piecewise-linear replacement may be operating on an incorrect interpretation of the source geometry.

This is currently a hypothesis, not yet a confirmed root cause.

New Debugging Rule

No larger CLRerNet training run will be launched until the target representation passes explicit geometry checks.

The required sequence is now:

Preserve and inspect the full BDD poly2d point representation rather than reducing every point immediately to (x, y).

Verify the official annotation semantics for line/path versus control points.

Reconstruct the annotated lane using the correct source geometry.

Render the reconstructed source lane against the raw BDD image.

Convert that validated source curve into CLRerNet's 72 fixed-y samples.

Decode the CLRerNet target back into image coordinates.

Require the source curve and CLRerNet round-trip curve to agree visually and numerically.

Only after the representation passes this test, rerun a tiny positive-image memorization experiment.

Only after memorization succeeds should training scale beyond the diagnostic subset.

Dataset Decision

BDD100K remains the primary DriveScene dataset.

CULane or CurveLanes may be used later only as a control experiment to reproduce CLRerNet in its native lane-detection setting if needed.

The purpose of the structured-lane branch remains to make explicit lane geometry work on the same diverse BDD100K driving data used throughout DriveScene, rather than replacing the project with a reproduction of CLRerNet on its preferred benchmark.

Phase 1 Status

The semantic branch remains successful and frozen for comparison:

V1 DeepLabV3 lane IoU: approximately 0.139

8k DeepLabV3 lane IoU: approximately 0.212

8k SegFormer-B2 best lane IoU: approximately 0.3524

8k SegFormer-B2 best foreground mIoU: approximately 0.5995

The structured lane branch remains open.

CLRerNet has not been rejected. Its integration and CUDA training path are functioning, but BDD annotation/representation correctness must now be proven before additional model training.

Final-Report Requirement

This adaptation difficulty should be preserved for the final V2 LaTeX report.

The report should explicitly discuss that applying a successful lane detector to BDD100K required more than architecture selection: annotation semantics, geometric representation, lane sampling, assignment, loss behavior, and inference decoding all had to agree.

The failed memorization test is an important engineering finding because it demonstrated that apparently healthy optimization curves can coexist with unusable geometric predictions when the data-model representation interface is wrong or insufficiently validated.


## 2026-08-18 — CLRerNet BDD Adaptation Root-Cause Investigation, Corrected Target Interface, and Failed Memorization Test

### Purpose of This Entry

This entry documents the CLRerNet debugging sequence in detail because several earlier intermediate conclusions were later shown to be incomplete or wrong.

The main problem was not simply that "CLRerNet performed poorly." The engineering problem was to determine whether poor learned lane geometry came from:

1. the CUDA/OpenMMLab implementation,
2. model initialization or optimization,
3. the BDD100K annotation parser,
4. the BDD-to-CLRerNet target conversion,
5. CLRerNet's fixed-row representation itself,
6. CLRerNet's assignment/loss behavior, or
7. a deeper mismatch between BDD100K's visible lane-marking segments and the lane-instance geometry CLRerNet was designed around.

The debugging rule adopted after the first failed learned-geometry sanity check was:

> **Do not scale CLRerNet training until the source annotation geometry and the model target geometry are proven correct independently of the model.**

This entry therefore supersedes the earlier August 15 statement that the first piecewise-linear adapter was "sufficiently validated for training integration." That statement reflected the evidence available at the time, but later learned-geometry tests showed that visualization-only validation had not been strong enough.

---

### Problem Statement

CLRerNet is attractive for DriveScene because, unlike the four-slot UFLD formulation, it can represent a variable number of explicit lane instances. Its standard lane representation contains:

- lane / non-lane classification,
- starting y,
- starting x,
- angle,
- length,
- 72 x-coordinates sampled at fixed image rows.

The first BDD100K adaptation appeared mechanically successful:

`BDD label -> DriveScene target -> CLRerNet loss -> backward -> optimizer step`

CUDA training also worked natively on the RTX 2080 SUPER.

However, actual predictions were geometrically poor even after loss decreased. A positive-only eight-image memorization test using the ImageNet-pretrained DLA-34 backbone also failed visually: the model could reduce its optimization losses but still did not reproduce the lane geometry of the same images it had repeatedly seen.

That meant the project could not responsibly proceed to a larger 256-image or 8,000-image training run. Before blaming the model or the dataset, the annotation-to-target interface had to be audited from first principles.

---

### What Was Wrong With the Original Adaptation

The original adaptation contained multiple independent geometry problems.

#### 1. BDD `poly2d` point-type information was discarded

The original loader extracted only x/y coordinates:

```python
points.append((float(p[0]), float(p[1])))

BDD lane poly2d points contain a third field that carries path semantics. The parser therefore destroyed information before CLRerNet target construction even began.

This mattered because some BDD lane markings are not simple straight polylines through every stored point. The point-type sequence can encode curved path geometry, including cubic Bézier behavior.

A source-geometry validator was created to reconstruct BDD paths using the annotation path semantics rather than treating every stored coordinate as an ordinary polyline vertex.

For the known failure sample bb9071ac-9f4af9b1:

two white markings had the common CCCL pattern,

two yellow markings had LL,

the correctly decoded BDD path differed from the naive control-point/polyline interpretation by up to approximately 17 px in the white markings.

This established that discarding the third poly2d field was a real parser bug.

However, this was not large enough to explain the entire learned-geometry failure by itself.

2. The earlier cubic-vs-linear diagnosis was based on degraded source geometry

An earlier diagnostic compared CLRerNet's cubic interpolation with DriveScene piecewise-linear interpolation and measured large differences on the same white markings:

maximum difference approximately 82.43 px for one lane,

maximum difference approximately 60.36 px for another.

At that stage, the piecewise-linear result looked more visually plausible, so the project replaced cubic interpolation with linear interpolation.

Later inspection showed that both approaches had been operating on x/y coordinates after the BDD point-type semantics had already been discarded.

Therefore:

the cubic-vs-linear comparison remains useful historical debugging evidence,

but the conclusion that "piecewise linear is the correct BDD source geometry" is superseded,

the correct source geometry must first be decoded from the original BDD poly2d semantics.

3. CLRerNet-style bottom extrapolation invented ground-truth geometry

The more consequential problem was bottom extrapolation.

The original DriveScene adapter retained behavior derived from CLRerNet's stock lane sampling logic: if a requested fixed row was below the bottom of the visible annotation, a line through the two bottom source points was used to extrapolate the lane downward.

For BDD100K, many annotations are visible painted marking segments rather than long lane-centerline instances extending toward the camera. Extrapolating these markings therefore created lane geometry that was not annotated and was not visibly present.

This was not merely a visualization artifact. Inspection of the pinned CLRerNet loss path showed that:

invalid target x-values such as -1e5 are masked,

out-of-image target x-values are masked,

but extrapolated x-values that remain inside the image are treated as ordinary valid ground truth.

Therefore the invented continuation could affect both:

assignment/matching between targets and lane priors, and

LaneIoU/regression supervision.

This explains how an adapter could look structurally compatible while still teaching the network geometry that BDD100K never supplied.

4. Simply deleting extrapolation would have introduced a second row-index bug

CLRerNet's 72 x-values correspond to fixed image rows. The original packer compacted sampled x-values into the beginning of the target array.

That behavior is only valid when the lane genuinely starts at the bottom portion of the fixed-row sequence.

For a BDD marking that genuinely exists only at fixed rows 31-35, simply removing extrapolation but still compacting the values would incorrectly relocate the marking to rows 0-4.

The corrected target therefore had to preserve the marking's actual row indices:

rows 0-30:   invalid (-1e5)
rows 31-35:  genuine sampled x values
rows 36-71:  invalid (-1e5)

with start_y, start_x, and length made consistent with that genuine contiguous row run.

Dataset-Wide BDD Path-Semantics Audit

The full internal train + development set was audited without touching the sealed holdout.

Dataset scope:

images audited: 9,000

painted parallel lane markings: 36,361

holdout access: none

Point-type/path patterns:

markings containing C: 6,657 (18.31%)

all-L: 29,704 (81.69%)

missing point type: 0

malformed path records: 0

Most common patterns:

LL: 29,582 (81.36%)

CCCL: 6,569 (18.07%)

all other patterns were individually rare

Approximately 99.43% of markings were therefore LL or CCCL, but rare patterns existed, so the shared BDD decoder was implemented generically instead of hard-coding only those two cases.

Question: Is CLRerNet's Stock 72-Row Resolution Itself Too Coarse?

Once correct BDD path semantics were available, a new true-geometry row-coverage audit was run.

This audit deliberately used:

decoded visible BDD path geometry,

no bottom extrapolation,

no model,

no holdout,

no attempt to force non-monotonic paths into CLRerNet's x(y) representation.

Results:

decoded markings: 36,361 / 36,361

decode failures: 0

markings with curved C semantics: 6,657 (18.31%)

decoded paths non-monotonic in y: 364 (1.001%)

Visible-path vertical span after scaling to 320-pixel model height:

p10: 9.66 px

p25: 23.29 px

median: 58.23 px

p75: 95.90 px

For the monotonic decoded paths:

Stock 72 rows

0 valid rows: 485 (1.35%)

1 valid row: 1,614 (4.48%)



=2 genuine contiguous rows: 33,898 (94.17%)

more than one valid run/gap: 0

median longest valid run: 13 rows

144 rows

0 valid rows: 196 (0.54%)

1 valid row: 525 (1.46%)



=2 genuine contiguous rows: 35,276 (98.00%)

more than one valid run/gap: 0

median longest valid run: 26 rows

288 rows

0 valid rows: 65 (0.18%)

1 valid row: 224 (0.62%)



=2 genuine contiguous rows: 35,708 (99.20%)

more than one valid run/gap: 0

median longest valid run: 53 rows

At stock 72 rows, style breakdown was:

solid: 91.34% with >=2 contiguous rows

dashed: 95.74% with >=2 contiguous rows

Decision From the Coverage Audit

Keep CLRerNet's stock 72-row resolution.

The 72-row representation is not the main blocker:

approximately 94% of monotonic visible BDD markings already produce at least two genuine contiguous samples,

the valid samples naturally form one contiguous run,

increasing to 144 or 288 rows improves coverage but would modify the model representation before the more basic adaptation issue is resolved.

The remaining very short and non-monotonic markings must be logged/skipped conservatively rather than fabricated.

Corrected BDD -> CLRerNet Geometry Pipeline

A shared BDD geometry path was introduced so training no longer begins from x/y coordinates with path semantics already discarded.

The corrected conceptual pipeline is:

raw BDD poly2d [x, y, point type]
    -> decode the actual visible BDD path
    -> scale to CLRerNet model coordinates
    -> reject rare paths that are not representable as monotonic x(y)
    -> sample only genuine intersections with the stock 72 fixed rows
    -> require one contiguous in-image run with at least 2 rows
    -> preserve those actual row indices
    -> fill every other target x row with -1e5
    -> NO bottom extrapolation

Project-owned implementation added during this debugging sequence includes:

src/v2/bdd_lane_geometry.py

src/v2/clrernet_bdd_segment_pack.py

src/v2/patch_smoke_test_for_segment_targets.py

src/v2/validate_clrernet_bdd_segment_roundtrip.py

src/v2/audit_bdd_clrernet_true_geometry_fast.py

The existing build_packed_sample() path in src/v2/smoke_test_clrernet_bdd.py was patched to use decoded BDD path geometry and the new segment-aware packer. Because the training and visualization scripts reuse this common path, the correction propagates through the experimental CLRerNet pipeline without modifying the pinned third-party CLRerNet repository.

Corrected-Target Round-Trip Validation

Before any new training, the corrected target representation was tested independently of the neural network.

Validation scope:

images selected: 501

splits: train + dev only

holdout: untouched

raw painted-lane candidates: 2,028

encoded targets: 1,854

Results:

round-trip failures: 0

maximum target-x round-trip error: 0.00003051 px

max_lanes skips: 0

multiple-valid-run skips: 0

packer one-row skips: 108

packer zero-row skips: 29

The validation explicitly checked that:

the encoded start row matches the first genuine valid fixed row,

the encoded length matches the genuine contiguous row span,

packed x values reproduce a fresh resampling of the decoded source path,

rows outside the genuine visible path remain invalid,

no target row is created below or above the visible annotation domain.

A visual overlay was also generated for bb9071ac-9f4af9b1:

results/v2/clrernet_segment_roundtrip/bb9071ac-9f4af9b1_roundtrip.png

Visual convention:

green: correctly decoded BDD source path

cyan: packed CLRerNet fixed-row target

The cyan target lay essentially on top of the green visible geometry and stopped where the real marking stopped. The large artificial downward extension seen in earlier adapters was gone.

Result

Corrected BDD -> CLRerNet target interface: PASS.

This is a much stronger validation than the earlier 101-image visualization-only check because it combines:

correct source annotation semantics,

dataset-wide coverage analysis,

explicit row-index preservation,

numerical round-trip assertions,

and direct visual confirmation.

Corrected-Target Eight-Image Memorization Experiment

After the target interface passed, the tiny positive-image memorization diagnostic was repeated using the corrected geometry path.

Configuration:

training images: 8

epochs: 100

batch size: 4

optimizer: AdamW

learning rate: 6e-4

scheduler: none

ImageNet-pretrained DLA-34 backbone

development access: none

holdout access: none

encoded lanes during the run: 40

reported skipped non-monotonic lanes in the selected training batch: 0

peak VRAM: approximately 1.42 GB

typical throughput: approximately 12-14 samples/s

Output directory:

results/v2/clrernet_segment_overfit8/

The corrected-target run did not show the loss collapse expected from a convincing eight-image memorization result.

Epoch 100:

avg total loss:   13.321114
classification:   0.621419
regression:       9.173267
LaneIoU:          3.526428

For comparison, the earlier flawed-target memorization run had reached approximately:

avg total loss:   2.687
classification:   0.402
regression:       0.871
LaneIoU:          1.414

The lower loss of the old run is not evidence that the old target geometry was better. The old adapter had already been shown to create artificial long lane continuations and to mis-handle BDD source semantics. The comparison instead suggests that CLRerNet's optimization machinery found those longer, CLRerNet-like targets easier to fit than the truthful short visible BDD marking segments.

Loss alone was not used to make the final decision because the previous debugging sequence had already demonstrated that apparently healthy losses can coexist with meaningless geometry.

Fair Visualization of the Corrected Memorization Run

The exact training-set visualizer was copied to a new experiment-specific script so the historical visualizer remained unchanged:

src/v2/visualize_clrernet_segment_overfit8.py

Two inference settings were corrected before judging the result:

extend_bottom = False

nms_topk = 16

The confidence threshold was intentionally kept low at 0.10 so potentially useful predictions would not be hidden by aggressive filtering.

Prediction counts and maximum confidences on the eight training images were:

GT=3  pred=16  max_conf=0.336
GT=6  pred=11  max_conf=0.217
GT=2  pred=15  max_conf=0.281
GT=5  pred=15  max_conf=0.271
GT=7  pred=11  max_conf=0.248
GT=3  pred=16  max_conf=0.320
GT=8  pred=15  max_conf=0.328
GT=6  pred=12  max_conf=0.322

Gallery:

results/v2/clrernet_segment_overfit8/train_visuals/

Visual inspection was decisive.

Across the training images, the red predictions were not small perturbations around the green ground-truth markings. They frequently:

appeared in the sky,

crossed buildings and unrelated image regions,

appeared on the vehicle hood,

formed jagged or nearly horizontal shapes,

produced many low-confidence candidates unrelated to visible road markings,

failed to reproduce obvious, long highway lane markings even though those same images had been shown to the network repeatedly during training.

The highway examples are particularly important because they contain visually strong, long, simple lane markings. Failure on those exact training images makes it difficult to attribute the result only to short or ambiguous BDD segments.

Result

Corrected-target eight-image memorization: FAIL.

This is now a legitimate model/adaptation failure rather than a failure that can be dismissed as obviously corrupted target geometry.

What Worked and What Failed

Worked / validated

BDD100K remains readable and fully available through the frozen V2 manifest.

CUDA environment on the RTX 2080 SUPER works.

PyTorch/MMCV/MMDetection/CLRerNet native CUDA path works.

CLRerNet native CUDA NMS works.

Forward loss, backward pass, finite gradients, optimizer updates, checkpoint loading, and prediction execution work.

ImageNet-pretrained DLA-34 loading works.

BDD lane poly2d point-type semantics are now preserved.

Correct source-path reconstruction works across all 36,361 audited painted parallel markings with 0 decode failures.

Stock 72-row resolution is adequate for the large majority of monotonic BDD markings.

The segment-aware packer preserves actual fixed-row positions.

Artificial bottom extrapolation has been removed.

Corrected targets numerically round-trip with 0 failures across the 501-image validation set.

Corrected targets visually overlay the BDD source geometry correctly.

Failed / superseded

Random-initialization 256-image run: not a valid architecture-quality test because it accidentally inherited pretrained=False from the smoke-test model builder.

Original cubic-spline interpretation: not a trustworthy BDD geometry interpretation because source poly2d point semantics had already been discarded.

First piecewise-linear adapter: improved some visual artifacts but was still based on degraded x/y-only geometry and retained invented bottom extrapolation.

Visualization-only adapter validation: insufficient; it did not prove that target rows, annotation semantics, assignment supervision, and learned geometry all agreed.

Old eight-image memorization test: failed visually and helped expose the adaptation problem, but its targets were later proven semantically/geometrically flawed.

Corrected eight-image memorization test: also failed, despite the target interface now being independently validated.

Current Engineering Interpretation

The project can now separate two questions that were previously entangled.

Question 1: Was the BDD -> CLRerNet target adapter wrong?

Yes.

The original adaptation had at least three important defects:

BDD path-type information was discarded.

visible BDD markings were extended downward with invented in-image geometry.

removing that extension without preserving actual fixed-row indices would have shifted genuine mid-image segments to the wrong target rows.

Those problems are now corrected and independently validated.

Question 2: Does fixing the target adapter make CLRerNet learn BDD visible marking segments?

Not under the current diagnostic formulation.

After the corrected target interface passed numerical and visual validation, CLRerNet still failed to memorize eight training images.

Therefore the current leading interpretation is a deeper representation/training mismatch between:

BDD100K's annotation semantics, which often describe visible painted marking segments, and

CLRerNet's lane-instance formulation, prior structure, assignment behavior, and training assumptions, which were developed around benchmark lane instances that behave more like long row-sampled lane curves.

This is stronger evidence than the earlier failed runs because the obvious annotation/packing corruption has now been removed from the causal chain.

However, this result does not prove that CLRerNet can never be adapted to BDD100K. It proves the narrower and defensible statement:

The current stock CLRerNet training formulation, when supplied with correctly encoded visible BDD marking segments, could not memorize an eight-image positive-only diagnostic set under the tested configuration.

Decision: Do Not Scale to More Images Yet

No 256-image, 1,000-image, or 8,000-image CLRerNet run should be launched from the current formulation.

Reason:

more data is useful for generalization after a model can fit the task,

but the current model cannot reproduce the geometry of the tiny set it was trained on,

scaling now would add compute and complexity without resolving the basic learning failure.

The structured-lane branch therefore reaches a formal diagnostic checkpoint:

CUDA execution                         PASS
Pretrained backbone                    PASS
BDD point-type/path decoding           PASS
True visible-path reconstruction       PASS
Stock 72-row coverage                  PASS
Segment-aware target packing           PASS
501-image numerical round trip         PASS
Visual target overlay                  PASS
Corrected 8-image memorization         FAIL

Phase 1 Consequence and Scope Control

CLRerNet should not be allowed to consume the rest of V2 Phase 1 indefinitely.

The semantic branch already has a viable production fallback:

V1 DeepLabV3 lane IoU: approximately 0.139

8k DeepLabV3 lane IoU: approximately 0.212

8k SegFormer-B2 best lane IoU: approximately 0.3524

8k SegFormer-B2 best foreground mIoU: approximately 0.5995

SegFormer-B2 therefore remains the frozen semantic road/lane baseline that can support later V2 geometry work.

CLRerNet may receive at most a narrowly scoped follow-up diagnostic if there is a specific, testable hypothesis about the remaining representation/assignment mismatch. It should not receive a larger-data training run merely to see whether more data helps.

If a final targeted diagnostic does not resolve the tiny-set memorization failure, the correct engineering action is to:

freeze the CLRerNet adaptation branch,

preserve the failure and root-cause investigation as a documented Phase 1 finding,

continue V2 using the validated SegFormer semantic interface and downstream geometry/world-model work.

Final-Report Finding To Preserve

The CLRerNet-on-BDD100K adaptation difficulty is an important V2 engineering result and should be explicitly documented in the final LaTeX report.

The main lesson is not "CLRerNet is bad." The lesson is:

Transferring a structured perception architecture to a new autonomous-driving dataset requires the source annotation semantics, geometric target representation, sampling rules, assignment/loss assumptions, and inference decoder to agree. A pipeline can execute correctly and show decreasing optimization loss while still learning unusable geometry if that interface is wrong or mismatched.

The project should preserve the chronology rather than hide earlier incorrect conclusions:

malformed target visualization observed,

cubic-vs-linear hypothesis formed,

linear adapter appeared to fix the visible hook,

CUDA training path validated,

random-initialization configuration mistake discovered,

pretrained eight-image memorization still failed,

BDD point-type semantics discovered to have been discarded,

bottom extrapolation shown to create valid-but-invented supervision,

correct source geometry and 72-row coverage audited,

segment-aware target packer implemented,

501-image numerical/visual round trip passed,

corrected-target eight-image memorization still failed.

That sequence is valuable because it demonstrates why healthy loss curves and a working training loop are not sufficient evidence of a correct perception system.

Current Status

Semantic road/lane branch: complete for current Phase 1 milestone; SegFormer-B2 frozen as baseline.

CLRerNet CUDA integration: working.

BDD -> CLRerNet source/target geometry interface: corrected and validated.

CLRerNet corrected-target tiny-set learning: failed memorization sanity check.

Large CLRerNet training: blocked pending a specific remaining hypothesis; do not scale by default.

V2 holdout: still sealed.

2026-08-19 — CLRerNet Final Isolation Diagnostics and Branch Closeout

Problem Statement

After correcting and validating the BDD100K -> CLRerNet target interface, the eight-image positive-only memorization test still failed visually.

That created an important ambiguity.

At that point, the project had proven that:

BDD poly2d path semantics were being decoded correctly;

visible BDD lane geometry was being reconstructed without invented continuation;

the stock 72-row representation was adequate for the large majority of painted markings;

the new segment-aware packer preserved the true row positions;

a 501-image round-trip test passed with zero failures;

visual target overlays were correct.

However, CLRerNet still produced poor predictions on the same eight images it had been trained on.

The remaining question was therefore:

Is the failure specific to BDD100K's visible lane-segment formulation, or is there still a deeper problem in the CLRerNet training / refinement / inference pipeline itself?

A final bounded set of diagnostics was performed before freezing the branch.

No larger-data training run was launched.

Corrected Eight-Image Memorization Run

The corrected BDD target path was used in the same tiny-set diagnostic setup:

training images: 8

positive-only selection

ImageNet-pretrained DLA-34

batch size: 4

epochs: 100

optimizer steps: 200

AdamW

learning rate: 6e-4

no scheduler

CULane auxiliary segmentation loss disabled

no development access

no holdout access

The corrected run encoded 40 lane targets.

At epoch 100:

avg total loss:   13.321114
classification:    0.621419
regression:        9.173267
LaneIoU:           3.526428

The training loop itself completed normally.

However, visualization on the exact same eight training images showed that the model had not memorized the visible BDD lane geometry.

Observed behavior included:

many predictions in unrelated image regions;

curves crossing sky, buildings, vehicle hoods, and non-lane road regions;

weak / distorted lane-prior-like shapes;

substantially more predicted candidates than visible ground-truth markings;

low maximum confidence, generally approximately 0.22-0.34;

poor geometric agreement even on simple highway scenes.

Inference for this check was deliberately made conservative and transparent:

extend_bottom=False

nms_topk=16

confidence threshold 0.10

This avoided hiding predictions and removed CLRerNet's stock bottom-extension visualization behavior as a confounding factor.

Result: corrected BDD eight-image memorization = FAIL.

This failure is materially stronger evidence than the earlier failed memorization run because the obvious source-geometry and target-packing errors had already been removed.

Synthetic Native-Target Isolation Test

To determine whether the remaining problem was caused by BDD adaptation or by the CLRerNet training path itself, BDD was removed from the experiment entirely.

A synthetic diagnostic was constructed with:

no BDD image;

no BDD JSON;

no C/L path decoding;

no DriveScene BDD target adapter;

no BDD segment-aware packer.

Instead, the test used:

one synthetic 800x320 road-like image;

one long, clean straight lane;

one directly constructed CLRerNet-native 78-value lane target;

all 72 row samples populated with genuine target values;

the same target repeated during training;

ImageNet-pretrained DLA-34;

AdamW;

learning rate 6e-4;

300 optimizer steps;

repeated batch size 4.

Synthetic target values included:

start_y: 1.0
start_x: 520.0 px
theta:   0.632940 normalized (~113.93 deg)
length:  72 rows

Initial synthetic loss:

step 1
total: 35.9044
cls:   16.6003
reg:   12.4196
IoU:    6.8845

After 300 optimizer steps:

total: 0.9237
cls:   0.0750
reg:   0.0619
IoU:   0.7868

Training runtime was approximately 69 seconds on the RTX 2080 SUPER.

This proved an important fact:

The CLRerNet CUDA/model/optimizer/loss pipeline is capable of driving a simple native-style training target to a very low loss.

However, the normal post-training inference visualization was still not a clean memorization result.

After training:

predictions retained: 9
maximum confidence:    0.353
closest predicted lane mean distance to GT: 27.86 px

The highest-confidence red prediction moved toward the synthetic green lane, but multiple spurious lanes remained and the result was not sufficiently clean to declare the entire inference path correct.

Therefore the synthetic experiment did not justify the simple conclusion that "CLRerNet is fully healthy and only BDD is the problem."

Instead, it motivated one additional diagnostic: inspect the exact raw prior selected by CLRerNet's own training assigner before NMS and final visualization.

Synthetic Matched-Prior Diagnostic

The already-trained synthetic checkpoint was evaluated without additional training.

For each of CLRerNet's three refinement stages, the project's diagnostic:

ran the normal network forward pass;

used CLRerNet's own training assigner;

identified the raw prior matched to the synthetic ground-truth lane;

compared its raw start parameters, length, and 72 x-samples directly against the target;

bypassed NMS;

disabled bottom extension.

Refinement Stage 1

Matched prior: 110

positive confidence:      0.624916
start_y:                  0.996594 vs 1.000000 GT
start_x:                520.830 px vs 520.000 px GT
theta:                  113.270 deg vs 113.929 deg GT
length:                  72.801 rows vs 72.000 GT

mean absolute x error:     2.243 px
maximum x error:           4.153 px

This is a strong raw geometric fit.

Refinement Stage 2

Matched prior: 140

positive confidence:      0.614447
start_y:                  0.991115 vs 1.000000 GT
start_x:                522.305 px vs 520.000 px GT
theta:                  113.089 deg vs 113.929 deg GT
length:                  72.007 rows vs 72.000 GT

mean absolute x error:     4.183 px
maximum x error:           6.883 px

Stage 2 also represented the synthetic lane accurately.

Refinement Stage 3

Matched prior: 91

positive confidence:      0.165477
start_y:                  1.023722 vs 1.000000 GT
start_x:                577.294 px vs 520.000 px GT
theta:                  121.500 deg vs 113.929 deg GT
length:                  73.081 rows vs 72.000 GT

mean absolute x error:    25.735 px
maximum x error:          56.471 px

The final refinement stage was substantially worse than Stages 1 and 2.

Directly decoding only this matched Stage-3 prior, with NMS bypassed and bottom extension disabled, produced all 72 lane points but retained the poor Stage-3 geometry.

Synthetic Diagnostic Interpretation

The synthetic test established that:

CLRerNet can learn a simple row-sampled lane target internally;

its first two refinement stages can match that target with only a few pixels of average x error;

the third refinement stage can degrade a previously accurate lane significantly;

therefore the final visualization issue is not explained only by NMS;

refinement behavior itself is a meaningful part of the remaining problem.

This narrowed the investigation from a generic "training may be broken" hypothesis to a specific late-refinement failure mode.

Final BDD Refinement-Stage Diagnostic

Because the synthetic test showed good early-stage geometry followed by Stage-3 degradation, one final no-training diagnostic was run on the corrected eight-image BDD checkpoint.

For each of the same eight training images:

the corrected BDD targets were used;

CLRerNet's own training assigner selected matched priors;

NMS was bypassed;

extend_bottom=False;

matched-prior geometry was measured independently at Stages 1, 2, and 3;

no development or holdout samples were accessed.

Per-Image Results

01 b85b0853-e2b7537e
  Stage 1: 139.7 px
  Stage 2: 105.7 px
  Stage 3: 148.7 px

02 b1d968b9-ce42734f
  Stage 1: 145.0 px
  Stage 2: 101.2 px
  Stage 3: 185.5 px

03 c817d55e-a60cc241
  Stage 1:  37.8 px
  Stage 2:  12.6 px
  Stage 3:  19.1 px

04 c0fb59eb-895d806d
  Stage 1: 110.9 px
  Stage 2: 110.5 px
  Stage 3: 108.3 px

05 bf3d49bf-b543e245
  Stage 1:  61.9 px
  Stage 2: 163.2 px
  Stage 3: 740.7 px

06 b62c825e-75f4cc31
  Stage 1:  53.0 px
  Stage 2:  76.9 px
  Stage 3: 225.4 px

07 be307493-a2247ebf
  Stage 1:  71.6 px
  Stage 2:  47.3 px
  Stage 3: 176.2 px

08 c84f848e-2a5e0737
  Stage 1:  78.0 px
  Stage 2:  54.8 px
  Stage 3:  53.3 px

Aggregate Results

Stage 1
  matched pairs:        29
  mean row-x error:     89.19 px
  median row-x error:   76.20 px
  mean max-x error:    163.63 px
  mean positive conf:    0.213

Stage 2
  matched pairs:        27
  mean row-x error:     87.21 px
  median row-x error:   71.82 px
  mean max-x error:    166.18 px
  mean positive conf:    0.214

Stage 3
  matched pairs:        27
  mean row-x error:    249.43 px
  median row-x error:  113.09 px
  mean max-x error:    344.81 px
  mean positive conf:    0.205

Final Technical Interpretation

The final diagnostics support two conclusions simultaneously.

1. Late refinement is a real failure mode

Stage 3 is substantially worse than Stages 1 and 2 on the corrected BDD memorization set.

Aggregate mean row-x error rises from approximately:

Stage 1: 89 px
Stage 2: 87 px
Stage 3: 249 px

The same qualitative pattern was already visible in the synthetic native-target test, where Stages 1 and 2 reached approximately 2-4 px mean error while Stage 3 degraded to approximately 26 px.

Therefore the final refinement stage is not merely exposing an upstream BDD parser problem. It can actively degrade lane geometry after an earlier stage has produced a better fit.

2. Removing Stage 3 would not solve the BDD problem

Stages 1 and 2 are better than Stage 3, but they are still far too inaccurate on the eight-image BDD training set.

Approximately 87-89 px mean row-x error on the exact training images is not successful memorization.

Therefore the BDD failure cannot be reduced to one defective final refinement layer.

The remaining issue is broader:

The stock CLRerNet representation, matching/refinement behavior, and training assumptions are not a good fit for the current DriveScene formulation of BDD100K visible painted-lane segments.

That conclusion is intentionally narrower than saying "CLRerNet is bad" or "CLRerNet cannot ever work on BDD100K."

A materially different adaptation could still be investigated in future work, for example:

reconstructing / grouping short BDD marking contours into longer lane instances before supervision;

modifying refinement strategy;

changing assignment behavior;

changing the task definition;

training on a benchmark with CLRerNet-native lane-instance semantics as a control.

Those directions are now outside the justified scope of the current V2 Phase 1 milestone.

Final CLRerNet Go / No-Go Decision

Decision: NO-GO for further CLRerNet development in the current V2 phase.

The branch is now frozen as a documented unsuccessful BDD adaptation experiment.

Do not:

launch a 256-image CLRerNet run;

launch a 1,000-image CLRerNet run;

launch an 8,000-image CLRerNet run;

spend additional Phase 1 time rewriting the assigner;

redesign the refinement architecture;

create artificial long BDD lane continuation solely to fit CLRerNet's preferred semantics.

Reason:

The model cannot adequately memorize the corrected eight-image BDD task, and the final diagnostics show that both the early-stage fit and late-stage refinement behavior remain problematic.

Scaling the dataset would therefore be scientifically weak and would risk consuming the broader DriveScene project without first resolving the basic task mismatch.

Final CLRerNet Evidence Summary

The completed investigation can be summarized as:

Official CLRerNet source pinned                PASS
Native CUDA environment                       PASS
CLRerNet custom CUDA NMS                       PASS
MMCV/MMDetection CUDA ops                     PASS
Forward / backward / optimizer                PASS
ImageNet-pretrained DLA-34                    PASS

Original BDD parser semantics                 FAIL
  -> discarded poly2d C/L path types

Original BDD geometry interpretation          FAIL
  -> control points treated incorrectly

Stock-style bottom extrapolation on BDD       FAIL
  -> invented valid in-image supervision

Correct BDD C/L path decoder                  PASS
True visible-path reconstruction              PASS
Dataset-wide path-pattern audit               PASS
Stock 72-row coverage                         PASS
  -> 94.17% >=2 genuine contiguous rows
Segment-aware target packer                   PASS
501-image round-trip validation               PASS
  -> 1,854 encoded targets
  -> 0 failures
  -> max x error ~0.00003 px
Visual round-trip overlay                     PASS

Corrected BDD 8-image memorization            FAIL
Synthetic native-target loss minimization     PASS
Synthetic Stage-1 matched geometry            PASS
Synthetic Stage-2 matched geometry            PASS
Synthetic Stage-3 geometry                    DEGRADED
BDD Stage-1 matched geometry                  POOR
BDD Stage-2 matched geometry                  POOR
BDD Stage-3 matched geometry                  SEVERELY DEGRADED

Current CLRerNet-on-BDD formulation           NO-GO

Phase 1 Closeout Implication

The failed CLRerNet adaptation does not block DriveScene V2.

The semantic perception branch remains available and frozen:

V1 DeepLabV3 lane IoU: approximately 0.139

8k DeepLabV3 lane IoU: approximately 0.212

8k SegFormer-B2 best lane IoU: approximately 0.3524

8k SegFormer-B2 best foreground mIoU: approximately 0.5995

SegFormer-B2 remains the practical semantic road/lane perception baseline for downstream V2 work.

The structured-lane investigation is preserved as a negative engineering result rather than being hidden or endlessly tuned.

The next project phase should proceed to:

Phase 2 — camera calibration and metric geometry

This begins the transition from image-space perception toward metric scene understanding / the 3D portion of DriveScene.

Final-Report Requirement

The final V2 LaTeX report should preserve this entire adaptation sequence as an engineering finding.

The most important lesson is:

A model can have a functioning CUDA training loop, finite gradients, decreasing losses, valid checkpoints, and even apparently successful target conversion while still failing to learn useful geometry if the source annotation semantics and model's task representation are mismatched.

The CLRerNet investigation should therefore be presented as a rigorous negative result:

the initial adapter contained real geometry errors;

those errors were found and corrected;

the corrected targets were numerically and visually validated;

a tiny-set memorization test still failed;

a BDD-free synthetic test demonstrated that the network can learn simple native-style geometry;

matched-prior diagnostics showed accurate early synthetic refinement and later degradation;

the same analysis on BDD showed poor early-stage fit and severe Stage-3 degradation;

further scaling was rejected because the model could not satisfy the basic memorization sanity check.

This is a stronger engineering conclusion than either silently abandoning CLRerNet or spending uncontrolled compute trying to force it to work.

CLRerNet Branch Status

Frozen / closed for the current V2 milestone.

Future reopening requires a new, explicit hypothesis and a bounded experiment rather than additional tuning of the current formulation.

Phase 0 — Freeze V1
Phase 1 — Lane/road perception
Phase 2 — Calibration and metric geometry
Phase 3 — Occupancy/free space
Phase 4 — Custom temporal tracking
Phase 5 — Persistent world model
Phase 6 — Motion-state estimation
Phase 7 — Trajectory prediction
Phase 8 — Uncertainty and path conflict
Phase 9 — CARLA validation
Phase 10 — Personal generalization
Phase 11 — Ablations/failure database
Phase 12 — Final report, demo, and defense

## 2026-12-14 - Classical OpenCV lane investigation (post-closeout supplement)

Source conversation: Recover V1 Project State. User requested a bounded, isolated experiment to reproduce the classical lane demonstration on the same footage, check it against existing V1/V2 lane work, and document the outcome for V2. No changes to the frozen V2 model, no retraining, and no use of the 1,000-image BDD100K holdout were authorized. The work was performed in [LOCAL_ARCHIVE]/Downloads/ClassicalLane_Test_20261214; the full report is archived at docs/V2/artifacts/classical_lane_exploration.md. This is a Phase 1 supplemental negative/educational result, not a reopening of Phase 1 or a Phase 3 input change.

Eleven experiments are documented: clean/difficult/mountain video reproduction; parameter and temporal tests; semantic lane IoU; stronger line-segment/convergence detector; annotation semantics and false-acceptance diagnostic; oracle mask geometry; oracle support-density ablation; correctly associated lane-instance fitting; robust fitting under synthetic contamination; oracle row association; and adaptive vanishing-point ROI.

Key quantitative evidence:
- Clean highway accepted 1251/1260 (99.3%); difficult highway 100/484 (20.7%); mountain 563/1199 (47.0%). Acceptance is not accuracy.
- On the original 1,000-image BDD development set, historical-mask paint micro IoU .023699; corrected C/L mask .024196; fixed ego-boundary fit .004370 (historical mask).
- Stronger classical line-segment/convergence: .094347 micro IoU on the 800-image comparison subset after selection on 200 images. Entire development set had been explored; no independent test. Historical SegFormer-B2 lane IoU .3524 is on all 1,000 dev images; not a matched-subset head-to-head comparison.
- Default fitter accepted 131/1000 images; only 9/131 accepted pairs met an optimistic annotation proximity criterion. Adaptive ROI accepted 203/1000, with 20/1000 meeting that criterion. Neither is independently labeled ego-lane accuracy.
- Oracle all-lane masks: 66 accepted / 32 supported; thicker masks or lower support threshold did not resolve geometry failures.
- Oracle correctly associated instance quadratic fitting: .196 px MAE on 19,457 held interior rows. Synthetic 20% outlier contamination: LS 10.851 px vs RANSAC .943 px; oracle slope association 99.79% correct vs nearest 65.98%. Privileged inputs and synthetic noise are not deployable accuracy.
- Retain SegFormer for downstream use. A possible later hybrid uses learned evidence, explicit instance association, robust image-space fitting (RANSAC), and temporal uncertainty. Do not imply it has been implemented or evaluated. Need genuine ego-lane labels and common evaluation metrics before claiming improvement. No further classical tuning merely to increase acceptance or improve visual appearance.
- The recovered Phase 3 SegFormer checkpoint now exists (metric reproduction, not historical identical weights). It was not used in the classical experiments; a direct hybrid comparison remains open.

Full methods, paths, per-experiment metrics and caveats: docs/V2/artifacts/classical_lane_exploration.md. Keep the original experiment folder and raw results. The user requested that this investigation be recorded in Phase 1 before advancing.

## 2026-12-15 - Raw evidence preservation and visual review

User approved the revised 22-section illustrated Phase 1 chat review in principle and asked that raw evidence and all artwork be saved before PDF creation. Exported 35 numbered figures plus extra 10b: 25 conceptual and 11 measured figures, PNG/SVG, plus 14 unmodified original measured images. Figure 17 uses actual original screenshots. Saved full available recovery training/per-image data, DeepLab history, plot values and explicit formula/input/result table. Example relative lane IoU improvement (.2120-.1387)/.1387 = 52.847873% (display 52.8%). Full Phase 1 review index: phase1_visual_review.md. Original historical SegFormer weights/history gaps remain. No new training or Phase 1 PDF.

## 2026-12-15 - Phase 1-3 documentation closeout

# Phases 1-3 research and documentation closeout (2026-12-15)

User authorized Phase 2 PDF and asked to close Phases 1-3 unless explicitly reopened. Phase 2 PDF completed using the same template as Phases 1 and 3: 45 pages, all 52 numbered figures, 19 equation cards, 15 original measured images (86 distinct visual assets). Phase 1: 31 pages, 50 figures; Phase 3: 29 pages, 42 figures. Total 105 pages and 178 distinct embedded assets across the three guides. All 105 pages independently rendered and text extraction passed; both WSL and Windows copies hash-match. Phase 1 final corrected equation spacing rechecked visually. Phase 2 full contact sheet and selected full-size pages visually checked.

All 31 surviving original Phase 2 numerical files (including 11 CSVs) hash-match live source and both review mirrors. All 244 original CSV file entries in the shared raw evidence archive hash-match the original snapshot inventory. Phase 2 review plot inputs (376 entries), source data and formulas preserved. This verifies surviving files in scope; it does not assert recovery of missing historical data. No inference/training/tuning performed.

Closeout disposition: Phases 1-3 are closed as research development and documentation milestones, not as production or safety-qualified perception. Phase 1 unresolved structured lane topology/ego lane assignment and missing historical SegFormer weights/evaluation data; recovered weights separate. Phase 2 long-range errors and regression in 40-60 m holdout range; complete historical per-pixel holdout residuals not established as saved. Phase 3 occupied recall and false-FREE limitations; full dense intermediate outputs per frame not retained. Targeted frozen replays may be useful later with approval, never silently replacing original results or tuning consumed holdout data. Independent off-device backup still needed. Technical study and interview defense can occur after closeout. No Phase 4 work authorized by this closeout.

Publication reminder: consider 12 short modular V2 videos, individual thumbnails/titles, a playlist and optional V1 split; brainstorming only, no video edits authorized. See publication_ideas.md.

PDFs are saved inside each phase's existing Windows Downloads review graphics folder in its technical_study_guide subfolder. See phase1_2_3_document_closeout_qa.json for exact paths/hashes.

2026-12-16: Retrospective media gaps addressed after Phase 7 completion. 18 new videos (6 each Phase 1, Phase 2 and A6), fully decoded, 90 total indexed MP4 files including 72 earlier sample-checked files. Three shared day/rain/night nuScenes scenes for Phase1 recovered SegFormer and Phase2 frozen adapted metric-depth replay; A6 uses three frozen velocity case scenes with exact saved error parity. Original keyframes, integer semantic masks, dense metric depth arrays, sparse LiDAR references, object geometry samples, timestamps and overlay stills retained. Phase 1 historical original weights remain missing; recovered model is explicitly labeled. Phase 2 annotation boxes are scaffolding rather than detector predictions; neither replay replaces original evaluation. New exports use timestamp-aware 10 FPS held camera keyframes. Windows per-phase real_scene_media_20261216 folders and master Downloads/DriveScene_Retrospective_Media_Index. Source and manifests in docs/V2/artifacts/retrospective_media_20261216. No training/tuning, no PDF modifications, no Phase 8. External backup and publication licensing remain outstanding.
