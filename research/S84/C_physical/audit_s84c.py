"""Independent arithmetic audit of published S84-C outputs, using source retrieval and frozen JSON."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'): os.environ[k]='1'
import argparse, collections, hashlib, io, json, pathlib, zipfile
import numpy as np
from scipy.stats import bootstrap

P=pathlib.Path(__file__).resolve().parent
def sha(x): return hashlib.sha256(x).hexdigest()
def load(p):return json.loads(pathlib.Path(p).read_text())
def av(x):return float(np.mean(x))
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--source',default=str(P/'source/airfoil.zip')); ap.add_argument('--out',default=str(P/'audit.json'))
    args=ap.parse_args()
    ncheck=0
    def check(x):
        nonlocal ncheck
        assert bool(x),f'assertion {ncheck+1}'
        ncheck+=1
    def close(x,y,atol=1e-10):check(np.allclose(x,y,atol=atol,rtol=0))
    protocol=load(P/'protocol.json');dev=load(P/'dev/dev_summary.json');fr=load(P/'dev/frozen.json');res=load(P/'held/results.json')
    for l in (P/'PRE_HELD.sha256').read_text().splitlines():
        a,b=l.split('  ',1);check(sha((P/b).read_bytes())==a)
    src=pathlib.Path(args.source).read_bytes();check(sha(src)==protocol['source_archive_sha256'])
    with zipfile.ZipFile(io.BytesIO(src)) as z:
        check(z.testzip() is None); data=z.read('airfoil_self_noise.dat')
    check(sha(data)==protocol['source_data_sha256'])
    # Independent parsing (entire data now allowed after GO).
    a=np.loadtxt(io.BytesIO(data));check(a.shape==(1503,6))
    keys=[f'{r[1]:.1f}|{r[2]:.4f}|{r[3]:.1f}' for r in a]
    key_arr=np.array(keys)
    groups={g:np.flatnonzero(key_arr==g) for g in sorted(set(keys))}
    check(len(groups)==106)
    c_by={g:a[ix[0],2] for g,ix in groups.items()}
    small_train_elig=[g for g,ix in groups.items()if a[ix[0],1]!=0 and c_by[g] not in (.0508,.3048)]
    small_held=set(sorted(small_train_elig,key=lambda g:hashlib.sha256(('S84C-8413|'+g).encode()).digest())[:len(small_train_elig)//4])
    partition={g:'HELD_CHORD' if c_by[g] in (.0508,.3048) else 'HELD_SETTING' if g in small_held else 'DEV' for g in groups}
    check(partition==dev['group_split']);check(dev['held_labels_parsed']==0)
    for mode in ('DEV','HELD_SETTING','HELD_CHORD'):
        gg=[g for g in groups if partition[g]==mode]
        check(len(gg)==res['partition'][mode]['n_groups']);check(sum(len(groups[g]) for g in gg)==res['partition'][mode]['n_rows'])
    f,theta,c,u,d,y=a.T
    # Basis transformation is invertible: no new observable is created.
    raw=np.column_stack((np.log(f/1000),theta,np.log(c/.1016),np.log(u/39.6),np.log(d/.01)))
    eye=np.eye(5,dtype=int)
    maps={'raw':eye.copy()}
    M=eye.copy();M[0]=[1,0,1,-1,0];M[4]=[0,0,-1,0,1];maps['st_chord']=M
    M=eye.copy();M[0]=[1,0,0,-1,1];M[4]=[0,0,-1,0,1];maps['st_delta']=M
    M=eye.copy();M[0]=[1,0,0,1,1];M[4]=[0,0,-1,0,1];maps['placebo']=M
    algebra={};errors={};cells={}
    for rep,M in maps.items():
        check(round(np.linalg.det(M))==1)
        recovered=(raw@M.T)@np.linalg.inv(M).T;close(raw,recovered,1e-13)
        algebra[rep]={'determinant':int(round(np.linalg.det(M))),'max_recovery_error':float(np.max(abs(raw-recovered)))}
        transformed=raw@M.T
        for family in ('ridge_poly2','extratrees'):
            name=family+'|'+rep;frozen=fr['fitted'][name]
            if family=='ridge_poly2':
                coef=np.array(frozen['coef']);p=np.array(frozen['powers'])
                Z=(transformed-np.asarray(frozen['mean']))/np.asarray(frozen['scale'])
                preds=[]
                for r in Z:
                    phi=[np.prod([x**n for x,n in zip(r,power)]) for power in p]
                    preds.append(float(np.dot(phi,coef)+frozen['intercept']))
                preds=np.asarray(preds)
            else:
                def each(r):
                    r=r.astype(np.float32);out=0.
                    for tr in frozen['trees']:
                        i=0
                        while tr['left'][i]!=tr['right'][i]:
                            i=tr['left'][i] if float(r[tr['feat'][i]])<=tr['th'][i] else tr['right'][i]
                        out+=tr['val'][i]
                    return out/len(frozen['trees'])
                preds=np.asarray([each(r) for r in transformed])
            for mode in ('DEV','HELD_SETTING','HELD_CHORD'):
                gg=[g for g in groups if partition[g]==mode];err={g:float(np.abs(preds[groups[g]]-y[groups[g]]).mean()) for g in gg}
                mean=av(list(err.values()))
                if mode=='DEV':
                    close(mean,dev['training_scores'][name]['equal_setting_MAE'])
                else:
                    r=res['held_scores'][mode][name]
                    check(err.keys()==r['MAE_group'].keys());close(mean,r['MAE_equal_group'])
                    for g,val in err.items():close(val,r['MAE_group'][g])
                    if mode=='HELD_CHORD':
                        cells[name]={str(size):{'groups':int(sum(c_by[g]==size for g in gg)),
                            'MAE_dB':av([err[g] for g in gg if c_by[g]==size])}for size in (.0508,.3048)}
                    outside=np.any((transformed<np.asarray(frozen['xmin'])-1e-12)|(transformed>np.asarray(frozen['xmax'])+1e-12),axis=1)
                    check(sum(outside[groups[g]].sum() for g in gg)==r['marginal_outside_rows'])
                    check(sum(outside[groups[g]].any() for g in gg)==r['marginal_outside_groups'])
    pvals=[];gate_count=0
    for k,g in enumerate(res['primary']):
        group=[x for x in groups if partition[x]==g['partition']]
        aa=res['held_scores'][g['partition']][g['model']+'|'+g['reference']]['MAE_group']
        bb=res['held_scores'][g['partition']][g['model']+'|'+g['candidate']]['MAE_group']
        paired=np.asarray([aa[x]-bb[x] for x in group]);close(paired.mean(),g['MAE_gain_dB'])
        check(int(np.count_nonzero(paired>0))==g['groups_improved']);check(len(group)==g['n_groups'])
        rng=np.random.default_rng(8414+k)
        draws=rng.integers(len(group),size=(20000,len(group)))
        lo,hi=np.percentile(paired[draws].mean(axis=-1),[2.5,97.5]);close([lo,hi],g['CI95_percentile'])
        signs=2*rng.integers(2,size=(50000,len(group)))-1
        p=(1+np.count_nonzero(signs.dot(paired)/len(group)>=paired.mean()-1e-14))/50001
        close(p,g['p_signflip']);pvals.append(float(p))
    running=0.
    for rank,idx in enumerate(sorted(range(len(pvals)),key=pvals.__getitem__)):
        g=res['primary'][idx];running=max(running,min(1.,(len(pvals)-rank)*pvals[idx]))
        close(running,g['p_Holm'])
        gate=bool(g['MAE_gain_dB']>=.25 and min(g['CI95_percentile'])>0 and running<=.05)
        check(gate==g['gate_pass']);gate_count+=gate
    check(gate_count==res['gates_pass'])
    # Matched scale pairs via independent dictionary of actual source orientations.
    known={(r[0],r[3]):r[5] for r in a if r[1]==0 and r[2]==.1016}
    pairs=collections.defaultdict(list)
    for i,r in enumerate(a):
        if r[1]==0 and r[2] not in (0.1016,) and (r[0],r[3]) in known:
            pairs[partition[keys[i]]].append((r[2]/.1016,r[5]-known[(r[0],r[3])],r[3],r[2]))
    check(len(pairs['DEV'])==133);check(len(pairs['HELD_CHORD'])==res['scale_contrasts_held']['pair_count']==103)
    for method in ('zero','log','linear_ratio','free_shape'):
        m=fr['scaling'][method]
        group_errors=collections.defaultdict(list)
        for b,v,s,c0 in pairs['HELD_CHORD']:
            shape=np.log(b) if m['p']==0 else (b**m['p']-1)/m['p']
            group_errors[(s,c0)].append(abs(v-m['beta_dB']*shape))
        cells_r=res['scale_contrasts_held']['models'][method]['cells']
        check(len(group_errors)==len(cells_r)==8)
        for r in cells_r:
            ee=group_errors[(r['speed'],r['chord'])]
            check(len(ee)==r['n']);close(av(ee),r['MAE_dB'])
        close(av([av(v) for v in group_errors.values()]),res['scale_contrasts_held']['models'][method]['MAE_equal_setting'])
    # Cross-check qualification counts against physical spectral support; all records retained.
    for mode,obj in [('DEV',dev['metrology']),*res['metrology'].items()]:
        for g,r in obj['groups'].items():
            ix=groups[g];check(partition[g]==mode);check(r['n']==len(ix)<20)
            check(r['band_min_Hz']==min(f[ix]) and r['band_max_Hz']==max(f[ix]))
            check(r['bands_axis_is_time']==False)
            for alg in ('native','f3'):
                check(r['engine'][alg]['raw_status']=='REFUSED_PREFLIGHT')
                check(r['engine'][alg]['field_count']==29)
            check(r['detrend_status']=='AVAILABLE_TRANSFORM');check(r['detrend_battery_status']=='PARTIAL_OR_REFUSED_REPRESENTATION')
        check(obj['counts']['native|REFUSED_PREFLIGHT']==len(obj['groups']))
        check(obj['counts']['f3|REFUSED_PREFLIGHT']==len(obj['groups']))
    check(res['flow_calibration']['D_dyn'] is None and res['flow_calibration']['dc'] is None)
    check(res['flow_contract_test']['status']=='REFUSED_TRUTHFUL_NON_COUPLING_CONTRACT')
    out={'assertions':ncheck,'status':'PASS','audit_scope':'independent parsing, frozen predictions, group weighting, comparison statistics, scale held arithmetic, support; not a new held experiment','invertibility':algebra,
         'held_chord_subgroup_descriptive_posthoc':cells,'held_gate_count':gate_count,'source_sha256':sha(src)}
    pathlib.Path(args.out).write_text(json.dumps(out,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
    print('audit',ncheck)
if __name__=='__main__':main()
