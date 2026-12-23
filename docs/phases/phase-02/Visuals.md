# Phase 2 — Metric geometry and depth: visual gallery

<img src="visuals/concept-cover.jpg" width="832" alt="Phase 2 concept illustration: Metric geometry and depth">

*Concept illustration — From camera observations to metric geometry and estimated depth. Not an experimental output.*


[Phase guide](README.md) · [All visual galleries](../../VISUALS.md) · [Technical report](Technical_Report.pdf)

Actual archived figures, selected for quick inspection. They are illustrative cases, not independent performance estimates. Original files remain in the Windows science archive.

## How to read this gallery

Phase 2 asks how a camera scene can be expressed in meters instead of pixels. Follow the evidence from sparse LiDAR projection to relative depth, then to metric reconstruction and reference sensitivity. A depth color map alone is not a calibrated distance measurement.

The featured examples below are the recommended starting point. The expanded collections contain additional archived visual evidence, including diagrams, plots and additional cases.

## 1. Projecting sparse depth observations into the camera

The colored points are projected LiDAR measurements in the RGB image, showing where a range reference is available. They do not form a complete depth map; pixels without a point have no direct LiDAR observation in this overlay.

![LiDAR projection onto camera](visuals/01-lidar-projection-onto-camera.jpg)

## 2. Relative depth is not distance in meters

The labels pair sampled relative-depth outputs with reference Z values for objects. Compare ordering (near versus far) before numerical scale: a relative network score cannot be interpreted as meters until an appropriate calibration or scale model is established.

![Relative-depth output](visuals/02-relative-depth-output.jpg)

## 3. Checking the reconstructed geometry against a reference

The six panels move from RGB to the original depth network output, adapted depth, projected LiDAR, object geometry and a top-down X/Z comparison. Compare predicted and reference object locations rather than judging depth by its color palette. Their separation is the reconstruction error.

![Measured visual validation](visuals/03-measured-visual-validation.jpg)

## 4. Why the reference definition changes the error

These bars compare geometry errors using different object reference points: cuboid center, median projected LiDAR surface and nearest projected surface. A vehicle has physical extent, so these points are not interchangeable. The comparison uses 275 archived object-associated observations; it illustrates reference sensitivity rather than establishing a universally best target.

![Surface vs centroid measurement](visuals/04-surface-vs-centroid-measurement.jpg)

## Additional camera and geometry examples

These archived examples connect the camera image to metric geometry. The depth panels help explain the process; quantitative errors in the report establish its accuracy.

### Projecting a 3D point into the camera

A manual projection places a known 3D point onto the front-camera image. The marked location illustrates how coordinates in 3D become a pixel location.

[![Projecting a 3D point into the camera](visuals/expanded/01-measured-depth-and-projection/cam-front-manual-projection-d2a82c8b.jpg)](visuals/expanded/01-measured-depth-and-projection/cam-front-manual-projection-d2a82c8b.jpg)

### Projected reference 3D boxes

Reference boxes projected into the front camera show the relationship between scene geometry and image coordinates; these are not the detector’s predicted boxes.

[![Projected reference 3D boxes](visuals/expanded/01-measured-depth-and-projection/cam-front-official-3d-boxes-1e5e3526.jpg)](visuals/expanded/01-measured-depth-and-projection/cam-front-official-3d-boxes-1e5e3526.jpg)

### Camera principal point

The marker shows the calibrated principal point, an intrinsic camera parameter used in the projection equations.

[![Camera principal point](visuals/expanded/01-measured-depth-and-projection/cam-front-principal-point-abaa350d.jpg)](visuals/expanded/01-measured-depth-and-projection/cam-front-principal-point-abaa350d.jpg)

### Depth comparison — example 02

Read the camera image, depth visualizations and geometric overlays together. Compare the same scene locations across panels rather than treating the display colors as distances in meters.

[![Depth comparison — example 02](visuals/expanded/01-measured-depth-and-projection/example-02-7399035b.jpg)](visuals/expanded/01-measured-depth-and-projection/example-02-7399035b.jpg)

### Depth comparison — example 04

A different street view shows how depth evidence and the geometric reference can be compared across the scene.

[![Depth comparison — example 04](visuals/expanded/01-measured-depth-and-projection/example-04-ce2815e7.jpg)](visuals/expanded/01-measured-depth-and-projection/example-04-ce2815e7.jpg)

### Depth comparison — difficult example 06

A difficult retained case illustrates why geometry and scale need numerical checks, not just a visually plausible depth map.

[![Depth comparison — difficult example 06](visuals/expanded/01-measured-depth-and-projection/example-06-04b1878f.jpg)](visuals/expanded/01-measured-depth-and-projection/example-06-04b1878f.jpg)

## Annotated video

Watch the sequence to inspect how results change across frames. Treat this as a demonstration; the corresponding quantitative evaluation establishes the measured performance.

[Open or download the annotated MP4](visuals/annotated-demo.mp4). GitHub may require downloading for playback.

## Expanded figure collections

**61 separate archived figures** in the categorized collections below (some are the preview figures above). Click a collection and then any individual figure. The full-resolution originals remain in their phase archive.

| Collection | Figures |
|---|---:|
| [Measured depth and projection](gallery/01-measured-depth-and-projection.md) | 14 |
| [Quantitative plots — part 1](gallery/02-quantitative-plots-01.md) | 24 |
| [Quantitative plots — part 2](gallery/02-quantitative-plots-02.md) | 5 |
| [Geometry and depth concepts](gallery/03-geometry-and-depth-concepts.md) | 18 |

