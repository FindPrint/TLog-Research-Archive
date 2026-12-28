"""S79-D independent verification of frozen historical replay and clean/alias predictions.
Optional --raw checks pinned source hashes and first-prefix classical descriptors.
No raw source published; no HELD refitting, no physical sampling-rate assumption."""
import argparse,json
from pathlib import Path
import numpy as np
from scipy.special import expit
from scipy import signal,stats
from common_audit import load,sha,assert_close
def typed_features(s):
    x=[]
    for k,z in sorted(s['f3']['fields'].items()):
        v=z['value']
        if k=='SpectralRegime':x.extend([int(v=='powerlaw_fbm'),int(v=='nonqualified_spectrum'),int(v is None)]);continue
        ok=type(v) in (float,int) and np.isfinite(v)
        if k=='LevinaBickel' and z.get('qualification')!='AVAILABLE_DESCRIPTIVE':ok=False
        x.extend([v if ok else np.nan,int(not ok)])
    return x
def feature(r,w,c,ex,alias=False,first=False):
    s=r['windows'][str(w)]['sensors'];a=s['1'];b=s['1' if alias else str(c)]
    if first:return a['rich']+(typed_features(a) if ex else [])
    return a['rich']+b['rich']+(typed_features(a)+typed_features(b) if ex else [])
def calc(X,fit):
    X=np.asarray(X,float);a=np.where(np.isfinite(X),X,np.array(fit['med']))
    Z=np.where(fit['active'],(a-fit['mu'])/fit['sd'],0.)
    m=Z@np.array(fit['coef'])+fit['bias']
    return expit(m) if fit['kind']=='logit' else m
def rich(x,f):
    n=len(x);xc=x-x.mean();fc=f-f.mean();sx=np.sqrt(np.sum(xc*xc)/n);sf=np.sqrt(np.sum(fc*fc)/n);z=xc/sx;u=fc/sf
    a=[x.mean(),np.log(sx),np.log(sf),f.mean(),np.max(abs(x)),np.median(abs(xc)),stats.skew(z),stats.kurtosis(z),np.quantile(z,.05),np.quantile(z,.95),np.mean(z[1:]*z[:-1]<0)]
    for l in [1,2,4,8,16]:a.extend([np.dot(z[l:],z[:-l])/(n-l),np.dot(z[l:],u[:-l])/(n-l),np.dot(z[:-l],u[l:])/(n-l)])
    X=np.array([z[j:j+6][::-1] for j in range(n-6)])
    # ridge least square via augmented rows, independent solution
    coef=np.linalg.lstsq(np.vstack([X,np.sqrt(.1)*np.eye(6)]),np.r_[z[6:],np.zeros(6)],rcond=None)[0]
    a+=coef.tolist()+[np.log(np.mean((z[6:]-X@coef)**2)+1e-12)]
    fr,px=signal.welch(xc,fs=1.,nperseg=min(n,64),noverlap=min(n,64)//2)
    _,pf=signal.welch(fc,fs=1.,nperseg=min(n,64),noverlap=min(n,64)//2)
    _,cross=signal.csd(fc,xc,fs=1.,nperseg=min(n,64),noverlap=min(n,64)//2)
    for low in np.arange(0,160,20)/320:
        i=(fr>=low)&(fr<low+.0625);A=np.sum(px[i]);B=np.sum(pf[i]);C=np.sum(cross[i]);H=C/(B+1e-20)
        a += [np.log(A+1e-20),np.log(B+1e-20),np.log(abs(H)+1e-20),np.cos(np.angle(H)),np.sin(np.angle(H)),np.clip(abs(C)**2/(A*B+1e-30),0,1)]
    return np.asarray(a)
def run(base,raw):
    p=load(base/'PROTOCOL_D.json');dev=load(base/'DEV.json');held=load(base/'HELD.json');fit=load(base/'FIT.json');pp=load(base/'predictions.json');s=load(base/'summary.json');check=0
    for a,k in [('PROTOCOL_D.json','protocol_sha'),('DEV.json','dev_sha'),('s79d.py','code_sha')]:assert sha((base/a).read_bytes())==fit[k];check+=1
    for a,k in [('FIT.json','fit_sha'),('HELD.json','held_sha'),('predictions.json','predictions_sha')]:assert sha((base/a).read_bytes())==s[k];check+=1
    # One physical rig, state-held, repeated trials within state.
    for rows,groups in [(dev,p['dev_states']),(held,p['held_states'])]:
        assert {r['state'] for r in rows}==set(groups)
        assert len(rows)==len(groups)*10 and len({r['index'] for r in rows})==len(rows)
        for r in rows:assert r['target']==int(r['state']>=10) and r['state']==r['index']//10+1;check+=2
    assert not set(p['dev_states'])&set(p['held_states']);assert not {r['index'] for r in dev}&{r['index'] for r in held};check+=2
    max_rich=0.;raw_checks=0
    if raw:
        from scipy.io import loadmat
        assert sha(raw.read_bytes())==p['source']['sha256']
        mat=loadmat(raw,simplify_cells=True);arr=mat['dataset'];assert arr.shape==(8192,5,170)
        assert np.array_equal(np.asarray(mat['states']).astype(int),np.repeat(np.arange(1,18),10))
        for r in [*dev,*held]:
            i=r['index']
            for w in p['windows']:
                force=arr[:w,0,i].astype(float);rw=r['windows'][str(w)]
                assert rw['force_sha256']==sha(force.astype('<f8').tobytes());raw_checks+=1
                for c in range(1,5):
                    x=arr[:w,c,i].astype(float);rec=rw['sensors'][str(c)]
                    assert rec['sha256']==sha(x.astype('<f8').tobytes());rr=rich(x,force)
                    max_rich=max(max_rich,float(np.max(abs(rr-rec['rich']))));assert_close(rr,rec['rich'],1e-6)
                    assert len(rec['f3']['fields'])==29;raw_checks+=3
    n=len(held);y=np.array([r['target'] for r in held]);dy=np.array([r['target'] for r in dev]);group=np.array([r['state'] for r in held]);dg=np.array([r['state'] for r in dev]);pairs=np.array([2,3,4]);max_delta=0.;num=0;all_scores={}
    for w in p['windows']:
        for ex in (0,1):
            k=f'{w}_{ex}';m=fit['models'][k];arch=pp[k]
            clean={};alias={};utilities=[];pre=[]
            for c in pairs:
                c=int(c);cv=m['cv'][str(c)];a=np.array(cv['probabilities']);loss=(dy-a)**2
                assert_close(loss,cv['loss']);assert_close(np.mean(loss),cv['mean_brier'])
                for g in p['dev_states']:assert_close(np.mean(loss[dg==g]),cv['group_loss'][str(g)])
                pre.append(np.mean(loss))
                clean[c]=calc([feature(r,w,c,ex) for r in held],m['pairs'][str(c)])
                alias[c]=calc([feature(r,w,c,ex,True) for r in held],m['pairs'][str(c)])
                utilities.append(calc([feature(r,w,c,ex,first=True) for r in held],m['policy'][str(c)]))
                for pred,archname in [(clean[c],'each_pair_predictions'),(alias[c],'alias_each_pair_predictions')]:
                    o=np.asarray(arch[archname][str(c)]);assert_close(pred,o,1e-9);max_delta=max(max_delta,float(np.max(abs(pred-o))));num+=n
                check+=2+len(p['dev_states'])
            best=int(pairs[np.argmin(pre)]);assert best==m['best_fixed']==arch['fixed_best']
            assert_close(np.quantile(np.asarray(m['cv']['4']['probabilities'])[dy==0],.95,method='higher'),m['C7_q95'])
            U=np.column_stack(utilities);acts=pairs[np.argmin(U,axis=1)];assert_close(U,arch['policy_expected_loss']);assert np.array_equal(acts,arch['adaptive_choice']);check+=4
            ap=np.array([clean[c][i] for i,c in enumerate(acts)]);aa=np.array([alias[c][i] for i,c in enumerate(acts)])
            assert_close(ap,arch['adaptive_probability']);assert_close(aa,arch['adaptive_alias_probability']);num+=2*n
            preds={'fixed':clean[4],'best_fixed':clean[best],'adaptive':ap,'alias_fixed':alias[4],'alias_best_fixed':alias[best],'alias_adaptive':aa}
            all_scores[k]={}
            for label,a in preds.items():
                q=(y-a)**2;e=(a>=.5)!=y;v=s['scores'][k][label]
                assert_close(q.mean(),v['brier']);assert int(e.sum())==v['errors'];check+=2
                all_scores[k][label]={}
                for g in p['held_states']:
                    zz=group==g;bb=q[zz].mean();assert_close(bb,v['groups'][str(g)]['brier']);assert int(e[zz].sum())==v['groups'][str(g)]['errors']
                    all_scores[k][label][g]=bb;check+=2
            q=np.mean([(y-a)**2 for a in clean.values()],axis=0);e=np.mean([(a>=.5)!=y for a in clean.values()],axis=0);v=s['scores'][k]['balanced_expected']
            assert_close(q.mean(),v['brier']);assert_close(e.sum(),v['expected_errors']);all_scores[k]['balanced_expected']={}
            for g in p['held_states']:
                zz=group==g;bb=q[zz].mean();assert_close(bb,v['groups'][str(g)]['brier']);assert_close(e[zz].sum(),v['groups'][str(g)]['expected_errors']);all_scores[k]['balanced_expected'][g]=bb;check+=2
            check+=2
            z=s['C7'][k];reject=(y==0)&(clean[4]>m['C7_q95']);assert z['C7_false_reject']==reject.sum() and z['C7_healthy_count']==sum(y==0);assert_close(z['C7_threshold'],m['C7_q95'])
            assert z['C7_false_reject_by_state']=={str(g):int(np.count_nonzero((group==g)&reject)) for g in p['held_states'] if g<10};check+=3
    rng=np.random.default_rng(790412);comp={}
    for w in p['windows']:
        a=all_scores[f'{w}_0'];b=all_scores[f'{w}_1']
        tasks=[(f'{w}_plus29_{q}',a[q],b[q]) for q in ['fixed','best_fixed','adaptive','balanced_expected']]
        tasks += [(f'{w}_adaptive_{ex}',s1['best_fixed'],s1['adaptive']) for ex,s1 in [(0,a),(1,b)]]
        for k,l,r in tasks:
            d=np.array([l[g]-r[g] for g in p['held_states']]);bs=d[rng.integers(0,len(d),(10000,len(d)))].mean(1);v=s['comparisons'][k]
            assert_close([d.mean(),*d,*np.quantile(bs,[.025,.975])],[v['mean_gain'],*v['state_gains'],*v['descriptive_state_bootstrap95']],1e-9);comp[k]=d.mean();check+=len(d)+3
    for q in ('fixed','best_fixed'):
        assert s['descriptive_screens']['plus29_'+q]==bool(comp[f'256_plus29_{q}']>=.01 and all(comp[f'{w}_plus29_{q}']>0 for w in (128,512)));check+=1
    for ex in (0,1):assert s['descriptive_screens'][f'adaptive_{ex}']==bool(comp[f'256_adaptive_{ex}']>=.01);check+=1
    return dict(checks=check+num+raw_checks,raw_optional=bool(raw),raw_checks=raw_checks,recorded_physical_trials=len(dev)+len(held),held_configs=len(p['held_states']),physical_rigs=1,predictions=num,max_prediction_delta=max_delta,max_rich_delta=max_rich,screens=s['descriptive_screens'],scope='all frozen pair/adaptive/alias predicted probabilities, CV selection and policy utility from saved fit, all state-group scores and descriptive bootstrap screens; optional raw hashes and classical descriptors. No held refit, F3 fields archived.')
if __name__=='__main__':
    pa=argparse.ArgumentParser();pa.add_argument('--bank',type=Path,required=True);pa.add_argument('--raw',type=Path);a=pa.parse_args();print(json.dumps(run(a.bank,a.raw),indent=2,sort_keys=True))
