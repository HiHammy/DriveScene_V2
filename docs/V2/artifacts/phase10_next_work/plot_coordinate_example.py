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
print(png)
