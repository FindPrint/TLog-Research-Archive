"""Independent audit of archived A. Does not import the runner or monolith."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import json,hashlib,pathlib,sys
import numpy as np
from scipy.special import expit
from scipy.stats import norm
P=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else '.')
load=lambda n:json.loads((P/n).read_text())
sha=lambda n:hashlib.sha256((P/n).read_bytes()).hexdigest()
prot=load('protocol.json');fit=load('fit.json');ref=load('REF.json')
held=load('HELD.json');pp=load('predictions.json');result=load('results.json')
assert len(held)==288 and len(pp)==len(held)
checks=0
fields=["Higuchi","Katz","Petrosian","Sevcik","BoxCounting","DFA_Dim","PermutationEntropy","CorrelationD2","InformationD1","TwoNN","VisibilityGraph","FisherInfo","LevinaBickel","PCAIntrinsic95","LocalPCA","GraphDimension","MFA_Dim","LZ76_Witness","SpectralBeta","SpectralR2","SpectralDimension","SpectralDimensionBruteInfo","SpectralRegime","Hurst","HurstRS_Raw","SampleEn","MaxLyapunov","MultifractalDeltaAlpha","SingularityFmax"]
H8=dict(C2=fields[:7],C3=fields[7:12],C5=fields[12:18],C6=fields[18:])
for k,n in [('protocol','protocol.json'),('script','s79a.py'),('REF','REF.json'),('DEV','DEV.json'),('CAL','CAL.json')]:
 assert sha(n)==fit[k+'_sha'];checks+=1
rng_check=[];max_raw=0.;max_rep=0.;max_prob=0.;max_utility=0.;near_ties=0;factorial_equal=0;negative_util=0
def field(k,b):
    v=b[k]
    if k=='SpectralRegime':return [1 if v=='powerlaw_fbm' else 0,1 if v=='nonqualified_spectrum' else 0,1 if v not in ('powerlaw_fbm','nonqualified_spectrum') else 0]
    return [v,0 if isinstance(v,(float,int)) and np.isfinite(v) else 1]
def model(m):
    base='rich' if m.startswith('RICH') or m.startswith('DROP_') or m.startswith('H8_DROP_') else 'basic'
    if m.endswith('29'):ks=fields
    elif m.startswith('ADD_'):ks=[m[4:]]
    elif m.startswith('DROP_'):ks=[k for k in fields if k!=m[5:]]
    elif m.startswith('H8_DROP_'):ks=[k for k in fields if k not in H8[m[8:]]]
    elif m.startswith('H8_'):ks=H8[m[3:]]
    else:ks=[]
    return base,ks
def feature_vector(h,k,m):
    base,ks=model(m);nb=16+(108 if base=='rich' else 0);nf=sum(3 if k=='SpectralRegime' else 2 for k in ks);vals=[]
    by={a:[] for a in range(4)}
    for a,z,record in zip(h['actions'][:k],h['traces'][:k],h['records'][:k]):
        by[a].append((np.asarray(z,dtype='<f8').tobytes(),record))
    for a,L in by.items():
        L.sort(key=lambda x:x[0]);vals.append(len(L))
        for _,rec in L:
            vals.append(1);vals.extend(rec['basic'])
            if base=='rich':vals.extend(rec['rich'])
            for kf in ks: vals.extend(field(kf,rec['fields']))
        for _ in range(k-len(L)):vals.extend([0]+[None]*(nb+nf))
    return np.asarray(vals,float)
def desc(z):
    q=np.array(z).reshape(8,12)
    return np.r_[np.mean(q,1),np.sqrt(np.mean(np.square(q),1))]
def independent_utility(hist,T,labels):
    e=np.zeros(len(T))
    for a,z in hist:e-=np.sum(np.square(T[:,a]-desc(z)),axis=1)/(2*prot['width']**2)
    # independently normalize by maximum, and clip roundoff.
    w=np.exp(e-e.max());w=w/w.sum();p=np.clip(w[labels==1].sum(),0,1)
    out=[]
    for a in range(4):
        mm=[];vv=[]
        for c in (0,1):
            x=T[labels==c,a];wc=w[labels==c]
            if wc.sum()<1e-250:wc=np.ones(len(wc))
            wc=wc/wc.sum();mu=np.sum(wc[:,None]*x,axis=0);mm.append(mu);vv.append(np.sum(wc[:,None]*(x-mu)**2,axis=0))
        out.append(float(p*(1-p)*np.sum((mm[0]-mm[1])**2/(vv[0]+vv[1]+prot['width']**2)))+.03*(a not in {b for b,z in hist}))
    return np.array(out)
T,ty,NT,Ny=[np.asarray(ref[k]) for k in ('templates','labels','nominal','nominal_labels')]
for i,(r,probs) in enumerate(zip(held,pp)):
    A=np.array(r['A']);assert (max(abs(np.linalg.eigvals(A)))>1)==bool(r['truth']);checks+=1
    assert np.isclose(max(abs(np.linalg.eigvals(A))),r['rho']);checks+=1
    # independent explicit powers vs recurrence in runner. Tolerance for horizon.
    responses=np.stack([np.linalg.matrix_power(A,t).T.reshape(-1) for t in range(prot['N'])],axis=1)
    if r['alias']:responses=responses[[0,0,2,2]]
    noise=np.random.default_rng(r['seed']).normal(0,prot['noise_sigma'],(4,4,prot['N']))
    pot=responses[:,None,:]+noise
    all_keys=set()
    for p in prot['policies']:
        h=r['policy'][p];counts=[0]*4;hist=[];actual=[a-a%2 if r['alias'] else a for a in h['actions']]
        assert actual==h['actual_actions'] and len(set(actual))==h['rank_actual'] and len(set(h['actions']))==h['rank_declared'];checks+=3
        for j,(a,z,rec,ss) in enumerate(zip(h['actions'],h['traces'],h['records'],h['selection'])):
            expected=pot[a,counts[a]];counts[a]+=1
            max_raw=max(max_raw,float(np.max(np.abs(expected-z))))
            assert np.allclose(expected,z,rtol=2e-12,atol=2e-12);checks+=1
            max_rep=max(max_rep,float(np.max(np.abs(desc(z)-rec['basic']))));assert np.allclose(desc(z),rec['basic'],rtol=1e-13,atol=1e-13)
            assert np.array_equal(rec['rich'][:96],z);checks+=2
            all_keys.add(np.asarray(z,dtype='<f8').tobytes())
            if j==0 or p=='REPEAT':assert a==0;checks+=1
            elif p=='FACTORIAL':assert a==j;checks+=1
            elif p=='RANDOM_BALANCED':
                assert a==int(np.random.default_rng(r['seed']^0xC317).permutation([1,2,3])[j-1]);checks+=1
            else:
                saved=np.asarray([v for b,v in ss]);assert np.all(saved>=0);negative_util+=int(np.sum(saved<0))
                best=np.max(saved);tol=1e-10*max(1,abs(best))
                assert a==int(np.flatnonzero(best-saved<=tol)[0]);checks+=1
                u=independent_utility(hist,*( (NT,Ny) if p=='CLASSICAL' else (T,ty) ))
                max_utility=max(max_utility,float(np.max(np.abs(saved-u))))
                assert np.allclose(saved,u,atol=1e-8,rtol=1e-8)
                b=int(np.flatnonzero(u.max()-u<=1e-10*max(1,abs(u.max())))[0])
                near_ties+=int(a!=b);assert u.max()-u[a]<=1e-8*max(1,abs(u.max()));checks+=2
            hist.append((a,z))
        ps=[float(2*norm.sf(abs(v)/(prot['noise_sigma']/np.sqrt(12)))) for a,z in hist if a in (1,2) for v in np.reshape(z,(8,12)).mean(1)]
        pv=min(1.,32*min(ps)) if ps else None;assert pv==h['C7_p'];checks+=1
        if sorted(h['actions'])==[0,1,2,3]:
            for a in range(4):assert h['traces'][h['actions'].index(a)]==r['policy']['FACTORIAL']['traces'][a];checks+=1
            assert probs[p]['RICH29']['4']==probs['FACTORIAL']['RICH29']['4'];checks+=1;factorial_equal+=1
        for m,ff in fit['fits'].items():
            for k,f in ff.items():
                x=feature_vector(h,int(k),m);v=np.where(np.isfinite(x),x,f['median']);z=np.where(f['qualified'],(v-np.asarray(f['mean']))/f['sd'],0)
                prob=float(expit(np.dot(z,f['coef'])+f['intercept']));orig=probs[p][m][k]
                max_prob=max(max_prob,abs(prob-orig));assert abs(prob-orig)<1e-12;checks+=1
    assert len(all_keys)==r['unique_batteries'];checks+=1
    if i%2==0:assert not r['alias'] and held[i+1]['alias'] and r['A']==held[i+1]['A'] and r['seed']==held[i+1]['seed'];checks+=1
    if (i+1)%48==0:print(i+1,file=sys.stderr)
# exact decision statistics; independent primary tests on frozen predictions.
Gs=[];OOD=set(prot['splits']['HELD']['families'])-set(prot['splits']['DEV']['families'])
for i,g in enumerate(prot['primary']):
    ix=[j for j,r in enumerate(held) if not r['alias'] and (g['subset']!='clean_OOD' or r['family'] in OOD)]
    y=np.asarray([held[j]['truth'] for j in ix]);l,r=g['left'],g['right'];al=np.asarray([pp[j][l[0]][l[1]]['4'] for j in ix]);ar=np.asarray([pp[j][r[0]][r[1]]['4'] for j in ix]);d=np.square(al-y)-np.square(ar-y);mean=d.mean()
    rg=np.random.default_rng(795000+i);ci=np.quantile(d[rg.integers(len(d),size=(5000,len(d)))].mean(1),[.025,.975]);pv=(1+np.sum((rg.choice([-1,1],size=(19999,len(d)))*d).mean(1)>=mean))/20000
    z=result['gates'][i];assert abs(z['gain']-mean)<1e-14 and np.allclose(z['ci95'],ci,atol=1e-14) and pv==z['p'];checks+=3;Gs.append((mean,ci,pv))
prev=0
for rank,i in enumerate(sorted(range(len(Gs)),key=lambda i:Gs[i][2])):
    m,c,p=Gs[i];prev=max(prev,min(1,(len(Gs)-rank)*p));passed=m>=.01 and c[0]>0 and prev<=.05
    assert prev==result['gates'][i]['holm_p'] and bool(passed)==result['gates'][i]['pass'];checks+=2
out={'passed':True,'checks':checks,'max_independent_raw_power_error':max_raw,'max_independent_descriptor_error':max_rep,'max_independent_probability_error':max_prob,'max_independent_utility_error':max_utility,'independent_near_tie_decisions':near_ties,'negative_stored_utilities':negative_util,'complete_factorial_episodes_identical_enriched_p':factorial_equal,'held_groups':len(held)//2}
print(json.dumps(out,sort_keys=True))
