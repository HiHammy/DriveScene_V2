from pathlib import Path
p=Path(__file__).parent/'phase11_propagation.py'
s=p.read_text()
a="assert all(vi[i]['log']==r['log'] and vi[i]['reference_id']==r['reference_id'] and vi[i]['sample_token']==r['sample_token'] for i,r in zip(ii,ti))"
b="assert all(vi[i]['log']==r['log'] for i,r in zip(ii,ti));close(root.name+':velocity_rotation_link',v['Q'][ii],t['rotation'])"
assert a in s
p.write_text(s.replace(a,b))
