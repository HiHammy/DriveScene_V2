# -*- coding: utf-8 -*-
"""Generate a standalone text-first Phase 10 report plus all 277 individually indexed evidence figures."""
from pathlib import Path
import csv, json, hashlib, math, time, re, textwrap, collections, sys, os
import matplotlib
matplotlib.use("Agg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_agg import FigureCanvasAgg, RendererAgg
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Rectangle
from PIL import Image
import numpy as np
D=Path('/mnt/c/Users/Michael/Downloads')
O=D/'DriveScene_Phase10_Final_Report_20261218'
A=D/'DriveScene_Phase10_Final_Figure_Atlas_20261218_v3'
assert O.is_dir() and A.is_dir()
PDF=O/'DriveScene_V2_Phase10_Technical_Report.pdf'
MD=O/'DriveScene_V2_Phase10_Technical_Report.md'
assert not PDF.exists(), 'Preserve existing PDF; version output before regeneration'
atlas=json.loads((A/'atlas_verification_receipt.json').read_text())
assert atlas['status']=='PASS' and atlas['figures_verified']==277
with (A/'figure_manifest.csv').open(encoding='utf-8-sig',newline='') as stream:
    M={int(r['id']):r for r in csv.DictReader(stream)}
assert set(M)==set(range(1,278))
C=json.loads((O/'phase10_report_content.json').read_text())
T0=time.monotonic()
NAVY='#17324D'; BLUE='#22679B'; TEAL='#087E80'; INK='#23354A'; MUTED='#546D7D'; LIGHT='#E8F1F5'; BORDER='#CDDCE4'; WHITE='#FFFFFF'; RED='#A44343'
FONT='DejaVu Sans'
matplotlib.rcParams.update({'font.family':FONT,'mathtext.fontset':'stix','pdf.fonttype':42,'pdf.compression':7,'axes.unicode_minus':False})
R=RendererAgg(1200,1400,120)
def clean(s):
    return str(s).replace('\u2013','-').replace('\u2014','-').replace('\u2011','-').replace('\u2212','-')
def props(size,weight='normal'):
    return FontProperties(family=FONT,size=size,weight=weight)
def measure(s,size,weight='normal',ismath=False):
    return R.get_text_width_height_descent(s,props(size,weight),ismath=ismath)[0]/120
def wrap(s,size,width,weight='normal'):
    s=clean(s)
    out=[]
    for para in s.splitlines() or ['']:
        line=''
        for word in para.split():
            candidate=(line+' '+word).strip()
            if line and measure(candidate,size,weight)>width:
                out.append(line);line=word
            else:line=candidate
            if measure(line,size,weight)>width:
                # Break only long path/identifier tokens rather than let them clip.
                piece=''
                for ch in line:
                    if piece and measure(piece+ch,size,weight)>width:
                        out.append(piece);piece=ch
                    else:piece+=ch
                line=piece
        out.append(line)
    return out
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    return h.hexdigest()
assert sha(A/'figure_manifest.csv')==atlas['manifest_sha']
# Layout pass: physical inches from upper left, figure images sized using native aspect ratio.
pages=[]; locations={}; headings=[]; append_sections=[]; used=set()
class Page:
    def __init__(self,title,sub='',land=False,kind='main'):
        self.title=clean(title);self.sub=clean(sub); self.w,self.h=(11,8.5) if land else (8.5,11)
        self.kind=kind;self.section_labels=[self.title];self.ops=[];self.y=1.10;self.left=.67;self.right=self.w-.67;self.bottom=self.h-.79
        self.cw=self.right-self.left
    def text(self,x,y,s,size=10.5,color=INK,weight='normal',align='left',ismath=False):
        if not ismath:s=clean(s)
        w=measure(s,size,weight,ismath)
        left=x if align=='left' else x-w/2 if align=='center' else x-w
        assert left>=.05 and left+w<=self.w-.03,(self.title,s,left,w,self.w)
        assert y>=.03 and y<=self.h-.08,(self.title,s,y)
        self.ops.append(('text',x,y,s,size,color,weight,align,ismath))
    def rect(self,x,y,w,h,fc,ec=None):
        assert x>=0 and y>=0 and x+w<=self.w+.001 and y+h<=self.h+.001
        self.ops.append(('rect',x,y,w,h,fc,ec))
    def img(self,x,y,w,h,fid):
        assert x>=self.left-.01 and y>=.1 and x+w<=self.right+.01 and y+h<=self.bottom+.01,(fid,x,y,w,h)
        self.ops.append(('img',x,y,w,h,fid))
def start_section(title,sub,cont=False):
    p=Page(title,sub)
    p.text(p.left,.98,sub,9,TEAL,'bold')
    lines=wrap(title+(" (continued)" if cont else ""),21,p.cw,'bold')
    y=1.21
    for line in lines:p.text(p.left,y,line,21,NAVY,'bold');y+=.32
    p.y=y+.15
    pages.append(p)
    return p
def line_text(p,text,size=10.3,weight='normal',color=INK,hang=0,line_h=None,after=.12):
    ls=wrap(text,size,p.cw-hang,weight)
    lh=line_h or size/72*1.34
    needed=len(ls)*lh+after
    if p.y+needed>p.bottom:
        if needed>p.bottom-2.1:
            # Split long text at line boundaries in the same section.
            for line in ls:
                if p.y+lh>p.bottom:p=start_section(p.title,p.sub,True)
                p.text(p.left+hang,p.y,line,size,color,weight);p.y+=lh
            p.y+=after;return p
        p=start_section(p.title,p.sub,True)
    for line in ls:p.text(p.left+hang,p.y,line,size,color,weight);p.y+=lh
    p.y+=after;return p
def math_block(p,b):
    eq='$'+b['latex']+'$'
    size=16.0
    while measure(eq,size,ismath=True)>p.cw-.35 and size>10.5:size-=.5
    assert measure(eq,size,ismath=True)<=p.cw-.25,eq
    _,ht,desc=R.get_text_width_height_descent(eq,props(size),ismath=True)
    ht=(ht+desc)/120+.20
    expl=wrap(b['explain'],9.1,p.cw-.36)
    h=ht+.22+len(expl)*.175+.12
    if p.y+h>p.bottom:p=start_section(p.title,p.sub,True)
    p.rect(p.left,p.y,p.cw,h-.045,LIGHT)
    # Math text passed as vector typesetting into PDF; top anchored.
    p.text(p.w/2,p.y+.085,eq,size,NAVY,align='center',ismath=True)
    yy=p.y+ht+.09
    for l in expl:p.text(p.left+.18,yy,l,9.1,MUTED);yy+=.175
    p.y+=h+.10;return p
def table(p,b):
    headers=[clean(x) for x in b['headers']];n=len(headers)
    # Different column widths for short first field vs long description. Text wraps inside each cell.
    weights=([.32,.68] if n==2 else [.32,.34,.34] if n==3 else [.29]+[(.71)/(n-1)]*(n-1))
    widths=[p.cw*w for w in weights]; fs=9.05 if n<5 else 8.25
    lh=.172 if n<5 else .157
    def rowlayout(values,ishead=False):
        lines=[wrap(v,fs,width-.18,'bold' if ishead else 'normal') for v,width in zip(values,widths)]
        h=max(map(len,lines))*lh+.19
        return lines,h
    hl,hh=rowlayout(headers,True)
    def draw_row(p,lines,ht,ishead=False,idx=0):
        p.rect(p.left,p.y,p.cw,ht,NAVY if ishead else (LIGHT if idx%2==0 else WHITE),BORDER)
        x=p.left
        for j,ls in enumerate(lines):
            yy=p.y+.085
            for l in ls:p.text(x+.085,yy,l,fs,WHITE if ishead else INK,'bold' if ishead else 'normal');yy+=lh
            x+=widths[j]
        p.y+=ht
    if p.y+hh+.33>p.bottom:p=start_section(p.title,p.sub,True)
    draw_row(p,hl,hh,True)
    for i,row in enumerate(b['rows']):
        assert len(row)==n
        ls,ht=rowlayout(row)
        if p.y+ht>p.bottom:
            p=start_section(p.title,p.sub,True);draw_row(p,hl,hh,True)
        assert p.y+ht<=p.bottom,(p.title,row,ht)
        draw_row(p,ls,ht,idx=i)
    p.y+=.17;return p
def fig_caption(fid,width):
    r=M[fid]
    title=f"F{fid:03d}  |  {r['title']}"
    lines=wrap(title,9.5,width,'bold')
    notes=wrap(r['interpretation'],8.5,width)
    # Source path is supplied in manifest; make original file(s) discoverable, without long private paths.
    sources='; '.join(Path(s).name for s in r['source'].split('; '))
    src=wrap('Source: '+sources,7.7,width)
    h=len(lines)*.18+len(notes)*.16+len(src)*.145+.12
    return lines,notes,src,h
def figure_block(p,fid,maxheight=4.05,appendix=False):
    if fid in used:
        # Cross-reference instead of duplicating a figure.
        return line_text(p,f"See F{fid:03d}: {M[fid]['title']} (previously included; full locator in the figure index).",9.1,color=MUTED)
    r=M[fid];aspect=int(r['width'])/int(r['height'])
    iw=min(p.cw,maxheight*aspect);ih=iw/aspect
    titles,notes,src,ch=fig_caption(fid,p.cw)
    h=ih+.12+ch+.15
    if p.y+h>p.bottom and not appendix:
        p=start_section(p.title,p.sub,True)
        # Avoid splitting caption from image; adjust only where necessary.
        available=p.bottom-p.y-ch-.27
        if ih>available:ih=available;iw=min(p.cw,ih*aspect);ih=iw/aspect
    assert p.y+ih+.12+ch<=p.bottom,(fid,p.title,p.y,ih,ch,p.bottom)
    p.img((p.w-iw)/2,p.y,iw,ih,fid);p.y+=ih+.12
    for l in titles:p.text(p.left,p.y,l,9.5,NAVY,'bold');p.y+=.18
    for l in notes:p.text(p.left,p.y,l,8.5,MUTED);p.y+=.16
    for l in src:p.text(p.left,p.y,l,7.7,MUTED);p.y+=.145
    p.y+=.19
    used.add(fid);locations[fid]=p
    return p
p=None
for i,c in enumerate(C,1):
    # Flow the next section onto a short continuation page where the first block
    # fits; preserve both section titles in the page index and exact TOC anchors.
    candidate=wrap(c['title'],21,7.16,'bold')
    first=c['blocks'][0]
    first_h=(len(wrap(first['text'],10.3,7.16))*.192+.15 if first['type']=='text' else 2.1)
    header_h=.54+len(candidate)*.32+.15
    if p is not None and p.y<6.1 and p.y+.32+header_h+min(first_h,2.25)<=p.bottom:
        p.y+=.20
        p.rect(p.left,p.y,p.cw,.012,BORDER);p.y+=.20
        p.title=clean(c['title']);p.sub=clean(c['sub']);p.section_labels.append(p.title)
        p.text(p.left,p.y,p.sub,9,TEAL,'bold');p.y+=.235
        for line in candidate:p.text(p.left,p.y,line,21,NAVY,'bold');p.y+=.32
        p.y+=.15
    else:
        p=start_section(c['title'],c['sub'])
    headings.append((i,c['title'],p))
    for b in c['blocks']:
        typ=b['type']
        if typ=='text':p=line_text(p,b['text'])
        elif typ=='heading':p=line_text(p,b['text'],12,'bold',NAVY)
        elif typ=='math':p=math_block(p,b)
        elif typ=='table':p=table(p,b)
        elif typ=='figures':
            for fid in b['ids']:p=figure_block(p,fid)
        else:raise RuntimeError(typ)
    p=line_text(p,'EVIDENCE  |  '+c['source'],8.6,'normal',MUTED,line_h=.17,after=.06)
main_count=len(pages)
# Evidence appendix: every remaining image, individually captioned and traceable, no duplicate images.
section_labels={
'01_Concepts_and_Roadmap':'Concepts and roadmap','02_Intake_and_Original_Pilot':'Intake and original pilot','03_Original_Core_Figures':'Original core figures','04_Individual_Original_Demos':'Original individual demonstrations','03B_Expanded_10G_to_10N':'Expanded 10G-10N','05_Post_Pilot_Motion_and_Cadence':'Post-pilot motion and cadence','06_Post_Pilot_Forecasting_and_Campaign':'Post-pilot forecasting and campaign','07_Closure_A_Measurement_Truth':'Closure A - measurement truth','08_Closure_B_Motion_Forecast':'Closure B - motion forecasting','09_Closure_C_Computational_Cost':'Closure C - computational cost','10_Individual_Annotated_Frame_Examples':'Individual annotated frame examples','11_Individual_Relative_Depth_Examples':'Individual relative-depth examples','12_Optional_Original_Clip_Review_Plates':'Original per-clip review plates'}
for sec in section_labels:
    ids=[i for i,r in M.items() if r['section']==sec and i not in used]
    if not ids:continue
    first=None
    while ids:
        fid=ids.pop(0);r=M[fid];aspect=int(r['width'])/int(r['height'])
        # Full-width landscape for multi-panel evidence or small-detail scientific plots.
        land=sec in ['03_Original_Core_Figures','12_Optional_Original_Clip_Review_Plates'] or (aspect>2.1 and sec!='10_Individual_Annotated_Frame_Examples')
        p=Page(section_labels[sec], 'EVIDENCE APPENDIX',land,kind='appendix')
        p.text(p.left,1.00,'EVIDENCE APPENDIX',8.8,TEAL,'bold')
        title_lines=wrap(section_labels[sec],16,p.cw,'bold'); yy=1.24
        for l in title_lines:p.text(p.left,yy,l,16,NAVY,'bold');yy+=.26
        p.y=yy+.11;pages.append(p)
        if first is None:first=p
        if land:
            cap=fig_caption(fid,p.cw)[-1]
            mh=min(5.4,p.bottom-p.y-cap-.32)
            figure_block(p,fid,mh,True)
        else:
            # Up to two separate large PNGs per page. If their native aspect/caption cannot fit, reserve a full page.
            room=p.bottom-p.y
            cap=fig_caption(fid,p.cw)[-1]
            if ids:
                fid2=ids[0];cap2=fig_caption(fid2,p.cw)[-1]
                mh=min(3.5,(room-cap-cap2-.60)/2)
                if mh>=2.85:
                    p=figure_block(p,fid,mh,True);p=figure_block(p,ids.pop(0),mh,True)
                else:p=figure_block(p,fid,min(5.8,room-cap-.32),True)
            else:p=figure_block(p,fid,min(5.8,room-cap-.32),True)
    append_sections.append((section_labels[sec],first,[r for r in M.values() if r['section']==sec]))
assert used==set(M),(len(used),set(M)-used)
assert len(locations)==277
# Reserve 4 front pages: cover, two contents pages, appendix navigator.
front=[]
cover=Page('DriveScene V2','',kind='cover')
cover.rect(0,0,8.5,2.2,NAVY)
cover.text(.68,.55,'DRIVESCENE  /  V2',13,WHITE,'bold')
cover.text(.68,1.01,'PHASE 10',35,WHITE,'bold')
cover.text(.68,2.68,'Real-world transfer &',26,NAVY,'bold')
cover.text(.68,3.12,'measurement validation',26,NAVY,'bold')
cover.text(.68,3.77,'Comprehensive technical research report',14,TEAL,'bold')
cover.text(.68,4.18,'Michael Arrant  |  18 December 2026',12,MUTED)
cover.rect(.68,4.81,7.14,1.12,LIGHT,BORDER)
for x,num,label in [( .93,'420','archived camera files'),(3.27,'49,474','front sampled frames'),(5.61,'277','indexed evidence figures')]:
    cover.text(x,5.02,num,22,NAVY,'bold');cover.text(x,5.47,label,9.5,MUTED)
cover.text(.68,6.35,'Research closeout: NO_PROMOTION',14,RED,'bold')
y=6.79
for line in wrap('Technical computation completed. Independent Tesla annotations, metric calibration and a sealed drive-level holdout remain absent. This is a private research report, not a road-readiness or safety certification.',11,7.1):
    cover.text(.68,y,line,11,INK);y+=.215
cover.text(.68,8.1,'Project repository: github.com/MichaelArrant/DriveScene_V2',10.0,BLUE)
cover.text(.68,8.43,'Standalone Phase 10 report  |  Detailed narrative, equations and full figure appendix',9.4,MUTED)
cover.text(.68,8.86,'Private local footage and underlying evidence remain on the workstation.',9.4,MUTED)
front.append(cover)
# headings can exceed one page: split exactly into two balanced sheets.
for ix,hs in enumerate([headings[:math.ceil(len(headings)/2)],headings[math.ceil(len(headings)/2):]]):
    p=Page('Contents','',kind='contents');p.text(p.left,1.04,'CONTENTS',9,TEAL,'bold');p.text(p.left,1.30,'Technical narrative'+(' (continued)' if ix else ''),22,NAVY,'bold');p.y=1.90
    for i,title,target in hs:
        page_num=pages.index(target)+5
        lines=wrap(f'{i:02d}   {title}',10.7,p.cw-.57)
        for j,l in enumerate(lines):
            p.text(p.left,p.y,l,10.7,INK,'bold' if j==0 else 'normal');p.y+=.19
        p.text(p.right,p.y-len(lines)*.19,str(page_num),10.7,BLUE,'bold','right')
        p.y+=.14
    assert p.y<=p.bottom,(p.y,p.bottom,len(hs))
    front.append(p)
p=Page('Evidence atlas navigator','',kind='contents');p.text(p.left,1.04,'EVIDENCE APPENDIX',9,TEAL,'bold');p.text(p.left,1.30,'Figure navigator',22,NAVY,'bold');p.y=1.94
p=line_text(p,'Every atlas figure appears once in this PDF. Figures already included in the narrative retain their original F-ID; remaining evidence is arranged by topic in the appendix. Open the individual PNGs for native-size inspection. The separate figure index CSV gives the exact page for all 277.',10.5)
for sec in section_labels:
    rs=[i for i,r in M.items() if r['section']==sec];pp=[pages.index(locations[i])+5 for i in rs]
    ap=[pages.index(locations[i])+5 for i in rs if locations[i].kind=='appendix']
    p.text(p.left,p.y,section_labels[sec],10.1,NAVY,'bold');p.text(p.right,p.y,f'{len(rs)} figures',9.4,MUTED,align='right');p.y+=.19
    label='F'+f'{min(rs):03d}'+'-F'+f'{max(rs):03d}'+f'  |  Narrative / appendix first page {min(pp)}'
    if ap:label+=f'; appendix {min(ap)}'
    p.text(p.left,p.y,label,8.7,MUTED);p.y+=.28
assert p.y<=p.bottom
front.append(p);assert len(front)==4
allpages=front+pages;pn={id(p):i+1 for i,p in enumerate(allpages)}
assert len(allpages)>100
print('LAYOUT',len(allpages),'pages, main',main_count,'appendix',len(pages)-main_count,'figures',len(locations),flush=True)
# PDF metadata and render pipeline. Build PDF from same page-plan as preview thumbnails.
preview=O/'layout_preview';preview.mkdir(exist_ok=True)
metadata={'Title':'DriveScene V2 Phase 10 - Real-world Transfer and Measurement Validation','Author':'Michael Arrant','Subject':'Technical research closeout, private evidence, no promotion','Keywords':'DriveScene, Phase 10, perception, motion forecasting, detector cadence, technical research'}
def render(p,num):
    fig=Figure(figsize=(p.w,p.h),dpi=125,facecolor=WHITE)
    FigureCanvasAgg(fig)
    if p.kind!='cover':
        fig.patches.append(Rectangle((0,.952),1,.048,transform=fig.transFigure,facecolor=NAVY,edgecolor='none'))
        fig.text(.67/p.w,.976,'DRIVESCENE V2  /  PHASE 10',fontsize=9,color=WHITE,weight='bold',va='center')
        fig.text((p.w-.67)/p.w,.976,'RESEARCH REPORT',fontsize=8,color=WHITE,ha='right',va='center')
    for op in p.ops:
        if op[0]=='text':
            _,x,y,s,size,col,weight,align,ismath=op
            fig.text(x/p.w,1-y/p.h,s,fontsize=size,color=col,weight=weight,ha=align,va='top',fontfamily=FONT)
        elif op[0]=='rect':
            _,x,y,w,h,fc,ec=op
            fig.patches.append(Rectangle((x/p.w,1-(y+h)/p.h),w/p.w,h/p.h,transform=fig.transFigure,fc=fc,ec=ec or 'none',lw=.6))
        elif op[0]=='img':
            _,x,y,w,h,fid=op
            r=M[fid];path=A/r['file']
            with Image.open(path) as im:
                im=im.convert('RGB');data=np.array(im)
            # Use original pixels and exact display aspect; avoid interpolation or source alteration.
            ax=fig.add_axes([x/p.w,1-(y+h)/p.h,w/p.w,h/p.h]);ax.imshow(data,interpolation='none',aspect='equal');ax.axis('off')
        else:raise RuntimeError(op)
    # Thin footer and folio.
    fig.patches.append(Rectangle((.67/p.w,.056),(p.w-1.34)/p.w,.0011,transform=fig.transFigure,fc=BORDER,ec='none'))
    fig.text(.67/p.w,.036,'Michael Arrant  |  Private research evidence  |  NO_PROMOTION',fontsize=8,color=MUTED,va='center')
    fig.text((p.w-.67)/p.w,.036,f'{num:03d} / {len(allpages):03d}',fontsize=8,color=MUTED,ha='right',va='center')
    return fig
tmp=PDF.with_suffix('.building.pdf')
assert not tmp.exists()
with PdfPages(tmp,metadata=metadata) as out:
    for num,p in enumerate(allpages,1):
        fig=render(p,num)
        out.savefig(fig,dpi=165)
        # Lightweight layout previews for every final page; not a substitute for actual PDF render.
        fig.savefig(preview/f'page_{num:03d}.png',dpi=60)
        fig.clear()
        if num==1 or num%20==0 or num==len(allpages):
            q={'status':'RENDERING','completed':num,'total':len(allpages),'elapsed_s':round(time.monotonic()-T0,1)}
            (O/'progress.json').write_text(json.dumps(q,indent=2)+'\n');print(q,flush=True)
    assert out.get_pagecount()==len(allpages)
# Validate PDF structure and page count, then atomically expose final output.
data=tmp.read_bytes()
assert data.startswith(b'%PDF-') and data.rstrip().endswith(b'%%EOF')
page_count=len(re.findall(rb'/Type\s*/Page\b',data));assert page_count==len(allpages),(page_count,len(allpages))
tmp.replace(PDF)
# Text-first report derived from same content and manifest. Links target same local original atlas.
with MD.open('w',encoding='utf-8') as md:
    md.write('# DriveScene V2 - Phase 10: Real-world transfer & measurement validation\n\nMichael Arrant | 18 December 2026 | Technical closeout: NO_PROMOTION\n\nProject: https://github.com/MichaelArrant/DriveScene_V2\n\n')
    for i,c in enumerate(C,1):
        md.write(f'\n## {i}. {c["title"]}\n\n')
        for b in c['blocks']:
            if b['type']=='text':md.write(b['text']+'\n\n')
            elif b['type']=='heading':md.write('### '+b['text']+'\n\n')
            elif b['type']=='math':md.write('$$\n'+b['latex']+'\n$$\n\n'+b['explain']+'\n\n')
            elif b['type']=='table':
                md.write('| '+' | '.join(b['headers'])+' |\n| '+' | '.join(['---']*len(b['headers']))+' |\n')
                for row in b['rows']:md.write('| '+' | '.join(x.replace('|','\\|') for x in row)+' |\n')
                md.write('\n')
            elif b['type']=='figures':
                for fid in b['ids']:
                    r=M[fid];link='../'+A.name+'/'+r['file'];md.write(f'- F{fid:03d} [{r["title"]}]({link}) — {r["interpretation"]} (PDF p. {pn[id(locations[fid])]})\n')
                md.write('\n')
        md.write('Evidence: '+c['source']+'\n\n')
    md.write('\n## Individual evidence figure appendix\n\nAll images are individually preserved. See [figure index](pdf_figure_index.csv) for page, source, limitations and checksums.\n\n')
    for fid,r in M.items():md.write(f'- F{fid:03d} [{r["title"]}](../{A.name}/{r["file"]}) — PDF p. {pn[id(locations[fid])]}, {r["interpretation"]}\n')
with (O/'pdf_figure_index.csv').open('w',encoding='utf-8-sig',newline='') as f:
    fields=['figure_id','pdf_page','section','title','image_file','kind','width','height','sha256','source','source_sha256','interpretation']
    w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
    for fid,r in M.items():
        w.writerow(dict(figure_id=f'F{fid:03d}',pdf_page=pn[id(locations[fid])],section=r['section'],title=r['title'],image_file='../'+A.name+'/'+r['file'],kind=r['kind'],width=r['width'],height=r['height'],sha256=r['sha256'],source=r['source'],source_sha256=r['source_sha256'],interpretation=r['interpretation']))
with (O/'page_index.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['page','section','kind','figure_ids'])
    for num,p in enumerate(allpages,1):
        w.writerow([num,' | '.join(p.section_labels),p.kind,' '.join(f'F{z[-1]:03d}' for z in p.ops if z[0]=='img')])
assert len(list(preview.glob('page_*.png')))==len(allpages)
result={'status':'PDF_BUILT_AWAITING_RENDER_REVIEW','pdf':PDF.name,'pages':page_count,'front_pages':len(front),'main_pages':main_count,'appendix_pages':len(pages)-main_count,'narrative_sections':len(C),'figures':len(locations),'unique_figures':len(used),'embedded_main_figures':sum(locations[k].kind=='main' for k in locations),'pdf_bytes':PDF.stat().st_size,'pdf_sha256':sha(PDF),'markdown_sha256':sha(MD),'figure_index_sha256':sha(O/'pdf_figure_index.csv'),'source_content_sha256':sha(O/'phase10_report_content.json'),'figure_manifest_sha256':sha(A/'figure_manifest.csv'),'preview_count':len(allpages),'elapsed_s':round(time.monotonic()-T0,1),'scientific_disposition':'NO_PROMOTION; owner review pending; no public publication or independent Tesla safety/metric truth claim.'}
(O/'build_receipt.json').write_text(json.dumps(result,indent=2)+'\n')
(O/'progress.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2),flush=True)
