# DriveScene V2 — Files and data inventory

This page answers three questions: **What did we put on GitHub? What remains on the Windows research PC? What did we actually verify?** The counts include archived material and are not a measure of research quality or completion. Raw datasets and recordings are separate from the numerical result tables used in the reports.

## Where to find things

- [Visual gallery](VISUALS.md) — individual screenshots and selected annotated videos.
- [PDF and figure generation code](REPORT_SOURCES.md) — scripts used to create the research documents and plots.
- [Archived research and utility scripts](archive/workstation_source/README.md) — older data preparation, experiment, plotting and troubleshooting helpers.
- [Report verification index](docs/REPORT_INDEX.csv) — all eleven original PDFs, byte-verified.

## Source code: what was checked

The code check compared exact file-content hashes of 693 distinct source/config contents across 31 named Windows evidence folders, recognized loose DriveScene download scripts and the WSL project worktree source directories. 654 are in the canonical tree; all 693 are in the current branch or archived checkpoint tag after the archive update. No source/config content in the scoped inventory remains unmatched. Older V1-era source remains in historical checkpoint tags rather than cluttering active V2. This is not a promise that a dependency, external drive, device or uninspected directory contains no additional source.

## Files stored on the Windows research PC (31 project folders under Downloads)

Total logical file size (including duplicate copies): **136.27 GB**. These numbers include repeated copies and temporary render pages. Images include raw input, intermediate simulation buffers, screenshots, report renders and charts. They do not mean unique photographs.

| Category | Local file count | Logical bytes |
|---|---:|---:|
| archives | 168 | 15.81 GB |
| data logs | 86,337 | 42.82 GB |
| images | 60,715 | 35.11 GB |
| other | 253 | 0.04 GB |
| pdf | 26 | 0.55 GB |
| source config | 806 | 0.01 GB |
| video | 1,436 | 39.95 GB |
| weights | 136 | 1.98 GB |

### How many original image and video files were also on GitHub?

- Images: 125 of 60,715 local file copies matched the earlier tracked tree byte-for-byte before the expanded-gallery update. This excludes images embedded in PDFs and the re-encoded gallery previews.
- Videos: 11 of 1,436 local file copies matched the earlier tracked tree byte-for-byte. Nine distinct selected annotated videos are included in the gallery.
- Full images and videos remain in their existing archives; the gallery is not a bulk data backup.

### Other large datasets (outside the 31-folder total)

- Extracted nuScenes directories in WSL: 9.55 GB and 58.49 GB.
- Downloaded nuScenes train/val tar archives: 45.36 GB. These overlap the extracted datasets in content.
- Tesla Phase 10 project folder: 71.67 GB, already included in the Windows total; encrypted source ZIPs 15.66 GB and decrypted ZIP copies 15.65 GB, plus derived evidence. Do not sum source and derived archive copies as unique camera footage.

No bulk dataset, complete media collection, or full checkpoint archive has been copied into Git for this handoff. Original datasets and generated artifacts were not moved.

## What was verified — and what was not

All 11 original phase reports were opened and SHA-256 matched against the local copies. Gallery images decoded and all 9 MP4s decoded at least one frame; all gallery/report source links resolved locally. The Phase 11 portable replay passed 45 contrasts / 315 scalar checks. Full raw pipeline and PDF rebuild were not repeated.

## Additional images and numerical files added to GitHub

- **1,015 separately indexed gallery images** and nine annotated videos; complete Phase 10 and 11 atlas coverage by source entry. Gallery JPEG viewing copies are not byte-identical originals.
- **785** numeric source records, **705** distinct repository data paths, **509** newly staged files (268.78 MB stored). Includes plot tables and row-level derived experimental evidence. [Data navigation](DATA_AND_RESULTS.md) and [provenance ledger](docs/DATA_MANIFEST.csv).
- Windows inventory totals remain gross logical bytes and include copied/repeated files. Source recordings, raw corpus and full caches are not backed up by Git.

## Gallery readability update

The original archived image collection counts above are unchanged. Additional display copies include 15 Phase 1 candidates (75 individual panels) regenerated from the recovered frozen checkpoint, 50 Phase 3–5 walkthrough assets separated or reconstructed from saved image/measurement evidence, and three Phase 8 region graph crops. All 15 archived lane IoUs were reproduced exactly; these are viewing copies and selected numerical replays, not a new benchmark. See the phase galleries for per-source manifests. No raw datasets, model checkpoints or full local archives were added.
