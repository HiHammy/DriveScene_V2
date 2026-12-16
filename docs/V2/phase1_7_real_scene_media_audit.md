# Retrospective real-scene media audit — 2026-12-16

Priority: finish the Phase 7 technical study guide first, following explicit PDF approval. This is an inventory/gap note, not permission to regenerate experiments or start Phase 8.

Checked Phase 1–7 project logs and actual Windows Downloads / WSL results folders. Counts below are existing MP4 files, not distinct source scenes or proof of video quality.

| Phase | Existing evidence and path (Windows Downloads) | Follow-up after Phase 7 |
| --- | --- | --- |
| 1 | DriveScene_Phase1_Review_Graphics: 99 files, no MP4; ClassicalLane_Test_20261214: 29 classical exploration MP4s also copied to Phase 3 archive. | Locate or render actual trained SegFormer lane/road overlays, representative success and failure, using frozen outputs/weights. Classical negative experiments do not replace trained model evidence. |
| 2 | DriveScene_Phase2_Review_Graphics: 201 files, no MP4. Actual camera/geometry/depth images saved; additional Phase 1/2 images retained under Phase 3 review archive. | Locate or render camera+depth+metric object geometry footage with fixed scales and calibration/reference caveats. |
| 3 | DriveScene_Phase3_Review_Graphics: 37 MP4s: four original occupancy sequences, four selected review clips, 29 classical lane experiment clips. Phase 3 log records 438 review JPEGs across 146 benchmark scenes and 5,857 preserved grid outputs. | Verify playback and index existing files; avoid redundant regeneration. |
| 4 | DriveScene_Phase4_Evidence: 12 MP4s (smoke, two-camera pilot, three original final holdout, four cross-view review, three iteration-3 final comparisons). | Index existing files and choose useful footage for eventual publication; no duplication needed. |
| 5 | DriveScene_Phase5_Review_Graphics/videos: 3 MP4s (better scene-1010, typical scene-0132, poor scene-0047). | Review playback/coverage and retain original source keyframes or references. |
| 6 | DriveScene_Phase6_Review_Graphics/videos: 3 final MP4s (higher error scene-0377, middle scene-1045, lower scene-0376); 3 draft copies/variants also exist. DriveScene_Phase6_Scaling_Review: 0 MP4, but A6 camera photos and plots saved. | Preserve original videos; consider actual A6 expanded-vs-old velocity comparison clips after Phase 7. |
| 7 | DriveScene_Phase7_Review_Graphics: 17 MP4 renderings across 4 unique CAM_FRONT scenes (8 nominal 2 FPS, 9 timestamp-aware 10 FPS keyframe-hold renderings). See video_review_index.csv and VIDEO_REVIEW_START_HERE.md; latest media commit ef50c06. | Ready for guide discussion. No embedded video required. |

No videos were newly rendered or modified by this retrospective audit. No Phase 1–6 PDF changes, no new experiments. Phase 1/2 findings mean no dedicated MP4 located in inspected canonical folders, not proof none exist elsewhere. Existing videos and original keyframes may be duplicated across folders, and source dataset footage remains at original dataset paths. Verify quality, provenance, licensing for public release and external backup during later comprehensive review.

Retention standard: preserve original camera frames or traceable source paths/timestamps/hashes, overlay video, representative high-quality stills, raw measured data, scripts, and a manifest. Prefer good/typical/poor examples and one multi-actor or multi-scene overview where appropriate. PDFs use stills and plots, not embedded videos. Keep raw/derived media organized for later YouTube editing.
