# Historical project log (public path-normalized copy)

The log preserves original milestone statements, including then-pending PDFs. The phase README records current publication status.

# DriveScene V2 — Phase 2 Project Log

## Phase 2 — Calibration and Metric Geometry

### Problem Statement

Phase 1 operated primarily in image coordinates: pixels, masks, lane geometry,
and detections.

Phase 2 begins the transition from image-space perception to physical scene
geometry.

The central question is:

> Given a monocular camera image and known camera calibration, can DriveScene
> estimate where relevant scene points and actors are located in physically
> meaningful ego-centric coordinates?

This phase must establish trustworthy camera geometry before later phases use
positions for occupancy, tracking, velocity, trajectory prediction, or
risk-related reasoning.

### Required Phase 2 Work

1. Select a calibrated metric driving dataset after a feasibility study.
2. Document:
   - image coordinate frame
   - camera coordinate frame
   - ego/vehicle coordinate frame
   - camera intrinsics
   - camera extrinsics
   - units and sign conventions
3. Implement and test projection / back-projection utilities.
4. Validate transforms using known ground-truth points.
5. Establish a relative-depth baseline.
6. Convert to and validate metric distance only where calibration and
   ground truth support meter-level claims.
7. Create development and untouched final-evaluation splits.

### Hard Rule

No meter-level claim is valid unless it is supported by calibration and
ground-truth validation.

### Phase 1 Input

Phase 1 is frozen.

Primary downstream semantic perception baseline:

- SegFormer-B2 best lane IoU: approximately 0.3524
- SegFormer-B2 best foreground mIoU: approximately 0.5995

CLRerNet-on-BDD adaptation is frozen as a documented negative result.

### Initial Phase 2 Status

Status: STARTED

Immediate task:

> Perform a small feasibility study of candidate calibrated metric datasets
> before selecting the Phase 2 dataset.

---

# 2026-08-19 — Phase 2 Initialization and Camera-Geometry Validation

## Dataset Strategy

BDD100K remains part of DriveScene V2 for continuity with V1, including segmentation, detection, tracking, difficult real-world scenes, and failure analysis.

BDD100K alone does not provide sufficient calibrated metric 3D ground truth to validate claims such as object distance in meters.

Phase 2 therefore adds nuScenes as a calibrated metric-geometry dataset.

Dataset roles:

- BDD100K
  - continuity with V1
  - real-world semantic perception
  - detection/tracking comparisons
  - failure and domain analysis
  - qualitative application of later geometry/world-model components

- nuScenes
  - camera intrinsics and extrinsics
  - ego pose
  - metric 3D annotations
  - quantitative validation of coordinate transforms
  - quantitative validation of object localization
  - later temporal/motion ground truth where appropriate

- CARLA
  - exact controlled ground truth
  - later localization, occupancy, persistence, motion, trajectory, and path-conflict validation

Important architectural rule:

nuScenes is an additional metric-validation dataset, not a replacement for BDD100K.

The DriveScene research goal remains camera-centric. Extra nuScenes sensor information can be used as ground truth without becoming an inference input.

---

## Phase 2 Environment

Created dedicated environment:

    .venv-phase2
    Python 3.10.12

The environment is intentionally separate from the frozen CLRerNet environment so Phase 2 dependencies cannot disturb the Phase 1 investigation.

Installed and verified:

    nuscenes-devkit

Import test:

    nuScenes devkit import OK

Result: PASS

---

## nuScenes Mini Dataset

Downloaded the official nuScenes v1.0-mini dataset.

Dataset root:

    [LOCAL_ARCHIVE]/datasets/nuscenes

Compressed archive:

    v1.0-mini.tgz
    approximately 3.9 GB

The dataset is stored outside the DriveScene Git repository.

Available filesystem space before extraction:

    approximately 930 GB

Extracted structure confirmed:

    maps/
    samples/
    sweeps/
    v1.0-mini/

The nuScenes devkit successfully loaded the mini dataset.

Loaded records:

    Scenes:              10
    Samples:             404
    Sample-data records: 31,206
    Sample annotations:  18,538

Result: PASS

---

## Initial CAM_FRONT Calibration Inspection

Selected the first synchronized sample in nuScenes mini.

CAM_FRONT image:

    samples/CAM_FRONT/n015-2018-07-24-11-22-45+0800__CAM_FRONT__1532402927612460.jpg

Resolution:

    1600 x 900

Camera intrinsic matrix K:

    [1266.417203046554, 0.0,               816.2670197447984]
    [0.0,               1266.417203046554, 491.50706579294757]
    [0.0,               0.0,               1.0]

Therefore:

    fx = 1266.4172 px
    fy = 1266.4172 px
    cx = 816.2670 px
    cy = 491.5071 px

Geometric image center:

    (800.0, 450.0)

Calibrated principal point:

    (816.2670, 491.5071)

Offset from geometric center:

    +16.267 px horizontally
    +41.507 px vertically

This confirms that DriveScene should use actual camera calibration rather than assuming the optical center equals width/2 and height/2.

Camera translation relative to ego:

    [1.70079118954,
     0.0159456324149,
     1.51095763913] m

Camera rotation relative to ego quaternion:

    [0.4998015430569128,
     -0.5030316162024876,
     0.4997798114386805,
     -0.49737083824542755]

Example ego global position:

    [411.4199861830012,
     1181.197175631848,
     0.0] m

Example ego global orientation quaternion:

    [0.5720063498929273,
     -0.0021434844534272707,
     0.011564094980151613,
     -0.8201648693182716]

---

## Principal-Point Visual Sanity Check

Created:

    src/v2/inspect_nuscenes_camera.py

Output:

    results/v2/phase2_camera_calibration/cam_front_principal_point.jpg

Visualization:

- green cross = geometric image center
- red cross = calibrated principal point

Observed principal-point location matched the calibration metadata.

Result: PASS

Important interpretation:

The principal point is where the camera optical axis intersects the image plane. It is not automatically the road horizon or vanishing point.

---

## Official nuScenes 3D Ground-Truth Reference

The official nuScenes renderer was used to project its metric 3D annotations onto the same CAM_FRONT image.

Output:

    results/v2/phase2_camera_calibration/cam_front_official_3d_boxes.png

These boxes are:

- not YOLO predictions
- not DriveScene predictions
- not manually drawn 2D boxes

They are nuScenes ground-truth 3D boxes projected into the camera using known calibration.

This image is treated as an answer-key/reference visualization for validating our own geometry implementation.

---

## Manual 3D Center Projection

Created:

    src/v2/validate_nuscenes_projection.py

Implemented manually:

    GLOBAL 3D annotation center
        ->
    GLOBAL to EGO
        ->
    EGO to CAMERA
        ->
    camera XYZ
        ->
    intrinsic matrix K
        ->
    image pixel (u, v)

For inverse rigid transformations, translation is removed and the inverse rotation is applied.

Selected visible pedestrian camera coordinates:

    X = -4.2004 m
    Y = -1.0912 m
    Z = 12.6909 m

Output:

    results/v2/phase2_camera_calibration/cam_front_manual_projection.jpg

The manually calculated image point landed in the expected scene region.

Result: PASS

Important interpretation:

Z = 12.69 m is forward depth along the camera optical axis.

It is not necessarily identical to Euclidean range:

    sqrt(X^2 + Y^2 + Z^2)

No monocular depth was predicted here. The 3D point itself came from nuScenes ground truth.

---

## Numerical Transform Validation Against Official nuScenes Devkit

Created:

    src/v2/validate_nuscenes_transform_against_devkit.py

Purpose:

Validate DriveScene's independently implemented:

    GLOBAL -> EGO -> CAMERA

transform against the official nuScenes devkit camera-frame coordinates.

Number of annotations compared:

    48

Results:

    Mean XYZ difference [m]:    0.000000000000
    Maximum XYZ difference [m]: 0.000000000000

For every tested annotation, DriveScene's camera-frame XYZ matched the official nuScenes result to the printed numerical precision.

Result: PASS

This is substantially stronger evidence than visual inspection alone.

Claim boundary:

This validates our software transform and coordinate conventions against the official devkit using the same calibration metadata.

It does NOT yet validate:

- monocular depth estimation
- learned object localization
- meter-level prediction accuracy from image pixels
- dataset-wide localization performance
- physical sensor calibration accuracy

---

## Manual Full 3D Bounding-Box Projection

Created:

    src/v2/project_nuscenes_box_manually.py

The script independently constructs a complete metric 3D cuboid using:

- ground-truth center
- width
- length
- height
- ground-truth orientation

Processing chain:

    metric box dimensions
        ->
    construct 8 box corners
        ->
    rotate into global orientation
        ->
    translate to global object position
        ->
    GLOBAL -> EGO
        ->
    EGO -> CAMERA
        ->
    project through K
        ->
    connect projected corners as wireframe

Selected object:

    vehicle.truck

Ground-truth dimensions:

    width  = 2.877 m
    length = 10.201 m
    height = 3.595 m

Camera-frame forward depth of center:

    14.845 m

Projected corners:

    0 (438.57, 340.77)
    1 (622.30, 345.22)
    2 (617.79, 573.16)
    3 (434.56, 569.42)
    4 (68.65, 203.35)
    5 (446.88, 213.31)
    6 (438.68, 679.09)
    7 (62.56, 672.09)

Output:

    results/v2/phase2_camera_calibration/cam_front_manual_3d_box.jpg

Visual inspection showed that the manually projected magenta cuboid aligned with the large truck and reproduced the expected perspective geometry.

Result: PASS

---

## Phase 2 Milestone Reached

Initial calibration and projection foundation:

    [PASS] Dedicated Phase 2 environment
    [PASS] nuScenes devkit installation
    [PASS] nuScenes mini dataset loading
    [PASS] CAM_FRONT intrinsic inspection
    [PASS] camera extrinsic inspection
    [PASS] ego-pose inspection
    [PASS] principal-point visual check
    [PASS] official 3D-box reference rendering
    [PASS] manual single-point 3D projection
    [PASS] numerical transform validation against official devkit
    [PASS] manual full 3D bounding-box projection

Validated transform chain:

    GLOBAL
       |
       v
    EGO
       |
       v
    CAMERA
       |
       v
    IMAGE

This establishes the coordinate-system plumbing needed by later metric localization, occupancy, temporal tracking, world state, motion estimation, and trajectory prediction.

---

## What Has NOT Been Solved Yet

This milestone must not be confused with monocular 3D estimation.

At this stage DriveScene uses known nuScenes metric 3D annotations as input to validate projection mathematics.

DriveScene has NOT yet demonstrated that it can infer an object's metric depth from the camera image itself.

The following claims are therefore NOT currently supported:

- DriveScene predicts object distance accurately.
- DriveScene reconstructs metric 3D objects from monocular images.
- DriveScene achieves meter-level object localization.

The currently supported claim is:

DriveScene's custom coordinate-transform and camera-projection implementation reproduces official nuScenes camera-frame geometry for the tested sample and correctly projects known metric 3D annotations into image coordinates.

---

## Next Phase 2 Work

Planned progression:

1. Refactor validated geometry into reusable coordinate/camera utilities.
2. Validate transforms across multiple samples and scenes.
3. Define development and untouched final-evaluation splits.
4. Establish metric ground-truth extraction for relevant actors.
5. Establish a relative-depth baseline.
6. Evaluate a monocular depth method.
7. Convert supported depth outputs into object-level metric localization.
8. Compare predicted metric depth/position against nuScenes ground truth.
9. Report error versus true range and preserve representative failures.
10. Apply the camera-centric system to BDD100K with appropriately weaker metric claims where calibration/ground truth are unavailable.

## 2026-08-21 — Dataset-Wide Camera Transform Validation

The initial GLOBAL -> EGO -> CAMERA coordinate-transform validation had previously been performed on one CAM_FRONT keyframe containing 48 3D annotations.

To ensure that the successful result was not specific to a single frame, the validation was expanded across every CAM_FRONT keyframe in nuScenes v1.0-mini.

Created:

    src/v2/validate_nuscenes_transforms_multiscene.py

Test coverage:

    Scenes checked:             10
    CAM_FRONT keyframes:        404
    3D box centers compared:    5,364

For every ground-truth annotation returned by the official nuScenes camera-frame API, DriveScene independently transformed the annotation center through:

    GLOBAL
       ->
    EGO
       ->
    CAMERA

The resulting camera-frame XYZ coordinate was compared numerically against the official nuScenes devkit result.

Results:

    Mean XYZ difference:    0.000000000000027 m
    Median XYZ difference:  0.000000000000018 m
    Maximum XYZ difference: 0.000000000000285 m

Configured tolerance:

    1e-9 m

Result:

    PASS

All 5,364 tested transforms agreed with the official nuScenes implementation well within the specified tolerance.

The remaining differences are at floating-point numerical precision and are not physically meaningful localization errors.

### Conclusion

The custom DriveScene GLOBAL -> EGO -> CAMERA transformation implementation is considered validated for the nuScenes-mini CAM_FRONT benchmark.

The transform implementation should now be treated as frozen infrastructure unless a later experiment produces evidence of an error.

Important claim boundary:

This validation proves coordinate-transform correctness against the official nuScenes implementation.

It does NOT prove monocular depth or metric localization accuracy because the 3D coordinates used in this test came from nuScenes ground truth.

### Phase 2 Status

Completed:

    [PASS] Calibrated metric dataset selected
    [PASS] Camera intrinsics inspected
    [PASS] Camera extrinsics inspected
    [PASS] Principal-point sanity check
    [PASS] Manual GLOBAL -> EGO -> CAMERA transform
    [PASS] Manual 3D -> image projection
    [PASS] Manual full 3D cuboid projection
    [PASS] Single-frame numerical validation
    [PASS] Multi-scene numerical validation
           404 keyframes / 5,364 objects / 10 scenes

Next major task:

    CAMERA IMAGE
         ->
    RELATIVE DEPTH ESTIMATION
         ->
    METRIC DEPTH / OBJECT LOCALIZATION
         ->
    COMPARE AGAINST NUSCENES GROUND TRUTH

    # 2026-08-21 — Relative and Metric Depth Baselines

## Transition From Geometry Validation to Monocular Depth

After validating the camera-coordinate infrastructure, Phase 2 moved from using known nuScenes 3D coordinates as projection inputs to estimating scene depth directly from monocular RGB images.

Important distinction:

    Geometry-validation stage:
        nuScenes supplied the known 3D answer
            ->
        DriveScene transformed/projected that answer

    Depth-estimation stage:
        CAM_FRONT RGB image only
            ->
        Depth Anything V2
            ->
        estimated scene depth

nuScenes 3D annotations and LiDAR are used only as evaluation ground truth.

They are NOT inference inputs to the depth model.

This preserves the camera-centric / monocular DriveScene architecture.

---

## Phase 2 PyTorch / CUDA Environment

Added GPU-enabled PyTorch to:

    .venv-phase2

Validated configuration:

    PyTorch:        2.5.0+cu121
    CUDA:           available
    CUDA version:   12.1
    GPU:            NVIDIA GeForce RTX 2080 SUPER

Result:

    PASS

---

## Depth Anything V2 Integration

Cloned the official Depth Anything V2 repository under:

    third_party/Depth-Anything-V2

Pinned repository commit:

    a561b849ebae10a6f5ef49e26c83cbbcd36c71bf

Downloaded the official relative-depth Small / ViT-S checkpoint:

    third_party/Depth-Anything-V2/checkpoints/
    depth_anything_v2_vits.pth

Checkpoint size:

    approximately 95 MB

The initial OpenCV installation pulled NumPy 2.x, which conflicted with nuscenes-devkit.

Conflict observed:

    nuscenes-devkit 1.2.0 requires numpy < 2.0.0

Environment was repaired and pinned to:

    numpy == 1.26.4
    opencv-python == 4.10.0.84

Validation:

    pip check -> No broken requirements found.

Depth Anything V2 import:

    PASS

nuScenes import:

    PASS

The repeated message:

    xFormers not available

is informational; inference successfully runs using the standard PyTorch implementation.

---

## First Image-Only Relative-Depth Inference

The same CAM_FRONT image used during calibration validation was processed using the pretrained Depth Anything V2 Small relative-depth model.

Input:

    CAM_FRONT RGB image only

Output:

    results/v2/phase2_relative_depth/
    n015-2018-07-24-11-22-45+0800__CAM_FRONT__1532402927612460.png

The generated depth visualization qualitatively showed expected scene structure:

    nearby truck / nearby road -> stronger near response
    mid-range traffic          -> intermediate response
    distant traffic/background -> weaker/far response
    sky                        -> very far response

This was the first Phase 2 experiment in which spatial/depth information was inferred from the image rather than supplied by nuScenes ground truth.

Important limitation:

Relative-depth values are NOT meters.

Result:

    QUALITATIVE PASS

---

## Single-Frame Relative-Depth Ordering Diagnostic

Created:

    src/v2/evaluate_relative_depth_single_frame.py

Purpose:

Test whether the camera-only relative-depth output correctly orders physically nearer and farther vehicles.

For each sufficiently visible vehicle:

    1. nuScenes supplied true camera-frame forward depth Z only for evaluation.
    2. The vehicle's 3D center was projected into the image.
    3. A small image patch around that location was sampled from the Depth Anything relative-depth map.
    4. Vehicle pairs separated by at least 2 m were tested for correct near/far ordering.

Results:

    Vehicles evaluated:                     7
    Pairwise comparisons >= 2 m:           20
    Correct comparisons:                   16
    Ordering accuracy:                  80.00%

The result was encouraging but too small to support a development-set claim.

---

## nuScenes Phase 2 Development / Holdout Split

Before expanding the depth experiments, a scene-level split was frozen to prevent evaluation leakage.

Created:

    src/v2/create_nuscenes_phase2_split.py

Saved:

    results/v2/phase2_splits/
    nuscenes_mini_scene_split.json

Policy:

    8 development scenes
    2 untouched final-evaluation scenes

The scene already used during calibration and early depth experiments was forced into development.

Previously inspected scene:

    scene-0061

Development scenes:

    scene-0061
    scene-0655
    scene-0757
    scene-0796
    scene-0916
    scene-1077
    scene-1094
    scene-1100

LOCKED final-evaluation scenes:

    scene-0103
    scene-0553

These two holdout scenes must not be inspected or used for model/hyperparameter decisions before final Phase 2 evaluation.

---

## Development-Set Relative-Depth Evaluation

Created:

    src/v2/evaluate_relative_depth_development.py

Evaluation coverage:

    Development scenes:             8
    CAM_FRONT keyframes:           323
    Usable vehicle observations:  1,303
    Holdout scenes evaluated:        0

Pairwise comparisons were restricted to objects within the SAME image.

This is important because relative-depth score magnitude is not assumed to have a globally consistent metric scale across unrelated frames.

Results:

    Minimum true separation: >= 2 m
        Correct:   2,312 / 2,502
        Accuracy: 92.41%

    Minimum true separation: >= 5 m
        Correct:   2,105 / 2,242
        Accuracy: 93.89%

    Minimum true separation: >= 10 m
        Correct:   1,738 / 1,817
        Accuracy: 95.65%

Saved:

    results/v2/phase2_relative_depth_dev/
    development_vehicle_depth_samples.csv

    results/v2/phase2_relative_depth_dev/
    development_frame_summary.csv

### Relative-Depth Conclusion

Depth Anything V2 Small demonstrates strong zero-shot relative-depth ordering on the nuScenes development split.

Accuracy increases as the physical separation between vehicles grows:

    92.41%  >= 2 m separation
    93.89%  >= 5 m separation
    95.65%  >= 10 m separation

Result:

    RELATIVE DEPTH BASELINE: PASS

Important claim boundary:

These results support near/far ordering.

They do NOT support meter-level localization.

No Depth Anything weights were trained or fine-tuned by DriveScene for these experiments.

---

# Metric-Depth Baseline

## Official Metric Model

Downloaded the official Depth Anything V2 Metric VKITTI Small / ViT-S checkpoint:

    third_party/Depth-Anything-V2/metric_depth/checkpoints/
    depth_anything_v2_metric_vkitti_vits.pth

Checkpoint size:

    approximately 95 MB

This pretrained model directly outputs a metric-depth map in meters.

Configuration:

    max_depth = 80 m

No DriveScene training or fine-tuning was performed.

---

## Initial Single-Frame Metric Diagnostic

The first metric-depth map was generated for the previously used CAM_FRONT image.

Output:

    results/v2/phase2_metric_depth_single/
    n015-2018-07-24-11-22-45+0800__CAM_FRONT__1532402927612460_raw_depth_meter.npy

Initial comparison against nuScenes 3D-box-center depth:

    Vehicles evaluated:        7
    MAE:                  13.164 m
    Median AE:            11.160 m
    Mean relative error:   28.29%

This was treated only as a diagnostic because a monocular depth model estimates the visible surface at a pixel, while a nuScenes annotation provides the center of a 3D bounding box.

---

## Focal-Length Scaling Hypothesis

A simple focal-length correction was tested because the metric checkpoint was trained on Virtual KITTI while nuScenes uses different camera intrinsics.

Approximate values:

    nuScenes focal length:        1266.417 px
    VKITTI reference focal:        725.009 px
    simple focal ratio:              1.7468

The raw metric output was multiplied by this ratio.

Results:

    RAW
        MAE:                  13.164 m
        Median AE:            11.160 m
        Mean relative error:   28.29%

    FOCAL-SCALED
        MAE:                  32.510 m
        Median AE:            44.635 m
        Mean relative error:   88.92%

Conclusion:

    SIMPLE FOCAL-RATIO SCALING: REJECTED

The naive correction significantly worsened the result and is not used as the Phase 2 metric-depth solution.

---

## 3D Box-Surface Hypothesis

A second hypothesis was tested:

Perhaps metric-depth error appeared artificially high because the model predicts a visible surface while the evaluation used the object's 3D box center.

Created:

    src/v2/evaluate_metric_depth_surface_single_frame.py

For each vehicle, the camera ray through the projected box center was intersected with the true oriented nuScenes 3D cuboid.

This produced the first ray-to-box surface depth.

Results:

    Box-center comparison:
        MAE:       13.164 m
        Median AE: 11.160 m

    Ray-to-box-surface comparison:
        MAE:       14.849 m
        Median AE: 13.145 m
        Mean relative error: 40.37%

Conclusion:

    BOX-SURFACE CORRECTION HYPOTHESIS: REJECTED

The poorer metric performance could not be explained by simply replacing box-center depth with cuboid-front-surface depth.

The cuboid is itself an approximation of physical object geometry and is not the preferred ground truth for dense surface depth.

---

# LiDAR-Based Metric Ground Truth

## Motivation

nuScenes provides LIDAR_TOP measurements of actual physical surfaces.

Therefore the metric-depth evaluation was changed from abstract 3D-box geometry to projected LiDAR surface measurements.

Important architectural rule:

    MODEL INPUT:
        CAM_FRONT RGB only

    EVALUATION ONLY:
        LIDAR_TOP metric measurements

LiDAR is an answer key / measuring instrument.

LiDAR is NOT an input to the DriveScene monocular depth model.

---

## LiDAR -> Camera Projection

Created:

    src/v2/evaluate_metric_depth_lidar_single_frame.py

The transform accounts for the fact that LiDAR and camera measurements may occur at different timestamps:

    LIDAR sensor
        ->
    ego frame at LiDAR timestamp
        ->
    global frame
        ->
    ego frame at camera timestamp
        ->
    CAM_FRONT frame
        ->
    image pixels

For duplicate LiDAR returns mapping to the same integer image pixel, the nearest measured surface was retained.

Single-frame coverage:

    Raw LIDAR_TOP points:                  34,688
    Projected inside CAM_FRONT:             3,060
    Unique image pixels compared:           3,051

A visual LiDAR overlay was saved:

    results/v2/phase2_metric_depth_lidar/
    single_frame_lidar_projected_overlay.jpg

Visual inspection showed projected LiDAR returns aligning plausibly with:

    road surface
    nearby truck
    vehicles
    construction barriers
    surrounding scene structure

Result:

    LIDAR -> CAMERA PROJECTION SANITY: PASS

---

## Single-Frame Metric Depth vs LiDAR

Depth Anything V2 Metric received only the RGB image.

Projected LiDAR was used as measured physical depth ground truth.

Single-frame results:

    Comparisons:             3,051
    MAE:                     5.814 m
    Median AE:               4.268 m
    RMSE:                    7.703 m
    Mean relative error:    40.58%
    Delta1 (<1.25x):        10.39%

Error by measured range:

    1-10 m
        n = 1,201
        MAE = 2.990 m

    10-20 m
        n = 1,098
        MAE = 5.269 m

    20-40 m
        n = 628
        MAE = 10.687 m

    40-60 m
        n = 96
        MAE = 10.626 m

    60-80 m
        n = 28
        MAE = 22.550 m

This suggested substantial metric-scale error, particularly at longer range.

The experiment was then expanded across the complete development split.

---

# Development-Set Metric Depth vs LiDAR

Created:

    src/v2/evaluate_metric_depth_development_lidar.py

Evaluation coverage:

    Development scenes:              8
    CAM_FRONT keyframes:           323
    Holdout scenes touched:          0
    LiDAR/image comparisons: 1,005,804

The metric model received only:

    CAM_FRONT RGB

Ground truth was:

    projected LIDAR_TOP camera-frame Z depth

Overall development results:

    MAE:                     6.526 m
    Median absolute error:   3.300 m
    RMSE:                   10.394 m
    Mean relative error:    36.45%
    Delta1 (<1.25x):        29.61%

Error by true LiDAR depth:

    1-10 m
        n = 420,435
        MAE = 2.472 m
        Median AE = 2.240 m
        Mean relative error = 37.50%
        Delta1 = 19.31%

    10-20 m
        n = 255,551
        MAE = 4.989 m
        Median AE = 3.933 m
        Mean relative error = 35.01%
        Delta1 = 40.10%

    20-40 m
        n = 240,057
        MAE = 9.991 m
        Median AE = 8.613 m
        Mean relative error = 35.28%
        Delta1 = 34.10%

    40-60 m
        n = 69,297
        MAE = 18.154 m
        Median AE = 15.542 m
        Mean relative error = 37.57%
        Delta1 = 40.03%

    60-80 m
        n = 20,464
        MAE = 28.976 m
        Median AE = 27.235 m
        Mean relative error = 42.85%
        Delta1 = 22.40%

Saved:

    results/v2/phase2_metric_depth_dev_lidar/
    development_frame_summary.csv

    results/v2/phase2_metric_depth_dev_lidar/
    development_depth_bin_summary.csv

    results/v2/phase2_metric_depth_dev_lidar/
    development_summary.json

---

## Metric-Depth Conclusion

The zero-shot pretrained Depth Anything V2 Metric VKITTI Small model does NOT transfer cleanly to nuScenes as an accurate meter-level depth estimator.

The development result shows:

    strong relative-depth ordering

but

    substantial absolute metric-scale error

especially at medium and long range.

Observed development performance:

    Relative depth ordering:
        92.41% >= 2 m separation
        93.89% >= 5 m separation
        95.65% >= 10 m separation

    Metric depth:
        MAE = 6.526 m
        RMSE = 10.394 m
        Mean relative error = 36.45%
        Delta1 = 29.61%

This distinction is an important Phase 2 engineering result:

    understanding which object is nearer
        !=
    correctly estimating its distance in meters

---

## Current Phase 2 Interpretation

The current evidence supports:

    [PASS] camera calibration / coordinate transforms
    [PASS] relative-depth estimation
    [PASS] quantitative relative-depth ordering
    [PASS] LiDAR-ground-truth projection and evaluation infrastructure
    [PASS] metric-depth model execution

The current evidence does NOT support:

    [FAIL] zero-shot metric-depth accuracy adequate for trustworthy
           DriveScene meter-level localization

Rejected hypotheses / approaches:

    [REJECTED] naive focal-ratio correction
    [REJECTED] box-center error explained solely by visible-surface mismatch
    [REJECTED] oriented cuboid ray-intersection as superior depth ground truth

Preferred metric ground truth:

    projected nuScenes LiDAR surface depth

---

## Training Status

No training or fine-tuning has been performed during Phase 2 so far.

Depth Anything V2 relative and metric networks are pretrained models.

The metric-depth development result now provides evidence that calibration, adaptation, or fine-tuning may be justified rather than being added merely for complexity.

Any learned adaptation must use DEVELOPMENT scenes only.

The following scenes remain untouched:

    scene-0103
    scene-0553

They are reserved for final evaluation.

---

## Immediate Next Decision

The next Phase 2 question is:

Can metric scale be substantially improved using only development data without destroying the strong relative-depth structure?

Candidate next experiments may include:

    1. simple learned global scale / shift calibration
    2. calibration conditioned on camera geometry
    3. more robust per-image or scene-level scale estimation where defensible
    4. fine-tuning a metric-depth model on development supervision if simpler
       calibration is insufficient

The next experiment should begin with the simplest defensible calibration baseline before modifying neural-network weights.

Final holdout scenes must remain untouched until the metric-depth method and hyperparameters are frozen.

# 2026-08-21 — Metric-Depth Calibration Diagnostics and Decision

## Motivation

The zero-shot Depth Anything V2 Metric VKITTI Small baseline showed useful monocular structure but weak absolute metric accuracy on nuScenes.

Development-set baseline:

    323 CAM_FRONT frames
    1,005,804 LiDAR/image depth comparisons

    MAE:                     6.526 m
    Median absolute error:   3.300 m
    RMSE:                   10.394 m
    Mean relative error:    36.45%
    Delta1 (<1.25x):        29.61%

Before modifying neural-network weights, Phase 2 tested whether the error could be explained and corrected by simple calibration.

The guiding principle was to try the simplest defensible correction first and stop escalating post-processing complexity if it failed to generalize.

---

## Internal Metric-Depth Calibration Split

Created:

    src/v2/create_nuscenes_metric_calibration_split.py

The existing eight Phase 2 development scenes were split at the SCENE level into:

    6 calibration scenes
    2 internal-validation scenes

The two final Phase 2 holdout scenes remained untouched.

Calibration scenes:

    scene-0061
    scene-0757
    scene-0916
    scene-1077
    scene-1094
    scene-1100

Internal-validation scenes:

    scene-0655
    scene-0796

Final evaluation holdout:

    scene-0103
    scene-0553

The heavily inspected scene-0061 was intentionally forced into the calibration set rather than internal validation.

Saved:

    results/v2/phase2_splits/
    nuscenes_metric_calibration_split.json

Final holdout scenes touched:

    0

---

## Global Scale and Affine Calibration

Created:

    src/v2/evaluate_metric_depth_calibration.py

The pretrained metric-depth network remained unchanged.

The following mappings were fitted using ONLY the six calibration scenes:

    A. Raw
        corrected = prediction

    B. Global scale
        corrected = a * prediction

    C. Global affine
        corrected = a * prediction + b

Fitted values:

    Scale-only:
        a = 1.03230305

    Affine:
        a = 0.86367578
        b = 3.96837675 m

Internal-validation coverage:

    Frames:            81
    LiDAR comparisons: 244,639

### Internal-Validation Results

RAW:

    MAE:                     6.015 m
    Median AE:               3.768 m
    RMSE:                    8.439 m
    Mean relative error:    42.38%
    Delta1:                 19.87%

GLOBAL SCALE:

    MAE:                     6.518 m
    Median AE:               4.266 m
    RMSE:                    8.924 m
    Mean relative error:    46.46%
    Delta1:                 16.04%

GLOBAL SCALE + OFFSET:

    MAE:                     7.287 m
    Median AE:               5.662 m
    RMSE:                    8.808 m
    Mean relative error:    62.68%
    Delta1:                 16.71%

Conclusion:

    GLOBAL SCALE:          REJECTED
    GLOBAL SCALE + OFFSET: REJECTED

Both corrections degraded internal-validation performance.

Therefore the metric-domain mismatch cannot be explained by a single global multiplicative or affine correction.

---

## Signed-Residual Diagnostic

Created:

    src/v2/diagnose_metric_depth_residuals.py

Purpose:

Determine whether the metric model exhibits a consistent physical bias as a function of true range or whether the error is primarily scene dependent.

Signed error definition:

    residual = predicted depth - true LiDAR depth

Therefore:

    positive residual -> model predicts TOO FAR
    negative residual -> model predicts TOO CLOSE

### Overall Residuals

Calibration scenes:

    Mean signed error:   -1.752 m
    Median signed error: +1.799 m
    Median pred / true:   1.204
    MAE:                  6.690 m

Internal validation:

    Mean signed error:   +4.247 m
    Median signed error: +3.445 m
    Median pred / true:   1.396
    MAE:                  6.015 m

### Residual by True Depth

CALIBRATION:

    1-10 m:
        mean error   +1.981 m
        median error +1.975 m
        median P/T    1.327

    10-20 m:
        mean error   +1.850 m
        median error +2.348 m
        median P/T    1.181

    20-40 m:
        mean error   -4.278 m
        median error -4.818 m
        median P/T    0.812

    40-60 m:
        mean error   -18.720 m
        median error -22.138 m
        median P/T     0.530

    60-80 m:
        mean error   -34.656 m
        median error -34.346 m
        median P/T     0.491

INTERNAL VALIDATION:

    1-10 m:
        mean error   +3.215 m
        median error +2.772 m
        median P/T    1.441

    10-20 m:
        mean error   +6.655 m
        median error +4.871 m
        median P/T    1.363

    20-40 m:
        mean error   +7.401 m
        median error +5.818 m
        median P/T    1.227

    40-60 m:
        mean error   -1.180 m
        median error -0.817 m
        median P/T    0.983

    60-80 m:
        mean error   -12.837 m
        median error -12.123 m
        median P/T     0.823

### Scene Dependence

Calibration-scene mean signed errors ranged approximately from:

    +3.305 m
    to
    -7.435 m

Examples:

    scene-0061: +3.191 m
    scene-0757: +3.305 m
    scene-0916: +2.380 m

    scene-1077: -6.830 m
    scene-1094: -7.435 m
    scene-1100: -5.292 m

Internal validation:

    scene-0655: +4.660 m
    scene-0796: +3.852 m

### Residual Diagnostic Conclusion

The metric-depth error exhibits BOTH:

    1. systematic range compression
    2. meaningful scene dependence

Broadly:

    nearby surfaces tend to be predicted too far away

while

    sufficiently distant surfaces tend to be predicted too close

The crossover distance changes by scene.

This explains why a single global scale or affine correction does not generalize.

Result:

    RANGE-COMPRESSION HYPOTHESIS: SUPPORTED

but

    A UNIVERSAL GLOBAL CALIBRATION MODEL: NOT SUPPORTED

---

## Monotonic Nonlinear Calibration

Because the signed-residual diagnostic showed systematic depth-range compression, one final nonlinear calibration baseline was allowed before considering neural-network adaptation.

Created:

    src/v2/evaluate_metric_depth_monotonic_calibration.py

Method:

    1. Use only calibration scenes.
    2. Divide model predictions into 32 prediction-quantile bins.
    3. Compute median true LiDAR depth in each bin.
    4. Enforce a non-decreasing mapping using weighted
       pooled-adjacent-violators.
    5. Apply the learned monotonic mapping to the two
       internal-validation scenes.

No neural-network weights were modified.

### Internal-Validation Results

RAW:

    MAE:                     6.015 m
    Median AE:               3.768 m
    RMSE:                    8.439 m
    Mean relative error:    42.38%
    Delta1:                 19.87%

MONOTONIC CALIBRATION:

    MAE:                     4.583 m
    Median AE:               2.061 m
    RMSE:                    7.542 m
    Mean relative error:    26.73%
    Delta1:                 63.29%

MAE improvement:

    -1.433 m
    -23.82%

### Error by True Range

RAW -> MONOTONIC:

    1-10 m:
        3.216 m -> 1.462 m

    10-20 m:
        6.701 m -> 5.759 m

    20-40 m:
        8.875 m -> 5.238 m

    40-60 m:
        10.082 m -> 10.321 m

    60-80 m:
        14.710 m -> 25.655 m

The nonlinear mapping substantially improved near- and mid-range metric accuracy, but the initial implementation catastrophically degraded the far range.

Inspection identified a specific implementation cause.

The final calibration knot was approximately:

    predicted depth: 49.438 m
    corrected depth: 45.613 m

The interpolation implementation clamped ALL predictions beyond the final knot to approximately 45.613 m.

Therefore long-range predictions could not remain long-range.

This was an extrapolation-policy artifact rather than evidence that monotonic calibration intrinsically fails at long distance.

---

## Tail-Safe Monotonic Calibration

Created:

    src/v2/evaluate_metric_depth_monotonic_tails.py

A conservative tail rule was introduced.

Inside the learned knot range:

    use the fitted monotonic calibration

Outside the learned range:

    preserve the endpoint correction
    but continue with slope = 1

For example, if:

    49.44 m predicted -> 45.61 m corrected

then the upper tail becomes approximately:

    59.44 m -> 55.61 m
    69.44 m -> 65.61 m
    79.44 m -> 75.61 m

rather than clamping every prediction to 45.61 m.

### Internal-Validation Results

RAW:

    MAE:                     6.015 m
    Median AE:               3.768 m
    RMSE:                    8.439 m
    Mean relative error:    42.38%
    Delta1:                 19.87%

MONOTONIC WITH CLAMPED TAILS:

    MAE:                     4.583 m
    Median AE:               2.061 m
    RMSE:                    7.542 m
    Mean relative error:    26.73%
    Delta1:                 63.29%

MONOTONIC WITH TAIL-SAFE EXTRAPOLATION:

    MAE:                     4.614 m
    Median AE:               2.065 m
    RMSE:                    7.629 m
    Mean relative error:    27.12%
    Delta1:                 63.57%

Tail-safe range results:

    1-10 m:
        MAE = 1.463 m

    10-20 m:
        MAE = 5.790 m

    20-40 m:
        MAE = 5.946 m

    40-60 m:
        MAE = 11.385 m

    60-80 m:
        MAE = 17.858 m

Equal-bin macro MAE:

    8.488 m

The tail-safe rule successfully removed the artificial far-range collapse:

    60-80 m clamped MAE:   25.655 m
    60-80 m tail-safe MAE: 17.858 m

However, the tail-safe calibrated model remained worse than the raw model at long range:

    40-60 m:
        raw       10.082 m
        calibrated 11.385 m

    60-80 m:
        raw       14.710 m
        calibrated 17.858 m

---

## Calibration Path Decision

The calibration experiments are now frozen.

Evidence:

    Global scale:
        FAILED

    Global affine scale + offset:
        FAILED

    Nonlinear monotonic calibration:
        substantially improves aggregate, near-range,
        and mid-range metric performance

    Tail-safe nonlinear calibration:
        fixes the artificial extrapolation failure

but:

        does not improve metric accuracy uniformly
        over the complete 1-80 m range

Therefore DriveScene will NOT continue inventing progressively more complex post-processing mappings merely to improve aggregate metrics.

This is an explicit scope / scientific-integrity decision.

Current conclusion:

    The pretrained Depth Anything V2 Metric VKITTI model contains
    useful monocular geometric structure.

    Its zero-shot absolute metric predictions exhibit systematic
    range compression and meaningful scene/domain dependence on
    nuScenes.

    Simple calibration is insufficient to produce uniformly reliable
    meter-level depth over the target range.

---

## Phase 2 Metric-Depth Status

Current evidence supports:

    [PASS] monocular relative-depth capability

    [PASS] quantitative relative-depth ordering

    [PASS] camera/world/ego coordinate infrastructure

    [PASS] LiDAR-to-camera metric evaluation infrastructure

    [PASS] identification of metric range compression

    [PASS] proof that nonlinear calibration can recover substantial
           near/mid-range accuracy

but:

    [NOT SOLVED] uniformly trustworthy metric depth across 1-80 m

The best internal-validation aggregate result so far is:

    Tail-safe monotonic calibration

        MAE:       4.614 m
        Median AE: 2.065 m
        RMSE:      7.629 m
        Rel error: 27.12%
        Delta1:    63.57%

This is materially better than the raw zero-shot baseline overall:

        MAE:       6.015 m
        Median AE: 3.768 m
        RMSE:      8.439 m
        Rel error: 42.38%
        Delta1:    19.87%

However, aggregate improvement must not obscure poor long-range behavior.

Range-specific metrics remain mandatory for subsequent Phase 2 decisions.

---

## Training / Adaptation Decision Point

No Phase 2 neural-network training or fine-tuning has occurred yet.

The calibration study now provides evidence that actual domain adaptation is justified.

The next step is NOT another calibration mapping.

The next step is to prepare a bounded nuScenes metric-depth adaptation experiment.

Proposed supervision:

    MODEL INPUT:
        CAM_FRONT RGB only

    TRAINING SUPERVISION:
        sparse projected LIDAR_TOP metric surface depth

    INFERENCE:
        CAM_FRONT RGB only

LiDAR remains supervision / ground truth and is not part of the deployed DriveScene inference path.

The next preparation step should quantify the six calibration scenes' sparse LiDAR supervision:

    number of training frames
    valid projected points per frame
    depth distribution
    spatial image coverage

After confirming supervision quality, define a bounded fine-tuning strategy for Depth Anything V2 Metric ViT-S.

Evaluation must continue to use ONLY:

    scene-0655
    scene-0796

for internal model selection.

The final Phase 2 holdout scenes remain untouched:

    scene-0103
    scene-0553

They must not be opened until architecture, training procedure, calibration choice, and hyperparameters are frozen.

---

## Current Phase 2 Direction

Phase 2 has now moved through:

    calibration infrastructure
        ->
    relative depth
        ->
    zero-shot metric depth
        ->
    metric ground-truth evaluation
        ->
    calibration hypothesis testing
        ->
    residual diagnosis
        ->
    nonlinear calibration
        ->
    decision to pursue bounded domain adaptation

The next milestone is:

    PREPARE AND VALIDATE NUSCENES SPARSE METRIC-DEPTH
    SUPERVISION FOR CAMERA-ONLY FINE-TUNING.

    2026-08-22 — Head-Only Metric-Depth Adaptation and Model Selection

## Motivation

The previous Phase 2 calibration study established that:

    relative depth transfers strongly to nuScenes

but

    zero-shot VKITTI metric depth does not provide uniformly reliable
    meter-level predictions on nuScenes

and

    increasingly complex post-hoc calibration should not be pursued
    indefinitely merely to improve aggregate metrics.

The next question was therefore:

    Can the pretrained Depth Anything V2 Metric ViT-S model be adapted
    directly to the nuScenes camera domain using sparse LiDAR metric
    supervision while retaining camera-only inference?

The intended architecture remained:

    INPUT:
        CAM_FRONT RGB only

    MODEL:
        Depth Anything V2 Metric ViT-S

    TRAINING SUPERVISION:
        projected LIDAR_TOP surface depth

    INFERENCE:
        CAM_FRONT RGB only

LiDAR remains training/evaluation ground truth.

It is NOT an inference input to DriveScene.

---

## Sparse Metric-Supervision Audit

Created:

    src/v2/audit_metric_depth_sparse_supervision.py

Purpose:

Before modifying model weights, determine whether the six calibration/training scenes contain enough projected LiDAR supervision to support a bounded metric-depth adaptation experiment.

Training/calibration data:

    Scenes:        6
    CAM_FRONT frames: 242

Projected sparse metric labels:

    Total labels:          761,165
    Mean labels/frame:       3,145.3
    Median labels/frame:     3,137
    Minimum/frame:           2,446
    Maximum/frame:           3,688

Average directly supervised image pixels:

    0.2184%

Although sparse as a percentage of the full image, approximately 3,000 metric surface measurements are available per training frame.

Spatial coverage:

    Grid: 4 rows x 8 columns = 32 cells

    Mean occupied cells/frame:
        26.07 / 32

    Median:
        26 / 32

The low supervision density in the top image row was expected because that region is largely sky.

The physically useful road/object regions received broad spatial coverage.

### Depth Distribution

Projected LiDAR supervision by true distance:

    1-10 m:
        312,939 points
        41.11%

    10-20 m:
        187,913 points
        24.69%

    20-40 m:
        194,153 points
        25.51%

    40-60 m:
         51,589 points
          6.78%

    60-80 m:
         14,571 points
          1.91%

Depth percentiles:

    P5:   4.92 m
    P25:  6.91 m
    P50: 12.61 m
    P75: 25.30 m
    P95: 47.80 m

Conclusion:

    SPARSE SUPERVISION QUANTITY: PASS

    SPATIAL COVERAGE: PASS

but:

    LONG-RANGE LABEL IMBALANCE: IMPORTANT LIMITATION

The supervision was judged sufficient for a bounded adaptation experiment, provided range-specific metrics remained mandatory.

Internal validation was not used during this audit.

Final holdout was not used.

---

## Official Depth Anything V2 Metric Training Recipe Review

The official metric-depth implementation was inspected before creating a custom DriveScene training loop.

Important findings:

The official DPT output head ends in:

    Sigmoid()

The model forward pass then multiplies the head output by:

    max_depth

For the DriveScene outdoor model:

    max_depth = 80 m

Therefore the model inherently predicts approximately within:

    0-80 m

The official metric training implementation uses:

    AdamW

with:

    lower learning rate for the DINOv2 encoder

    10x larger learning rate for the depth head

The official loss is:

    SiLogLoss

with:

    diff_log = log(target) - log(prediction)

and:

    sqrt(
        mean(diff_log^2)
        -
        0.5 * mean(diff_log)^2
    )

The official training recipe confirmed that direct metric-domain adaptation is consistent with the model's intended use.

---

# Head-Only Fine-Tuning Run 1

## Experimental Design

Created:

    src/v2/train_metric_depth_head_nuscenes.py

Run 1 deliberately used a conservative adaptation strategy.

Starting checkpoint:

    official Depth Anything V2 Metric VKITTI ViT-S

Frozen:

    DINOv2 image encoder

Trainable:

    DPT metric-depth head only

Parameter counts:

    Trainable:
        2,728,513

    Frozen:
        22,056,576

Training data:

    6 scenes
    242 CAM_FRONT frames
    761,165 sparse LiDAR metric labels

Internal validation:

    scene-0655
    scene-0796

    81 CAM_FRONT frames
    244,639 LiDAR/image comparisons

Final holdout:

    scene-0103
    scene-0553

Holdout scenes touched:

    0

Training configuration:

    Epochs:       3
    Initial LR:   5e-5
    Optimizer:    AdamW
    Weight decay: 0.01

Loss:

    0.5 * global SiLog

    +

    0.5 * equal-depth-bin SiLog

Depth bins:

    1-10 m
    10-20 m
    20-40 m
    40-60 m
    60-80 m

The purpose of the bin-balanced component was to prevent the large number of near-range LiDAR points from completely dominating the training objective.

---

## Mandatory Pre-Training Baseline Reproduction

Before modifying any weights, the Run-1 script reproduced the previously established raw metric-depth internal-validation benchmark.

Previously measured:

    MAE = 6.015 m

Run-1 script before training:

    MAE = 6.015 m

Absolute difference:

    0.000 m

Result:

    BASELINE REPRODUCTION: PASS

This substantially increases confidence that subsequent metric improvements are due to model adaptation rather than evaluator changes.

---

## Run-1 Results

### Epoch 1

Training loss:

    0.2536

Internal validation:

    MAE:                  3.709 m
    Median AE:            1.148 m
    RMSE:                 7.231 m
    Mean relative error: 19.56%
    Delta1:              80.50%

Depth-bin MAE:

    1-10 m:    1.117 m
    10-20 m:   3.068 m
    20-40 m:   6.822 m
    40-60 m:  10.142 m
    60-80 m:  14.776 m

---

### Epoch 2

Training loss:

    0.2104

Internal validation:

    MAE:                  3.312 m
    Median AE:            0.622 m
    RMSE:                 6.945 m
    Mean relative error: 14.84%
    Delta1:              81.85%

Depth-bin MAE:

    1-10 m:    0.632 m
    10-20 m:   2.570 m
    20-40 m:   5.811 m
    40-60 m:  10.648 m
    60-80 m:  19.192 m

Epoch 2 produced the best point-weighted aggregate MAE.

---

### Epoch 3

Training loss:

    0.1944

Internal validation:

    MAE:                  3.323 m
    Median AE:            0.606 m
    RMSE:                 6.920 m
    Mean relative error: 14.72%
    Delta1:              81.39%

Depth-bin MAE:

    1-10 m:    0.652 m
    10-20 m:   2.455 m
    20-40 m:   5.463 m
    40-60 m:  11.216 m
    60-80 m:  21.609 m

Training loss continued to decrease while validation improvement saturated and long-range accuracy worsened.

This showed that training loss alone was not an adequate model-selection criterion.

---

## Run-1 Improvement

Raw VKITTI internal-validation MAE:

    6.015 m

Best Run-1 aggregate MAE:

    3.312 m

Absolute improvement:

    2.703 m

Relative MAE reduction:

    approximately 44.9%

The adapted neural depth head therefore substantially outperformed both:

    raw zero-shot VKITTI metric depth

and

    post-hoc monotonic calibration

Previous tail-safe monotonic calibration:

    MAE = 4.614 m

Run-1 epoch 2:

    MAE = 3.312 m

Conclusion:

    DIRECT DOMAIN ADAPTATION: STRONGLY SUPPORTED

However, the aggregate result hid a major long-range regression.

---

# Fine-Tuned Signed-Residual Diagnostic

Created:

    src/v2/diagnose_finetuned_metric_depth_residuals.py

The best Run-1 aggregate checkpoint, epoch 2, was evaluated for signed error.

Definition:

    signed error =
        predicted depth - true LiDAR depth

Positive:

    prediction too far

Negative:

    prediction too close

Overall:

    Comparisons:          244,639
    Mean signed error:      +0.079 m
    Median signed error:    +0.086 m
    Median pred / true:      1.012
    MAE:                     3.312 m

Although the overall signed bias was nearly zero, range-specific behavior revealed severe cancellation.

### Signed Error by True Depth

1-10 m:

    Mean error:       +0.526 m
    Median error:     +0.073 m
    Median pred/true:  1.012
    MAE:               0.632 m

10-20 m:

    Mean error:       +2.062 m
    Median error:     +0.564 m
    Median pred/true:  1.042
    MAE:               2.570 m

20-40 m:

    Mean error:       +1.272 m
    Median error:     -0.284 m
    Median pred/true:  0.989
    MAE:               5.811 m

40-60 m:

    Mean error:       -6.944 m
    Median error:     -6.612 m
    Median pred/true:  0.864
    MAE:              10.648 m

60-80 m:

    Mean error:       -19.033 m
    Median error:     -17.362 m
    Median pred/true:   0.747
    MAE:               19.192 m

Conclusion:

The fine-tuned head was clearly pulling distant geometry toward the camera.

Result:

    FAR-RANGE DEPTH COMPRESSION AFTER RUN 1:
        CONFIRMED

The apparently near-zero aggregate signed error was caused by cancellation between:

    positive near/mid-range residuals

and

    strongly negative far-range residuals

This reinforced the requirement to retain range-specific metrics.

---

# Run-1 Depth-Bin Participation Audit

The original assumption that the rare 60-80 m bin might frequently be omitted from the per-frame balanced loss was tested.

The Run-1 balanced loss required at least:

    10 LiDAR points

within a depth bin for that bin to contribute.

Results:

1-10 m:

    >=10 points:
        242 / 242 frames

10-20 m:

    >=10 points:
        242 / 242 frames

20-40 m:

    >=10 points:
        242 / 242 frames

40-60 m:

    >=10 points:
        242 / 242 frames

60-80 m:

    >=1 point:
        233 / 242 frames

    >=10 points:
        217 / 242 frames

    mean points/frame:
        60.2

Conclusion:

The far-range regression was NOT primarily caused by the 60-80 m loss bin being absent from most training frames.

Instead, Run 1 still contained a:

    50% global point-weighted SiLog component

which retained substantial influence from the highly imbalanced raw LiDAR distribution.

---

# Head-Only Fine-Tuning Run 2

## Experimental Change

Created:

    src/v2/train_metric_depth_head_nuscenes_run2.py

Run 2 changed exactly one major training variable.

Everything else remained approximately fixed:

    same official VKITTI starting checkpoint
    same frozen DINOv2 encoder
    same trainable DPT head
    same training scenes
    same internal-validation scenes
    same LR
    same optimizer
    same 3-epoch schedule

Run-1 loss:

    50% global SiLog
    +
    50% equal-bin SiLog

Run-2 loss:

    100% equal-depth-bin SiLog

The purpose was to test whether stronger range balancing could preserve long-range geometry.

---

## Run-2 Baseline Reproduction

Before Run-2 training:

    MAE = 6.015 m

Result:

    BASELINE REPRODUCTION: PASS

Final holdout scenes touched:

    0

---

## Run-2 Results

### Epoch 1

Training balanced SiLog:

    0.2444

Internal validation:

    MAE:                  3.739 m
    Median AE:            0.629 m
    RMSE:                 7.602 m
    Mean relative error: 19.02%
    Delta1:              80.31%

Depth-bin MAE:

    1-10 m:    0.883 m
    10-20 m:   3.661 m
    20-40 m:   7.208 m
    40-60 m:   9.117 m
    60-80 m:  13.550 m

This was the first adapted checkpoint to improve every evaluated true-depth range relative to the raw VKITTI model.

---

### Epoch 2

Internal validation:

    MAE:                  3.603 m
    Median AE:            0.694 m
    RMSE:                 7.363 m
    Mean relative error: 17.47%
    Delta1:              80.15%

Depth-bin MAE:

    1-10 m:    0.820 m
    10-20 m:   3.170 m
    20-40 m:   6.483 m
    40-60 m:  10.150 m
    60-80 m:  17.218 m

---

### Epoch 3

Internal validation:

    MAE:                  3.590 m
    Median AE:            0.691 m
    RMSE:                 7.216 m
    Mean relative error: 17.86%
    Delta1:              79.99%

Depth-bin MAE:

    1-10 m:    0.894 m
    10-20 m:   3.185 m
    20-40 m:   6.198 m
    40-60 m:   9.995 m
    60-80 m:  17.869 m

The script's point-weighted MAE criterion selected epoch 3.

However, that criterion was judged inappropriate for the intended DriveScene metric-depth operating range.

---

# Model-Selection Criterion Reassessment

The raw LiDAR evaluation contains far more near-range than long-range points.

Therefore minimizing point-weighted aggregate MAE naturally emphasizes short-range performance.

For DriveScene, a model that slightly improves aggregate MAE by significantly degrading distant metric geometry is not necessarily preferable.

An equal-depth-bin macro MAE was therefore examined.

Approximate macro-bin MAE:

    Raw VKITTI:
        8.717 m

    Run 1 epoch 2:
        7.771 m

    Run 2 epoch 1:
        6.884 m

    Run 2 epoch 2:
        7.568 m

    Run 2 epoch 3:
        7.628 m

Run-2 epoch 1 therefore produced the strongest balanced-range result despite not producing the lowest point-weighted aggregate MAE.

This is an important model-selection finding:

    LOWEST AGGREGATE MAE
        !=
    BEST MODEL ACROSS THE INTENDED DEPTH RANGE

---

# Run-2 Epoch-1 Reproduction

Because the original Run-2 script overwrote its best checkpoint whenever point-weighted MAE improved, the original epoch-1 checkpoint was not preserved.

A dedicated reproduction was therefore performed.

Created:

    src/v2/reproduce_metric_depth_run2_epoch1.py

The reproduction intentionally used:

    the original official VKITTI checkpoint

    frozen DINOv2 encoder

    trainable depth head

    100% equal-depth-bin SiLog

    same training-scene order / seed convention

    same first-epoch LR trajectory as original Run 2

The resulting checkpoint was saved as:

    models/v2/phase2_metric_depth_head_finetune_run2/
    epoch1_range_balanced.pth

### Reproduced Internal-Validation Results

Comparisons:

    244,639

Overall:

    MAE:                  3.702 m
    Median AE:            0.674 m
    RMSE:                 7.478 m
    Mean relative error: 19.04%
    Delta1:              80.37%

Depth-bin MAE:

    1-10 m:
        0.927 m

    10-20 m:
        3.546 m

    20-40 m:
        6.921 m

    40-60 m:
        9.365 m

    60-80 m:
        14.004 m

Equal-depth-bin macro MAE:

    6.953 m

The exact reproduction differed slightly from the original Run-2 epoch-1 result:

    Original epoch-1 overall MAE:
        3.739 m

    Reproduced:
        3.702 m

Small differences are consistent with GPU/CUDA nondeterminism.

Crucially, the primary experimental conclusion reproduced:

    ALL FIVE DEPTH RANGES IMPROVED RELATIVE TO THE RAW VKITTI BASELINE

Raw -> reproduced one-epoch adaptation:

    1-10 m:
        3.216 -> 0.927 m

    10-20 m:
        6.701 -> 3.546 m

    20-40 m:
        8.875 -> 6.921 m

    40-60 m:
        10.082 -> 9.365 m

    60-80 m:
        14.710 -> 14.004 m

---

# Phase 2 Metric-Depth Candidate Freeze

The current metric-depth model candidate is now:

    Depth Anything V2 Metric ViT-S

starting from:

    official VKITTI metric checkpoint

with:

    DINOv2 encoder frozen

and:

    DPT metric-depth head fine-tuned for ONE epoch

using:

    100% equal-depth-bin SiLog

Training supervision:

    projected nuScenes LIDAR_TOP metric surface depth

Inference input:

    CAM_FRONT RGB only

Candidate checkpoint:

    models/v2/phase2_metric_depth_head_finetune_run2/
    epoch1_range_balanced.pth

Internal-validation performance:

    Overall MAE:          3.702 m
    Median AE:            0.674 m
    RMSE:                 7.478 m
    Mean relative error: 19.04%
    Delta1:              80.37%

Macro depth-bin MAE:

    6.953 m

This checkpoint is preferred over later epochs because it improves all five depth ranges rather than trading long-range performance for lower point-weighted aggregate error.

---

## Why Training Stops Here

Further training epochs demonstrated a consistent pattern:

    near-range performance continued improving

while:

    far-range performance began degrading

The model therefore began over-specializing toward the dominant near/mid-range sparse supervision.

No encoder unfreezing was required to demonstrate substantial metric-domain adaptation.

The head alone had sufficient capacity to improve the model materially.

Therefore DriveScene will NOT:

    unfreeze the encoder merely for additional complexity

or

    continue adding training tricks without a specific new hypothesis.

This is a deliberate bounded-training decision.

---

## Current Metric-Depth Evidence

RAW VKITTI:

    Overall MAE:
        6.015 m

    Macro-bin MAE:
        approximately 8.717 m

TAIL-SAFE POST-HOC CALIBRATION:

    Overall MAE:
        4.614 m

RUN-1 BEST AGGREGATE CHECKPOINT:

    Overall MAE:
        3.312 m

but:

    60-80 m MAE:
        19.192 m

REPRODUCED RUN-2 ONE-EPOCH RANGE-BALANCED CHECKPOINT:

    Overall MAE:
        3.702 m

    Macro-bin MAE:
        6.953 m

    60-80 m MAE:
        14.004 m

The selected candidate sacrifices some point-weighted aggregate MAE relative to Run-1 epoch 2 in exchange for substantially more balanced performance over the full evaluated range.

---

# Final Holdout Policy

The final Phase 2 holdout remains:

    scene-0103
    scene-0553

These scenes have still not been:

    visually inspected for model selection

    evaluated with the metric-depth model

    used for calibration

    used for training

    used for hyperparameter selection

The metric-depth architecture, training procedure, loss, epoch count, and selected checkpoint are now sufficiently defined to permit a final holdout evaluation.

Any further modification motivated by final-holdout results would invalidate that holdout as an unbiased final evaluation set.

---

# Immediate Next Steps

The current intended sequence is:

    1. Freeze the one-epoch range-balanced metric-depth checkpoint.

    2. Run ONE final evaluation on the previously untouched
       scene-0103 and scene-0553 holdout.

    3. Record the result without tuning to it.

    4. Use the frozen metric-depth component to construct
       object-level metric geometry / XYZ estimates.

    5. Validate the object-level metric representation.

    6. Freeze and close Phase 2.

Important:

The final holdout result is an evaluation result, not a new tuning signal.

If the holdout exposes a serious limitation, that limitation should be reported honestly rather than repeatedly optimizing against those scenes.

# 2026-08-22 — Final Metric-Depth Holdout Evaluation

## Purpose

After the metric-depth architecture, training procedure, loss, epoch count, and selected checkpoint were frozen, Phase 2 opened the two previously untouched nuScenes scenes for ONE final evaluation.

Final holdout scenes:

    scene-0103
    scene-0553

These scenes had not previously been used for:

    training
    calibration
    hyperparameter selection
    checkpoint selection
    model architecture decisions
    qualitative model inspection

The final holdout evaluation therefore provides the strongest Phase 2 evidence for generalization beyond the development/model-selection scenes.

Important policy:

    The final holdout is now CONSUMED.

No subsequent metric-depth tuning may use these scenes as a development signal.

---

## Frozen Metric-Depth Model

Final selected checkpoint:

    models/v2/phase2_metric_depth_head_finetune_run2/
    epoch1_range_balanced.pth

Architecture:

    Depth Anything V2 Metric ViT-S

Initialization:

    official VKITTI metric-depth checkpoint

Frozen:

    DINOv2 encoder

Fine-tuned:

    DPT metric-depth head

Training duration:

    1 epoch

Training loss:

    100% equal-depth-bin SiLog

Training supervision:

    projected nuScenes LIDAR_TOP metric surface depth

Inference input:

    CAM_FRONT RGB only

LiDAR is NOT required during inference.

---

## Final Holdout Evaluation Coverage

Holdout scenes:

    2

CAM_FRONT keyframes:

    81

Projected LiDAR/image metric comparisons:

    212,778

Two fixed models were evaluated:

    A. Original zero-shot VKITTI metric-depth model

    B. Frozen DriveScene one-epoch range-balanced adaptation

No model or hyperparameter changes were made after observing holdout results.

---

# Raw VKITTI Final-Holdout Baseline

Overall:

    Comparisons:          212,778
    MAE:                    4.714 m
    Median AE:              3.261 m
    RMSE:                   6.359 m
    Mean relative error:   37.57%
    Delta1:                23.41%

Depth-bin results:

    1-10 m:
        n = 102,541
        MAE = 3.023 m
        Median AE = 2.678 m
        Delta1 = 1.81%

    10-20 m:
        n = 57,595
        MAE = 5.354 m
        Median AE = 4.659 m
        Delta1 = 25.89%

    20-40 m:
        n = 35,453
        MAE = 5.368 m
        Median AE = 4.194 m
        Delta1 = 69.37%

    40-60 m:
        n = 13,792
        MAE = 9.926 m
        Median AE = 8.969 m
        Delta1 = 54.64%

    60-80 m:
        n = 3,397
        MAE = 16.934 m
        Median AE = 16.629 m
        Delta1 = 27.20%

Equal-depth-bin macro MAE:

    8.121 m

---

# Frozen DriveScene Final-Holdout Result

Overall:

    Comparisons:          212,778
    MAE:                    2.856 m
    Median AE:              0.674 m
    RMSE:                   5.746 m
    Mean relative error:   15.34%
    Delta1:                83.82%

Depth-bin results:

    1-10 m:
        n = 102,541
        MAE = 0.769 m
        Median AE = 0.376 m
        Delta1 = 96.32%

    10-20 m:
        n = 57,595
        MAE = 2.792 m
        Median AE = 1.497 m
        Delta1 = 78.24%

    20-40 m:
        n = 35,453
        MAE = 4.633 m
        Median AE = 3.222 m
        Delta1 = 75.18%

    40-60 m:
        n = 13,792
        MAE = 10.950 m
        Median AE = 10.132 m
        Delta1 = 49.67%

    60-80 m:
        n = 3,397
        MAE = 15.554 m
        Median AE = 15.633 m
        Delta1 = 29.88%

Equal-depth-bin macro MAE:

    6.940 m

---

# Final Holdout Comparison

Overall MAE:

    Raw VKITTI:
        4.714 m

    Frozen DriveScene:
        2.856 m

Absolute change:

    -1.858 m

Relative improvement:

    39.41%

---

Macro depth-bin MAE:

    Raw VKITTI:
        8.121 m

    Frozen DriveScene:
        6.940 m

Absolute change:

    -1.181 m

Relative improvement:

    14.55%

---

## Range-Specific Generalization

Raw -> frozen DriveScene MAE:

    1-10 m:
        3.023 -> 0.769 m

        improvement:
        2.254 m
        approximately 74.6%

    10-20 m:
        5.354 -> 2.792 m

        improvement:
        2.562 m
        approximately 47.9%

    20-40 m:
        5.368 -> 4.633 m

        improvement:
        0.735 m
        approximately 13.7%

    40-60 m:
        9.926 -> 10.950 m

        regression:
        +1.024 m
        approximately 10.3% worse

    60-80 m:
        16.934 -> 15.554 m

        improvement:
        1.380 m
        approximately 8.1%

The frozen DriveScene model therefore improved:

    4 of 5 evaluated depth ranges

on the previously untouched final scenes.

The 40-60 m interval remained a clear limitation and slightly regressed relative to the raw VKITTI baseline.

This limitation must be reported rather than tuned away using the consumed holdout.

---

# Final Metric-Depth Interpretation

The final holdout supports the core Phase 2 metric-depth hypothesis.

A small, bounded domain-adaptation procedure:

    frozen DINOv2 encoder

    one epoch of depth-head fine-tuning

    equal-depth-bin SiLog

    sparse projected nuScenes LiDAR supervision

produced a substantial generalization improvement on previously unseen scenes.

Final holdout overall MAE:

    4.714 m
        ->
    2.856 m

Final holdout mean relative error:

    37.57%
        ->
    15.34%

Final holdout Delta1:

    23.41%
        ->
    83.82%

This demonstrates that the poor zero-shot metric performance was not merely an unavoidable property of monocular depth.

A significant portion of the VKITTI -> nuScenes metric-domain mismatch could be corrected by adapting only the metric-depth head while preserving the pretrained DINOv2 encoder.

---

## Why the One-Epoch Range-Balanced Model Was the Correct Final Candidate

The lowest point-weighted internal-validation MAE had been achieved by a different checkpoint:

    Run-1 epoch 2:
        3.312 m internal-validation MAE

However, that model substantially degraded far-range performance:

    60-80 m:
        19.192 m MAE

The selected one-epoch range-balanced model instead prioritized performance across the full evaluated range.

Its reproduced internal-validation result was:

    Overall MAE:
        3.702 m

    Macro-bin MAE:
        6.953 m

    60-80 m:
        14.004 m

The final holdout result supports that model-selection philosophy.

The selected model generalized with:

    39.41% lower overall MAE

and:

    14.55% lower macro-bin MAE

than the raw metric model.

This provides evidence that:

    lowest point-weighted aggregate error

is not always the most appropriate selection criterion for a system expected to reason across a broad physical operating range.

---

# Scientific Claim Boundary

Phase 2 may now claim:

    Monocular relative-depth ordering is strong on the nuScenes
    development data.

    Zero-shot VKITTI metric depth transfers poorly to nuScenes.

    Simple global calibration is insufficient.

    Sparse LiDAR-supervised head-only adaptation materially improves
    absolute metric depth.

    The frozen adapted model generalized to previously untouched
    scene-level holdout data.

It may NOT claim:

    uniformly precise metric depth over the entire 1-80 m range

or:

    production-grade long-range localization accuracy.

The 40-60 m holdout regression and remaining large absolute far-range errors are explicit limitations.

---

# Final Holdout Status

The following scenes are now permanently marked:

    FINAL HOLDOUT — CONSUMED

    scene-0103
    scene-0553

They must not be reused for:

    model tuning
    loss design
    epoch selection
    checkpoint selection
    calibration fitting
    architecture selection

Any later evaluation on these scenes is descriptive only and cannot be treated as independent model-selection evidence.

---

# Phase 2 Status After Final Metric-Depth Holdout

Completed:

    [PASS] nuScenes calibration infrastructure

    [PASS] GLOBAL -> EGO -> CAMERA transformations

    [PASS] camera projection validation

    [PASS] development / holdout protocol

    [PASS] monocular relative-depth baseline

    [PASS] quantitative relative-depth ordering

    [PASS] LiDAR metric ground-truth projection

    [PASS] zero-shot metric-depth benchmark

    [PASS] metric calibration study

    [PASS] sparse-supervision audit

    [PASS] bounded head-only domain adaptation

    [PASS] range-balanced model selection

    [PASS] checkpoint reproduction

    [PASS] final previously untouched holdout evaluation

Still required before Phase 2 closeout:

    object-level metric XYZ integration

    object-level geometry validation

    final Phase 2 interface / artifact freeze

    concise Phase 2 conclusions and limitations

---

# Immediate Next Step

The metric-depth research/tuning loop is now CLOSED.

The next task is not additional depth-model optimization.

The next task is to convert the frozen metric-depth output into useful structured metric geometry for later DriveScene phases.

Conceptually:

    RGB frame
        ->
    frozen metric-depth model
        ->
    metric depth map
        +
    camera intrinsics
        +
    object image location
        ->
    object-level metric camera-frame position

For a pixel:

    (u, v)

with predicted metric depth:

    Z

and camera intrinsics:

    fx, fy, cx, cy

the corresponding camera-frame coordinates can be recovered using:

    X = (u - cx) * Z / fx

    Y = (v - cy) * Z / fy

    Z = predicted metric forward depth

The next Phase 2 milestone is therefore:

    OBJECT-LEVEL METRIC XYZ

followed by quantitative validation against nuScenes ground-truth 3D geometry.

---

# 2026-08-22 — Object-Level Metric Geometry and Phase 2 Closeout

## Object-Level Metric XYZ Baseline

After the metric-depth model and final-holdout evaluation were frozen, Phase 2 moved from dense
surface-depth evaluation to object-associated metric geometry.

The purpose of this experiment was to isolate the geometry question from detector/tracker error.
nuScenes ground-truth 3D boxes were therefore used only as image-region scaffolding. The monocular
depth model itself continued to receive CAM_FRONT RGB only.

Eligibility was fixed before observing the result:

- category begins with `vehicle.`
- visibility token >= 3
- true cuboid-center camera-frame depth satisfies `1 <= Z < 80 m`
- all projected cuboid corners satisfy camera `Z > 1 m`
- clipped projected rectangle width and height are each at least 12 pixels

The image anchor was the center of the clipped projected rectangle.

A square central patch used radius:

    r = clip(0.10 * min(box_width, box_height), 3, 12)

The representative predicted depth was the median valid frozen-model metric depth inside that patch.

Backprojection used the validated calibrated camera model:

    X = (u - cx) * Z / fx
    Y = (v - cy) * Z / fy
    Z = predicted metric forward depth

Usable object observations:

    336

Internal-validation results:

    X MAE                         1.170 m
    Y MAE                         0.099 m
    Z MAE                         5.083 m
    Z median absolute error       3.692 m
    Z mean signed error          +1.340 m
    mean XYZ error                5.326 m
    median XYZ error              3.805 m
    mean ground-plane XZ error    5.323 m

Interpretation:

The camera-frame backprojection produced plausible lateral geometry, but several-meter forward-depth
error remained.

The resulting claim is intentionally narrow:

    metric object-position estimation given an externally supplied object image region

This is not yet a detector-independent complete object-localization pipeline.

## Object XYZ Error Decomposition

The 336 saved object predictions were decomposed to determine whether the dominant error came from
the image anchor, the camera projection mathematics, or representative monocular depth.

The mean 2D rectangle-center to true projected 3D-center image offset was:

    mean      34.65 px
    median     4.25 px

Two oracle diagnostics were then compared.

Current image anchor + perfect true object-center Z:

    mean XYZ error    0.371 m

Perfect projected object-center ray + predicted Z:

    mean XYZ error    5.361 m

Current combined method:

    mean XYZ error    5.326 m

Conclusion:

Representative monocular metric depth, not camera projection mathematics, is the dominant
object-position error source.

The global/ego/camera transform and backprojection implementation remain frozen infrastructure.

## Object-Depth Sampling Ablation

The original central-median sampler was defined before this ablation and was not selected
retrospectively.

Six sampling rules were evaluated on the same 336-object set without retraining:

    center pixel             MAE 5.099 m   median 3.740 m   signed +1.345 m
    central median           MAE 5.083 m   median 3.692 m   signed +1.340 m
    central p25              MAE 5.030 m   median 3.904 m   signed +0.706 m
    central p75              MAE 5.215 m   median 3.441 m   signed +2.048 m
    inner-box median         MAE 5.013 m   median 3.549 m   signed +1.753 m
    lower-center median      MAE 4.860 m   median 3.925 m   signed -0.444 m

The best MAE improvement was only:

    5.083 m -> 4.860 m
    improvement = 0.223 m ~= 4.4%

The lower-center sampler also worsened median absolute error.

Decision:

Do not continue tuning image-region sampling heuristics. Pixel selection is not the dominant source
of the several-meter object-position error.

## Visual Validation Packet

A deterministic six-frame qualitative packet was created from internal-validation scenes only.
The consumed final holdout was not reused.

Each composite contains:

- CAM_FRONT RGB
- raw VKITTI metric depth
- adapted DriveScene metric depth
- projected LiDAR metric truth
- object geometry overlays
- camera-frame top-down X/Z visualization

Five frames span near through far object ranges and one frame intentionally represents a difficult
high-error case.

The visual packet supports the numerical decomposition:

- image-space alignment can look plausible even when metric forward depth is wrong
- lateral ray geometry is generally sensible
- forward Z error dominates
- long-range and scene-dependent failures remain visible
- top-down X/Z visualization exposes errors that camera overlays can hide

## Surface-versus-Centroid Diagnostic

A final diagnostic tested whether the several-meter object error was primarily caused by comparing
a visible-surface monocular measurement with the physical center of a nuScenes 3D cuboid.

LiDAR association was performed in physical 3D.

For each eligible object, only LiDAR points satisfying the nuScenes physical cuboid
`points_in_box()` test were retained.

These object-gated LiDAR returns were transformed through:

    LiDAR sensor
        ->
    ego at LiDAR timestamp
        ->
    global
        ->
    ego at camera timestamp
        ->
    CAM_FRONT camera frame

Valid object-associated LiDAR was available for:

    275 of the original 336 object observations

The consumed final holdout was not reused.

Prediction versus physical cuboid center:

    count                      275
    MAE                        4.957527 m
    median absolute error      3.469062 m
    mean signed error         +1.078663 m

Prediction versus median object-gated LiDAR surface:

    MAE                        5.047306 m
    median absolute error      3.228036 m
    mean signed error         +2.642536 m

Prediction versus nearest projected object-gated LiDAR surface:

    MAE                        4.739668 m
    median absolute error      2.817709 m
    mean signed error         +2.556329 m

Nearest local surface versus physical cuboid center:

    MAE                        1.779720 m
    median absolute error      1.853151 m
    mean signed error         -1.477666 m

The visible object surface therefore differs physically from the latent cuboid center, with the
surface generally lying closer to the camera.

However, changing the prediction target from cuboid center to the nearest object-gated surface
improved MAE only from:

    4.958 m -> 4.740 m

The improvement is approximately:

    0.218 m

Therefore the surface-versus-centroid target mismatch is real, but it explains only a minority of
the remaining several-meter error.

Representative monocular metric depth remains the dominant limitation.

The nearest object-gated LiDAR surface was also not exact pixel-level truth at the image anchor:

    mean projection distance       17.555 px
    median projection distance     14.397 px

The diagnostic therefore provides physically object-associated visible-surface evidence, not dense
exact-anchor surface ground truth.

## Final Phase 2 Object Semantics

The Phase 2 object-level output is now frozen as:

    OBJECT-ASSOCIATED VISIBLE-SURFACE METRIC MEASUREMENT

expressed in the calibrated camera frame.

It must not be silently renamed or interpreted as a directly measured physical actor centroid.

Conceptually:

    Phase 2 measurement
        object-associated visible-surface metric XYZ
                  |
                  v
    Phase 4/5 temporal estimator
        repeated measurements
        + persistent identity
        + motion
        + uncertainty
                  |
                  v
    Persistent actor state
        estimated physical center
        velocity
        covariance
        temporal history

The measurement and the latent actor state are intentionally different physical concepts.

For later evaluation, two target views remain useful:

1. visible-surface error
   - measures fidelity to object-associated visible geometry

2. cuboid-center error
   - measures the consequence of treating the raw Phase 2 measurement as an approximation of
     physical actor position

These quantities must remain explicitly labeled and must not be collapsed into a generic
"object XYZ error."

## Phase 2 Final Claim Boundary

Phase 2 now supports the following claims:

- the custom global/ego/camera transform chain reproduces official nuScenes geometry to
  floating-point precision
- monocular relative-depth ordering is strong on development data
- the zero-shot VKITTI metric checkpoint does not transfer cleanly to nuScenes
- simple global metric calibration is insufficient
- sparse LiDAR-supervised head-only adaptation materially improves RGB-only metric depth
- the frozen range-balanced model generalizes to the previously untouched two-scene final holdout
- object-level camera backprojection is not the dominant source of object-position error
- representative monocular depth is the dominant current object-geometry limitation
- visible surface and physical object center are meaningfully different physical targets
- the Phase 2 object interface is an object-associated visible-surface metric measurement rather
  than a directly measured physical centroid

Phase 2 does NOT support claims of:

- uniformly precise 1-80 m metric depth
- production-grade long-range localization
- detector-independent complete object localization
- direct monocular measurement of physical actor centroids
- safety-certified object position

## Phase 2 Status

    [PASS] calibrated camera geometry
    [PASS] dataset-wide transform validation
    [PASS] monocular relative-depth baseline
    [PASS] quantitative relative-depth ordering
    [PASS] LiDAR metric ground-truth projection
    [PASS] zero-shot metric-depth benchmark
    [PASS] metric calibration study
    [PASS] sparse-supervision audit
    [PASS] bounded head-only domain adaptation
    [PASS] range-balanced model selection
    [PASS] checkpoint reproduction
    [PASS] final previously untouched holdout evaluation
    [PASS] object-level metric XYZ baseline
    [PASS] object XYZ error decomposition
    [PASS] object-depth sampling ablation
    [PASS] visual validation packet
    [PASS] surface-versus-centroid diagnostic
    [PASS] final object-measurement semantics frozen

PHASE 2 RESEARCH LOOP: CLOSED

No additional Phase 2 model tuning is justified without a materially new hypothesis or evidence of
an implementation error.

The next system-development phase is:

    Phase 3 — Occupancy and Free Space


## 2026-12-15 - Raw evidence preservation and visual review

Original surviving Phase 2 raw numerical artifacts, calibration metadata, split manifests, model weights and source code are included in the V2 raw evidence archive. Final holdout JSON has full-precision aggregate/bin metrics; preservation of every original per-pixel prediction/residual is not verified. Preserve consumed holdout and do not tune against it. Phase 2 illustrated chat review/PDF remain pending.

## 2026-12-15 - Approved visual review graphics and equations

# Phase 2 visual review archive

User approved saving every Phase 2 chart, conceptual image, weighting diagram and equation as PNG, consistent with Phase 1 and Phase 3. The same graphics are also exported as SVG. All 52 numbered chat review figures (23 conceptual, 29 measured/source-derived) and 19 equation cards are present. Fifteen original measured media files, including six original visual-validation composites, calibration overlays, depth maps and contact sheet, are preserved unchanged. The review plot source table contains 376 entries, and original surviving Phase 2 numerical result files are copied to 04_plot_source_data/original_results. Derived calculations and verification JSON included.

The review proceeds through roadmap, projection and calibration (1-10), relative and metric depth and LiDAR reference (11-20), scene splits and calibration hypotheses (21-26), sparse supervision and training objectives (27-35), final holdout (36-39), object XYZ and error analysis (40-48), visual validation and later integration (49-52). Equations are individually saved in 05_equations. The interactive backprojection is frozen at the default example, and all three states of the measured projected-depth visualization are shown. The nonlinear calibration figure now uses original fitted knots. Conceptual figures are static redraws, not pixel-identical client exports.

The original numerical sources are read directly where available; historical log-only numbers are identified. Verification independently reconstructs relative ordering, first-frame MAE, development weighted MAE, object XYZ MAE, nearest-surface MAE and supervision counts from existing records; holdout improvement derived from original aggregate JSON. Full historical per-pixel holdout residuals remain an open preservation gap. No additional inference/training, no PDF.

Windows: Downloads/DriveScene_Phase2_Review_Graphics. WSL: results/v2/phase2_review_graphics. Generator: src/v2/export_phase2_review_graphics.py. See manifest and export summary here.

## 2026-12-15 - Phase 1-3 documentation closeout

# Phases 1-3 research and documentation closeout (2026-12-15)

User authorized Phase 2 PDF and asked to close Phases 1-3 unless explicitly reopened. Phase 2 PDF completed using the same template as Phases 1 and 3: 45 pages, all 52 numbered figures, 19 equation cards, 15 original measured images (86 distinct visual assets). Phase 1: 31 pages, 50 figures; Phase 3: 29 pages, 42 figures. Total 105 pages and 178 distinct embedded assets across the three guides. All 105 pages independently rendered and text extraction passed; both WSL and Windows copies hash-match. Phase 1 final corrected equation spacing rechecked visually. Phase 2 full contact sheet and selected full-size pages visually checked.

All 31 surviving original Phase 2 numerical files (including 11 CSVs) hash-match live source and both review mirrors. All 244 original CSV file entries in the shared raw evidence archive hash-match the original snapshot inventory. Phase 2 review plot inputs (376 entries), source data and formulas preserved. This verifies surviving files in scope; it does not assert recovery of missing historical data. No inference/training/tuning performed.

Closeout disposition: Phases 1-3 are closed as research development and documentation milestones, not as production or safety-qualified perception. Phase 1 unresolved structured lane topology/ego lane assignment and missing historical SegFormer weights/evaluation data; recovered weights separate. Phase 2 long-range errors and regression in 40-60 m holdout range; complete historical per-pixel holdout residuals not established as saved. Phase 3 occupied recall and false-FREE limitations; full dense intermediate outputs per frame not retained. Targeted frozen replays may be useful later with approval, never silently replacing original results or tuning consumed holdout data. Independent off-device backup still needed. Technical study and interview defense can occur after closeout. No Phase 4 work authorized by this closeout.

Publication reminder: consider 12 short modular V2 videos, individual thumbnails/titles, a playlist and optional V1 split; brainstorming only, no video edits authorized. See publication_ideas.md.

PDFs are saved inside each phase's existing Windows Downloads review graphics folder in its technical_study_guide subfolder. See phase1_2_3_document_closeout_qa.json for exact paths/hashes.

2026-12-16: Retrospective media gaps addressed after Phase 7 completion. 18 new videos (6 each Phase 1, Phase 2 and A6), fully decoded, 90 total indexed MP4 files including 72 earlier sample-checked files. Three shared day/rain/night nuScenes scenes for Phase1 recovered SegFormer and Phase2 frozen adapted metric-depth replay; A6 uses three frozen velocity case scenes with exact saved error parity. Original keyframes, integer semantic masks, dense metric depth arrays, sparse LiDAR references, object geometry samples, timestamps and overlay stills retained. Phase 1 historical original weights remain missing; recovered model is explicitly labeled. Phase 2 annotation boxes are scaffolding rather than detector predictions; neither replay replaces original evaluation. New exports use timestamp-aware 10 FPS held camera keyframes. Windows per-phase real_scene_media_20261216 folders and master Downloads/DriveScene_Retrospective_Media_Index. Source and manifests in docs/V2/artifacts/retrospective_media_20261216. No training/tuning, no PDF modifications, no Phase 8. External backup and publication licensing remain outstanding.
