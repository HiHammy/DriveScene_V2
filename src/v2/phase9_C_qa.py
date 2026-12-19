"""Independent integrity QA for 9C measured outputs, not performance acceptance."""
import argparse,csv,hashlib,json
from pathlib import Path
import numpy as np, cv2
from phase9_C_score import ray_box, DATA,OUT,ROOT,sha,dump,rows
from phase9_carla_geometry import ds_ego_from_optical
def main():
    p=argparse.ArgumentParser();p.add_argument('split',choices=['development','holdout']);p.add_argument('--smoke',action='store_true');a=p.parse_args()
    assert not(a.smoke and a.split=='holdout')
    work=OUT/('development_smoke' if a.smoke else a.split);pred=work/'predictions';ev=work/'evaluation'
    lo,hi,hit=ray_box(np.array([-5.,0.,0.]),np.array([[1.,0.,0.],[1.,1.,0.],[-1.,0.,0.]]),np.ones(3))
    assert hit.tolist()==[True,False,False] and np.allclose([lo[0],hi[0]],[4,6])
    rr=rows(ev/'per_frame.csv');summary=json.loads((ev/'summary.json').read_text())
    expected=20 if a.smoke else (1600 if a.split=='development' else 3200)
    assert len(rr)==expected and len({(r['episode'],r['frame']) for r in rr})==expected
    assert len(list(pred.glob('*/*.npz')))==expected
    assert len(list((ev/'grids').glob('*/*.npz')))==expected
    assert len(rows(ev/'depth_ranges.csv'))==expected*5
    assert summary['overall']['frames']==expected
    checks=0;images=0;manifest=[]
    for r in rr:
        e,f=r['episode'],r['frame']
        with np.load(pred/e/(f+'.npz'),allow_pickle=False) as pz,np.load(ev/'grids'/e/(f+'.npz'),allow_pickle=False) as rz:
            st=pz['state'];rf=rz['reference_ground'];ro=rz['reference_visible_actor_surface'];ru=rz['reference_unknown']
            assert not (rf&ro).any() and np.array_equal(ru,~(rf|ro))
            assert np.isin(st,[0,1,2]).all()
            pf=st==1;po=st==2
            for k,val in dict(ground_ref=rf.sum(),surface_ref=ro.sum(),free_tp=(pf&rf).sum(),false_free_surface=(pf&ro).sum(),occ_tp=(po&ro).sum(),false_occ_ground=(po&rf).sum(),pred_free=pf.sum(),pred_occ=po.sum(),pred_free_unknown=(pf&ru).sum(),pred_occ_unknown=(po&ru).sum()).items():assert int(r[k])==val,(e,f,k)
            assert np.isfinite(pz['depth_stride4']).all()
            assert np.isin(pz['semantic'],[0,1,2,3]).all()
            assert not (pz['conflict'] & (st!=0)).any()
        checks+=1
    for path in sorted((ev/'reviews').glob('*/*.png')):
        im=cv2.imread(str(path));assert im is not None and im.shape==(408,1223,3),path
        images+=1
    assert images==(20 if a.smoke else expected//8)
    for path in sorted(work.rglob('*')):
        if path.is_file() and path.name not in ('qa.json','sha256_manifest.csv'):
            manifest.append((path.relative_to(work).as_posix(),path.stat().st_size,sha(path)))
    with (work/'sha256_manifest.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['relative_path','bytes','sha256']);w.writerows(manifest)
    dump(work/'qa.json',dict(status='PASS',scope='Integrity QA, not performance promotion; all grid counts independently recomputed; sampled ray test; overlays decoded; stored evidence hashes',frames=checks,review_images=images,files_hashed=len(manifest),bytes=sum(x[1] for x in manifest)))
    print((work/'qa.json').read_text())
if __name__=='__main__':main()
