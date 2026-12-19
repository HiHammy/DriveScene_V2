# Phase 4 · Higher-scoring scene — scene 0806

[Back to featured gallery](../Visuals.md) · [Technical report](../Technical_Report.pdf)

Each image is the same moment (frame 20) with a different algorithm’s estimate. Muted blue = annotation reference; green = tracker and track ID. Scene-level HOTA (a combined detection/association score) for DS-Track-C **46.7%**, BoT-SORT **45.0%**, DS-Track-A **52.4%**. These percentages are for the sequence, not the still.

**DS-Track-C — classical DriveScene tracker**

[![DS-Track-C — classical DriveScene tracker](../visuals/walkthroughs/case-1/ds-track-c.jpg)](../visuals/walkthroughs/case-1/ds-track-c.jpg)

**BoT-SORT — existing baseline**

[![BoT-SORT — existing baseline](../visuals/walkthroughs/case-1/bot-sort.jpg)](../visuals/walkthroughs/case-1/bot-sort.jpg)

**DS-Track-A — appearance/camera-motion candidate**

[![DS-Track-A — appearance/camera-motion candidate](../visuals/walkthroughs/case-1/ds-track-a.jpg)](../visuals/walkthroughs/case-1/ds-track-a.jpg)

The IDs are local to each tracker. Read a tracker’s identity continuity over a video or measured matching table; a single frame does not establish switches or fragmentation.
