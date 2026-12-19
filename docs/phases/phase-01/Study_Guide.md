# Phase 01 study guide — Semantic segmentation

**Target study time: 15 minutes**, including worked calculations and retrieval practice. Times are estimates, not a deadline; use the PDF pages to investigate unfamiliar concepts. Worked examples are illustrative unless explicitly labeled actual archived results. Try the questions before looking at the answer key.

## Study objective (2 min)

At the end of this lesson, you should be able to explain why a pixel-level lane predictor is different from a lane geometry or vehicle-control solution, how SegFormer learns, and why lane IoU must be interpreted alongside annotation support.

**Pipeline position:** camera image → semantic class logits → mask → later metric geometry and spatial evidence. V1 object boxes do not tell us which pixels are drivable. A segmentation model predicts a class at each location instead.

## Concepts and algorithms (4 min)

- **Semantic segmentation** assigns a class to each pixel. It does not assign identities to instances. Road/alternative drivable area and lane markings are comparatively thin or imbalanced classes.
- **Ground truth** in BDD100K is a supplied annotation, not a perfect reconstruction of every physical road marking. A missing label can mean unannotated rather than absent.
- **SegFormer** uses a hierarchical Transformer encoder to obtain multi-scale features and a lightweight decoder to combine them. Self-attention can integrate context beyond adjacent pixels; this is useful when paint is weak, curved or partly occluded. The decoder restores a dense class map.
- **Training versus inference:** training compares logits to labels and changes weights; inference freezes weights and predicts masks. The number of train images and a held-out evaluation protocol determine what the reported accuracy actually means.
- **Class imbalance:** if 95% of pixels are not lanes, predicting background everywhere can look accurate under pixel accuracy while failing the actual task. Lane-focused loss weighting or model selection can help but may increase false positives. Phase 1 explored segmentation approaches and the 8k-image SegFormer-B2 run, while evaluating lane performance separately from dominant classes.

Lane masks and row-based lane regressors are not interchangeable. A row-sampled predictor assumes a representation of individual lane curves, whereas the BDD annotations and their point/curve semantics require a compatible parser. Treat representation mismatch as a data/label engineering problem before declaring a network inadequate.

## Mathematics and worked example (4 min)

For pixel $i$ with logits $z_{ic}$, convert to a distribution over classes:

$$p_{ic}=\frac{\exp(z_{ic})}{\sum_k\exp(z_{ik})}.$$

For label $y_i$, cross-entropy is

$$L=-\frac{1}{N}\sum_{i=1}^{N}w_{y_i}\log p_{i,y_i}.$$

$w_c$ is an optional class weight. Changing weights changes the training objective, not the definition of IoU. Ignored labels must not silently become background.

For one class, intersection over union is

$$\mathrm{IoU}=\frac{TP}{TP+FP+FN}.$$

TP = correctly predicted lane pixels; FP = predicted lane outside the annotation; FN = labeled lane missed. True negatives do not improve lane IoU. Precision = TP/(TP+FP); recall = TP/(TP+FN). All three answer different questions.

**Illustrative calculation (not an experiment):** a label contains 100 lane pixels and the model predicts 90, with 60 overlapping. TP=60, FP=30, FN=40. IoU=60/130=0.462, precision=60/90=0.667, recall=60/100=0.600. If you increase confidence threshold and predict fewer lane pixels, FP might fall but FN may rise. A best-looking threshold on the test set is not a legitimate unbiased selection.

For attention, the conceptual operation is $\mathrm{softmax}(QK^\top/\sqrt{d_k})V$. Query/key similarity weights value features. Attention is learned feature aggregation, not physical evidence that the network "knows" lane geometry.

## What our research decided (2 min)

The documented lane-focused SegFormer-B2 result reached lane IoU **0.3524**. This is an image-space result against the specified labels, not a measurement of all physical lanes or road safety. Phase 11 also found that lane performance responds to the amount of label support; a zero-support stratum cannot establish physical absence. Retain lane segmentation as a measured observation interface; later geometry and memory should preserve uncertainty.

The distinction matters downstream: an absent mask passed as "definitely no lane" can create a false spatial conclusion. Report failure cases, class-specific metrics, development/holdout split, and supported reference limits rather than just a single average.

## Retrieval practice (3 min)

1. Why can very high pixel accuracy coexist with poor lane IoU?
2. Recompute the example IoU if TP=70, FP=20, FN=30.
3. What changes when we increase the lane-class loss weight?
4. Why can't a missing lane annotation be treated as proof of no physical lane?
5. Why is a dense semantic mask not yet a metric lane curve?

### Answer key

1. Background dominates, and pixel accuracy rewards true negatives. IoU excludes true negatives.
2. $70/(70+20+30)=0.5833$.
3. Incorrect lane predictions contribute more to the objective; performance may trade precision against recall. IoU definition stays fixed.
4. The reference can be incomplete; the physical object and the annotation are different.
5. The mask gives pixel labels only. Camera calibration, depth and a coordinate model are required to infer physical geometry.

### Evidence navigation

- [Phase 1 report, pp. 5–8](Technical_Report.pdf#page=5): BDD100K, class imbalance, cross-entropy and IoU.
- [Phase 1 report, pp. 10–13](Technical_Report.pdf#page=10): SegFormer and metric interpretation.
- [Phase 1 report, pp. 18–20](Technical_Report.pdf#page=18): lane results and example context.
- [Phase 11 synthesis, pp. 10–11](../phase-11/Technical_Report.pdf#page=10): lane support audit.
- Read [Project Log](Project_Log.md) when studying the experiment chronology and exact checkpoint lineage.
