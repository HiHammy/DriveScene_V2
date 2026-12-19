# Phase 10 — Closure A Measurement Truth

[Back to phase gallery](../Visuals.md) · [All phases](../../../../VISUALS.md)

Archived evidence. Every image is separately clickable; filenames/IDs follow the original analysis. These are selected viewing copies, not newly measured results.

**Reading this collection:** Check the coordinate convention and source support for each measurement. A corrected coordinate transform addresses that diagnostic, not the absence of independent ground truth. Open any image for the larger viewing copy. Captions distinguish archived evidence from interpretation; selected cases do not estimate failure frequency.

### 116 detector proxy versus annotation backed recall

**Original figure title:** Detector proxy versus annotation-backed recall. Compare detector agreement with recall against separately projected annotation boxes. Agreement with the detector is a proxy, not an independent measurement of recall. **Archived context:** Common 1,152 odd frames; 4,901 projected nuScenes reference boxes; not Tesla labels. [Technical report, p. 60](../Technical_Report.pdf).

[![116 detector proxy versus annotation backed recall](../visuals/expanded/08-closure-a-measurement-truth/116-detector-proxy-versus-annotation-backed-recall-2d3ddaa9.jpg)](../visuals/expanded/08-closure-a-measurement-truth/116-detector-proxy-versus-annotation-backed-recall-2d3ddaa9.jpg)

### 117 detector proxy versus annotation precision

Compare proxy agreement with precision against the projected reference. A prediction that agrees with another model is not automatically correct. **Archived context:** Historical common support; projected official 3D annotations, not manual 2D Tesla labels. [Technical report, p. 133](../Technical_Report.pdf).

[![117 detector proxy versus annotation precision](../visuals/expanded/08-closure-a-measurement-truth/117-detector-proxy-versus-annotation-precision-721fd53d.jpg)](../visuals/expanded/08-closure-a-measurement-truth/117-detector-proxy-versus-annotation-precision-721fd53d.jpg)

### 118 shared misses against independent projected reference

Look for reference objects missed by both systems. Shared misses disappear from a detector-agreement score but remain errors against an independent reference. **Archived context:** Both dense detector and sparse tracker miss the same eligible objects. [Technical report, p. 61](../Technical_Report.pdf).

[![118 shared misses against independent projected reference](../visuals/expanded/08-closure-a-measurement-truth/118-shared-misses-against-independent-projected-reference-d9eb218d.jpg)](../visuals/expanded/08-closure-a-measurement-truth/118-shared-misses-against-independent-projected-reference-d9eb218d.jpg)

### 119 ground truth hit categories

Separate the reference objects detected by both variants, only one, or neither. These categories distinguish relative agreement from actual reference recall. **Archived context:** Counts on common unobserved odd frames. Prediction categories omit ignored predictions. [Technical report, p. 134](../Technical_Report.pdf).

[![119 ground truth hit categories](../visuals/expanded/08-closure-a-measurement-truth/119-ground-truth-hit-categories-69e81242.jpg)](../visuals/expanded/08-closure-a-measurement-truth/119-ground-truth-hit-categories-69e81242.jpg)

### 120 prediction agreement categories

Compare prediction categories at the same frame support; matching predictions and reference-supported correct detections are different quantities. **Archived context:** Counts on common unobserved odd frames. Prediction categories omit ignored predictions. [Technical report, p. 135](../Technical_Report.pdf).

[![120 prediction agreement categories](../visuals/expanded/08-closure-a-measurement-truth/120-prediction-agreement-categories-a99b6431.jpg)](../visuals/expanded/08-closure-a-measurement-truth/120-prediction-agreement-categories-a99b6431.jpg)

### 121 scene level proxy optimism

**Original figure title:** Scene-level proxy optimism. Read the difference between proxy and annotation-backed evaluation by scene. Positive apparent improvement can be overstated if both systems make the same errors. **Archived context:** Each dot is one historical scene; marker size reflects reference support. Not independent Tesla truth. [Technical report, p. 62](../Technical_Report.pdf).

[![121 scene level proxy optimism](../visuals/expanded/08-closure-a-measurement-truth/121-scene-level-proxy-optimism-6787035c.jpg)](../visuals/expanded/08-closure-a-measurement-truth/121-scene-level-proxy-optimism-6787035c.jpg)

### 122 projected reference identity consistency

**Original figure title:** Projected-reference identity consistency. Distinguish image-space measurements, relative depth and independently validated metric truth. Some tests use independent public-dataset annotations; real-world Tesla footage demonstrations use offline proxies, not Tesla internal outputs. **Archived context:** Projected camera-reference diagnostic on all frames, not official nuScenes tracking metric. [Technical report, p. 136](../Technical_Report.pdf).

[![122 projected reference identity consistency](../visuals/expanded/08-closure-a-measurement-truth/122-projected-reference-identity-consistency-150ab4b8.jpg)](../visuals/expanded/08-closure-a-measurement-truth/122-projected-reference-identity-consistency-150ab4b8.jpg)

### 123 identity switches and fragments

Distinguish image-space measurements, relative depth and independently validated metric truth. Some tests use independent public-dataset annotations; real-world Tesla footage demonstrations use offline proxies, not Tesla internal outputs. **Archived context:** Historical projected-reference matching; not true Tesla identity evaluation. [Technical report, p. 137](../Technical_Report.pdf).

[![123 identity switches and fragments](../visuals/expanded/08-closure-a-measurement-truth/123-identity-switches-and-fragments-ff03fe4b.jpg)](../visuals/expanded/08-closure-a-measurement-truth/123-identity-switches-and-fragments-ff03fe4b.jpg)

### 124 tesla independent label readiness

Distinguish image-space measurements, relative depth and independently validated metric truth. Some tests use independent public-dataset annotations; real-world Tesla footage demonstrations use offline proxies, not Tesla internal outputs. **Archived context:** Overlapping secondary reviews are not extra independent frames. No model-inferred labels treated as truth. [Technical report, p. 38](../Technical_Report.pdf).

[![124 tesla independent label readiness](../visuals/expanded/08-closure-a-measurement-truth/124-tesla-independent-label-readiness-5ee44427.jpg)](../visuals/expanded/08-closure-a-measurement-truth/124-tesla-independent-label-readiness-5ee44427.jpg)

### 125 reference diagnostic archived comparison

Distinguish image-space measurements, relative depth and independently validated metric truth. Some tests use independent public-dataset annotations; real-world Tesla footage demonstrations use offline proxies, not Tesla internal outputs. **Archived context:** Original final reference comparison; historical projected annotations only. [Technical report, p. 138](../Technical_Report.pdf).

[![125 reference diagnostic archived comparison](../visuals/expanded/08-closure-a-measurement-truth/125-reference-diagnostic-archived-comparison-97af2cb6.jpg)](../visuals/expanded/08-closure-a-measurement-truth/125-reference-diagnostic-archived-comparison-97af2cb6.jpg)

