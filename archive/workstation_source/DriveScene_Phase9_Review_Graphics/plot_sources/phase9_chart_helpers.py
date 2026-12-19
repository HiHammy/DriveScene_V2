import json, numpy as np, matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch,Rectangle,Circle,Ellipse,Polygon
d=json.load(open('/tmp/p9in.json'))
N='#102e48';B='#216697';G='#007b6b';R='#bf4628';A='#cc8416';K='#566b7b';L='#d7e2e9';V='#73589c';BG='#f5f8fa'
fam=['Lead braking','Cut-in','Occlusion','Pedestrian','Weather']
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'axes.labelcolor':K,'axes.edgecolor':L,'text.color':N,'xtick.color':K,'ytick.color':N,'xtick.major.size':0,'ytick.major.size':0,'legend.frameon':False,'figure.dpi':110})
def fig(i,title,subtitle='',h=3.65,free=False,left=.19):
 global a,f,num
 num=i; f=plt.figure(figsize=(8.1,h),facecolor='white')
 f.text(.032,1-.24/h,'9.'+str(i).zfill(2),color=G,weight='bold',size=12,va='center')
 f.text(.126,1-.24/h,title,weight='bold',size=14,va='center')
 f.text(.032,1-.55/h,subtitle,size=10.4,color=K,va='center')
 a=f.add_axes([.03 if free else left,.08/h if free else .39/h,.94 if free else .96-left,1-(.85 if free else 1.21)/h])
 if free: a.set(xlim=(0,100),ylim=(0,40));a.axis('off')
 return a
def save():
 f.savefig('/tmp/ds9_%s.png'%num,dpi=118,facecolor='white',bbox_inches='tight',pad_inches=.12);plt.close(f)
def tx(x,y,t,c=N,size=11,b=False,ha='center'):a.text(x,y,t,color=c,ha=ha,va='center',fontsize=size,weight='bold' if b else 'normal')
def box(x,y,w,h,t,c=B,size=11):
 a.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.22,rounding_size=1.1',facecolor=c+'10',edgecolor=c,lw=1.2));tx(x+w/2,y+h/2,t,c,size,True)
def arr(x,y,x2,y2,c=K):
 a.annotate('',xy=(x2,y2),xytext=(x,y),arrowprops={'arrowstyle':'-|>','color':c,'lw':1.7,'mutation_scale':13,'shrinkA':0,'shrinkB':0})
def line(xx,yy,c=K,ls='-',lw=1.5):a.plot(xx,yy,color=c,ls=ls,lw=lw)
def bar(i,t,sub,labels,x,y=None,unit='',dec=2,col=B,col2=G,h=3.7,left=.21,cap=None):
 a=fig(i,t,sub,h,left=left);p=np.arange(len(x));a.invert_yaxis();a.set_yticks(p,labels);a.set_axisbelow(True);a.grid(axis='x',color=L,alpha=.7)
 for j,z in enumerate([x] if y is None else [x,y]):
  m=a.barh(p+(0 if y is None else (2*j-1)*.18),z,.54 if y is None else .32,color=col if j==0 else col2)
  a.bar_label(m,labels=[f'{e:,.{dec}f}'+unit for e in z],padding=4,color=N,size=10)
 a.set_xlim(0,cap or max(list(x)+([] if y is None else list(y)))*1.20);save()
def stack(i,t,sub,labels,values,colors=(B,R,L),h=3.55):
 a=fig(i,t,sub,h,left=.2);a.set_yticks(range(len(labels)),labels);a.set_xlim(0,100);a.set_xticks([0,25,50,75,100],['0%','25%','50%','75%','100%']);a.invert_yaxis()
 for j,v in enumerate(values):
  s=0
  for k,u in enumerate(v):
   w=100*u/sum(v);a.barh(j,w,left=s,height=.62,color=colors[k])
   if w>=8:tx(s+w/2,j,f'{w:.1f}%',N if colors[k]==L else 'white',10,True)
   s+=w
 save()
