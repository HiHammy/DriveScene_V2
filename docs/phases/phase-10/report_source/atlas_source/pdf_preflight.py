from pathlib import Path
import importlib.util, shutil, sys
print(sys.executable, {p:importlib.util.find_spec(p) is not None for p in ['reportlab','pypdf','pdfplumber','fitz','matplotlib','PIL','pandas']},flush=True)
print({p:shutil.which(p) for p in ['pdflatex','lualatex','pdftoppm','pdfinfo','pdftotext','gs','wkhtmltopdf','tectonic']},flush=True)
r=Path('/home/michael/DriveScene-phase10/docs/V2')
for i in range(1,10):
    p=r/f'phase{i}_project_log.md'; print('\n---',p.name);print('\n'.join(p.read_text(errors='replace').splitlines()[:10]))
for n in ('phase9_to_12_closeout_checklist.md','phase12_text_first_documentation_requirements.md','user_requirements_and_continuity.md'):
    p=r/n; print('\n---',n);print('\n'.join(p.read_text(errors='replace').splitlines()[:35]))
