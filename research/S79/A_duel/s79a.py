import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import argparse, hashlib, importlib.util, json, math, pathlib,sys, platform
import numpy as np
from scipy.special import logsumexp, expit
from scipy.stats import norm
from sklearn.linear_model import LogisticRegression
from concurrent.futures import ProcessPoolExecutor
HERE=pathlib.Path(__file__).resolve().parent
P=json.loads((HERE/'protocol.json').read_text())
POL=P['policies'];N=P['N'];SIG=P['noise_sigma'];WIDTH=P['width'];ACTS=list(range(4))
FROOT=pathlib.Path(os.environ.get('TLOG_MONOLITH',str(HERE.parent/'root'/'TLog_V3_2_5_Universel_Candidate.py')))
FIELDS=["Higuchi","Katz","Petrosian","Sevcik","BoxCounting","DFA_Dim","PermutationEntropy","CorrelationD2","InformationD1","TwoNN","VisibilityGraph","FisherInfo","LevinaBickel","PCAIntrinsic95","LocalPCA","GraphDimension","MFA_Dim","LZ76_Witness","SpectralBeta","SpectralR2","SpectralDimension","SpectralDimensionBruteInfo","SpectralRegime","Hurst","HurstRS_Raw","SampleEn","MaxLyapunov","MultifractalDeltaAlpha","SingularityFmax"]
H8={'C2':FIELDS[:7],'C3':FIELDS[7:12],'C5':FIELDS[12:18],'C6':FIELDS[18:]}
OOD=set(P['splits']['HELD']['families'])-set(P['splits']['DEV']['families'])
MODELS={'BASIC':('basic',[]),'RICH':('rich',[]),'BASIC29':('basic',FIELDS),'RICH29':('rich',FIELDS)}
MODELS.update({'ADD_'+k:('basic',[k]) for k in FIELDS})
MODELS.update({'DROP_'+k:('rich',[x for x in FIELDS if x!=k]) for k in FIELDS})
MODELS.update({'H8_'+k:('basic',v) for k,v in H8.items()})
MODELS.update({'H8_DROP_'+k:('rich',[x for x in FIELDS if x not in v]) for k,v in H8.items()})
def sha(n):return hashlib.sha256((HERE/n).read_bytes()).hexdigest()
def dump(n,x): (HERE/n).write_text(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
def load(n):return json.loads((HERE/n).read_text())
def finite(v):return isinstance(v,(float,int,np.number)) and np.isfinite(v)
def rotation(theta):
    c,s=np.cos(theta),np.sin(theta);return np.array([[c,-s],[s,c]])
def mat(f,y,rng,split):
    bounds=P[('unstable' if y else 'stable')+'_rho_'+('HELD' if split=='HELD' else 'DEV_REF_CAL')]
    d=rng.uniform(*bounds);o=rng.uniform(.55,.86);theta=rng.uniform(-np.pi,np.pi);Q=rotation(theta)
    if f=='negative_real':
        A=np.diag([-d,-o] if rng.integers(2)==0 else [-o,-d])
    elif f=='mixed_sign':
        eig=[-d,o] if rng.integers(2)==0 else [d,-o];A=Q@np.diag(eig)@Q.T
    elif f=='jordan':
        A=Q@np.array([[rng.choice([-1,1])*d,rng.uniform(-.12,.12)],[0,rng.choice([-1,1])*o]])@Q.T
    elif f=='elliptic_negative':
        A=d*rotation(rng.uniform(2.35,3.08)*rng.choice([-1,1]))
    elif f=='oblique_near_defective':
        o=d-rng.uniform(.025,.12);sg=rng.choice([-1,1]);V=Q@np.array([[1,rng.uniform(2,4)*rng.choice([-1,1])],[0,1]])
        A=V@np.diag([sg*d,sg*o])@np.linalg.inv(V)
    elif f=='shear_opposite':
        A=Q@np.array([[d,rng.uniform(.28,.6)*rng.choice([-1,1])],[0,-o]])@Q.T
    else:raise ValueError(f)
    assert (max(abs(np.linalg.eigvals(A)))>1)==bool(y)
    return A
def groups(split):
    c=P['splits'][split];rng=np.random.default_rng(c['seed'])
    for f in c['families']:
        for y in (0,1):
            for i in range(c['per_family_class']):
                A=mat(f,y,rng,split);seed=int(rng.integers(2**32))
                yield f,y,A.tolist(),seed
def response(A):
    R=np.empty((4,N));powA=np.eye(2)
    for t in range(N):R[:,t]=powA.T.reshape(-1);powA=A@powA
    return R
def potential(A,seed,alias):
    R=response(A)
    if alias:R=R[[0,0,2,2]]
    return R[:,None,:]+np.random.default_rng(seed).normal(0,SIG,(4,4,N))
def blocks(z):
    z=np.asarray(z);return z.reshape(*z.shape[:-1],8,12).mean(-1)
def descriptor(z):
    z=np.asarray(z);return np.concatenate([blocks(z),np.sqrt(np.mean(z.reshape(*z.shape[:-1],8,12)**2,axis=-1))],axis=-1)
def templates_ref():
    refs=[];labels=[];ids=[]
    for f,y,A,seed in groups('REF'):
        x=potential(A,seed,False);refs.append(descriptor(x[:,:3]).mean(axis=1));labels.append(y);ids.append([f,y,A,seed])
    return np.asarray(refs),np.array(labels),ids
def nominal():
    R=[];ys=[]
    for y in (0,1):
        for d in ((.93,.98) if y==0 else (1.006,1.022)):
            for sign in (-1,1):
                for o in (.65,.84):
                    for th in (0,np.pi/3,2*np.pi/3):
                        Q=rotation(th)
                        for K in (np.diag([sign*d,o]), np.diag([sign*d,-o]),np.array([[sign*d,.16],[0,sign*o]]),d*rotation(sign*1.9)):
                            A=Q@K@Q.T;R.append(descriptor(response(A)));ys.append(y)
    return np.array(R),np.array(ys)
def posterior(history,T,ty):
    lp=np.zeros(len(T))
    for a,z in history:lp-=np.sum((T[:,a,:]-descriptor(z))**2,axis=-1)/(2*WIDTH**2)
    q=np.exp(lp-logsumexp(lp));q=q/q.sum();p=float(np.clip(q[ty==1].sum(),0,1));return q,p
def utility(history,T,ty):
    q,p=posterior(history,T,ty);used={a for a,z in history};out=[]
    for a in ACTS:
        means=[];vars=[]
        for c in (0,1):
            w=q[ty==c];z=T[ty==c,a]
            if w.sum()<1e-250:w=np.ones(len(w))
            w=w/w.sum();mu=w@z;means.append(mu);vars.append(w@((z-mu)**2))
        u=float(p*(1-p)*np.sum((means[0]-means[1])**2/(vars[0]+vars[1]+WIDTH**2)))+.03*(a not in used)
        out.append([a,u])
    peak=max(v for a,v in out);tol=1e-10*max(1,abs(peak))
    return min(a for a,v in out if peak-v<=tol),out
def choose(policy,hist,T,ty,NT,Ny,seed):
    k=len(hist)
    if k==0 or policy=='REPEAT':return 0,[]
    if policy=='FACTORIAL':return k,[]
    if policy=='RANDOM_BALANCED':return int(np.random.default_rng(seed^0xC317).permutation([1,2,3])[k-1]),[]
    return utility(hist,*( (NT,Ny) if policy=='CLASSICAL' else (T,ty) ))
def episode(policy,pot,T,ty,NT,Ny,seed,K=4):
    hist=[];scores=[];counts=np.zeros(4,int)
    for j in range(K):
        a,s=choose(policy,hist,T,ty,NT,Ny,seed);k=counts[a];counts[a]+=1;hist.append((a,pot[a,k].copy()));scores.append(s)
    return hist,scores
MONO=None
def est(z):
    global MONO
    if MONO is None:
        assert hashlib.sha256(FROOT.read_bytes()).hexdigest()==P['monolith_sha256']
        spec=importlib.util.spec_from_file_location('frozen_monolith',FROOT);MONO=importlib.util.module_from_spec(spec);sys.modules[spec.name]=MONO;spec.loader.exec_module(MONO)
    b=MONO.f3_compute_29_estimators(z)
    assert set(b)==set(FIELDS)
    return {k:v if isinstance(v,str) else float(v) if finite(v) else None for k,v in b.items()}
def rich_record(z):
    z=np.asarray(z);s=np.abs(np.fft.rfft(z))**2
    band=[float(np.log1p(x.sum())) for x in np.array_split(s,8)]
    comp=np.linalg.lstsq(np.stack([z[1:-1],z[:-2]],axis=1),z[2:],rcond=None)[0]
    pred=comp[0]*z[1:-1]+comp[1]*z[:-2]
    return list(z)+band+[float(np.log1p(np.max(np.abs(z)))),float(comp[0]),float(comp[1]),float(np.sqrt(np.mean((z[2:]-pred)**2)))]
def key(z):return np.ascontiguousarray(z,dtype='<f8').tobytes()
def encode_field(b,k):
    v=b[k]
    if k=='SpectralRegime':return [int(v=='powerlaw_fbm'),int(v=='nonqualified_spectrum'),int(v not in ('powerlaw_fbm','nonqualified_spectrum'))]
    return [float(v) if finite(v) else None,int(not finite(v))]
def make_policy_data(a,T,ty,NT,Ny,seed,alias,cache,policy):
    h,sel=episode(policy,a,T,ty,NT,Ny,seed);used=np.zeros(4,int)
    for k in (1,2,3):
        p=a.copy();used*=0
        for i,z in h[:k]:used[i]+=1
        rg=np.random.default_rng(seed^0x51A8)
        for i in ACTS:p[i,used[i]:]=rg.normal(0,100,p[i,used[i]:].shape)
        alternate,_=episode(policy,p,T,ty,NT,Ny,seed,K=k)
        assert all(aa==bb and np.array_equal(x,z) for (aa,x),(bb,z) in zip(h,alternate))
    for a,z in h:
        q=key(z)
        if q not in cache:cache[q]={'basic':descriptor(z).tolist(),'rich':rich_record(z),'fields':est(z)}
    actual=[a-a%2 if alias else a for a,z in h]
    ps=[float(2*norm.sf(abs(b)/(SIG/np.sqrt(12)))) for a,z in h if a in (1,2) for b in blocks(z)]
    return {'actions':[a for a,z in h],'actual_actions':actual,'selection':sel,'traces':[z.tolist() for a,z in h],'records':[cache[key(z)] for a,z in h],
            'rank_declared':len(set(a for a,z in h)),'rank_actual':len(set(actual)),'C7_p':min(1.,32*min(ps)) if ps else None}
def row(job):
    f,y,A,seed,alias,T,ty,NT,Ny=job
    pot=potential(np.array(A),seed,alias);cache={}
    data={p:make_policy_data(pot,T,ty,NT,Ny,seed,alias,cache,p) for p in POL}
    # All complete factorial episodes with identical set/order-independent noise are byte-exact.
    for p in POL:
        if sorted(data[p]['actions'])==ACTS:
            for a in ACTS:
                assert data[p]['traces'][data[p]['actions'].index(a)]==data['FACTORIAL']['traces'][a]
    return {'family':f,'truth':y,'A':A,'seed':seed,'alias':alias,'policy':data,'rho':float(max(abs(np.linalg.eigvals(A)))),'unique_batteries':len(cache)}
def rows(split,T,ty,NT,Ny,workers):
    jobs=[(*g,a,T,ty,NT,Ny) for g in groups(split) for a in ([False,True] if split=='HELD' else [False])]
    out=[]
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for i,r in enumerate(ex.map(row,jobs,chunksize=2)):
            out.append(r)
            if (i+1)%12==0:print(split,i+1,flush=True)
    return out
def make_x(r,p,k,model):
    base,ks=MODELS[model];hist=r['policy'][p];out=[]
    nb=16+(108 if base=='rich' else 0)
    nf=sum(3 if z=='SpectralRegime' else 2 for z in ks)
    order=sorted(range(k),key=lambda i:(hist['actions'][i],key(hist['traces'][i])))
    for a in ACTS:
        ids=[i for i in order if hist['actions'][i]==a];out.append(len(ids))
        for j in range(k):
            if j>=len(ids):out.extend([0]+[None]*nb+[None]*nf);continue
            i=ids[j];b=hist['records'][i];v=[1]+b['basic']
            if base=='rich':v+=b['rich']
            for field in ks:v.extend(encode_field(b['fields'],field))
            out.extend(v)
    return out
def fit_one(x,y,w):
    a=np.array(x,float);present=np.isfinite(a)
    m=np.array([np.median(a[present[:,i],i]) if present[:,i].any() else 0 for i in range(a.shape[1])])
    v=np.where(present,a,m);mu=v.mean(axis=0);sd=v.std(axis=0);q=sd>1e-10*np.maximum(1,np.abs(mu));sd=np.where(q,sd,1.)
    z=np.where(q,(v-mu)/sd,0)
    clf=LogisticRegression(C=.2,solver='lbfgs',max_iter=2000,tol=1e-9,random_state=0).fit(z,y,sample_weight=w)
    return {'median':m.tolist(),'mean':mu.tolist(),'sd':sd.tolist(),'qualified':q.tolist(),'coef':clf.coef_[0].tolist(),'intercept':float(clf.intercept_[0]),'n_iter':int(clf.n_iter_[0])}
def predict(r,p,k,m,f):
    a=np.array(make_x(r,p,k,m),float);v=np.where(np.isfinite(a),a,np.array(f['median']))
    z=np.where(f['qualified'],(v-np.array(f['mean']))/np.array(f['sd']),0)
    return float(expit(z@np.array(f['coef'])+f['intercept']))
def fit_models(dev):
    y=[r['truth'] for r in dev for p in POL];weights=np.full(len(y),1/len(POL));F={}
    for m in MODELS:
        F[m]={}
        for k in ((2,4) if m in ('BASIC','RICH','BASIC29','RICH29') else (4,)):
            F[m][str(k)]=fit_one([make_x(r,p,k,m) for r in dev for p in POL],y,weights)
    return F
def probs(rows,F):
    return [{p:{m:{k:predict(r,p,int(k),m,f) for k,f in by.items()} for m,by in F.items()} for p in POL} for r in rows]
def stats(rr,pp,thr):
    y=np.array([r['truth'] for r in rr]);o={}
    for p in POL:
        out={}
        for m in pp[0][p]:
            out[m]={}
            for k in pp[0][p][m]:
                a=np.array([q[p][m][k] for q in pp]);br=(a-y)**2;er=(a>=.5)!=y;confidence=np.abs(a-.5);valid=confidence>=thr[p][m][k];sel=np.lexsort((np.arange(len(rr)),-confidence))[:len(rr)//2]
                out[m][k]={'n':len(y),'brier':float(br.mean()),'errors':int(er.sum()),'coverage':float(valid.mean()),'risk':float(er[valid].mean()) if valid.any() else None,'risk50':float(er[sel].mean()) if len(sel) else None}
        o[p]=out
    return o
def gates(rr,pp):
    o=[]
    for i,g in enumerate(P['primary']):
        idx=[j for j,r in enumerate(rr) if not r['alias'] and (g['subset']!='clean_OOD' or r['family'] in OOD)]
        y=np.array([rr[j]['truth'] for j in idx]);l,r=g['left'],g['right'];a=np.array([pp[j][l[0]][l[1]]['4'] for j in idx]);b=np.array([pp[j][r[0]][r[1]]['4'] for j in idx]);d=(a-y)**2-(b-y)**2
        rg=np.random.default_rng(795000+i);obs=float(d.mean());boot=d[rg.integers(len(d),size=(5000,len(d)))].mean(1);perm=(rg.choice([-1,1],size=(19999,len(d)))*d).mean(1)
        o.append(dict(**g,n=len(idx),gain=obs,ci95=np.quantile(boot,[.025,.975]).tolist(),p=float((1+np.sum(perm>=obs))/20000)))
    prev=0
    for rank,i in enumerate(sorted(range(len(o)),key=lambda j:o[j]['p'])):
        prev=max(prev,min(1,(len(o)-rank)*o[i]['p']));g=o[i];g['holm_p']=prev;g['pass']=bool(g['gain']>=.01 and g['ci95'][0]>0 and prev<=.05)
    return o
def main():
    ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['dev','held','replay']);ap.add_argument('--workers',type=int,default=2);a=ap.parse_args()
    assert hashlib.sha256(FROOT.read_bytes()).hexdigest()==P['monolith_sha256']
    if a.mode=='dev':
        assert not (HERE/'HELD.json').exists()
        T,ty,ids=templates_ref();NT,Ny=nominal();dump('REF.json',{'templates':T.tolist(),'labels':ty.tolist(),'nominal':NT.tolist(),'nominal_labels':Ny.tolist(),'groups':ids})
        dev=rows('DEV',T,ty,NT,Ny,a.workers);dump('DEV.json',dev);F=fit_models(dev)
        cal=rows('CAL',T,ty,NT,Ny,a.workers);dump('CAL.json',cal);CP=probs(cal,F)
        th={p:{m:{k:float(np.quantile([abs(q[p][m][k]-.5) for q in CP],.25,method='lower')) for k in F[m]} for m in F} for p in POL}
        dump('fit.json',{'protocol_sha':sha('protocol.json'),'script_sha':sha('s79a.py'),'source_sha':P['monolith_sha256'],'REF_sha':sha('REF.json'),'DEV_sha':sha('DEV.json'),'CAL_sha':sha('CAL.json'),'fits':F,'confidence_threshold':th})
        dump('CAL_predictions.json',CP);dump('environment.json',{'python':sys.version,'platform':platform.platform(),'numpy':np.__version__})
        print('DEV frozen',sha('fit.json'),flush=True);return
    f=load('fit.json');assert all(f[x+'_sha']==sha(n) for x,n in [('protocol','protocol.json'),('script','s79a.py'),('REF','REF.json'),('DEV','DEV.json'),('CAL','CAL.json')])
    ref=load('REF.json');T,ty,NT,Ny=[np.array(ref[k]) for k in ('templates','labels','nominal','nominal_labels')];F=f['fits']
    if a.mode=='held':
        assert not (HERE/'HELD.json').exists()
        rr=rows('HELD',T,ty,NT,Ny,a.workers);dump('HELD.json',rr);pp=probs(rr,F);dump('predictions.json',pp)
        subs={'clean_all':lambda r:not r['alias'],'clean_OOD':lambda r:not r['alias'] and r['family'] in OOD,'clean_seen':lambda r:not r['alias'] and r['family'] not in OOD,'alias_all':lambda r:r['alias']}
        subs.update({'clean_'+fam:lambda r,fam=fam:not r['alias'] and r['family']==fam for fam in P['splits']['HELD']['families']})
        scores={}
        for s,fn in subs.items():
            idx=[i for i,r in enumerate(rr) if fn(r)];scores[s]=stats([rr[i] for i in idx],[pp[i] for i in idx],f['confidence_threshold'])
        c7={};avail={};rank={};sets={}
        for alias in (False,True):
            sub=[r for r in rr if r['alias']==alias]
            c7[str(alias)]={p:{'testable':sum(r['policy'][p]['C7_p'] is not None for r in sub if r['family']=='negative_real'),'reject':sum(r['policy'][p]['C7_p'] is not None and r['policy'][p]['C7_p']<=.05 for r in sub if r['family']=='negative_real')} for p in POL}
            avail[str(alias)]={p:{k:sum(b['fields'][k] is not None for r in sub for b in r['policy'][p]['records']) for k in FIELDS} for p in POL}
            rank[str(alias)]={p:{'declared_full':sum(r['policy'][p]['rank_declared']==4 for r in sub),'actual_full':sum(r['policy'][p]['rank_actual']==4 for r in sub),'mismatch':sum(r['policy'][p]['rank_actual']!=r['policy'][p]['rank_declared'] for r in sub)} for p in POL}
            sets[str(alias)]={p:sum(sorted(r['policy'][p]['actions'])==ACTS for r in sub) for p in POL}
        dump('results.json',{'fit_sha':sha('fit.json'),'held_sha':sha('HELD.json'),'prediction_sha':sha('predictions.json'),'scores':scores,'gates':gates(rr,pp),'C7':c7,'C8':rank,'availability':avail,'complete_factorial':sets,'independent_groups':len(rr)//2,'policy_episodes':len(rr)*len(POL),'recordings':len(rr)*len(POL)*4,'unique_batteries':sum(r['unique_batteries'] for r in rr),'prefix_invariance_checks':len(rr)*len(POL)*3})
        print('HELD done',sha('results.json'),flush=True)
    else:
        rr=load('HELD.json');pp=load('predictions.json');idx=[0,1,24,25,96,97,192,193,240,241,286,287];out=[]
        for i in idx:
            r=rr[i];z=row((r['family'],r['truth'],r['A'],r['seed'],r['alias'],T,ty,NT,Ny));assert r==z and probs([z],F)[0]==pp[i];out.append(i)
        dump('replay.json',{'exact':True,'rows':out,'fit_sha':sha('fit.json'),'held_sha':sha('HELD.json')});print('exact replay',len(out))
if __name__=='__main__':main()
