from pathlib import Path
R=Path(__file__).resolve().parent
p=R/'main.tex'
s=p.read_text(encoding='utf-8')
if r'\setcounter{page}{2}' not in s:s=s.replace(r'\end{titlepage}',r'\end{titlepage}'+'\n'+r'\setcounter{page}{2}')
p.write_text(s,encoding='utf-8')
p=R/'build_phase11_report.py'
s=p.read_text(encoding='utf-8')
if r'\setcounter{page}{2}' not in s:s=s.replace(r'\end{titlepage}',r'\end{titlepage}'+'\n'+r'\setcounter{page}{2}')
p.write_text(s,encoding='utf-8')
