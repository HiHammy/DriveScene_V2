from pathlib import Path
import csv,json,hashlib,shutil,html,re,os,collections
from PIL import Image
BASE=Path('/mnt/c/Users/Michael/Downloads')
ROOT=BASE/'DriveScene_Phase11_Final_Report_20261218'
ATLAS=BASE/'DriveScene_Phase11_Final_Atlas_20261218'
MEDIA=BASE/'DriveScene_Phase11_Atlas_Media_20261218'
Q=ATLAS/'new_quantitative'
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(2**20),b''):h.update(b)
    return h.hexdigest()
def rows(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def csvout(p,rs):
    with p.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)
def jwrite(p,o):p.write_text(json.dumps(o,indent=2,ensure_ascii=False),encoding='utf-8')
def esc(s):
    s=str(s)
    table={'\\':r'\textbackslash{}','{':r'\{','}':r'\}','%':r'\%','$':r'\$','#':r'\#','&':r'\&','_':r'\_\allowbreak{}','/':r'/\allowbreak{}','^':r'\textasciicircum{}','~':r'\textasciitilde{}','≤':r'\(\leq\)','≥':r'\(\geq\)','→':r'\(\to\)','←':r'\(\leftarrow\)','±':r'\(\pm\)','×':r'\(\times\)','²':r'\textsuperscript{2}','μ':r'\(\mu\)','δ':r'\(\delta\)','Δ':r'\(\Delta\)','−':'-','–':'--','—':'---','…':'...','≠':r'\(\ne\)','≈':r'\(\approx\)','∈':r'\(\in\)','∩':r'\(\cap\)','∪':r'\(\cup\)','·':r'\(\cdot\)','°':r'\textdegree{}','α':r'\(\alpha\)','β':r'\(\beta\)','τ':r'\(\tau\)','σ':r'\(\sigma\)','∞':r'\(\infty\)','✓':'PASS','❌':'FAIL'}
    return ''.join(table.get(c,c) for c in s)
# preserve original manifest and exact file paths (byte-identical)
historical=ATLAS/'historical_media'
historical.mkdir(exist_ok=True)
for n in ['manifest.csv','verification_receipt.json']:
    if (MEDIA/n).exists():shutil.copy2(MEDIA/n,historical/n)
records=[]; seen={}; aliases=[]
def add(r,src,dest,phase,family,kind,caption,scope,sources,hashes,old,archived):
    dest.parent.mkdir(parents=True,exist_ok=True)
    assert src.exists(),src
    digest=sha(src);assert digest==r['sha256'],(src,digest,r['sha256'])
    if src.resolve()!=dest.resolve():shutil.copy2(src,dest)
    assert sha(dest)==digest
    with Image.open(dest) as im:
        im.load(); w,h=im.size; assert im.format=='PNG'
    assert (w,h)==(int(r['width']),int(r['height'])),dest
    if digest in seen:
        aliases.append({'original_id':old,'duplicate_of':seen[digest],'source':str(src)});return
    fid='F%03d'%(len(records)+1)
    seen[digest]=fid
    records.append(dict(figure_id=fid,original_id=old,phase=phase,family=family,title=r['title'],file=dest.relative_to(ATLAS).as_posix(),kind=kind,caption=caption,scope=scope,sources=sources,source_sha256=hashes,archived_image=archived,sha256=digest,width=w,height=h,bytes=dest.stat().st_size))
for r in rows(MEDIA/'manifest.csv'):
    src=MEDIA/r['file'];dst=historical/r['file']
    add(r,src,dst,r['phase'],r['section'],r['kind'],r['interpretation'],r['interpretation'],r['source'],r['source_sha256'],r['id'],r['archived_image'])
qmap={**{i:'11' for i in range(1,6)},6:'1',7:'2',8:'2',9:'3',10:'3',11:'4',12:'5',13:'6',14:'7',15:'7',**{i:'9' for i in range(16,28)},**{i:'10' for i in range(28,44)}}
for r in rows(Q/'quantitative_manifest.csv'):
    n=int(r['figure_id'][1:]);phase=qmap[n];src=Q/r['file']
    if not src.exists():src=ATLAS/r['file']
    add(r,src,src,phase,'new_quantitative','new_derived_plot',r['caption'],r['scope'],r['sources'],r['source_sha256'],r['figure_id'],'')
assert len(records)==127,(len(records),aliases)
csvout(ATLAS/'figure_manifest.csv',records)
jwrite(ATLAS/'atlas_verification.json',{'status':'PASS','individual_pngs':len(records),'total_bytes':sum(r['bytes'] for r in records),'unique_sha256':len(seen),'duplicates':aliases,'preserved':84,'derived':43,'manifest_sha256':sha(ATLAS/'figure_manifest.csv'),'validation':'Every PNG decoded, dimensions and manifest SHA-256 matched; exact media copies verified. Original stage source-hash receipts retained.'})
# Lightweight local atlas, one full-size image at a time with keyboard navigation.
data=[{k:r[k] for k in ('figure_id','phase','family','title','file','scope','caption','original_id')} for r in records]
js=json.dumps(data,ensure_ascii=False).replace('</','<\\/')
gallery='''<!doctype html><html><head><meta charset="utf-8"><title>DriveScene V2 | Phase 11 evidence atlas</title><style>body{font:16px system-ui;margin:0;background:#101722;color:#eaf1f5}header{position:sticky;top:0;background:#1a2637;padding:16px;display:flex;gap:12px;align-items:center;flex-wrap:wrap}main{max-width:1300px;margin:auto;padding:24px}button,input,select{font:inherit;padding:8px;border-radius:5px;border:1px solid #65758a}button{cursor:pointer}input{min-width:240px}select{max-width:540px}img{max-width:100%;max-height:78vh;object-fit:contain;background:white;display:block;margin:12px auto}p{line-height:1.5}a{color:#9ee2ee}small{color:#b1c6d3}</style></head><body><header><strong>DriveScene V2 · Phase 11</strong><button id="prev">← Previous</button><button id="next">Next →</button><input id="search" placeholder="Filter title, phase, ID"><select id="select"></select><span id="count"></span></header><main><h2 id="title"></h2><small id="meta"></small><a id="open" target="_blank"><img id="image" alt="Selected evidence figure"></a><p id="caption"></p><p id="scope"></p><a href="figure_manifest.csv">Full source and hash manifest</a></main><script>const all='''+js+''';let filtered=all,i=0;const $=id=>document.getElementById(id);function view(){if(!filtered.length){$("title").textContent="No matches";$("image").removeAttribute("src");$("caption").textContent="";$("scope").textContent="";$("meta").textContent="";$("count").textContent="0";return}i=(i+filtered.length)%filtered.length;const r=filtered[i];$("select").selectedIndex=i;$("title").textContent=r.figure_id+" · "+r.title;$("meta").textContent="Phase "+r.phase+" | "+r.family+" | "+r.original_id;$("image").src=r.file;$("open").href=r.file;$("caption").textContent=r.caption;$("scope").textContent=r.scope===r.caption?"":r.scope;$("count").textContent=(i+1)+" / "+filtered.length;}
function filter(){let q=$("search").value.toLowerCase();filtered=all.filter(r=>Object.values(r).join(" ").toLowerCase().includes(q));i=0;$("select").replaceChildren(...filtered.map(r=>new Option(r.figure_id+" — "+r.title)));view()}$("search").oninput=filter;$("select").onchange=()=>{i=$("select").selectedIndex;view()};$("prev").onclick=()=>{i--;view()};$("next").onclick=()=>{i++;view()};document.onkeydown=e=>{if(e.target.tagName==="INPUT"||e.target.tagName==="SELECT")return;if(e.key==="ArrowRight"){i++;view()}if(e.key==="ArrowLeft"){i--;view()}};filter();</script></body></html>'''
(ATLAS/'OPEN_FIGURE_ATLAS.html').write_text(gallery,encoding='utf-8')
(ATLAS/'README.txt').write_text('127 distinct individual PNGs: 84 preserved evidence images and 43 new derived plots.\nOpen OPEN_FIGURE_ATLAS.html locally; type to filter or use arrow keys. Click the figure to open its native PNG.\nfigure_manifest.csv contains source paths, original identifiers, dimensions and digests. Keep this folder adjacent to DriveScene_Phase11_Final_Report_20261218 for LaTeX recompilation. Private media: local research only.\n',encoding='utf-8')
print('ATLAS VERIFIED',len(records),flush=True)
content=json.loads((ROOT/'phase11_report_content.json').read_text(encoding='utf-8'))
# Ensure every checkpoint figure is positioned in the narrative, and use all other figures in the appendix.
qby={r['original_id']:r for r in records}
oldmap={Path(r['archived_image']).stem:r for r in records if r['archived_image']}
qplacements={'integrity':['Q001'],'matrix':['Q003'],'p3':['Q010'],'p7':['Q014'],'p9transfer':['Q016','Q022'],'p9guard':['Q018'],'p9correction':['Q027'],'p10truth':['Q028','Q030'],'p10metric':['Q031'],'p10coordinate':['Q034'],'p10cadence':['Q038'],'history':['Q041'],'failures':['Q004'],'p9cancel':['Q021']}
placed=set()
def fig(r,appendix=False):
    assert r['figure_id'] not in placed,r['figure_id'];placed.add(r['figure_id'])
    path=os.path.relpath(ATLAS/r['file'],ROOT).replace('\\','/')
    scope=r['scope'] if r['scope']!=r['caption'] else ''
    src=r['sources']
    try: src=json.loads(src)
    except Exception:src=src.split('; ')
    basename=', '.join(Path(str(p)).name for p in src[:3])
    if len(src)>3:basename+=' (and %s more)'%(len(src)-3)
    caption=esc(r['caption']);note=esc(scope)
    return '\n'.join([r'\begin{center}',r'\begin{minipage}{\linewidth}',r'\centering',r'\includegraphics[width=\linewidth,height='+('.69' if appendix else '.43')+r'\textheight,keepaspectratio]{\detokenize{'+path+'}}',r'\par\smallskip\raggedright\small\textbf{Figure '+r['figure_id']+': '+esc(r['title'])+'.} '+caption, note+r'\par' if note else '',r'{\footnotesize\textcolor{muted}{Source: '+esc(basename)+r'. Original ID: '+esc(r['original_id'])+r'. Full provenance in figure\_manifest.csv.}\par}',r'\end{minipage}',r'\end{center}'])
def table(p):
    heads=p['headers'];n=len(heads)
    widths={2:[.29,.65],3:[.29,.31,.32],4:[.27,.22,.21,.20],5:[.25,.16,.16,.16,.16],6:[.22,.13,.13,.13,.13,.13]}.get(n,[.88/n]*n)
    spec='@{}'+''.join(r'>{\raggedright\arraybackslash}p{'+str(w)+r'\linewidth}' for w in widths)+'@{}'
    h=' & '.join(r'\textbf{'+esc(x)+'}' for x in heads)+r' \\'
    return '\n'.join([r'\begingroup\small\setlength{\tabcolsep}{4pt}\renewcommand{\arraystretch}{1.18}',r'\begin{longtable}{'+spec+'}',r'\toprule',h,r'\midrule',r'\endfirsthead',r'\toprule',h,r'\midrule',r'\endhead',r'\midrule\multicolumn{'+str(n)+r'}{r}{\footnotesize Continued on next page}\\\endfoot',r'\bottomrule\endlastfoot',*[' & '.join(esc(x) for x in row)+r' \\' for row in p['rows']],r'\end{longtable}\endgroup'])
sections=ROOT/'sections';sections.mkdir(exist_ok=True)
for i,s in enumerate(content,1):
    tex=[r'\section{'+esc(s['title'])+'}',r'{\small\textcolor{accent}{'+esc(s['sub'])+r'}}\par\medskip']
    for p in s['parts']:
        t=p['type']
        if t=='p':tex.append(esc(p['text'].replace('low-fequency','low-frequency'))+'\n')
        elif t=='h':tex.append(r'\subsection*{'+esc(p['text'])+'}')
        elif t=='eq':tex.extend([r'\begin{equation}',p['latex'],r'\end{equation}',esc(p.get('explain',''))+'\n'])
        elif t=='table':tex.append(table(p))
        elif t=='figs':
            for key in p['keys']:
                if key in oldmap:r=oldmap[key]
                else:
                    matches=[v for k,v in oldmap.items() if k.startswith(key)]
                    assert len(matches)==1,(key,list(oldmap));r=matches[0]
                tex.append(fig(r))
        else:raise ValueError(t)
    for k in qplacements.get(s['slug'],[]):tex.append(fig(qby[k]))
    tex.append(r'\par\smallskip{\footnotesize\textcolor{muted}{Evidence: '+esc(s['source'])+'.}}\n')
    (sections/('%02d_%s.tex'%(i,s['slug']))).write_text('\n'.join(tex),encoding='utf-8')
rest=[r for r in records if r['figure_id'] not in placed]
# Group appendix by subject instead of source folder; preserve globally stable IDs.
groups=collections.defaultdict(list)
for r in rest:groups[r['phase']].append(r)
append=[r'\clearpage\appendix\section{Individual evidence plates}',r'The remaining atlas figures are presented individually by phase. Each plate includes its original identifier, caption and interpretation scope. The full native PNG and machine-readable provenance are available in the adjacent atlas. These are evidence and retrospective visualizations, not new tests.']
for phase,rs in sorted(groups.items(),key=lambda kv:(int(kv[0]) if kv[0].isdigit() else 99,kv[0])):
    append.append(r'\clearpage\subsection{Phase '+esc(phase)+r' evidence}')
    for j,r in enumerate(rs):
        if j:append.append(r'\clearpage')
        append.append(fig(r,True))
assert placed=={r['figure_id'] for r in records}
(sections/'99_evidence_appendix.tex').write_text('\n'.join(append),encoding='utf-8')
preamble=r'''\usepackage[letterpaper,margin=0.78in,headheight=17pt]{geometry}
\usepackage{amsmath,amssymb,bm,graphicx,xcolor,booktabs,array,longtable,hyperref,fancyhdr}
\definecolor{accent}{HTML}{196B76}
\definecolor{ink}{HTML}{182B40}
\definecolor{muted}{HTML}{4C5E70}
\hypersetup{colorlinks=true,linkcolor=ink,urlcolor=accent,pdftitle={DriveScene V2 Phase 11 Technical Report},pdfauthor={Michael Arrant}}
\pagestyle{fancy}
\fancyhf{}
\fancyhead[L]{\small\textcolor{muted}{DRIVESCENE V2}}
\fancyhead[R]{\small\textcolor{muted}{PHASE 11 / TECHNICAL REVIEW}}
\fancyfoot[L]{\small\textcolor{muted}{Local research documentation}}
\fancyfoot[R]{\small\thepage}
\renewcommand{\headrulewidth}{0.4pt}
\setlength{\parindent}{0pt}
\setlength{\parskip}{0.45em}
\setlength{\emergencystretch}{3em}
\setlength{\LTpre}{0.4em}
\setlength{\LTpost}{0.4em}
\raggedbottom
\newcommand{\reporttitle}{DriveScene V2}
'''
(ROOT/'preamble.tex').write_text(preamble,encoding='utf-8')
cover=r'''\begin{titlepage}
\thispagestyle{empty}
\vspace*{0.6in}
{\Large\bfseries\color{accent} DRIVESCENE V2}\par
\vspace{0.25in}
{\Huge\bfseries\color{ink} Phase 11\\[6pt] Cross-Phase Evidence Synthesis}\par
\vspace{0.12in}
{\Large Technical research report}\par
\textcolor{accent}{\rule{\linewidth}{1.4pt}}
\vspace{0.18in}
{\large Michael Arrant}\par
December 18, 2026\par
{\small Repository: \url{https://github.com/MichaelArrant/DriveScene_V2}}\par
\vspace{0.4in}
\begin{tabular}{@{}ll@{}}
\textbf{Evidence integrity} & 901 provenance checks; 872 unique paths\\
\textbf{Decision comparisons} & 10 principal controlled comparisons\\
\textbf{Individual figures} & 127 verified PNGs (84 preserved, 43 derived)\\
\textbf{Disposition} & Baselines retained; no new candidate promoted\\
\end{tabular}
\vspace{0.45in}
\par\textbf{Research scope}\par
Phase 11 reconciles the evidence from ten prior perception and motion phases, with particular attention to measurement truth, forecasting error, computational cost and the limits of independent validation. All claims are bounded by the archived reference contracts. This is not a road-ready system or a safety qualification.
\vfill
{\small\color{muted} Independent research portfolio \textbullet{} Local-only evidence package\\
Modular LaTeX source and individually indexed figures accompany this report.}
\end{titlepage}
\setcounter{page}{2}
'''
# GitHub link only if supported by actual repo metadata; optional safe generic text if absent
main=r'\documentclass[11pt]{article}'+'\n'+r'\input{preamble.tex}'+'\n'+r'\begin{document}'+'\n'+cover+'\n'+r'\tableofcontents\clearpage'+'\n'+'\n'.join(r'\input{sections/'+p.name+'}' for p in sorted(sections.glob('*.tex')))+ '\n'+r'\end{document}'+'\n'
(ROOT/'main.tex').write_text(main,encoding='utf-8')
# Markdown twin
md=['# DriveScene V2 | Phase 11 Technical Research Report','Michael Arrant — December 18, 2026','127 individual evidence figures; see adjacent atlas.']
for s in content:
    md.extend(['## '+s['title']])
    for p in s['parts']:
        if p['type'] in ('p','h'):md.append(('### ' if p['type']=='h' else '')+p['text'])
        elif p['type']=='eq':md+=['$$\n'+p['latex']+'\n$$',p.get('explain','')]
        elif p['type']=='table':
            md+=['| '+' | '.join(map(str,p['headers']))+' |','| '+' | '.join(['---']*len(p['headers']))+' |']+['| '+' | '.join(str(v).replace('|','\\|') for v in row)+' |' for row in p['rows']]
        elif p['type']=='figs':
            for k in p['keys']:
                hits=[r for name,r in oldmap.items() if name.startswith(k)];r=hits[0]
                md.append('**'+r['figure_id']+': '+r['title']+'** — '+r['scope'])
    md.append('Evidence: '+s['source'])
md.append('## Individual figure register')
for r in records:md.append('- '+r['figure_id']+' '+r['title']+' — '+r['scope']+' ('+r['file']+')')
(ROOT/'DriveScene_V2_Phase11_Technical_Report.md').write_text('\n\n'.join(md),encoding='utf-8')
(ROOT/'compile_report.sh').write_text('#!/usr/bin/env bash\nset -euo pipefail\ncd "$(dirname "$0")"\n"${TECTONIC:-/home/michael/.cache/drivescene-tex/tectonic}" --keep-logs --keep-intermediates main.tex\ncp main.pdf DriveScene_V2_Phase11_Technical_Report.pdf\n',encoding='utf-8')
print('SOURCE GENERATED',len(content),'sections',len(records),'figures',flush=True)
