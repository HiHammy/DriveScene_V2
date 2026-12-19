#!/usr/bin/env python3
"""Documentation-only illustrative geometry; no footage processing, training or scheduling."""
from pathlib import Path
import shutil
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch
root=Path.home()/"DriveScene-phase10"
docs=root/"docs/V2"
art=docs/"artifacts/phase10_next_work"
art.mkdir(parents=True,exist_ok=True)
fig=plt.figure(figsize=(13,6),facecolor="white")
gs=fig.add_gridspec(1,2,width_ratios=[1,1.35],left=.055,right=.975,bottom=.21,top=.81,wspace=.24)
ax=fig.add_subplot(gs[0]); ax.set_aspect("equal"); ax.set_xlim(-8,11); ax.set_ylim(-3,25)
ax.set_title("A  |  World coordinates (meters)",loc="left",fontweight="bold",fontsize=14)
ax.set_xlabel("Lateral position (m)"); ax.set_ylabel("Forward position (m)")
ax.axvline(0,color="#c7d0d8",linestyle="--",linewidth=1)
ax.axvspan(-2,5,color="#eef2f5",zorder=0)
for y,c,label in [(0,"#427da6","Ego at t0"),(8,"#00897b","Ego at t1")]:
    ax.add_patch(Rectangle((-0.9,y-1.6),1.8,3.2,facecolor=c,edgecolor="white",linewidth=1.5,zorder=3))
    ax.text(-1.3,y,label,ha="right",va="center",color=c,fontsize=10,fontweight="bold")
ax.add_patch(Rectangle((2.1,18.0),1.8,4.0,facecolor="#d97721",edgecolor="white",linewidth=1.5,zorder=3))
ax.text(4.1,20.8,"Parked car\n(3 m, 20 m)",ha="left",va="center",fontsize=10,color="#975411",fontweight="bold")
ax.plot([0,3],[0,20],"--",color="#427da6",alpha=.8); ax.plot([0,3],[8,20],"--",color="#00897b",alpha=.8)
ax.text(1.6,9.5,"20 m\nforward",color="#427da6",fontsize=10,ha="left")
ax.text(1.9,15.6,"12 m\nforward",color="#00897b",fontsize=10,ha="left")
ax.annotate("",xy=(-.05,6.2),xytext=(-.05,1.8),arrowprops=dict(arrowstyle="->",color="#344054",linewidth=2))
ax.grid(alpha=.16)
ax2=fig.add_subplot(gs[1]); ax2.set_title("B  |  Camera image coordinates (pixels)",loc="left",fontweight="bold",fontsize=14)
ax2.set_xlim(0,1280);ax2.set_ylim(720,0);ax2.set_aspect("equal")
ax2.set_xlabel("Horizontal pixel coordinate u");ax2.set_ylabel("Vertical pixel coordinate v")
ax2.axhspan(0,360,color="#e7f0f8");ax2.axhspan(360,720,color="#e9edf0")
ax2.axvline(640,color="#99a6b4",linestyle="--",linewidth=1)
ax2.text(640,110,"Optical center u = 640",ha="center",color="#475467",fontsize=10)
# Simple pinhole example: same fixed world point, camera translates +8 m forward.
f=600.; cx=640.; lateral=3.; z0=20.; z1=12.
u0=cx+f*lateral/z0; u1=cx+f*lateral/z1
# Vertical center chosen for illustration; width scales with distance.
for u,z,c,lbl,y in [(u0,z0,"#427da6","t0: 730 px",385),(u1,z1,"#00897b","t1: 790 px",410)]:
    w=f*1.8/z; h=f*1.5/z
    ax2.add_patch(Rectangle((u-w/2,y-h/2),w,h,edgecolor=c,facecolor="none",linewidth=3,zorder=4))
    ax2.scatter([u],[y],s=30,color=c,zorder=5)
    ax2.annotate(lbl,xy=(u,y),xytext=(u-145 if z==z0 else u+115,270 if z==z0 else 505),ha="center",fontsize=11,color=c,fontweight="bold",arrowprops=dict(arrowstyle="->",color=c))
ax2.annotate("",xy=(u1,550),xytext=(u0,550),arrowprops=dict(arrowstyle="<->",color="#344054",linewidth=2))
ax2.text((u0+u1)/2,580,"60 px horizontal shift",ha="center",fontsize=9,color="#344054")
ax2.text(640,650,"Same object; larger box and shifted pixel center",ha="center",fontsize=11,fontweight="bold",color="#344054")
fig.suptitle("World-space vs. image-space prediction",fontsize=21,fontweight="bold",x=.055,ha="left",y=.96)
fig.text(.055,.88,"Illustrative parked-car example: ego moves 8 m forward while the other vehicle remains stationary.",fontsize=11,color="#344054")
fig.text(.055,.075,"World-space displacement = 0 m. Image-space displacement = 60 pixels horizontally.  u = cx + f*x/z (assumed f = 600 px).",fontsize=11,fontweight="bold")
fig.text(.055,.035,"Conceptual pinhole model, not a Tesla calibration or measured result. Vertical position and box height are illustrative.",fontsize=9,color="#475467")
png=art/"world_space_vs_image_space_prediction.png";fig.savefig(png,dpi=180,bbox_inches="tight",pad_inches=.15);plt.close(fig)
source=Path(__file__).read_text(encoding="utf-8").split("\nsource=Path(__file__)",1)[0]
(art/"plot_coordinate_example.py").write_text(source+"\nprint(png)\n",encoding="utf-8")
# Make the diagram available alongside the user's Windows review graphics.
win=Path("/mnt/c/Users/Michael/Downloads/DriveScene_Phase10_Review_Graphics_20261218")
if win.is_dir(): shutil.copy2(png,win/png.name)
plan=docs/"phase10_next_work_plan.md"
plan.write_text("""# Phase 10 pilot checkpoint and proposed next work — 2026-12-18

**Status: planning only.** Owner intends to authorize a subsequent unattended research run, but explicitly requested no research processing, training, queue activation, watchdog setup, or new downloads now. Keep Phase 10 technically completed baseline 10A–N frozen, scientific disposition NO_PROMOTION, no final PDF yet. The existing 30 inspected windows are development evidence, not an independent future holdout.

## Interview wording
**Controlled simulation-based validation and failure analysis of a camera-centric autonomous perception pipeline.** Phase 9 used 120 simulated episodes (40 development, 80 holdout), and development-only geometry correction studies; it was not a comprehensive synthetic neural-network retraining campaign. Phase 10 reused the frozen RGB perception/tracking stack and reference-free image-space diagnostics; no unvalidated metric 3D or world-space prediction conclusions.

## World-space versus image-space
See [original conceptual diagram](artifacts/phase10_next_work/world_space_vs_image_space_prediction.png) and its [generation source](artifacts/phase10_next_work/plot_coordinate_example.py). Pixel motion combines actor motion, camera motion and perspective. Metric trajectories require trustworthy camera calibration, depth/scale, time alignment, reference pose and coordinate-frame transforms; reconstruction may be estimated, but independent references are necessary to validate it. No Tesla calibration or measured numerical geometry is implied by the toy illustration.

## Proposed order and parallel streams (not launched)
1. A — Inventory the **existing** approximately 70 GB of the owner's local footage, approved paths only. Hash exact duplicates and group near-duplicate/repeated routes; inspect quality/camera condition/metadata/timestamps; retain originals; build reviewed, drive-grouped train/dev/sealed holdout manifests. Do not use the already inspected 30 clips as final independent holdout. Keep private data local; no external Tesla downloads yet.
2. B — BDD100K: audit original training/validation split, recovered weights and lane annotation semantics; compare 8k fixed baseline against a controlled 16k expansion using unchanged validation and metrics; advance to 32k only if marginal benefit warrants it. Avoid split leakage.
3. C — nuScenes: audit existing labelled geometry, motion, and forecast splits/results; expand the supervised study where specific errors justify it; compare metric models against simple baselines on fixed held-out scenes.
4. D — CARLA: reproduce isolated failures with controlled references; selective algorithmic or synthetic training experiments only when a hypothesis/metric and independent test set justify them. No broad synthetic data regeneration merely for volume.
5. E — Tesla adaptation: after screening/split freeze, choose validated supervision or self-supervised objectives, start frozen-model baseline, then targeted ablations. Evaluate independently labelled image-space results where possible; investigate calibration and independent metric references before world-space accuracy claims.

## First unattended run design (proposal; requires authorization)
- Read-only preflight on 2026-12-18: Intel Core i7-9700K, 8 cores / 8 logical processors, 31.9 GiB RAM, RTX 2080 SUPER 8 GiB VRAM (2.18 GiB used at snapshot), C: 149.4 GiB free. Recheck free disk, external storage mount/health and existing processes immediately before any run.
- CPU stream: metadata/hash/decode screening, deterministic manifest construction, quality and duplicate grouping, existing evidence analysis. Start with conservative worker count, RAM and disk controls, measure throughput; never duplicate the original 70 GB or extract all frames blindly.
- GPU stream: exactly one GPU-intensive job; only execute independently frozen, smoke-tested experiments after checking checkpoints/splits and resource budget. A BDD learning-curve pilot is an option if prerequisites ready; otherwise queue useful frozen inference on approved development footage. No training on a sealed test set.
- First compare expanded frozen baseline; improve algorithm/data one variable at a time; compare revised algorithms against same held-out inputs. Prioritize higher cadence/pose/depth and trajectory failure diagnostics. More data alone cannot resolve calibration/metric observability or bad algorithm assumptions.
- Use separate immutable run IDs, inputs/model/code hashes, compact milestone logs, checkpoints, measured throughput estimates, and completion receipts. Preserve all original 10A–N evidence and 54 presentation figures. Do not overwrite completed runs.
- For an eventual eight-hour run, preflight + smoke tests, CPU/GPU queues where independent, periodic heartbeat (e.g. 5 minutes), resume from last verified checkpoint, at most 3 retries for transient infrastructure failures, and explicit pause on scientific/data-integrity or persistent failures. A local watchdog may restart known jobs; it cannot reliably invent a code correction or make a research decision. Any scheduled assistant repair/check-in depends on normal availability/usage and separate authorization. No blanket self-edit/retry loop that could silently change experimental definitions. No guaranteed eight-hour completion; ETA after pilot throughput.
- Stop at terminal checkpoint, disable only this run's watchdog, preserve evidence manifest and summarize blockers/next decisions. No physical vehicle control/safety deployment.
""",encoding="utf-8")
log=docs/"phase10_project_log.md"
marker="## Proposed post-pilot workstreams (planning only) — 2026-12-18"
existing=log.read_text(encoding="utf-8")
if marker not in existing:
    with log.open("a",encoding="utf-8") as h:
        h.write("\n\n"+marker+"\nOwner requests defer PDF and preserve existing 10A–N technical baseline; 54 numbered review figures and source manifest saved on Windows; two contact sheets saved in the personal project Library. Next proposed research: quality-screen existing ~70 GB, freeze independent drive splits, BDD controlled expansion, supervised nuScenes geometry/motion, selective CARLA diagnostics, Tesla-domain experiments. Public Tesla clips deferred. See [phase10_next_work_plan.md](phase10_next_work_plan.md), including world/image-space diagram and read-only hardware inventory. Phase 9 interview wording: controlled simulation-based validation and failure analysis of a camera-centric autonomous perception pipeline. No research jobs, downloads, training, queue or watchdog activated. Await explicit launch authorization; preserve NO_PROMOTION baseline and scientific blockers.\n")
print("Planning note:",plan)
print("Conceptual PNG:",png)
print("Project log:",log)
