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
