# Archived research and utility scripts

This folder preserves **older Python, PowerShell and other research helpers copied from the Windows/WSL workstation into GitHub**. During development we wrote many small scripts to prepare data, launch and monitor experiments, recover from failures, create figures and check outputs. Some were one-time tools, not reusable algorithm modules. Keeping them here preserves the development record without mixing them with the main implementation. These are archived copies, not current execution instructions.

## Examples of what is here

| Purpose | Example |
|---|---|
| Prepare an experiment queue | [prepare_expanded_queue.py](DriveScene_Phase10_Footage/Phase10_Automation/prepare_expanded_queue.py) — prepares additional Phase 10 work. |
| Monitor long-running jobs | [phase10_campaign_watchdog_20261218.ps1](DriveScene_Phase10_Footage/Phase10_Automation/phase10_campaign_watchdog_20261218.ps1) — historical automation for monitoring the campaign. |
| Create review figures | [generate_phase10_review_figures.py](DriveScene_Phase10_Footage/Phase10_Automation/generate_phase10_review_figures.py) — Phase 10 plotting and review assets. |
| Inspect experiment errors | [audit_kf_regression.py](DriveScene_Phase10_Footage/Phase10_Research_Kalman_v1/audit_kf_regression.py) — investigates Kalman-filter regression. |
| Verify saved evidence | [collect_verified_media.py](DriveScene_Phase11_Atlas_Media_20261218/collect_verified_media.py) — collects previously verified media for the Phase 11 atlas. |

## Should I run these?

Generally, no. Some scripts have machine-specific paths, obsolete APIs, incomplete tests or destructive maintenance operations. Start from [the current source code index](../../docs/SOURCE_CODE.md) and phase guides instead. Only run an archived script after checking exactly what it does.

The [file inventory](MANIFEST.csv) records the original workstation-relative paths and exact file-content identifiers. No bulk recordings, datasets, checkpoint weights or generated media are added here.
