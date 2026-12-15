from pathlib import Path
import sys, csv, shutil
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch, Polygon, Circle, Ellipse, FancyArrowPatch
from matplotlib.colors import ListedColormap
from matplotlib.lines import Line2D
ROOT=Path(__file__).resolve().parents[2]
OUT=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/"results/v2/phase3_review_graphics"
OUT.mkdir(parents=True,exist_ok=False)
for sub in ("01_conceptual_diagrams","02_measured_plots","03_original_measured_examples"): (OUT/sub).mkdir()
G="#16a34a"; R="#dc2626"; B="#2563eb"; A="#d97706"; N="#9ca3af"; S="#64748b"; INK="#1e293b"; L="#e8edf3"
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":12,"axes.spines.top":False,"axes.spines.right":False,"svg.fonttype":"none","figure.facecolor":"white","text.color":INK,"axes.labelcolor":INK,"xtick.color":INK,"ytick.color":INK})
manifest=[]
def save(f,stem,title,kind,detail):
    sub="01_conceptual_diagrams" if kind=="conceptual" else "02_measured_plots"
    p=OUT/sub/stem
    f.savefig(p.with_suffix(".png"),dpi=200,facecolor="white",bbox_inches="tight",pad_inches=.18)
    f.savefig(p.with_suffix(".svg"),facecolor="white",bbox_inches="tight",pad_inches=.18)
    manifest.append((sub+"/"+stem,title,kind,detail))
    plt.close(f)
def diagram(title,n=1,size=(8,4.6)):
    f,axes=plt.subplots(1,n,figsize=size,squeeze=False)
    f.suptitle(title,fontsize=17,fontweight="bold",y=.98)
    for ax in axes[0]: ax.set_xlim(0,10);ax.set_ylim(0,10);ax.set_aspect("equal");ax.axis("off")
    f.subplots_adjust(top=.85,bottom=.07,wspace=.15)
    return f,axes[0]
def rect(ax,x,y,w,h,c,alpha=1,edge=None,ls="-",lw=1,rounding=0):
    p=FancyBboxPatch((x,y),w,h,boxstyle=f"round,pad=0,rounding_size={rounding}",facecolor=c,edgecolor=edge or c,alpha=alpha,linewidth=lw,linestyle=ls) if rounding else Rectangle((x,y),w,h,facecolor=c,edgecolor=edge or c,alpha=alpha,linewidth=lw,linestyle=ls)
    ax.add_patch(p)
def txt(ax,x,y,t,sz=11,c=INK,ha="center",bold=False):ax.text(x,y,t,ha=ha,va="center",fontsize=sz,color=c,fontweight="bold" if bold else "normal")
def line(ax,x,y,c=S,ls="-",lw=1.5):ax.plot(x,y,color=c,linestyle=ls,linewidth=lw)
def arrow(ax,p,q,c=B,ls="-"):ax.add_patch(FancyArrowPatch(p,q,arrowstyle="-|>",mutation_scale=14,color=c,linewidth=1.8,linestyle=ls))
def ego(ax,x,y):ax.add_patch(Polygon([(x,y+.5),(x-.35,y-.3),(x+.35,y-.3)],closed=True,color=B))
def grid(ax,x=2,y=1.5,nc=7,nr=9,step=.7,free=(),occ=(),hist=()):
    for r in range(nr):
        for c in range(nc):
            k=(c,r); col=R if k in occ else G if k in free else A if k in hist else L
            rect(ax,x+c*step,y+r*step,step-.045,step-.045,col,alpha=.82 if col!=L else .8)
def vehicle(ax,x,y,w=2.3,h=3.8,c=S,alpha=1):
    rect(ax,x,y,w,h,c,alpha,rounding=.25)
    rect(ax,x+.17*w,y+.64*h,.66*w,.17*h,"#cbd5e1",alpha,rounding=.12)
    rect(ax,x+.17*w,y+.17*h,.66*w,.13*h,"#cbd5e1",alpha,rounding=.10)
def road(ax,mode="semantic",car=True):
    rect(ax,.3,1,9.4,7.8,"#9ab4c9" if mode=="semantic" else "#312e81",.8)
    ax.add_patch(Polygon([(.3,1),(3.9,6.7),(6.1,6.7),(9.7,1)],facecolor="#475569" if mode=="semantic" else "#d4b91e"))
    if mode=="semantic":ax.add_patch(Polygon([(1.1,1),(4,6.6),(6,6.6),(8.9,1)],facecolor=G,alpha=.42))
    line(ax,[5,5],[1,6.6],"white","--",2)
    if car:rect(ax,6.1,3.6,1.5,1.1,S,rounding=.15);rect(ax,5.95,3.45,1.8,1.4,"none",edge=R,lw=2)
def barplot(stem,title,labels,values,detail,colors=None,maxx=None,xlabel="Percent (%)"):
    f,ax=plt.subplots(figsize=(9,max(3.3,.53*len(labels)+1.4)))
    yy=np.arange(len(labels)); vals=np.asarray(values)
    ax.barh(yy,vals,color=colors or [S]*len(vals),height=.57)
    ax.set_yticks(yy,labels);ax.invert_yaxis();ax.set_xlabel(xlabel);ax.set_xlim(0,maxx or max(vals)*1.23);ax.grid(axis="x",alpha=.16);ax.set_axisbelow(True)
    for y,v in zip(yy,vals): ax.text(v+(maxx or max(vals)*1.23)*.012,y,f"{v:.2f}" + ("%" if "%" in xlabel else ""),va="center",fontweight="bold",fontsize=11)
    ax.set_title(title,loc="left",fontsize=16,fontweight="bold",pad=16)
    f.tight_layout();save(f,stem,title,"measured",detail)
def grouped(stem,title,labels,a,b,detail,la="Free recall",lb="False-free rate"):
    f,ax=plt.subplots(figsize=(10,4.9));y=np.arange(len(labels))
    ax.barh(y-.18,a,.32,label=la,color=G);ax.barh(y+.18,b,.32,label=lb,color=R)
    ax.set_yticks(y,labels);ax.invert_yaxis();ax.set_xlim(0,100);ax.set_xlabel("Percent (%)");ax.grid(axis="x",alpha=.2);ax.set_axisbelow(True)
    for j,v in enumerate(a):ax.text(v+1,y[j]-.18,f"{v:.2f}%",va="center",fontsize=10)
    for j,v in enumerate(b):ax.text(v+1,y[j]+.18,f"{v:.2f}%",va="center",fontsize=10)
    ax.legend(frameon=False,loc="lower right");ax.set_title(title,loc="left",fontsize=16,fontweight="bold",pad=16);f.tight_layout();save(f,stem,title,"measured",detail)
def donut(stem,title,labels,counts,colors,detail):
    f,ax=plt.subplots(figsize=(8,4.4));total=sum(counts)
    ax.pie(counts,colors=colors,startangle=90,counterclock=False,wedgeprops={"width":.24,"edgecolor":"white"})
    txt(ax,0,0,f"{max(counts)/total*100:.2f}%\n{labels[counts.index(max(counts))]}",19,bold=True)
    ax.legend([f"{l}: {v:,} ({v/total*100:.2f}%)" for l,v in zip(labels,counts)],loc="center left",bbox_to_anchor=(1,.5),frameon=False)
    ax.set_title(title,loc="left",fontsize=16,fontweight="bold");save(f,stem,title,"measured",detail)
# 01 project progression
f,axs=diagram("From image perception to persistent scene understanding",4,(14,4.8))
for i,a in enumerate(axs):
    if i<2:road(a,"semantic" if i==0 else "depth")
    elif i==2:grid(a,1.5,1.4,9,10,.78,free={(c,r) for c in range(3,6) for r in range(7)},occ={(6,5),(7,5),(6,6)});ego(a,5,.8)
    else:
        line(a,[2,2],[1,9],N,"--");line(a,[8,8],[1,9],N,"--");vehicle(a,4,1.1,1.2,1.8,B);vehicle(a,4,4,1.2,1.8,R);vehicle(a,6.5,5,1.2,1.8,A);arrow(a,(4.6,5.8),(4.8,8.6),G,"--");arrow(a,(7.1,6.8),(6,9),G,"--")
    txt(a,5,9.55,["Phase 1","Phase 2","Phase 3","Phases 4-8"][i],14,bold=True);txt(a,5,.1,["Semantics / detection","Metric geometry","Occupancy / free space","Persistent state / motion"][i],10)
save(f,"01_project_progression","Project progression","conceptual","Four conceptual panels from the review.")
# 02 BEV
f,aa=diagram("Bird's-eye-view occupancy grid",size=(6.6,7));a=aa[0]
grid(a,2,1.2,11,16,.5,free={(c,r) for r in range(12) for c in range(3,8)},occ={(3,7),(4,7),(3,8),(4,8),(7,3),(8,3),(7,4),(8,4)})
ego(a,4.75,1.1)
for m in [0,20,40,60,80]:txt(a,1.8,1.2+m*.1,f"{m} m",9,ha="right")
txt(a,2,.6,"25 m left",9);txt(a,7.5,.6,"25 m right",9);txt(a,4.75,.15,"Ego vehicle",10)
for i,(c,t) in enumerate([(G,"FREE"),(R,"OCCUPIED"),(L,"UNKNOWN")]):rect(a,8,7.8-i*.7,.35,.35,c);txt(a,8.45,7.98-i*.7,t,8,ha="left")
save(f,"02_bev_occupancy_grid","BEV occupancy grid","conceptual","160 x 100 actual cells; schematic reduced grid, 0.5 m real resolution.")
# 03 projection
f,aa=diagram("Camera backprojection",size=(8,5));a=aa[0];a.set_aspect("auto")
axp=(1,1.5);p=(8.2,7.5);arrow(a,axp,p);a.add_patch(Polygon([(3,2.2),(3,7.4),(4.5,8.2),(4.5,3)],facecolor=B,alpha=.15,edgecolor=B))
for j in range(1,4):line(a,[3,4.5],[2.2+j*1.3,3+j*1.3],N)
rect(a,7.4,6,1.65,2.1,R,.55,rounding=.15);a.scatter([1,3.9,8.2],[1.5,3.9,7.5],c=[B,A,A],s=60,zorder=5)
txt(a,1,.8,"Camera origin");txt(a,3.75,8.7,"Image plane");txt(a,8.2,8.7,"3D object");txt(a,4.1,3.4,"(u,v)",10,A);txt(a,6,6.1,"Viewing ray",11,B);txt(a,5,.5,"p_camera = Z K^-1 [u, v, 1]^T",13,bold=True)
save(f,"03_camera_backprojection","Camera backprojection","conceptual","Optical-axis depth Z, not ray length.")
# 04 coordinate systems
f,aa=diagram("Camera and ego coordinate systems",2,(9,4.7))
a,b=aa;txt(a,5,9,"Camera frame",13,bold=True);txt(b,5,9,"Ego frame",13,bold=True)
for q,c,t in [((8,5),R,"+X right"),((4,1.7),G,"+Y down"),((1.4,7.8),B,"+Z forward")]:arrow(a,(4,5),q,c);txt(a,q[0],q[1]-.55,t,10,c)
vehicle(b,4.1,2.6,1.9,3.3,N,.3)
for q,c,t in [((5,8),R,"+X forward"),((1.2,4.2),G,"+Y left"),((8,7.1),B,"+Z up")]:arrow(b,(5,4.2),q,c);txt(b,q[0],q[1]+.45,t,10,c)
f.text(.5,.06,"p_ego = R_ec p_camera + t_ec",ha="center",fontsize=13)
save(f,"04_coordinate_frames","Camera and ego frames","conceptual","Coordinate convention and extrinsic transform.")
# 05 grid mapping default
f,aa=diagram("Physical position to discrete grid cell",size=(7,6));a=aa[0]
grid(a,2.2,1.2,10,16,.48);ego(a,4.6,1.2);x,y=18.4,2.3;px=4.6-y*4.8/50;py=1.2+x*7.68/80
line(a,[4.6,px],[1.2,py],B,"--");a.scatter([px],[py],s=75,c=R,zorder=5);txt(a,7.25,6.2,"18.4 m ahead\n2.3 m left",11,ha="left");txt(a,7.25,4.5,"Row = 36\nColumn = 54",12,ha="left",bold=True)
for m in [0,40,80]:txt(a,2,1.2+m*7.68/80,f"{m} m",10,ha="right")
save(f,"05_position_to_grid","Position-to-grid example","conceptual","Static default state of the interactive sliders: X=18.4 m, Y=2.3 m.")
# 06 ground filtering
f,aa=diagram("Ground-height filtering",size=(9,4.4));a=aa[0];a.set_aspect("auto")
rect(a,.2,1.9,9.6,1.1,G,.12);line(a,[.2,9.8],[2.45,2.45],S);line(a,[.2,9.8],[1.9,1.9],G,"--");line(a,[.2,9.8],[3,3],G,"--")
rect(a,.8,2.45,1.8,1.4,B,.65,rounding=.18);rect(a,6.2,2.45,2.1,2.3,R,.28,edge=R,rounding=.2)
for x in [1.2,2.2,6.6,7.9]:a.add_patch(Circle((x,2.45),.21,color=S))
a.scatter(np.linspace(3,9.2,12),[2.5,2.35,2.6,2.45,2.55,2.48,2.5,2.6,2.4,2.6,2.45,2.5],color=G,s=23)
a.scatter([6.4,6.5,7,7.7,8.1],[3.7,4.3,4.5,4.5,3.6],color=R,s=30);arrow(a,(5.8,6.8),(6.6,2.65),A,"--")
txt(a,5.8,7.5,"Object contact points can also pass the filter",12,A);txt(a,5,1.1,"Ground plane: |Z_ego| <= 0.25 m",12,bold=True)
save(f,"06_ground_height_filter","Ground-height filtering","conceptual","Near-ground points are not necessarily traversable.")
# 07 semantic fusion
f,aa=diagram("Semantic and geometric evidence fusion",3,(12,4.5))
road(aa[0]);txt(aa[0],5,.35,"SegFormer road semantics",11,bold=True)
for r in range(9):
 for c in range(10):
  if abs(c-4.5)<(9-r)*.55+1:aa[1].scatter(.8+c*.93,1.4+r*.76,c=G,s=20,alpha=.65)
txt(aa[1],5,.35,"Near-ground geometry",11,bold=True)
grid(aa[2],1.3,1.3,10,10,.72,free={(c,r) for r in range(8) for c in range(2,8) if abs(c-4.5)<4-r*.35});ego(aa[2],4.9,.8);txt(aa[2],5,.2,"Intersection: FREE evidence",11,bold=True)
save(f,"07_semantic_geometry_fusion","Semantic + geometry fusion","conceptual","F = ground-height gate AND road semantic gate, before actor veto.")
# 08 and 09 object sampling
for multi in (False,True):
 f,aa=diagram("Multi-pixel surface evidence" if multi else "Single-point object measurement",2,(9,5))
 a,b=aa
 rect(a,1,2.5,8,5.5,L);rect(a,2.2,3.1,5.6,2.7,S,rounding=.35);a.add_patch(Polygon([(3,5.8),(4,7),(6.4,7),(7.2,5.8)],color=N))
 for x in [3.1,6.8]:a.add_patch(Circle((x,3.1),.5,color=INK))
 rect(a,1.8,2.45,6.4,4.95,"none",edge=R,lw=2)
 if multi:
  rect(a,3.08,3.44,3.84,2.97,A,.10,edge=A,ls="--")
  for x in np.linspace(3.3,6.7,7):
   for y in np.linspace(3.65,6.2,5):a.scatter(x,y,c=A,s=12)
 else:rect(a,4.45,4.4,1.1,1.1,A,.25,edge=A,ls="--");a.scatter(5,4.95,c=A,s=40)
 txt(a,5,1.4,"Inner 60% box, stride 4" if multi else "Robust central depth patch",11)
 grid(b,1.4,1.4,9,9,.8,occ={(c,r) for c in range(3,6) for r in (4,5)}|{(4,3)} if multi else {(4,4)})
 txt(b,5,.65,"Multiple surface cells" if multi else "One occupied cell",12,bold=True)
 stem="09_multi_pixel_surface" if multi else "08_single_point_occupancy"
 save(f,stem,stem[3:].replace("_"," ").title(),"conceptual","Schematic sampling and grid evidence.")
# 10 surface/footprint
f,aa=diagram("Point vs. visible surface vs. full physical footprint",3,(12,5.5))
for i,a in enumerate(aa):
 footprint={(c,r) for c in range(2,6) for r in range(2,9)}
 occ={(4,2)} if i==0 else {(c,2) for c in range(2,6)} if i==1 else footprint
 grid(a,1.7,1.2,8,11,.72,occ=occ)
 rect(a,1.7+2*.72,1.2+2*.72,4*.72-.045,7*.72-.045,"none",edge=S,ls="--" if i<2 else "-",lw=1.8)
 ego(a,4.6,.8)
 txt(a,5,9.7,["Point measurement","Observed surface","Physical footprint"][i],12,bold=True);txt(a,5,.1,["One location","Visible geometry","Estimated extent"][i],10)
save(f,"10_point_surface_footprint","Point vs surface vs footprint","conceptual","Physical extent is not directly observed by a camera.")
# 11 accurate versus noisy
f,aa=diagram("Why higher footprint recall can be misleading",2,(9,5.5))
for i,a in enumerate(aa):
 fp={(c,r) for c in range(2,5) for r in range(2,8)}
 occ={(2,2),(3,2),(4,2)} if not i else {(2,2),(3,2),(4,2),(2,3),(3,3),(4,4),(2,5),(3,5),(4,6),(1,2),(5,4)}
 grid(a,1.7,1.2,8,10,.75,occ=occ)
 rect(a,3.2,2.7,2.25-.045,4.5-.045,"none",edge=S,ls="--",lw=2)
 ego(a,4.7,.8);txt(a,5,9.45,["Accurate surface","Noisy depth surface"][i],13,bold=True)
 txt(a,5,.12,["3 / 18 = 16.7% recall","9 / 18 = 50% recall"][i],12,bold=True,c=S if not i else A)
save(f,"11_noisy_depth_metric_trap","Depth noise and footprint recall","conceptual","Hypothetical example, not experimental data.")
# 12 arbitration
f,aa=diagram("Evidence arbitration: conflict means UNKNOWN",4,(13,4.2))
for i,(a,free,occ,result,color) in enumerate(zip(aa,[1,0,0,1],[0,1,0,1],["FREE","OCCUPIED","UNKNOWN","CONFLICT -> UNKNOWN"],[G,R,N,A])):
 rect(a,1.2,6.5,3,2,G if free else L,rounding=.2);rect(a,5.8,6.5,3,2,R if occ else L,rounding=.2)
 txt(a,2.7,9.2,"Free",12);txt(a,7.3,9.2,"Occupied",12)
 arrow(a,(5,6),(5,4.7),S);rect(a,3.3,2,3.4,2.3,color,rounding=.25)
 txt(a,5,1.1,result,11,bold=True)
save(f,"12_evidence_arbitration","Evidence arbitration","conceptual","Separate conflict mask; conflicting cell state remains UNKNOWN.")
# 13 ego motion
f,aa=diagram("Ego-motion compensation",size=(7,6));a=aa[0]
rect(a,2.5,.5,5,9,L);line(a,[3,3],[.5,9.5],N);line(a,[7,7],[.5,9.5],N);line(a,[5,5],[.5,9.5],N,"--")
vehicle(a,5.8,7.2,1.15,1.6,R);vehicle(a,4.1,.8,1.3,1.6,B,.27);vehicle(a,4.1,3.5,1.3,1.6,B)
arrow(a,(4.75,2.5),(4.75,3.45),B)
line(a,[5.4,6.37],[1.5,7.2],S,"--");line(a,[5.4,6.37],[4.3,7.2],G)
txt(a,2.3,1.5,"Previous ego",10,ha="right");txt(a,2.3,4.2,"Current ego",10,ha="right");txt(a,7.6,8,"Stationary car",10,ha="left")
txt(a,7.8,5.2,"Current range",10,G,ha="left");txt(a,7.8,2.5,"Previous range",10,S,ha="left")
save(f,"13_ego_motion_compensation","Ego-motion compensation","conceptual","Relative coordinates change even for stationary objects.")
# 14 temporal variants
f,axes=plt.subplots(2,2,figsize=(9,8));f.suptitle("Four temporal occupancy policies",fontsize=17,fontweight="bold")
for i,a in enumerate(axes.ravel()):
 a.set(xlim=(0,10),ylim=(0,10),aspect="equal");a.axis("off")
 current={(c,r) for c in range(3,6) for r in range(1,5)}
 hist=[set(),{(c,r) for c in range(5,8) for r in range(3,7)},{(c,r) for c in range(2,6) for r in range(3,7)},set()][i]
 grid(a,1,1.2,10,8,.8,free=current if i<3 else {(c,r) for c,r in current if r>=3},hist=hist);ego(a,5,.8)
 txt(a,5,9.15,["Current only","Unaligned carry","Ego-aligned carry","Two-frame agreement"][i],13,bold=True)
f.legend(handles=[Line2D([0],[0],marker="s",color="w",markerfacecolor=G,markersize=12,label="Current / accepted"),Line2D([0],[0],marker="s",color="w",markerfacecolor=A,markersize=12,label="Historical-only")],loc="lower center",ncol=2,frameon=False)
save(f,"14_temporal_policies","Temporal policy comparison","conceptual","Four conceptual variants; no actual grid displayed.")
# 15 datasets
f,aa=diagram("Complementary datasets: BDD100K and nuScenes",2,(9,5))
road(aa[0]);txt(aa[0],5,.3,"BDD100K: 2D semantics / detection",11,bold=True)
a=aa[1];rng=np.random.default_rng(20261214)
p=rng.uniform([.5,1.3],[9.5,8.4],(125,2));a.scatter(p[:,0],p[:,1],c=G,s=10,alpha=.65);rect(a,6,5,2,2,R,.18,edge=R,lw=2)
line(a,[6,6.9,8.9,8],[7,7.7,7.7,7],R);line(a,[8,8.9],[5,5.7],R);line(a,[8.9,8.9],[5.7,7.7],R)
txt(a,5,.3,"nuScenes: metric 3D reference",11,bold=True)
save(f,"15_dataset_roles","Dataset roles","conceptual","Illustrative, not dataset sample imagery.")
# 16 sparse reference (revised to match approved layout)
f,aa=plt.subplots(1,2,figsize=(12,8))
f.suptitle("Sparse reference is not dense physical truth",fontsize=25,fontweight="bold",y=.97)
for i,a in enumerate(aa):
 a.set(xlim=(0,10),ylim=(0,12),aspect="equal");a.axis("off")
 rect(a,.15,.3,9.7,11.35,"#f0f3f7",edge="#dbe1e9",rounding=.35,lw=1.5)
 rect(a,.15,10.35,9.7,1.3,"#e1e6ee",rounding=.3)
 txt(a,5,11.0,["Conceptual physical scene","Sparse reference labels"][i],15,bold=True)
 occ={(c,r) for c in (4,5) for r in (5,6,7)}
 sparse={(3,7),(2,5),(1,3)}
 for r in range(9):
  for c in range(6):
   k=(c,r);state="O" if k in occ else "F" if not i or k in sparse else ""
   color="#48c94d" if state=="F" else "#ff665c" if state=="O" else "#e9edf2"
   edge="#209a33" if state=="F" else "#b92b22" if state=="O" else "#a1aab6"
   x=2.0+c*1.0;y=1.65+r*.93
   rect(a,x,y,1,.93,color,edge=edge,lw=1.15)
   if state:txt(a,x+.5,y+.465,state,14,INK,bold=True)
 ego(a,5,1.0)
f.subplots_adjust(top=.88,bottom=.12,wspace=.05,left=.02,right=.98)
from matplotlib.patches import Patch
f.legend(handles=[Patch(facecolor="#48c94d",edgecolor="#209a33",label="Free"),Patch(facecolor="#ff665c",edgecolor="#b92b22",label="Occupied"),Patch(facecolor="#e9edf2",edgecolor="#a1aab6",label="Unknown / unlabeled"),Line2D([0],[0],marker="^",color="w",markerfacecolor=B,markersize=12,label="Ego")],loc="lower center",bbox_to_anchor=(.5,.045),ncol=4,frameon=True,fontsize=13)
save(f,"16_sparse_reference","Sparse versus dense reference","conceptual","Revised to match approved chat image: explicit cell borders, aligned occupied footprint, sparse free labels and legend. Illustrative only.")
# 17 metrics
f,aa=diagram("What the occupancy metrics count",3,(10,4))
for a,(title,t,p,good) in zip(aa,[("True FREE",G,G,True),("False FREE",R,G,False),("Missed occupied",R,N,False)]):
 txt(a,5,8.7,title,13,bold=True);rect(a,1,4,3.2,3.2,t,rounding=.2);rect(a,5.8,4,3.2,3.2,p,rounding=.2)
 txt(a,2.6,3,"Reference",11);txt(a,7.4,3,"Prediction",11);txt(a,5,1.2,"CORRECT" if good else "ERROR",11,G if good else R,bold=True)
save(f,"17_metric_examples","Metric examples","conceptual","Example labels for free recall, false-free and occupied recall.")
# 18 sequence tracking
f,aa=diagram("From isolated observations to persistent actors",3,(11,5))
for i,a in enumerate(aa):
 road(a,car=False);rect(a,4-i*.15,3-i*.2,1.6+i*.3,1.2+i*.2,S,rounding=.15)
 rect(a,3.8-i*.15,2.8-i*.2,2+i*.3,1.6+i*.2,"none",edge=A if i==1 else G,ls="--" if i==1 else "-",lw=2)
 txt(a,5,9.35,f"Frame {i+1} - "+("Missed" if i==1 else "Detected"),12,bold=True)
f.text(.5,.04,"Persistent Track ID 17: same physical object over time",ha="center",fontsize=14,color=B,fontweight="bold")
save(f,"18_persistent_tracking","Persistent tracking","conceptual","Hypothetical track; no Phase 4 implementation implied.")
# 19 future actor state
f,aa=diagram("Future persistent actor-state representation",2,(10,5))
a,b=aa;line(a,[2,2],[1,9],N,"--");line(a,[8,8],[1,9],N,"--");vehicle(a,4,1,1.5,2.1,B);a.add_patch(Ellipse((5.8,6.4),4.4,3.9,facecolor=R,alpha=.12,edgecolor=R,linestyle="--"));vehicle(a,5.05,5.1,1.5,2.5,S);arrow(a,(5.8,7.6),(5.8,9),G)
txt(b,5,9,"Track ID 17",17,bold=True)
for j,(k,v) in enumerate([("Forward position","23.4 m"),("Lateral position","2.1 m left"),("Velocity","8.2 m/s"),("Status","Observed"),("Uncertainty","Covariance"),("Future trajectory","Distribution")]):
 txt(b,.5,7.9-j*1.1,k,10,ha="left");txt(b,9.5,7.9-j*1.1,v,11,ha="right",bold=True)
save(f,"19_future_actor_state","Future actor state","conceptual","All values hypothetical; no Phase 4/5 results.")
# 20 experimental progression
f,aa=diagram("Experimental progression and freeze boundary",size=(8,6));a=aa[0];a.set_aspect("auto")
for j,(count,title,desc,col) in enumerate([("81 frames","Initial development","2 scenes; development ablations",S),("323 frames","Expanded diagnostic","8 scenes; includes prior depth calibration",S),("5,857 frames","Independent validation","146 scenes; frozen candidate",B)]):
 y=7.4-j*3;rect(a,1.5,y,7,2.05,L,edge=col,rounding=.2);txt(a,2,y+1.55,title,11,ha="left",bold=True);txt(a,2,y+.9,count,19,col,ha="left",bold=True);txt(a,2,y+.35,desc,10,ha="left")
 if j<2:arrow(a,(5,y),(5,y-.83),S)
txt(a,8.7,4.1,"FREEZE",10,B,ha="left",bold=True)
save(f,"20_experimental_progression","Experimental progression","conceptual","Measured sample counts; flow diagram is schematic.")
# 21-35 measured plots, using reported review values (rounded as displayed).
detail="Original 81-frame development set; frame-macro percentages."
f,ax=plt.subplots(figsize=(8,4.6))
a=[85.55,90.48,91.67];b=[15.18,23.07,34.18];xs=[.25,.5,1.]
ax.plot(xs,a,"o-",color=G,label="Free recall");ax.plot(xs,b,"o-",color=R,label="False-free rate");ax.set(xlabel="Ground height tolerance (m)",ylabel="Percent (%)",ylim=(0,100),xticks=xs);ax.grid(alpha=.2);ax.legend(frameon=False)
for x,y in zip(xs,a):ax.annotate(f"{y:.2f}%",(x,y),xytext=(0,9),textcoords="offset points",ha="center",fontsize=10)
for x,y in zip(xs,b):ax.annotate(f"{y:.2f}%",(x,y),xytext=(0,-17),textcoords="offset points",ha="center",fontsize=10)
ax.set_title("Depth-only ground-height threshold sweep",loc="left",fontweight="bold",fontsize=16);f.tight_layout();save(f,"21_ground_threshold_sweep","Ground-height threshold sweep","measured",detail)
grouped("22_semantic_fusion_ablation","Free-space evidence fusion",["Depth only","Strict semantic gate","Broad semantic gate","Integrated candidate"],[85.55,47.74,61.58,61.02],[15.18,4.32,5.44,4.26],detail)
barplot("23_occupied_surface_ablation","Independent occupied-space recall",["Single-point","Surface >= 3 pixels","Surface >= 1 pixel"],[.53,12.62,22.35],"5,857 independent keyframes; frame-macro recall.",[S,S,G],30)
barplot("24_root_cause_diagnostic","Occupied-evidence root-cause diagnostic",["Selected pipeline","Before arbitration","Remove semantic gate","Remove height gate","Annotation boxes","Annotation boxes, no gates","Idealized cuboid surfaces","Object-associated LiDAR"],[20.76,21.13,21.13,22.33,26.90,29.11,6.36,6.82],detail+" Oracle/ LiDAR comparisons are diagnostic, not deployable predictors or theoretical bounds.",[G,S,S,S,B,B,A,A],35)
f,ax=plt.subplots(figsize=(8.5,5.2))
for name,x,y,c,offset in [("Current",5.66,61.14,B,(-10,-20)),("Aligned",6.90,64.39,A,(-35,11)),("Unaligned",7.18,65.39,R,(12,-16)),("Agreement",2.82,51.61,G,(7,10))]:
 ax.scatter(x,y,c=c,s=80,zorder=3);ax.annotate(name,(x,y),xytext=offset,textcoords="offset points",color=c,fontsize=11,fontweight="bold")
ax.set(xlim=(2,8.4),ylim=(45,70),xlabel="False-free rate (%) - lower is better",ylabel="Free recall (%) - higher is better");ax.grid(alpha=.22);ax.set_title("Temporal evidence trade-off",loc="left",fontsize=16,fontweight="bold");f.tight_layout();save(f,"25_temporal_tradeoff","Temporal trade-off","measured","5,857 independent frames; frame-macro values.")
donut("26_reference_distribution","Sparse reference state distribution",["FREE","OCCUPIED","UNKNOWN"],[1464864,1849940,90397196],[G,R,N],"Independent benchmark: 93,712,000 cell observations.")
barplot("27_final_benchmark_metrics","Final independent benchmark",["Free recall","Known free precision","Occupied recall","Known occupied precision","False-free rate","False-occupied rate"],[61.14,91.56,22.35,94.74,5.66,.76],"5,857 frames; frame-macro averages. Known precision excludes UNKNOWN reference cells.",[G,G,R,G,R,R],105)
labels=["0-10 m","10-20 m","20-40 m","40-60 m","60-80 m"]
barplot("28_free_recall_by_distance","Free-space recall by forward distance",labels,[82.82,61.90,23.64,5.34,.22],"Independent frame-macro range bins.",[G,G,A,R,R],100)
barplot("29_false_free_by_distance","False-free rate by forward distance",labels,[19.47,15.38,5.38,2.01,.47],"Independent frame-macro range bins.",[R,R,A,S,S],24)
barplot("30_occupied_recall_by_distance","Occupied-space recall by forward distance",labels,[15.86,32.55,27.03,14.31,6.73],"Independent frame-macro range bins.",[S,G,G,S,R],40)
f,ax=plt.subplots(figsize=(9,4.6));mae=[.769,2.792,4.633,10.950,15.554]
for j,v in enumerate(mae):
 for k in range(32):ax.add_patch(Rectangle((k,j-.3),.87,.6,facecolor=A if k<v/.5 else L,edgecolor="none"))
 ax.text(32.3,j,f"{v/.5:.1f} cells",va="center",fontsize=11,fontweight="bold")
ax.set(xlim=(0,38),ylim=(4.5,-.5),yticks=range(5),yticklabels=["1-10 m"]+labels[1:],xlabel="Equivalent 0.5 m cell widths");ax.set_title("Phase 2 depth error relative to grid resolution",loc="left",fontsize=16,fontweight="bold");ax.grid(axis="x",alpha=.12);f.tight_layout();save(f,"31_depth_error_cell_widths","Depth error in cell widths","measured","Phase 2 separate holdout MAE / 0.5 m; not actual BEV displacement.")
f,ax=plt.subplots(figsize=(9,5.5))
classes=["Bendy buses","Passenger cars","Adult pedestrians","Trucks","Motorcycles","Trailers","Traffic cones"];pairs=[(22,31),(294,510),(15,50),(8,36),(0,9),(0,16),(0,101)]
vals=[100*a/b for a,b in pairs];yy=np.arange(len(classes));ax.barh(yy,vals,color=[G if v>50 else A for v in vals],height=.57);ax.set_yticks(yy,classes);ax.invert_yaxis();ax.set(xlim=(0,110),xlabel="Class-compatible detection match rate (%)");ax.grid(axis="x",alpha=.15)
for y,v,(m,n) in zip(yy,vals,pairs):ax.text(v+1,y,f"{v:.1f}% ({m}/{n})",va="center",fontsize=10)
ax.set_title("Object-detection match rate by class",loc="left",fontsize=16,fontweight="bold");f.tight_layout();save(f,"32_detection_by_class","Detection match by class","measured","81 development frames; class-compatible IoU >= 0.5. Small classes and repeat observations limit inference.")
donut("33_missed_occupied_breakdown","Why reference-occupied cells were missed",["No surface evidence","Conflict arbitration"],[1405515,17166],[R,A],"1,422,681 misses on independent benchmark; evidence-level audit, not upstream causal shares.")
f,ax=plt.subplots(figsize=(8,3.0));ax.barh([0],[373],color=G,height=.4);ax.barh([0],[429],left=[373],color=R,height=.4);ax.text(186.5,0,"373 matched\n46.51%",ha="center",va="center",color="white",fontweight="bold");ax.text(587.5,0,"429 unmatched\n53.49%",ha="center",va="center",color="white",fontweight="bold");ax.set(xlim=(0,802),yticks=[],xlabel="Eligible annotated observations");ax.set_title("Overall detector coverage on development data",loc="left",fontsize=16,fontweight="bold");f.tight_layout();save(f,"34_detection_coverage","Overall detector coverage","measured","373/802, class-compatible matching, 81 frames.")
grouped("35_development_vs_independent","Expanded development vs. independent results",["Free recall","Known free precision","False-free rate","Occupied recall","Known occupied precision","False-occupied rate"],[66.87,92.42,5.60,23.43,94.95,1.11],[61.14,91.56,5.66,22.35,94.74,.76],"323 development diagnostic frames vs. 5,857 independent keyframes; frame-macro.",la="323-frame diagnostic",lb="Independent benchmark")
# Correct grouped comparison legend colors: these indicate cohort, not good/bad.
# Extra review figures used immediately before the long review.
barplot("36_phase1_lane_comparison","Lane perception context",["Classical paint filtering","Improved classical detector","V2 DeepLabV3","V2 SegFormer-B2"],[2.37,9.43,21.20,35.24],"IoU values on differing development subsets; not a matched head-to-head.",[S,S,S,G],45)
# copy exact original measured artifacts, no synthetic substitution.
sources=[ROOT/"docs/V2/final_report/figures/phase3_independent_range.png"]+sorted((ROOT/"results/v2/phase3_closeout").glob("*.jpg"))
for p in sources:
 if not p.is_file():raise FileNotFoundError(p)
 shutil.copy2(p,OUT/"03_original_measured_examples"/p.name)
 manifest.append(("03_original_measured_examples/"+p.name,p.stem,"original measured","Unmodified copy from "+str(p.relative_to(ROOT))))
with (OUT/"manifest.csv").open("w",newline="") as h:
 w=csv.writer(h,lineterminator="\n");w.writerow(["path_or_stem","title","type","provenance_and_limits"]);w.writerows(manifest)
(OUT/"README.txt").write_text("DRIVESCENE V2 - PHASE 3 REVIEW GRAPHICS\n\n20 conceptual diagrams, 16 data plots, and 5 original measured images. PNG (200 dpi) and SVG versions of each recreated review graphic. Original evidence images copied without edits.\n\nThe inline chat visuals cannot be exported directly from the current interface. These are faithful redraws with the same concepts, colors, layout intent, and reported numerical values, not pixel-identical originals. The interactive slider figure is saved at its default position. No PDF.\n\n01_conceptual_diagrams: illustrative only; future state values hypothetical.\n02_measured_plots: plots of reported rounded review values, not new experiments. See manifest.csv for cohort and caveats.\n03_original_measured_examples: original benchmark figure and measured review images.\n\nThe final review video is not included; it remains at results/v2/phase3_closeout/phase3_final_measured_sequences.mp4.\n\nSource: src/v2/export_phase3_review_graphics.py; phase3_project_log.md; phase3 report and archived results.\n")
print(f"Exported {len(manifest)} graphics, {len(list(OUT.rglob('*.png')))} PNG, {len(list(OUT.rglob('*.svg')))} SVG and {len(list(OUT.rglob('*.jpg')))} JPEG",flush=True)
