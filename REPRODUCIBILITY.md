# Reproducibility

## Portable headline-result arithmetic replay

From a fresh checkout, with Python 3 (standard library only):

    python scripts/reproduce_phase11_ab08.py

The script reads the Phase 11 selected comparison register, checks the frozen Phase 9 clearance-veto AB08 candidate and control fractions, recomputes the percentage-point difference, checks the 2% gate, and prints the decision. It needs no models, raw footage, GPU or external packages. Expected: 18.1325% to 10.5509%, -7.5816 percentage points; acceptance fails. This replays a recorded summary, not independent model inference or raw-cell reconstruction.

## Full experiments

The original code and configs are research scripts, some with workstation-specific input paths. Raw BDD100K/nuScenes/CARLA inputs, model checkpoints, software environments and private Tesla evidence are not shipped. Start with the relevant phase report, original protocol and configurations. Full clean-machine replay, calibrated real-world validation and end-to-end timing are not certified by this release.

## Phase 11A portable contrast replay

[Self-contained sufficient-statistics bundle](docs/V2/phase11_A_preliminary/portable_metric_reproduction/README.md). A fresh-folder run on the Windows WSL workstation passed all 45 contrasts / 315 scalar comparisons. It is a numerical replay, not a full pipeline reproduction.
