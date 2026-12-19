from pathlib import Path
import re
p=Path('/home/michael/DriveScene-phase7/src/v2/export_phase7_chat_review.py')
s=p.read_text()
s=re.sub(r'\\(mathbf|mathbb|mathcal)\s+([A-Za-z])',lambda m:'\\'+m[1]+'{'+m[2]+'}',s)
s=s.replace("if k=='7.6':\n  ax.text(.5,.5,'$'+e+'$',ha='center',va='center',fontsize=20)\n else:ax.text(.5,.5,'$'+e+'$',ha='center',va='center',fontsize=18)",'''if k in ('7.2','7.6'):
  f.set_size_inches(9,2.2 if k=='7.2' else 3.6)
  ax.set_xlim(0,1);ax.set_ylim(0,1)
  ax.text(.26,.5,r'$\\\\mathbf{p}(t)=$' if k=='7.2' else r'$\\\\hat{\\\\mathbf{T}}=$',ha='right',va='center',fontsize=22)
  n=2 if k=='7.2' else 6
  yy=np.linspace(.81,.19,n)
  for i,y in enumerate(yy):
   if n==2:ax.text(.5,y,r'$x(t)$' if i==0 else r'$y(t)$',ha='center',va='center',fontsize=20)
   else:
    ax.text(.43,y,rf'$\\\\hat x_{{{i+1}}}$',ha='center',va='center',fontsize=20)
    ax.text(.57,y,rf'$\\\\hat y_{{{i+1}}}$',ha='center',va='center',fontsize=20)
  ax.plot([.34,.31,.31,.34],[.92,.92,.08,.08],color=dark,lw=1.7);ax.plot([.66,.69,.69,.66],[.92,.92,.08,.08],color=dark,lw=1.7)
  ax.text(.73,.5,r'$\\\\in\\\\mathbb{R}^{2}$' if n==2 else r'$\\\\in\\\\mathbb{R}^{6\\\\times2}$',va='center',fontsize=20)
 else:ax.text(.5,.5,'$'+e+'$',ha='center',va='center',fontsize=18)''')
# Escape only inserted python literal slashes: replace double backslashes in raw string segments (outside original source)
s=s.replace("r'$\\\\\\\\","r'$\\\\").replace("rf'$\\\\\\\\","rf'$\\\\").replace(r'\\mathbf',r'\mathbf').replace(r'\\mathbb',r'\mathbb').replace(r'\\hat',r'\hat').replace(r'\\in',r'\in').replace(r'\\times',r'\times')
# safer direct fix inserted lines use a single slash in raw strings
s=s.replace(r'\\mathbf',r'\mathbf').replace(r'\\mathbb',r'\mathbb').replace(r'\\hat',r'\hat').replace(r'\\in',r'\in').replace(r'\\times',r'\times')
p.write_text(s)
