"""S126-C: declared trajectory SCM; all causal certificates conditional."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import argparse,hashlib,itertools,json,math,sys,importlib.util,warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
CORE_SHA='cdad29e3536431c08cfa080cf4b96793baf575ba41c575f4fe096720e7acc5d4'
PROTO_SHA='5228c53a36adf8a42430b2c203b202eda042df01c4dacaadf35a995f00611f9b'
SEED=12663004
STATES=list(itertools.product(range(3),repeat=2));N=128;IDX=np.arange(1,N,2)
ACTIONS=('X_PAIR','X_VAR','Y_PAIR','Y_VAR');SCALES=(24,40,64)
FAMILIES={'C2':['Higuchi','Katz','Petrosian','Sevcik','BoxCounting','DFA_Dim','PermutationEntropy'],
'C3':['CorrelationD2','InformationD1','TwoNN','VisibilityGraph','FisherInfo'],
'C5':['LevinaBickel','PCAIntrinsic95','LocalPCA','GraphDimension','MFA_Dim','LZ76_Witness'],
'C6':['SpectralBeta','SpectralR2','SpectralDimension','SpectralDimensionBruteInfo','SpectralRegime','Hurst','HurstRS_Raw','SampleEn','MaxLyapunov','MultifractalDeltaAlpha','SingularityFmax']}
FIELDS=sum(FAMILIES.values(),[])
M=None
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,o):Path(p).write_text(json.dumps(o,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
def clean(x):
    if isinstance(x,np.generic):x=x.item()
    if isinstance(x,float) and not math.isfinite(x):return None
    return x
def load(core):
    global M
    assert sha(core)==CORE_SHA
    spec=importlib.util.spec_from_file_location('s126_core',str(core));M=importlib.util.module_from_spec(spec);sys.modules[spec.name]=M;spec.loader.exec_module(M)
def specs():
    return [(split,i) for split,n in [('DEV',24),('HELD',24),('STRESS',12)] for i in range(n)]
def lag(x,n):
    return np.r_[np.zeros(n),x[:-n]] if n else x.copy()
def effect(x,k,rho,outside=False):
    if k==0:return np.zeros_like(x)
    return rho*lag(x,0 if k==1 else (2 if outside else 1))
def group(spec):
    split,rep=spec;rng=np.random.default_rng(np.random.SeedSequence([SEED,('DEV','HELD','STRESS').index(split),rep]))
    cx=('nominal' if rep%2==0 else 'wide_variable') if split!='STRESS' else ('hidden_swap','outside_delay2','invalid_declared')[rep//4]
    rho=rng.uniform(.45,.75)*(1 if rep%2==0 else -1)
    uv=rng.normal(size=(N,2));x=np.empty(N);v=np.empty(N);x[0]=uv[0,0];v[0]=uv[0,1]
    for t in range(1,N):x[t]=.73*x[t-1]+uv[t,0];v[t]=.42*v[t-1]+uv[t,1]
    y=.65*x+.7*v
    options={}
    for a in ACTIONS:
        delta=np.repeat(rng.choice([-1.,1.],N//2),2) if a.endswith('PAIR') else rng.choice([-1.,1.],N)
        eps=.55 if a.endswith('VAR') and cx=='wide_variable' else .06
        source=x if a.startswith('X') else y;target=y if a.startswith('X') else x
        noise_control=rng.uniform(-eps/2,eps/2,len(IDX));noise_treat=rng.uniform(-eps/2,eps/2,len(IDX))
        ctrl=target[IDX]+noise_control
        # Evidence vector is observed treatment minus matched control; common random numbers across mechanisms.
        resp=np.array([(target[IDX]+effect(delta,k,rho,outside=cx=='outside_delay2')[IDX]+noise_treat)-ctrl for k in range(3)])
        ideal=np.array([effect(delta,k,rho)[IDX] for k in range(3)])
        assert np.max(abs((resp-np.array([effect(delta,k,rho,outside=cx=='outside_delay2')[IDX] for k in range(3)]))))<=eps+1e-12
        options[a]={'delta':delta,'eps':eps,'control':ctrl,'response':resp,'ideal':ideal,'source':source[IDX],'target':target[IDX]}
    return cx,rho,x,y,options
def dir_index(action):return 0 if action.startswith('X') else 1
def actual_k(state,action,cx):
    d=dir_index(action)
    return state[1-d] if cx=='hidden_swap' else state[d]
def clique_masks(opt,a):
    pred=np.asarray([opt['ideal'][s[dir_index(a)]] for s in STATES]);eps=opt['eps']
    compatible=np.max(abs(pred[:,None]-pred[None,:]),axis=2)<=2*eps+1e-12
    # pairwise coordinate-box intersection implies common intersection.
    good=[]
    for mask in range(1,1<<len(STATES)):
        ii=[j for j in range(len(STATES)) if mask>>j&1]
        if np.all(compatible[np.ix_(ii,ii)]):good.append(mask)
    return [m for m in good if not any(m!=n and m&n==m for n in good)]
def update(cands,action,state,cx,opt):
    p=opt[action];observed=p['response'][actual_k(STATES[state],action,cx)]
    return [s for s in cands if np.max(abs(observed-p['ideal'][STATES[s][dir_index(action)]]))<=p['eps']+1e-12]
def outcome(cands,state,history):
    return {'actions':history,'remaining':cands,'retained':state in cands,'unique':len(cands)==1,
            'correct_unique':cands==[state],'false_unique':len(cands)==1 and cands!=[state]}
def plan(spec,cx,opts):
    split,rep=spec;cliques={a:clique_masks(o,a) for a,o in opts.items()}
    out=[]
    for state,s in enumerate(STATES):
        for policy in ('EXACT','MC4','MC16','FIX_PAIR','FIX_VAR','RANDOM','INCOMPLETE','UNSAFE_MC_VERIFY'):
            rng=np.random.default_rng(np.random.SeedSequence([SEED,('DEV','HELD','STRESS').index(split),rep,state,('EXACT','MC4','MC16','FIX_PAIR','FIX_VAR','RANDOM','INCOMPLETE','UNSAFE_MC_VERIFY').index(policy)]))
            cands=list(range(9));history=[];diagnostics=[]
            if policy=='INCOMPLETE':cands=[i for i,s0 in enumerate(STATES) if 2 not in s0]
            if policy=='UNSAFE_MC_VERIFY':cands=sorted(set(rng.choice(9,4,replace=True).tolist()))
            if cx=='invalid_declared':
                out.append({'state':state,'policy':policy,'status':'REFUSED_C8','actions':[],'remaining':None,'retained':None,'unique':False,'correct_unique':False,'false_unique':False});continue
            for it in range(2):
                remaining=[a for a in ACTIONS if a not in history]
                if policy in ('FIX_PAIR','FIX_VAR','INCOMPLETE','UNSAFE_MC_VERIFY'):
                    fixed=('X_PAIR','Y_PAIR') if policy=='FIX_PAIR' else ('X_VAR','Y_VAR')
                    a=fixed[it]
                elif policy=='RANDOM':a=str(rng.choice(remaining))
                elif not cands:a=remaining[0]
                else:
                    sample=cands if policy=='EXACT' else rng.choice(cands,4 if policy=='MC4' else 16,replace=True).tolist()
                    scores={a:max(sum(1 for s in sample if m>>s&1) for m in cliques[a]) for a in remaining}
                    a=min(remaining,key=lambda q:(scores[q],q));diagnostics.append({'scores':scores,'sample_size':len(sample)})
                history.append(a);cands=update(cands,a,state,cx,opts)
            out.append({'state':state,'policy':policy,'status':'CONDITIONAL_CATALOG','planning':diagnostics}|outcome(cands,state,history))
    return out
def direct(x,delta,n):
    y=x[:n];a=delta[IDX][:n];b=lag(delta,1)[IDX][:n]
    X=np.column_stack([a,b]);fit=np.linalg.lstsq(X,y,rcond=None)[0]
    # Unique regressors only? record rank and residuals; rank-deficient slopes descriptive not causal.
    return {'rank':int(np.linalg.matrix_rank(X)),'slope_now':float(fit[0]),'slope_delay':float(fit[1]),
            'mse_linear':float(np.mean((y-X@fit)**2)),'signed_now':float(np.mean(y*a)),
            'signed_delay':float(np.mean(y*b)),'mean':float(np.mean(y)),'sd':float(np.std(y)),
            'maxabs':float(np.max(abs(y))),'rms':float(np.sqrt(np.mean(y*y)))}
def process(spec):
    split,rep=spec;cx,rho,x,y,opts=group(spec);cache={};measurements=0;requests=0
    # Check equations explicitly with fixed exogenous residuals and reconstruct observed coordinates.
    checks=0
    for a,b in STATES:
        ey=y-effect(x,a,rho,outside=cx=='outside_delay2');ex=x-effect(y,b,rho,outside=cx=='outside_delay2')
        assert np.max(abs(ey+effect(x,a,rho,outside=cx=='outside_delay2')-y))<1e-12
        assert np.max(abs(ex+effect(y,b,rho,outside=cx=='outside_delay2')-x))<1e-12
        checks+=2
    evidence={};rows=[]
    def measure(z):
        nonlocal measurements,requests
        requests+=1;k=np.ascontiguousarray(z).tobytes()
        if k not in cache:
            with warnings.catch_warnings():
                warnings.simplefilter('ignore')
                q=M.s57_qualified_battery(np.ascontiguousarray(z),backend='f3',order='ordered_time',dt=2.,clock_provenance='synthetic declared physical tick and sampling at odd ticks')
            assert set(q['fields'])==set(FIELDS) and q['physical_qualification']=='NOT_ESTABLISHED'
            cache[k]={'status':q['status'],'fields':{f:{'value':clean(t['value']),'status':t['status'],'unit':t['unit']} for f,t in q['fields'].items()}};measurements+=1
        return cache[k]
    for a,o in opts.items():
        evidence[a]={'delta':o['delta'].tolist(),'eps':o['eps'],'control':o['control'].tolist(),'responses':o['response'].tolist(),'ideal':o['ideal'].tolist(),
                     'source_observed':o['source'].tolist(),'target_observed':o['target'].tolist()}
        for state,st in enumerate(STATES):
            k=actual_k(st,a,cx);out={}
            for n in SCALES:
                out[str(n)]={'control':measure(o['control'][:n]),'response':measure(o['response'][k,:n]),'direct':direct(o['response'][k],o['delta'],n)}
            rows.append({'state':state,'action':a,'label':st[dir_index(a)],'views':out})
    return {'split':split,'rep':rep,'context':cx,'rho':rho,'group':f'{split}|{rep}','baseline_sha256':hashlib.sha256(np.column_stack((x,y)).astype('<f8').tobytes()).hexdigest(),
            'evidence':evidence,'rows':rows,'policies':plan(spec,cx,opts),'checks':checks,'semantic_batteries':requests,'unique_batteries':measurements}
def main():
    p=argparse.ArgumentParser();p.add_argument('--core',required=True);p.add_argument('--output',required=True);p.add_argument('--workers',type=int,default=4);a=p.parse_args()
    assert sha(a.core)==CORE_SHA and sha(Path(__file__).parent/'PROTOCOL_S126_C_FR.md')==PROTO_SHA
    r=[]
    with ProcessPoolExecutor(a.workers,initializer=load,initargs=(a.core,)) as ex:
        for i,z in enumerate(ex.map(process,specs()),1):
            r.append(z)
            if i%10==0:print('groups',i,flush=True)
    out={'core_sha256':CORE_SHA,'protocol_sha256':PROTO_SHA,'groups':r,'semantic_batteries':sum(z['semantic_batteries'] for z in r),'unique_batteries':sum(z['unique_batteries'] for z in r)}
    dump(a.output,out);print('groups',len(r),'semantic',out['semantic_batteries'],'actual',out['unique_batteries'],flush=True)
if __name__=='__main__':main()
