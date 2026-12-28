"""Independent S79-A audit; no import of bank runner or monolith, no held refit.
Recomputes stored policy decisions from strictly acquired observations, all frozen
probabilities, gate bootstrap/sign tests, exact common-action equivalence, C7/C8."""
import argparse, hashlib, math, json
from pathlib import Path
import numpy as np
from scipy.special import expit,logsumexp
from scipy.stats import norm
from common_audit import load,sha,holm,assert_close,write

FIELDS=["Higuchi","Katz","Petrosian","Sevcik","BoxCounting","DFA_Dim","PermutationEntropy","CorrelationD2","InformationD1","TwoNN","VisibilityGraph","FisherInfo","LevinaBickel","PCAIntrinsic95","LocalPCA","GraphDimension","MFA_Dim","LZ76_Witness","SpectralBeta","SpectralR2","SpectralDimension","SpectralDimensionBruteInfo","SpectralRegime","Hurst","HurstRS_Raw","SampleEn","MaxLyapunov","MultifractalDeltaAlpha","SingularityFmax"]
H8={"C2":FIELDS[:7],"C3":FIELDS[7:12],"C5":FIELDS[12:18],"C6":FIELDS[18:]}
def fields_for(m):
    if m in ('BASIC','RICH'):return []
    if m in ('BASIC29','RICH29'):return FIELDS
    if m.startswith('H8_DROP_'):return [v for v in FIELDS if v not in H8[m.removeprefix('H8_DROP_')]]
    if m.startswith('H8_'):return H8[m.removeprefix('H8_')]
    if m.startswith('ADD_'):return [m.removeprefix('ADD_')]
    if m.startswith('DROP_'):return [v for v in FIELDS if v!=m.removeprefix('DROP_')]
    raise ValueError(m)
def basic(z):
    s=np.asarray(z).reshape(8,12)
    return np.r_[np.sum(s,axis=1)/12,np.linalg.norm(s,axis=1)/np.sqrt(12)]
def richer(z):
    z=np.array(z);ener=np.abs(np.fft.rfft(z))**2
    inp=np.column_stack((z[1:-1],z[:-2]));coef=np.linalg.pinv(inp)@z[2:];res=z[2:]-inp@coef
    return np.r_[z,[np.log1p(sum(a)) for a in np.array_split(ener,8)],np.log1p(np.max(np.abs(z))),coef,np.linalg.norm(res)/np.sqrt(len(res))]
def descriptors(history,T,labs,width):
    # Independently re-evaluate posterior via vectorized history likelihood,
    # stable normalization after shifting by minimum squared distance.
    dist=np.zeros(T.shape[0])
    for a,t in history:dist+=np.sum((T[:,a]-basic(t))**2,axis=-1)
    u=np.exp(-(dist-dist.min())/(2*width**2));q=u/u.sum()
    p=np.clip(q@labs,0,1);used={a for a,_ in history};scores=[]
    for a in range(4):
        mean=[];var=[]
        for c in (0,1):
            data=T[labs==c,a];w=q[labs==c]
            if w.sum()<1e-250:w=np.ones_like(w)
            w/=w.sum();m=np.einsum('i,ij->j',w,data);mean.append(m)
            var.append(np.einsum('i,ij->j',w,(data-m)**2))
        scores.append(float(p*(1-p)*np.sum((mean[0]-mean[1])**2/(var[0]+var[1]+width**2)))+.03*(a not in used))
    return np.array(scores)
def slot_matrix(rows,pol,k):
    # Reconstruct design matrix as separate basic/rich and field arrays per action-slot.
    # Each slot has presence, 16 basic, 108 rich, 59 field/missing/category.
    n=len(rows);m=len(pol);X=np.full((n*m,4,k,1+16+108+59),np.nan)
    counts=np.zeros((n*m,4))
    for r_i,r in enumerate(rows):
        for p_i,p in enumerate(pol):
            e=r['policy'][p];j=r_i*m+p_i
            for a in range(4):
                ids=[i for i in range(k) if e['actions'][i]==a]
                counts[j,a]=len(ids); X[j,a,:,0]=0
                ids.sort(key=lambda i:np.asarray(e['traces'][i],dtype='<f8').tobytes())
                for pos,i in enumerate(ids):
                    b=e['records'][i];x=[1]+b['basic']+b['rich']
                    for field in FIELDS:
                        v=b['fields'][field]
                        if field=='SpectralRegime':
                            x += [int(v=='powerlaw_fbm'),int(v=='nonqualified_spectrum'),int(v not in ('powerlaw_fbm','nonqualified_spectrum'))]
                        else:x += [v,int(v is None)]
                    X[j,a,pos]=x
    return X,counts
def design(X,counts,mode):
    cols=list(range(1+16+108 if mode.startswith(('RICH','DROP_','H8_DROP_')) else 17));fset=set(fields_for(mode));i=125
    for f in FIELDS:
        dim=3 if f=='SpectralRegime' else 2
        if f in fset:cols+=list(range(i,i+dim))
        i+=dim
    arr=X[:,:,:,cols].reshape(X.shape[0],4,-1)
    return np.concatenate([counts[:,:,None],arr],axis=2).reshape(X.shape[0],-1)
def apply(Z,f):
    z=np.where(np.isfinite(Z),Z,f['median'])
    z=np.where(f['qualified'],(z-np.array(f['mean']))/np.array(f['sd']),0.)
    return expit(z@np.array(f['coef'])+f['intercept'])
def run(path):
    path=Path(path);p=load(path/'protocol.json');f=load(path/'fit.json');ref=load(path/'REF.json')
    for x,fn in [('protocol','protocol.json'),('script','s79a.py'),('REF','REF.json'),('DEV','DEV.json'),('CAL','CAL.json')]:
        assert f[x+'_sha']==sha((path/fn).read_bytes()),fn
    checks=5;rows=load(path/'HELD.json');pred=load(path/'predictions.json');res=load(path/'results.json')
    for fn,k in [('HELD.json','held_sha'),('predictions.json','prediction_sha'),('fit.json','fit_sha')]:
        assert sha((path/fn).read_bytes())==res[k];checks+=1
    pol=p['policies'];sig=p['noise_sigma'];width=p['width'];N=p['N'];T=np.array(ref['templates']);labels=np.array(ref['labels']);NT=np.array(ref['nominal']);Nl=np.array(ref['nominal_labels'])
    # Pairing, independent group count, and exact labels from known matrix spectral radii.
    byseed={}
    for r in rows:
        byseed.setdefault(r['seed'],[]).append(r)
    assert len(byseed)==res['independent_groups'] and len(rows)==2*len(byseed)
    for pair in byseed.values():
        assert {r['alias'] for r in pair}=={True,False};assert pair[0]['A']==pair[1]['A'] and pair[0]['truth']==pair[1]['truth'];checks+=2
    near=[];max_utility=0.;max_trace=0.;max_rich=0.;complete_pairs=0;all_c7={};all_rank={}
    for i,r in enumerate(rows):
        A=np.array(r['A']);alias=r['alias'];rho=max(abs(np.linalg.eigvals(A)));assert_close(rho,r['rho']);assert (rho>1)==bool(r['truth']);checks+=2
        pure=np.array([np.linalg.matrix_power(A,t).T.flatten() for t in range(N)]).T
        if alias:pure=pure[[0,0,2,2]]
        potential=pure[:,None,:]+np.random.default_rng(r['seed']).normal(size=(4,4,N))*sig
        for pname in pol:
            ep=r['policy'][pname]
            assert len(ep['traces'])==len(ep['actions'])==len(ep['records'])==4
            hist=[];counts=[0]*4;ps=[];true_actions=[]
            for j,(a,z,rec) in enumerate(zip(ep['actions'],ep['traces'],ep['records'])):
                z=np.asarray(z);max_trace=max(max_trace,float(np.max(np.abs(z-potential[a,counts[a]]))))
                assert_close(z,potential[a,counts[a]],1e-9);counts[a]+=1
                if not j or pname=='REPEAT':assert a==0
                elif pname=='FACTORIAL':assert a==j
                elif pname=='RANDOM_BALANCED':assert a==np.random.default_rng(r['seed']^0xC317).permutation([1,2,3])[j-1]
                else:
                    v=descriptors(hist,NT if pname=='CLASSICAL' else T,Nl if pname=='CLASSICAL' else labels,width)
                    orig=np.array([s[1] for s in ep['selection'][j]]);max_utility=max(max_utility,np.max(abs(orig-v)))
                    peak=max(orig);tol=1e-10*max(1,abs(peak));assert a==next(k for k,x in enumerate(orig) if peak-x<=tol)
                    new_peak=max(v);new_sel=next(k for k,x in enumerate(v) if new_peak-x<=1e-10*max(1,abs(new_peak)))
                    if new_sel!=a:near.append(dict(row=i,policy=pname,step=j,archived=a,recomputed=new_sel,utility_gap=float(new_peak-v[a])))
                    assert_close(orig,v,1e-8)
                hist.append((a,z))
                assert_close(rec['basic'],basic(z))
                rich=richer(z);max_rich=max(max_rich,float(np.max(abs(rich-rec['rich']))));assert_close(rec['rich'],rich,1e-7)
                assert set(rec['fields'])==set(FIELDS)
                if a in (1,2):ps.extend(2*norm.sf(abs(z.reshape(8,12).mean(1))/(sig/np.sqrt(12))))
                true_actions.append(a-a%2 if alias else a)
                checks+=6
            assert true_actions==ep['actual_actions']
            assert len(set(ep['actions']))==ep['rank_declared'] and len(set(true_actions))==ep['rank_actual'];checks+=2
            cp=min(1.,32*min(ps)) if ps else None
            if cp is None:assert ep['C7_p'] is None
            else:assert_close(cp,ep['C7_p'],1e-12)
            checks+=1
            if sorted(ep['actions'])==[0,1,2,3]:
                for a in range(4):assert ep['traces'][ep['actions'].index(a)]==r['policy']['FACTORIAL']['traces'][a]
                complete_pairs+=1;checks+=4
    # Compare original model vectors, all CAL probabilities & held probabilities to independent design.
    all_max=0.;num_pred=0;cal=load(path/'CAL.json')
    for subset,rows_,pred_ in [('held',rows,pred),('cal',cal,load(path/'CAL_predictions.json'))]:
        for k in (2,4):
            X,c=slot_matrix(rows_,pol,k)
            for mode,by in f['fits'].items():
                if str(k) not in by:continue
                calc=apply(design(X,c,mode),by[str(k)])
                obs=np.array([rp[pi][mode][str(k)] for rp in pred_ for pi in pol]);assert_close(calc,obs,1e-9)
                all_max=max(all_max,float(np.max(abs(calc-obs))));num_pred+=len(calc)
                if subset=='cal':
                    a=np.abs(calc.reshape(len(rows_),len(pol))-.5)
                    for j,pi in enumerate(pol):assert_close(np.quantile(a[:,j],.25,method='lower'),f['confidence_threshold'][pi][mode][str(k)],1e-9);checks+=1
    checks+=num_pred
    # All archived metrics by subgroup, including abstention.
    ood=set(p['splits']['HELD']['families'])-set(p['splits']['DEV']['families']);gates=[]
    for sub,metrics in res['scores'].items():
        ids=[i for i,r in enumerate(rows) if ((r['alias'] and sub=='alias_all') or (not r['alias'] and (sub=='clean_all' or sub=='clean_OOD' and r['family'] in ood or sub=='clean_seen' and r['family'] not in ood or sub=='clean_'+r['family'])))]
        y=np.array([rows[i]['truth'] for i in ids]);assert len(y)>0
        for pi,by in metrics.items():
            for m,byk in by.items():
                for k,v in byk.items():
                    q=np.array([pred[i][pi][m][k] for i in ids]);e=(q>=.5)!=y;b=(q-y)**2;c=np.abs(q-.5);keep=c>=f['confidence_threshold'][pi][m][k];top=np.lexsort((np.arange(len(ids)),-c))[:len(ids)//2]
                    assert len(y)==v['n'] and int(e.sum())==v['errors']
                    assert_close([b.mean(),keep.mean(),e[top].mean()],[v['brier'],v['coverage'],v['risk50']])
                    if keep.any():assert_close(e[keep].mean(),v['risk'])
                    else:assert v['risk'] is None
                    checks+=6
    for i,g in enumerate(p['primary']):
        ids=[j for j,r in enumerate(rows) if not r['alias'] and (g['subset']!='clean_OOD' or r['family'] in ood)]
        y=np.array([rows[i]['truth'] for i in ids]);a,b=[np.array([pred[i][t[0]][t[1]]['4'] for i in ids]) for t in (g['left'],g['right'])]
        d=(a-y)**2-(b-y)**2;rg=np.random.default_rng(795000+i)
        bidx=rg.integers(len(d),size=(5000,len(d)));boots=np.mean(d[bidx],axis=1)
        rsign=rg.choice([-1,1],size=(19999,len(d)));pv=(1+np.count_nonzero(np.sum(rsign*d,axis=1)/len(d)>=d.mean()))/20000
        gates.append([float(d.mean()),float(np.quantile(boots,.025)),float(np.quantile(boots,.975)),pv])
    adj=holm([g[-1] for g in gates])
    for g,ap,orig in zip(gates,adj,res['gates']):
        assert_close(g,[orig['gain'],*orig['ci95'],orig['p']],1e-8)
        assert_close(ap,orig['holm_p']);assert orig['pass']==bool(g[0]>=.01 and g[1]>0 and ap<=.05);checks+=6
    for condition,val in res['C7'].items():
        alias=condition=='True';diags=[r for r in rows if r['alias']==alias and r['family']=='negative_real']
        for pi,v in val.items():
            ps=[r['policy'][pi]['C7_p'] for r in diags];assert v=={'testable':sum(x is not None for x in ps),'reject':sum(x is not None and x<=.05 for x in ps)};checks+=2
        split=[r for r in rows if r['alias']==alias]
        for pi,v in res['C8'][condition].items():
            eps=[r['policy'][pi] for r in split]
            assert v=={'declared_full':sum(e['rank_declared']==4 for e in eps),'actual_full':sum(e['rank_actual']==4 for e in eps),'mismatch':sum(e['rank_declared']!=e['rank_actual'] for e in eps)};checks+=3
            assert res['complete_factorial'][condition][pi]==sum(sorted(e['actions'])==[0,1,2,3] for e in eps);checks+=1
    return dict(checks=checks,independent_groups=len(byseed),rows=len(rows),all_prediction_checks=num_pred,max_prediction_delta=all_max,complete_policy_histories=complete_pairs,near_ties=near,max_utility_delta=float(max_utility),max_trace_delta=max_trace,gates_passed=sum(g['pass'] for g in res['gates']),scope='all recorded held acquisitions, all held/CAL model outputs, all archived subgroup metrics and primary gates; F3 field values taken from archives; no refit or physical qualification')
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--bank',type=Path,required=True);args=ap.parse_args();print(json.dumps(run(args.bank),indent=2,sort_keys=True))
