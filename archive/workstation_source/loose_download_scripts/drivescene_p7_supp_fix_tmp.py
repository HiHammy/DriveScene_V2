from pathlib import Path
import shutil
R=Path('/home/michael/DriveScene-phase7'); p=R/'src/v2/finalize_phase7_chat_review.py'
t=p.read_text().replace(r'\frac1T',r'\frac{1}{T}').replace(r'\frac12',r'\frac{1}{2}')
p.write_text(t)
shutil.copy2('/mnt/c/Users/Michael/Downloads/DriveScene_Phase7_Review_Graphics/equations/equations.tex',R/'results/v2/phase7_chat_review_20261216/equations/equations.tex')
