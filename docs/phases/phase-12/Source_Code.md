# Phase 12 — Source code and configuration

[Phase guide](README.md) · [All phase code](../../../SOURCE_CODE.md) · [Data and results](Data_and_Results.md)

## How these files fit together

Inspect the frozen reproduction helpers and integration/reproducibility scope. This is not a completed Phase 12 campaign or final report.

The roles below are an index, not an execution order. Start with the research guide and frozen protocols. Scripts marked historical are experiments or utilities, not necessarily retained candidates. Descriptions come from module docstrings where available, otherwise from filenames and source structure; file literals are not guaranteed outputs.


## Other / shared

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [phase12_frozen_reproduction.py](../../../src/v2/phase12_frozen_reproduction.py) | Run original frozen Phase7 confirmation evaluator, separate output, no fit. | Symbols: sha, dump, read; File literals: velocity_metrics.csv, trajectory_metrics.csv, paired_log_bootstrap.csv, protocol.json, status.json, summary.json, verification.json, predictions.npz |

## Historical workstation versions

These are not the canonical run entry points. They are preserved for traceability, debugging and recovery.

| File | Why it exists | Source interface / references |
|---|---|---|
| [phase12_inventory_probe.py](../../../archive/workstation_source/DriveScene_Phase11_Audit/phase12_inventory_probe.py) | Checks or diagnoses phase12 inventory probe. | Imports: pathlib |
| [phase12_probe.py](../../../archive/workstation_source/DriveScene_Phase11_Audit/phase12_probe.py) | Checks or diagnoses phase12 probe. | Imports: pathlib |

## Common helpers

[Shared source and configuration](../../../SOURCE_CODE.md#shared-and-unclassified-helpers).
