# Phase 10 expanded blind annotation packet — review protocol

The 365 planned frames are a frozen systematic sample of 73 already-development clips. This is an expansion of label coverage, NOT a new independent holdout. Keep the frame-to-clip source key private and separate from the reviewer.

1. Review image_id PNGs in manifest order without model overlays, model predictions, or experimental outcomes. Do not mark labels verified merely because a model suggested them.
2. Label visible road users with class, tight visible 2D bounding box, occlusion/truncation indicator, and ambiguity flag. Keep empty frames and unknown objects explicit rather than dropping them.
3. Lane/drivable annotations require a separate written class policy consistent with DriveScene's target rasterizer; do not equate shoulders with drivable lanes. Record ambiguous boundaries instead of forcing labels.
4. Double-label a fixed subset of at least 20% before evaluating model agreement: select by SHA-256 of image_id in ascending order. Check class agreement, IoU and lane-mask overlap; independently adjudicate disagreements. The 365 images remain unlabeled until a human reviews them.
5. Track identity cannot be verified from isolated still frames; use the earlier Phase 10M sequence packet for IDF1 and identity-switch evaluation. Do not infer metric depth, speed or ego pose from these labels.
6. Freeze the final human-labeled ledger and hash before measuring detector precision/recall or segmentation IoU; report all denominator and uncertainty decisions, per provisional drive group and per clip.
