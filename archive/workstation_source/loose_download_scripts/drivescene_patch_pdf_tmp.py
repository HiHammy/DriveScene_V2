from pathlib import Path
p=Path('/home/michael/DriveScene-phase7/src/v2/export_phase7_approved_study_guide.py')
s=p.read_text();a=s.index('clips={}\n');b=s.index('fontdir=',a)
s=s[:a]+"clip_rows=json.loads((Q/'phase7_equations_vector.clips.json').read_text())\nclips={k:fitz.Rect(clip_rows[i]) for k,i in eqlookup.items()}\n"+s[b:]
p.write_text(s)
