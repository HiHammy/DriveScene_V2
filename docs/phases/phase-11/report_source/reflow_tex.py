from pathlib import Path
R=Path(__file__).resolve().parent
for p in (R/'sections').glob('*.tex'):
    s=p.read_text(encoding='utf-8')
    # Break file-name tokens at underscores, periods and path separators. Do not change graphic paths.
    lines=[]
    for line in s.splitlines():
        if r'\includegraphics' not in line and not line.startswith('\\'):
            line=line.replace(r'\_',r'\_\allowbreak{}')
            line=line.replace('.csv','.csv\\allowbreak{}').replace('.json','.json\\allowbreak{}').replace('.md','.md\\allowbreak{}').replace('.tex','.tex\\allowbreak{}')
            line=line.replace('/','/\\allowbreak{}')
        if 'Evidence: ' in line or 'Source: ' in line:
            line=line.replace(r'\_',r'\_\allowbreak{}')
        lines.append(line)
    p.write_text('\n'.join(lines)+'\n',encoding='utf-8')
# Generator parity: escape underscores and slashes in regular text only.
p=R/'build_phase11_report.py';s=p.read_text(encoding='utf-8')
s=s.replace("'_':r'\\_'","'_':r'\\_\\allowbreak{}','/':r'/\\allowbreak{}'")
p.write_text(s,encoding='utf-8')
print('reflowed all text')
