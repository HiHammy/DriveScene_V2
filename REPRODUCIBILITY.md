# How to reproduce research results

This page explains how to check selected reported results yourself, and what you would need to repeat the original experiments. **Recalculating a result from saved measurements is different from rerunning the original model on the input data.** Only the numerical checks described here have been verified in a fresh folder; a complete model-to-report rebuild is not certified.

## Check a reported result with Python

From a fresh checkout, with Python 3 (standard library only):

    python scripts/reproduce_phase11_ab08.py

This example reads the saved Phase 11 comparison table for a Phase 9 experiment (AB08). It recomputes the percentage-point change between the original method and the clearance-veto variant and checks the research acceptance threshold. It needs no models, raw footage, GPU or external packages. Expected: 18.1325% to 10.5509%, -7.5816 percentage points; acceptance fails. This replays a recorded summary, not independent model inference or raw-cell reconstruction.

## Rerun a full experiment (additional files required)

The original code and configs are research scripts, some with workstation-specific input paths. Raw BDD100K/nuScenes/CARLA inputs, model checkpoints, software environments and private Tesla evidence are not shipped. Start with the relevant phase report, original protocol and configurations. Full clean-machine replay, calibrated real-world validation and end-to-end timing are not certified by this release.

## Check 45 additional Phase 11 comparisons

[Self-contained sufficient-statistics bundle](docs/V2/phase11_A_preliminary/portable_metric_reproduction/README.md). A fresh-folder run on the Windows WSL workstation passed all 45 contrasts / 315 scalar comparisons. It is a numerical replay, not a full pipeline reproduction.
