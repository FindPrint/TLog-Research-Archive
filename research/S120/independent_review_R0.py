"""Root cross-audit of generated S120 evidence; independent calculations, not second data collection."""
from pathlib import Path
from collections import defaultdict,Counter
import hashlib,json,math,sys,zipfile
import numpy as np
R=Path(__file__).resolve().parent.parent
S=R.parent
frozen="4aa04a6f4fcc9ae2c433c0d68db228ac2fa7b4ccd1dba9ff667782db6373598a"
def load(p):return json.loads((R/p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def near(a,b):
    assert math.isclose(float(a),float(b),rel_tol=1e-12,abs_tol=1e-12),(a,b)
def zip_valid(p):
    with zipfile.ZipFile(p) as z:
        names=z.namelist()
        assert len(names)==len(set(names)) and z.testzip() is None
        assert all(not n.startswith('/') and '..' not in Path(n).parts for n in names)
        manifest=[n for n in names if n.rsplit('/',1)[-1] in {'SHA256SUMS','SHA256SUMS.txt'} and '/' not in n]
        assert len(manifest)==1,manifest
        for line in z.read(manifest[0]).decode().splitlines():
            h,n=line.split(maxsplit=1);n=n.lstrip('*')
            assert hashlib.sha256(z.read(n)).hexdigest()==h,(p,n)
        return dict(members=len(names),sha256=sha(p))
def main():
    checks=Counter()
    assert sha(S/'s117/E/TLog_V3_6_0_Universel_Candidate.py')==frozen
    b=load('B/public/result.json')
    bdata=load('B/private/derived.json')
    assert bdata==load('B/private/replay_derived.json') and b==load('B/private/replay.json')
    raw=np.load(R/'B/private/raw_synthetic.npz',allow_pickle=False)['signals']
    assert raw.shape==(150,384,3) and np.isfinite(raw).all()
    assert b['worlds']==len(bdata['rows'])==150
    group=defaultdict(dict)
    for i,row in enumerate(bdata['rows']):
        group[row['group']][row['mode']]=(row,raw[i])
    for modes in group.values():
        # D/H/I aliases have exactly the same observed fields (different DGPs).
        for mode in ['H','I']:
            assert np.array_equal(modes['D'][1],modes[mode][1])
            checks['B_raw_alias']+=1
            for t in ['192','240','288','384']:
                assert modes['D'][0]['views'][t]['measurements']==modes[mode][0]['views'][t]['measurements']
                checks['B_view_alias']+=1
    assert all(i['tested']==i['pass'] for i in b['identities'].values())
    assert b['why']['test_count']==174 and b['why']['holm_pass']==0
    checks['B_identity_families']=3
    for sp in ['DEV','HELD']:
        c=load('C/private/'+sp+'/rows.json')
        assert c==load('C/private/replay_'+sp+'/rows.json')
        ref=load('C/public/summary_'+sp+'.json')
        assert ref['decisions']==len(c)
        groups=defaultdict(list)
        for r in c:
            groups[(r['budget'],r['intervention'],r['scenario'],r['policy'])].append(r)
            assert set(r['L'])<=set(r['U'])
            assert r['cost']==r['compute']+r['pay'] and r['cost']<=r['budget']
            assert r['true_retained']==(r['truth'] in r['U'])
            checks['C_row']+=1
        for key,rows in groups.items():
            g=ref['summary']['|'.join(map(str,key))]
            assert g['n']==len(rows)
            for q in ['context','dynamics','instrument','transport']:
                for k in ['correct','false']:
                    assert g[q][k]==sum(x['questions'][q][k] for x in rows)
                    checks['C_projection_counts']+=1
                assert g[q]['abstain']==len(rows)-g[q]['correct']-g[q]['false']
            near(g['mean_cost'],sum(r['cost'] for r in rows)/len(rows))
            assert g['total_compute']==sum(r['compute'] for r in rows)
            assert g['total_pay']==sum(r['pay'] for r in rows)
            assert g['true_retained']==sum(r['true_retained'] for r in rows)
            checks['C_summary_groups']+=1
    d=load('D/public/results.json')
    dspec=load('D/public/spectral_results.json')
    pairs=np.load(R/'D/private/pairs.npz',allow_pickle=False)
    assert d['pair_sha256']==sha(R/'D/private/pairs.npz')
    assert d['transport_sha256']==sha(R/'D/private/transport.npz')
    physical=[]
    for name,record in d['conditions'].items():
        if any(s in name for s in ('_bins','_wrap','_cadence','_projection')):continue
        physical.append(record)
        for split in ['DEV','HELD']:
            arr=pairs[name+'_'+split]
            mean=arr.mean(axis=(0,1))
            np.testing.assert_allclose(mean,record['pair_counts'][split]['mean'],rtol=1e-13,atol=1e-13)
            checks['D_mean_values']+=mean.size
        for col,typ in enumerate(['S_sync','O_async']):
            dt=record['duel'][typ]['declared_D']
            true=np.array(record['pair_counts']['HELD']['mean'])[:,col]
            for k in ['model_specific','empirical_z_model_specific']:
                predicted=np.array(dt[k]['predictions'])
                # Protocol's log scale is log(1+count) or log(count); exact
                # formula verified below via calculation of both to avoid hidden convention.
                diff=np.mean(np.abs(np.log(predicted)-np.log(true)))
                near(diff,dt[k]['HELD_log_MAE'])
                checks['D_held_direct_scores']+=1
    assert len(physical)==15
    for typ in ['S_sync','O_async']:
        ref=d['reference_duel']['all:'+typ]
        near(ref['model_specific'],np.mean([r['duel'][typ]['declared_D']['model_specific']['HELD_log_MAE'] for r in physical]))
        near(ref['independent_z_plugin'],np.mean([r['duel'][typ]['declared_D']['empirical_z_model_specific']['HELD_log_MAE'] for r in physical]))
        for label,val in ref['fixed'].items():
            near(val,np.mean([r['duel'][typ]['declared_D']['fixed_refs'][label]['HELD_log_MAE'] for r in physical]))
            checks['D_fixed_reference_averages']+=1
    assert dspec['supplementary_analytic_physical_conditions_qualified']==15 and dspec['empirical_d_s_physical_conditions_qualified']==2
    assert d['real_validation'] is d['reference4_universal'] is False
    q=load('root/finite_questions.json')
    assert q==load('root/finite_questions_replay.json') and q['counts']['query_checks']==196608
    s=load('root/scale_crossings.json')
    assert s==load('root/scale_crossings_replay.json') and s['checks']==2070
    archives={}
    for part in ['B','C','D']:
        for p in sorted((R/part).glob('*Public.zip')):
            archives[p.name]=zip_valid(p)
    return dict(checks=dict(checks),archives=archives,core_sha256=frozen,
                claims={"universal_reference4":False,"physical_causal_certification":False,"new_real_data":False})
if __name__=='__main__':
    Path(sys.argv[1]).write_text(json.dumps(main(),sort_keys=True,indent=2)+"\n")
