from pathlib import Path
p=Path(__file__).with_name('failure_review.py');s=p.read_text()
s=s.replace("q['reference_ids']==r['reference_key']];assert len(m)==1,(r,m)","q['reference_ids']==r['reference_key'] and q['variant']==r['observation'].rsplit('(',1)[1][:-1]];assert len(m)==1,(r,m)")
p.write_text(s)
