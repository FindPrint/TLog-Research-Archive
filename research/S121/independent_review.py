"""Publication cross-audit of publicly reportable summaries, no real trajectory payloads read."""
from pathlib import Path
import zipfile,hashlib,json,math,sys
from collections import Counter
from scipy.stats import chi2
R=Path(__file__).resolve().parent.parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads((R/p).read_text())
def near(a,b):assert math.isclose(float(a),float(b),rel_tol=1e-12,abs_tol=1e-12),(a,b)
def archive(p):
    with zipfile.ZipFile(p) as z:
        names=z.namelist();assert len(names)==len(set(names)) and z.testzip() is None
        assert all(not n.startswith('/') and '..' not in Path(n).parts for n in names)
        manifests=[n for n in names if "/" not in n and n in {"SHA256SUMS","SHA256SUMS.txt","ARCHIVE_SHA256SUMS"}]
        assert len(manifests)==1
        for line in z.read(manifests[0]).decode().splitlines():
            h,n=line.split(maxsplit=1);n=n.lstrip('*')
            assert hashlib.sha256(z.read(n)).hexdigest()==h,(p,n)
        return dict(sha256=sha(p),members=len(names))
def main():
    frozen='b965636e249a198dde78e9c6182f468d920836d666207fdd7279ecf3dda13732'
    assert sha(R.parent/'s120/A/TLog_V3_6_1_Universel_Candidate.py')==frozen
    cnt=Counter()
    mark=read('root/markov_results.json');orient=read('root/orientation_results.json')
    assert mark==read('root/markov_results_replay.json')
    assert orient==read('root/orientation_results_replay.json')
    assert mark['counts']['return_reverse_exact']==6480 and orient['counts']['return_diagonal_equal']==1360
    reviewer=read('root/review/results.json');assert reviewer==read('root/review/results_replay.json')
    assert reviewer['assertions']==109033
    # Public aggregate relabeling and metric replay from the source-specific real report.
    d=read('D/public/droplet_R1_results.json')
    macro={m:[] for m in ['Gaussian','empirical_prefix']}
    for row in d['rows']:
        if row['split']!='HELD':continue
        assert row['diameter_um']<=row['diameter_limit_um'] and row['last_frame']>row['cutoff_frame']>=row['first_frame']
        droplet={m:[] for m in macro}
        for l,lag in row['lags'].items():
            p=lag['first']['return_endpoint_rate'];q=lag['second']['return_endpoint_rate']
            msd=lag['first']['MSD_um2']
            for radius,v in p.items():
                for mode,pred in [('Gaussian',chi2.cdf(3*float(radius)**2/msd,df=3)),('empirical_prefix',v)]:
                    near(pred,lag['predicted_return'][mode][radius])
                    e=abs(pred-q[radius]);near(e,lag['absolute_error'][mode][radius])
                    droplet[mode].append(e);cnt['D_aggregate_prediction_checks']+=2
            for half in ['first','second']:
                t=lag[half];assert t['pairs']>=100
                near(sum(t['component_MSD_um2']),t['MSD_um2'])
                near(t['centered_MSD_um2']+sum(x*x for x in t['mean_displacement_um']),t['MSD_um2'])
                cnt['D_aggregate_msd_checks']+=2
        for mode,v in droplet.items():
            val=sum(v)/len(v);macro[mode].append(val)
            near(val,d['summary']['per_held_droplet_MAE'][row['file']][mode]);cnt['D_macro_checks']+=1
    assert all(len(v)==4 for v in macro.values())
    for mode,v in macro.items():near(sum(v)/len(v),d['summary']['macro_MAE'][mode]);cnt['D_macro_checks']+=1
    # All public payloads must pass CRC + their own recorded manifests.
    ar={}
    for part in ('A','B','C','D'):
        for p in sorted((R/part).glob('*Public.zip')):ar[p.name]=archive(p)
    return dict(frozen_core_sha256=frozen,checks=dict(cnt),cross_review_assertions=reviewer['assertions'],
                archive_checks=ar,observed_real_macro_MAE={m:sum(v)/len(v) for m,v in macro.items()},
                claim_universal_ref4=False,real_external_independent_laboratory=False,scope="public aggregate arithmetic and archive integrity, no re-reading real trajectory or new independent data")
if __name__=='__main__':Path(sys.argv[1]).write_text(json.dumps(main(),indent=2,sort_keys=True)+"\n")
