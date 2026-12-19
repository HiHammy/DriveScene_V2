"""Read-only numerical reconciliation and bounded research disposition.
No thresholds modified, no new fitting; comparison gates are diagnostic transfer checks.
"""
from phase9_D_transfer import *
import math
def review(out):
    report={}
    for split,n in [('development',40),('holdout',80)]:
        D=BASE/'9D'/split;E=BASE/'9E'/split;F=BASE/'9F'/split
        assert read(D/'predictions/progress.json')['frames']==n*40
        sh=0
        for ep in sorted(p for p in (D/'predictions').iterdir() if p.is_dir()):
            for f,h in read(ep/'manifest.json').items():assert sha(ep/f)==h;sh+=1
        assert len(list((DATA/split).iterdir()))==n
        ds=read(D/'evaluation/summary.json')['variants'];drows=rows(D/'evaluation/per_episode.csv')
        es=read(E/'evaluation/summary.json')['methods'];erows=rows(E/'evaluation/scored.csv')
        fs=read(F/'summary.json')['methods'];frows=rows(F/'coverage_risk.csv');geo=rows(F/'future_geometry.csv')
        assert len(geo)==6*len(frows)
        for name,v in ds.items():
            rr=[r for r in drows if r['variant']==name];assert len(rr)==n
            for k in ('gt','pred','tp','fp','fn','id_switches','fragments','idtp','idfp','idfn'):
                assert sum(int(r[k]) for r in rr)==v[k],(name,k)
        for name,v in es.items():
            rr=[r for r in erows if r['method']==name];assert len(rr)==v['n'];assert sum(int(r['future_supported']) for r in rr)==v['future_n']
            for k in ('ade','fde','velocity_error','displacement_ade','oracle_anchor_ade','oracle_velocity_ade'):
                a=[float(r[k]) for r in rr if r[k] != '']
                if a:assert math.isclose(float(np.mean(a)),v[k],rel_tol=1e-8,abs_tol=1e-8),(name,k)
        for name,v in fs.items():
            rr=[r for r in frows if r['uncertainty_method']==name];assert len(rr)==v['n']
            assert math.isclose(np.mean([int(r['joint_covered']) for r in rr]),v['joint_coverage'],abs_tol=1e-12)
            assert math.isclose(np.mean([float(r['mean_area_m2']) for r in rr]),v['area_m2'],rel_tol=1e-9)
        da=ds['ds_track_a'];cl=ds['classical_raw'];h=es['hgb'];zero=es['zero'];kf=es['cv_kf']
        cond=fs['conditioned_propagated_ellipse'];fixed=fs['fixed_propagated_ellipse']
        fr=[r for r in frows if r['uncertainty_method']=='conditioned_propagated_ellipse']
        groups=collections.defaultdict(list)
        for r in fr:groups[r['group']].append(int(r['joint_covered']))
        support=[float(np.mean(v)) for v in groups.values() if len(v)>=100]
        report[split]=dict(episodes=n,frames=n*40,tracking_artifact_hashes_verified=sh,tracking_checks=dict(idf1_vs_classic=da['idf1']>=cl['idf1'],mota_within_002=da['mota']>=cl['mota']-.02,id_switch_no_increase=da['id_switches']<=cl['id_switches']),motion_checks=dict(velocity_5pct_vs_zero=h['velocity_error']<=.95*zero['velocity_error'],velocity_vs_kf=h['velocity_error']<=kf['velocity_error'],displacement_ade_vs_zero=h['displacement_ade']<=zero['displacement_ade'],absolute_ade_vs_zero=h['ade']<=zero['ade']),uncertainty_checks=dict(coverage_088=cond['joint_coverage']>=.88,area_ratio_090=cond['area_m2']<=.9*fixed['area_m2'],supported_subgroups_ge_080=bool(support) and min(support)>=.8,minimum_supported_group_coverage=min(support) if support else None),risk_checks=dict(unique_positive_actors=cond['unique_positive_actors'],positive_support_ge30=cond['unique_positive_actors']>=30),scope='Reference comparison only; no promotion from a previously exposed simulator cohort.')
    dump(out/'numerical_qa.json',dict(status='PASS_RECONCILIATION',checks=report,limits='Does not establish performance acceptance. No fresh holdout for 9C-B; Phase 9D-G fixed transfer only, missing histories or labels excluded and counted, correlated windows. Neither risk proxy nor simulation establishes safe vehicle behavior.'))
    print('9H numerical reconciliation PASS',flush=True)
if __name__=='__main__':review(BASE/'9H')
