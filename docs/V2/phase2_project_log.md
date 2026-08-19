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

