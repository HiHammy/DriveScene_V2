from pathlib import Path
import csv,json,hashlib,shutil,re,math,os
import fitz
import numpy as np
import pandas as pd
from PIL import Image,ImageDraw
R=Path.home()/'DriveScene-phase8'; S=R/'results/v2/phase8_H_review'; D=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase8_Evidence'); W=D/'8H_review'; Q=D/'pdf_qa'
OUT=R/'results/v2/phase8_technical_study_guide';OUT.mkdir(exist_ok=True);P=OUT/'DriveScene_V2_Phase8_Technical_Study_Guide.pdf'
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
inv=pd.read_csv(S/'inventory.csv'); assert len(inv)==557
for i,r in enumerate(inv.itertuples(),1):
 assert sha(S/r.path)==sha(W/r.path)==r.sha256,r.path
 if i%150==0:print('Evidence files verified:',i,flush=True)
print('Verified 557 original files and mirror',flush=True)
eqdoc=fitz.open(Q/'phase8_equations_vector.pdf'); assert len(eqdoc)==64 and sha(Q/'phase8_equations_vector.pdf')=='854a86ada666fce9da8bde6ea23f577935cc33cf4a6e4645fe6437a3e1c0ad8c'
eqs=[m.group(1) for m in re.finditer(r'^% (\d{2}_[^\n]+)',(S/'equation_ledger/phase8_equations.tex').read_text(),re.M)];assert len(eqs)==64
clips={}
for i,pg in enumerate(eqdoc):
 pix=pg.get_pixmap(matrix=fitz.Matrix(2,2),colorspace=fitz.csGRAY);a=np.frombuffer(pix.samples,np.uint8).reshape(pix.height,pix.width);ys,xs=np.where(a<160)
 assert len(xs)>40,(i,len(xs))
 assert xs.min()>4 and xs.max()<pix.width-4,(i,'horizontal clipping')
 clips[f'E{i+1:02d}']=fitz.Rect(8,max(0,ys.min()/2-7),pg.rect.width-8,min(pg.rect.height,ys.max()/2+7))
 assert clips[f'E{i+1:02d}'].height<135
print('64 vector equations verified and clipped',flush=True)
pages=json.loads((Q/'phase8_study_guide_pages.json').read_text(encoding='utf-8-sig'))
assets=[a for p in pages for a in p['assets']]; assert sorted(a for a in assets if re.fullmatch('E\d+',a))==[f'E{i:02d}' for i in range(1,65)]
figs={f'F:{p.stem}':p for p in sorted((S/'figures').glob('*.png'))};assert len(figs)==32 and set(figs)==set(a for a in assets if a.startswith('F:'))
cams={f'C:{p.name}':p for p in sorted((S/'camera_stills').glob('*.png'))};assert len(cams)==8 and set(cams)==set(a for a in assets if a.startswith('C:'))
ims=figs|cams
fid={k:f'F{i:02d}' for i,k in enumerate(figs,1)}
cid={k:f'CAM{i:02d}' for i,k in enumerate(cams,1)}
AE=S/'plot_sources/phase8_AE';F=S/'plot_sources/phase8_F';G=S/'plot_sources/phase8_G'
def csvdf(base,n):return pd.read_csv(base/n)
def pc(x):return f'{100*float(x):.2f}%'
def dec(x,n=2):return f'{float(x):,.{n}f}'
def integers(r,ks):return [f'{int(r[k]):,}' for k in ks]
def unique(df,**f):
 for k,v in f.items():df=df[df[k]==v]
 assert len(df)==1,(f,len(df))
 return df.iloc[0]
def table(headers,rows,widths=None):return dict(headers=headers,rows=rows,widths=widths)
tables={}
tables['headline']=table(['Key result','Frozen transfer evidence'],[['Joint uncertainty coverage','93.03% (7,892 supported windows)'],['Selected mean region area','607.25 m²; 18.30% smaller than fixed ellipse'],['Potential overlap false flags','4,413 / 7,872 reference-negative windows'],['Decision','Uncertainty research candidate only; conflict rule not promoted']],[.43,.57])
tables['roadmap']=table(['Phase','Research scope'],[[str(i),x] for i,x in enumerate(['Semantic road and lane perception','Calibration and metric geometry','Occupancy and free-space reasoning','Temporal tracking and identity association','Persistent actor world state','Metric motion and velocity estimation','Trajectory prediction and future actor-state estimation','Uncertainty propagation, TTC and predicted path conflicts (current)','CARLA validation with simulator ground truth','Personal / external generalization','System-level ablations and evaluation','Final report, integrated demo and defense'],1)],[.13,.87])
tables['stages']=table(['Experiment','Objective'],[['8A','Frozen source contract and eligibility'],['8B','Current position / velocity uncertainty'],['8C','Future uncertainty propagation and calibration'],['8D','Relative geometry and TTC proxy'],['8E','Time-matched ego-corridor proxy'],['8F','Development ablation and selection'],['8G','Frozen cross-phase transfer'],['8H','Real-camera evidence and technical closeout']],[.18,.82])
tables['allocation']=table(['Partition','Recording logs','Purpose'],[['Fit','8','Estimate scales and moments'],['Calibration','4','Empirical quantiles'],['Development','4','Compare and freeze candidate'],['Transfer','14','No fitting; prior Phase 3 exposure']],[.31,.22,.47])
tables['eligibility']=table(['Cohort','Scenes','Histories','Complete six queries','Supported'],[['Train (fit + cal)','194','29,764','24,812','15,238'],['Development','19','3,073','2,568','1,398'],['Transfer','113','15,307','12,937','7,892']],[.26,.12,.19,.22,.21])
cur=csvdf(F,'current_state_90_ablation.csv');trcur=csvdf(G,'8G_current_coverage.csv');currows=[]
for q in ['position','velocity']:
 for m in ['fixed','conditioned']:
  x=unique(cur,stage='8B_'+q,method=m,partition='development',nominal=.9,group='all')
  y=unique(trcur,quantity=q,method=m,nominal=.9,group_kind='all',group='all')
  currows.append([q.title()+' '+m,pc(x.coverage),dec(x.mean_radius,3),pc(y.coverage),dec(y.mean_radius,3)])
tables['current']=table(['Quantity / method','Dev coverage','Dev radius','Transfer coverage','Transfer radius'],currows,[.31,.17,.17,.18,.17])
ab=csvdf(F,'selection_gates.csv'); labels={'fixed_circle':'Fixed circle','fixed_propagated_ellipse':'Fixed propagated ellipse','conditioned_circle':'Conditioned circle','conditioned_propagated_ellipse':'Conditioned propagated ellipse','conditioned_empirical_ellipse':'Conditioned empirical ellipse'}
tables['ablation']=table(['Method','Joint cov.','Mean area m²','Worst group','Qualified'],[[labels[r.method],pc(r.coverage),dec(r.mean_area_m2),pc(r.min_supported_subgroup_coverage),'Yes' if r.qualified else ('Reference' if r.method=='fixed_propagated_ellipse' else 'No')] for r in ab.itertuples()],[.39,.15,.17,.16,.13])
tables['future_dev']=table(['Method','All-six pointwise','Joint-band coverage','Mean joint area m²'],[['Fixed circle','88.91%',pc(ab.iloc[0].coverage),dec(ab.iloc[0].mean_area_m2)],['Fixed propagated ellipse','89.34%',pc(ab.iloc[1].coverage),dec(ab.iloc[1].mean_area_m2)]],[.34,.22,.22,.22])
ttcdev=csvdf(AE,'8D_proxy_metrics.csv')
ttr=csvdf(G,'8G_TTC_metrics.csv')
def ttctable(df,dev=False):
 data=[]
 for m,l in [('disk_entry','Disk entry'),('radial_vs_disk','Radial vs. disk')]:
  r=unique(df,**({'partition':'development','method':m} if dev else {'method':m}))
  data.append([l]+integers(r,['tp','fp','fn','tn'])+[str(int(r['both_within_3s'])),dec(r['mae_both_within_3s' if dev else 'mae_within_3s'],3)])
 return table(['Method','TP','FP','FN','TN','Both ≤3 s','MAE (s)'],data,[.29,.10,.10,.10,.13,.14,.14])
tables['ttc_dev']=ttctable(ttcdev,True);tables['ttc_transfer']=ttctable(ttr)
corr=csvdf(AE,'8E_proxy_metrics.csv')
def conftable(rows):return table(['Proxy rule','TP','FP','FN','TN'],rows,[.46,.12,.14,.12,.16])
rows=[]
for m,d,l in [('empirical_circle','nominal_time_matched','Nominal'),('empirical_circle','potential_time_matched','Circle potential'),('propagated_ellipse','potential_time_matched','Ellipse outer potential'),('propagated_ellipse','contained_time_matched','Containment sufficient'),('propagated_ellipse','nominal_spatial_corridor','Spatial corridor (different proxy)')]:
 r=unique(corr,partition='development',method=m,decision=d); rows.append([l]+integers(r,['tp','fp','fn','tn']))
tables['corridor_dev']=conftable(rows)
geom=csvdf(F,'conflict_geometry_ablation.csv');rows=[]
for m,d,l in [('fixed_propagated_ellipse','outer_circle','Fixed ellipse outer'),('fixed_propagated_ellipse','exact_region','Fixed ellipse exact'),('conditioned_propagated_ellipse','outer_circle','Conditioned ellipse outer'),('conditioned_propagated_ellipse','exact_region','Conditioned ellipse exact'),('conditioned_propagated_ellipse','contained_sufficient','Conditioned containment')]:
 r=unique(geom,partition='development',method=m,decision=d,radius_m=2);rows.append([l]+integers(r,['tp','fp','fn','tn']))
tables['geomdev']=conftable(rows)
tables['transfer']=table(['Transfer count','Value'],[['Scenes / recording logs','113 / 14'],['CAM_FRONT keyframes','4,538'],['Velocity histories / labels','15,307 / 9,605'],['Position reference labels','9,611'],['Complete six-query windows','12,937'],['Reference-supported / unsupported','7,892 / 5,045'],['Unique supported scene/actor pairs','1,099']],[.61,.39])
ft=csvdf(G,'8G_future_coverage.csv');rows=[]
for m in ['fixed_circle','fixed_propagated_ellipse','conditioned_propagated_ellipse']:
 r=unique(ft,method=m,nominal=.9,group_kind='all',group='all')
 rows.append([labels[m],pc(r.joint_coverage),dec(r.mean_area_m2),pc(r.pointwise_3s),dec(r.mean_3s_area_m2)])
tables['future_transfer']=table(['Method','Joint cov.','Mean area m²','3 s cov.','3 s area m²'],rows,[.34,.15,.17,.15,.19])
tables['gates']=table(['Frozen gate','Observed','Result'],[['Aggregate joint ≥88%','93.03%','Pass'],['Supported subgroup ≥80%','87.38%','Pass'],['Area ratio ≤0.90','0.8170','Pass'],['At least 4 recording logs','14 transfer logs','Numeric pass'],['At least 30 positive unique pairs','11','Fail'],['At least 4 positive logs','8','Pass'],['Strict independent recording logs','0 certified fresh','Fail']],[.53,.28,.19])
cg=csvdf(G,'8G_geometry_conflicts.csv');rows=[]
for d,l in [('nominal','Nominal'),('exact_region','Selected exact region'),('outer_circle','Selected outer disk'),('contained_sufficient','Containment sufficient')]:
 r=unique(cg,method='conditioned_propagated_ellipse',decision=d,radius_m=2);rows.append([l]+integers(r,['tp','fp','fn','tn']))
tables['conflict_transfer']=conftable(rows)
cases=pd.read_csv(S/'case_selection.csv');case_labels=['Nominal true positive','Nominal miss; potential positive','Potential false flag','Clear; reference negative']
tables['cases']=table(['Scene / frame / ID','Proxy case','Min. nominal m','Mean area m²'],[[f'{r.scene} / {r.frame} / {r.id}',case_labels[i],dec(r.min_nominal_distance_m),dec(r.area_m2)] for i,r in enumerate(cases.itertuples())],[.29,.36,.17,.18])
vm=pd.read_csv(S/'real_scene_videos/video_manifest.csv')
tables['media']=table(['Scene / actor','Original keyframes','Raw MP4','Annotated MP4'],[[f'{r.scene} / {r.track_id}',str(r.frames),'Yes','Yes'] for r in vm.itertuples() if r.kind=='original camera keyframes'],[.39,.25,.18,.18])
assert set(tables)==set(a[2:] for a in assets if a.startswith('T:')),(set(tables),set(a[2:] for a in assets if a.startswith('T:')))
print('Tables reconstructed from archived CSVs and frozen checkpoint metadata',flush=True)
# Match the first six guide series: Letter, teal band, DejaVu fonts, concise headers, author/footer.
fontdir=Path('/usr/share/fonts/truetype/dejavu'); regular=fontdir/'DejaVuSans.ttf';bold=fontdir/'DejaVuSans-Bold.ttf'
fnt=fitz.Font(fontfile=str(regular));bfnt=fitz.Font(fontfile=str(bold))
INK=(.09,.15,.23);MUT=(.31,.38,.45);TEAL=(.03,.50,.51);LINE=(.86,.89,.93);WHITE=(1,1,1);PALE=(.92,.96,.96)
out=fitz.open(); index=[];toc=[];last=None
def put(pg,rect,s,size=10.5,b=False,color=INK,align=0):
 v=pg.insert_textbox(fitz.Rect(rect),s,fontname='DVbold' if b else 'DV',fontsize=size,color=color,lineheight=1.20,align=align)
 assert v>=-.05,(pg.number+1,s[:100],rect,size,v)
def wrap(s,width,sz,b=False):
 f=bfnt if b else fnt; lines=[]; buf=''
 for word in str(s).split():
  test=(buf+' '+word).strip()
  if buf and f.text_length(test,fontsize=sz)>width:lines.append(buf);buf=word
  else:buf=test
 if buf:lines.append(buf)
 return lines or ['']
def tableplan(t):
 ws=t['widths'] or [1/len(t['headers'])]*len(t['headers']);assert abs(sum(ws)-1)<.001,ws
 widths=[532*v for v in ws];font=8.8;rows=[t['headers']]+t['rows'];plans=[]
 for i,row in enumerate(rows):
  cell=[wrap(x,w-12,font,i==0) for x,w in zip(row,widths)]
  h=max(len(x) for x in cell)*font*1.32+11
  plans.append((cell,h))
 return widths,plans,font,sum(v[1] for v in plans)
def drawtable(pg,t,y):
 widths,plans,font,h=tableplan(t);x0=40
 for i,(cell,rh) in enumerate(plans):
  color=TEAL if i==0 else PALE if i%2 else (.97,.98,.98)
  pg.draw_rect(fitz.Rect(x0,y,572,y+rh),color=None,fill=color)
  x=x0
  for text,cw in zip(cell,widths):
   put(pg,(x+6,y+4,x+cw-5,y+rh),'\n'.join(text),font,i==0,WHITE if i==0 else INK)
   x+=cw
  y+=rh
 return y
def titleasset(k):
 if k.startswith('E'):return 'Equation 8.'+str(int(k[1:]))+' — '+eqs[int(k[1:])-1][3:].replace('_',' ')
 if k.startswith('F:'):
  n=k[2:];return n.replace('_',' ').replace('8H ','').strip()
 if k.startswith('C:'):
  return ('Original camera keyframe' if 'original' in k else 'Camera-only current observation overlay')+' — case '+k.split('_')[1]
 return k[2:].replace('_',' ').title()
def asset_id(k):return k if k.startswith('E') else fid[k] if k in fid else cid[k] if k in cid else 'T:'+k[2:]
def caption(pg,k,y):
 put(pg,(40,y,572,y+16),asset_id(k)+' | '+titleasset(k),8,False,MUT)
 return y+18
N=len(pages)
for j,p in enumerate(pages,1):
 pg=out.new_page(width=612,height=792);pg.insert_font(fontname='DV',fontfile=str(regular));pg.insert_font(fontname='DVbold',fontfile=str(bold))
 pg.draw_rect(fitz.Rect(0,0,612,15),color=None,fill=TEAL)
 put(pg,(40,25,370,42),'DRIVESCENE V2     /     TECHNICAL STUDY GUIDE',9.2,True,TEAL)
 put(pg,(355,25,572,43),p['section'],8.4,True,MUT,2)
 title=wrap(p['title'],532,18,True); th=len(title)*24
 put(pg,(40,52,572,52+th+7),'\n'.join(title),18,True)
 y=52+th+9;pg.draw_line((40,y),(572,y),color=LINE,width=.8);y+=13
 if p['section']!=last:toc.append([1,p['section'],j]);last=p['section']
 toc.append([2,p['title'],j])
 sz=10.5 if p['assets'] else 11.5;lines=wrap(p['body'],532,sz);h=(len(lines)+.6)*sz*1.30
 put(pg,(40,y,572,y+h),'\n'.join(lines),sz);y+=h+9
 # Allocate exact table sizes, readable vector equation blocks, and remaining figure area.
 plan=[]
 for k in p['assets']:
  if k.startswith('T:'):
   th=tableplan(tables[k[2:]])[-1];plan.append((k,'table',th+24))
  elif k.startswith('E'):
   re_=clips[k];sc=min(1.20,520/re_.width);plan.append((k,'vector_latex',max(50,re_.height*sc+23)))
  else:
   im=ims[k];pix=fitz.Pixmap(str(im));ww=pix.width;hh=pix.height
   plan.append((k,'source_image',min(514,520*hh/ww)+24))
 fixed=sum(hh for _,kind,hh in plan if kind!='source_image'); imageh=sum(hh for _,kind,hh in plan if kind=='source_image')
 free=730-y-fixed
 assert free>=-1,(j,p['title'],y,fixed,free)
 scale=min(1,free/imageh) if imageh else 1
 for k,kind,desired in plan:
  if kind=='table':
   y=drawtable(pg,tables[k[2:]],y);y=caption(pg,k,y+3)+3
   path='generated native table';hash_=''
  elif kind=='vector_latex':
   rr=clips[k];sc=min(1.2,520/rr.width);ww=rr.width*sc;hh=rr.height*sc
   pg.show_pdf_page(fitz.Rect((612-ww)/2,y,(612+ww)/2,y+hh),eqdoc,int(k[1:])-1,clip=rr);y=caption(pg,k,y+hh+3)+3
   path='equation_ledger/'+eqs[int(k[1:])-1]+'.svg';hash_=sha(S/path)
  else:
   im=ims[k];pix=fitz.Pixmap(str(im));maxh=desired*scale-24;assert maxh>=72,(j,k,maxh)
   sc=min(520/pix.width,maxh/pix.height);ww=pix.width*sc;hh=pix.height*sc
   pg.insert_image(fitz.Rect((612-ww)/2,y,(612+ww)/2,y+hh),filename=str(im));y=caption(pg,k,y+hh+3)+3
   path=str(im.relative_to(S));hash_=sha(im)
  index.append(dict(id=asset_id(k),key=k,title=titleasset(k),archive_path=path,archive_sha256=hash_,pdf_page=j,render=kind))
 assert y<=735,(j,p['title'],y)
 pg.draw_line((40,744),(572,744),color=LINE,width=.8)
 put(pg,(40,751,572,764),'Phase 8 of 12  |  Research milestone  |  December 2026',8,False,MUT)
 put(pg,(40,766,480,782),'Michael Arrant  |  github.com/MichaelArrant/DriveScene_V2',8,False,MUT)
 pg.insert_link({'kind':fitz.LINK_URI,'from':fitz.Rect(105,765,350,782),'uri':'https://github.com/MichaelArrant/DriveScene_V2'})
 put(pg,(480,766,572,782),f'{j:02d} / {N:02d}',8,False,MUT,2)
 if j%10==0:print('Assembled pages:',j,flush=True)
out.set_toc(toc);out.set_metadata({'title':'DriveScene V2 - Phase 8 Technical Study Guide','author':'Michael Arrant','subject':'Uncertainty propagation, relative TTC and predicted path conflict proxies','keywords':'DriveScene V2, Phase 8, nuScenes, uncertainty, calibration, trajectory'})
out.save(P,garbage=4,deflate=True);out.close()
# Render every page and verify inclusion, boundaries, links, vector XObjects.
render=Q/'render';render.mkdir(exist_ok=True);contact=[]; maxtext=0
with fitz.open(P) as pdf:
 assert len(pdf)==N
 for j,p in enumerate(pages):
  pg=pdf[j];t=pg.get_text()
  assert 'Michael Arrant' in t and 'Phase 8 of 12' in t and len(pg.get_links())==1
  for k in p['assets']:assert asset_id(k)+' |' in t,(j,k)
  assert len(pg.get_images())==sum(k in ims for k in p['assets']),(j,'image count')
  assert len(pg.get_xobjects())>=sum(k.startswith('E') for k in p['assets']),(j,'vector count')
  for b in pg.get_text('dict')['blocks']:
   if b['type']==0:
    x0,y0,x1,y1=b['bbox']
    assert x0>=0 and y0>=0 and x1<=612.5 and y1<=792.5,(j,b['bbox'])
  pix=pg.get_pixmap(matrix=fitz.Matrix(1.15,1.15));f=render/f'page_{j+1:03}.png';pix.save(f)
  img=Image.open(f).convert('RGB');img.thumbnail((307,396));tile=Image.new('RGB',(315,423),'white');tile.paste(img,((315-img.width)//2,23));ImageDraw.Draw(tile).text((8,4),f'{j+1:02d} | {p["section"][:26]}',fill='black');contact.append(tile)
for start in range(0,N,12):
 ts=contact[start:start+12];im=Image.new('RGB',(315*4,423*3),'#e5e7eb')
 for i,t in enumerate(ts):im.paste(t,((i%4)*315,(i//4)*423))
 im.save(Q/f'contact_{start//12+1:02}.jpg',quality=87)
with (OUT/'pdf_inclusion_checklist.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(index[0]));w.writeheader();w.writerows(index)
(OUT/'guide_tables.json').write_text(json.dumps(tables,ensure_ascii=False,indent=2))
(OUT/'guide_summary.json').write_text(json.dumps({'pages':N,'equations_vector':64,'figures':32,'camera_stills':8,'native_table_placements':sum(x['render']=='table' for x in index),'asset_placements':len(index),'evidence_inventory_verified':557,'previous_guides_pages':[31,45,29,96,87,116,81],'sha256':sha(P),'bytes':P.stat().st_size,'math_rendering':'64 numbered true pdfLaTeX vector equations with embedded Type 1 fonts, original source preserved; no raster equation substitutes','qa':'Every page rendered, inclusion, footer, link and vector/image checks passed; visual review pending','scope':'No new inference or training; no PDF modifications to Phases 1–7; no Phase 9 work.'},indent=2))
for n in ['phase8_study_guide_pages.json','phase8_equations_vector.tex','phase8_equations_vector.pdf','prior_guides_manifest.json']:shutil.copy2(Q/n,OUT/n)
shutil.copy2(Path(__file__),OUT/Path(__file__).name)
print((OUT/'guide_summary.json').read_text(),flush=True)
