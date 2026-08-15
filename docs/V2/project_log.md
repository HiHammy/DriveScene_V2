# DriveScene V2 Project Log

## 2026-08-10 — V2 Initialization

### V1 Freeze

Completed the transition from DriveScene V1 to V2.

V1 was frozen on the `main` branch and tagged:

```text
v1.0-final

```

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
