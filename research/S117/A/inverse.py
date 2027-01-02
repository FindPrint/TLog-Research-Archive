#!/usr/bin/env python3
"""S117-A exact compatible sets vs inverse-MC subsets. Entirely synthetic."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[k]='1'
from pathlib import Path
import argparse,collections,itertools,math,json,platform
import numpy as np
from scipy.special import logsumexp

OUT=Path(__file__).resolve().parent
DVAL=tuple(range(1,11));AVAL=(.5,1.,1.5,2.);LVAL=(0,16,64)
MVAL=('SINGLE','DUAL');ACQ=('LOCAL','UNIFORM');LAM=(.02,.08,.32);KAP=(.5,2.);CVAL=(0.,.06);DIF=(0.,.03)
TIMES=np.array([1.25,1.5,2.,4.,8.,16.,32.,64.])
LEVELS={'micro':np.r_[0:3,8:11],'meso':np.r_[3:6,11:14],'macro':np.r_[6:8,14:16],
        'micro_meso':np.r_[0:6,8:14],'all':np.arange(16)}
FEATURES=('lambda','log_kappa','D_geom','alpha','c_cal','d_cal','support','protocol','reaction','Fourier_.5','Fourier_2')
EPS=np.r_[np.full(16,.03),np.array([.004,.03,.35,.06,.005,.005,.05,.1,.03,.015,.015])]
PARAMS=('M','L','A','D','alpha','lambda','kappa','c','d')
QUESTIONS=PARAMS+('R2','R4','R6','P0','P1','P2')
PLANQ=('D','M','A','R4','alpha')
N=2*3*2*10*4*3*2*2*2
CHECKS=0
def ck(x,msg):
    global CHECKS
    CHECKS+=1
    if not x: raise AssertionError(str(msg))
def reaction(M,lam,t):
    if M=='SINGLE':return -lam*t
    if M=='DUAL':return logsumexp(np.array([np.log(.7)-lam*t,np.log(.3)-4*lam*t]),axis=0)
    if M=='TRIPLE':return logsumexp(np.array([np.log(.6)-lam*t,np.log(.3)-4*lam*t,np.log(.1)-9*lam*t]),axis=0)
    raise ValueError(M)

def predict(theta):
    M,L,A,D,a,l,k,c,d=theta
    t=np.r_[1.,TIMES]
    lr=reaction(M,l,t)
    if A=='LOCAL':
        if L==0: lr=lr-(D/a)*np.log(k*t)
        else:
            j=np.arange(L)
            om=(4*np.sin(np.pi*j/L)**2)**(a/2)
            q=np.exp(-k*t[:,None]*om).mean(axis=1)
            lr=lr+D*np.log(q)
    lr=np.diff(lr,prepend=lr[0]).cumsum()[1:]
    out=np.r_[lr+c*(TIMES-1),lr+(c+d)*(TIMES-1)]
    extra=[l,math.log(k),D,a,c,d,-1. if L==0 else math.log(L),float(A!='LOCAL'),
           float(reaction(M,l,np.array(8.))-reaction(M,l,np.array(1.))),
           l+k*.5**a,l+k*2.**a]
    return np.r_[out,extra]

def labels(theta):
    M,L,A,D,a,l,k,c,d=theta
    return theta+tuple(int(np.sign(D-r)) for r in (2,4,6))+tuple(int(np.sign(D-a*(p+1))) for p in (0,1,2))

def bit_hist(labels_array):
    if len(labels_array)==0:return np.zeros(len(QUESTIONS),dtype=np.uint16)
    return np.bitwise_or.reduce(labels_array,axis=0)
def popcounts(bits):
    return np.array([int(b).bit_count() for b in bits],dtype=np.int16)
def sparse(o):return {k:int(v) for k,v in o.items()}
def aggq():return {'n':0,'sum_cardinality':0,'singleton':0,'known_truth':0,'truth_excluded':0,'wrong_singleton':0,'nonempty':0}
def levelrec():return {'n':0,'exact_empty':0,'sum_candidates':0,'question':{q:aggq() for q in QUESTIONS},'mc':{str(b):{'draws':0,'empty_when_exact_nonempty':0,'exact_nonempty_draws':0,'truth_state_missed':0,'true_state_in_exact_draws':0,'expected_empty_sum':0.,'question':{q:{'draws':0,'mc_false_singleton':0,'mc_singletons':0,'truth_projection_missed_when_exact_has_truth':0,'exact_truth_projection_draws':0,'wrong_singleton':0,'same_projection':0} for q in QUESTIONS}} for b in (64,256,1024)}}

def update_exact(r,bits,tbits,cards,valid):
    r['n']+=1;r['exact_empty']+=int(not valid)
    for j,q in enumerate(QUESTIONS):
        s=r['question'][q];s['n']+=1;s['sum_cardinality']+=int(cards[j]);s['singleton']+=int(cards[j]==1);s['nonempty']+=int(cards[j]>0)
        if tbits[j]!=0:
            s['known_truth']+=1;s['truth_excluded']+=int((bits[j]&tbits[j])==0);s['wrong_singleton']+=int(cards[j]==1 and (bits[j]&tbits[j])==0)
        else:s['wrong_singleton']+=int(cards[j]==1)

def pmiss(K,b):
    if K==0:return 1.
    if N-K<b:return 0.
    # product is probability of no marked item in b successive draws
    return math.exp(math.fsum(math.log1p(-K/(N-j)) for j in range(b)))

def score_window(values,lab,eps):
    """Worst cardinality of question and population over all real measurements."""
    if len(values)==0:return (0,0)
    order=np.argsort(values,kind='stable');v=values[order];ls=lab[order]
    freq=collections.Counter();j=0;maxq=0;maxn=0
    for i in range(len(v)):
        while j<len(v) and v[j]-v[i]<=2*eps+2e-11:
            freq[int(ls[j])]+=1;j+=1
        maxq=max(maxq,len(freq));maxn=max(maxn,j-i)
        freq[int(ls[i])]-=1
        if freq[int(ls[i])]==0:del freq[int(ls[i])]
    return maxq,maxn

def choice(indices,mat,bits,j):
    if not len(indices):return None
    return min(range(len(FEATURES)),key=lambda f:(*score_window(mat[indices,16+f],bits[indices,j],EPS[16+f]),f))

def planrec():
    return {'worlds':0,'no_choice':0,'measured':0,'sum_initial_questions':0,'sum_final_questions':0,'decided':0,'wrong_conditional_singleton':0,'known_truth':0,'truth_after':0,'true_state_present_after':0,'present_true_state_prior':0,'selection_hist':{f:0 for f in FEATURES}}
def main():
    global CHECKS
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,default=OUT/'results.json');args=ap.parse_args()
    catalogue=list(itertools.product(MVAL,LVAL,ACQ,DVAL,AVAL,LAM,KAP,CVAL,DIF));ck(len(catalogue)==N,'N')
    labelvalues=[list(dict.fromkeys(x)) for x in zip(*(labels(t) for t in catalogue))]
    maps=[{v:1<<i for i,v in enumerate(vals)} for vals in labelvalues]
    def tbits(t):return np.array([mp.get(v,0) for mp,v in zip(maps,labels(t))],dtype=np.uint16)
    bits=np.stack([tbits(t) for t in catalogue]);mat=np.stack([predict(t) for t in catalogue])
    ck(np.all(np.isfinite(mat)),'finite')
    # Exact constructive aliases, compare all temporal observations.
    xa=('SINGLE',0,'LOCAL',2,1.,.02,.5,0.,.03)
    xb=('SINGLE',0,'LOCAL',4,2.,.08,2.,.06,.03)
    ua=('SINGLE',0,'UNIFORM',1,.5,.02,.5,0.,0.)
    ub=('SINGLE',64,'UNIFORM',10,2.,.08,2.,.06,0.)
    alias=[{'pair':[x,y],'max_temporal_difference':float(np.max(np.abs(predict(x)[:16]-predict(y)[:16]))),'differing_questions':[q for q,v,w in zip(QUESTIONS,labels(x),labels(y)) if v!=w]} for x,y in ((xa,xb),(ua,ub))]
    ck(all(z['max_temporal_difference']<1e-12 for z in alias),'analytic aliases')
    kinds=('nominal','lambda_off','alpha_off','support_off','mechanism_off','hidden_bias')
    rng=np.random.default_rng(11700017)
    # All worlds selected before evaluating inverse; no overlap in base states.
    base_ix=rng.choice(N,320,replace=False)
    worlds=[]
    offdefs={'lambda_off':(5,.05),'alpha_off':(4,1.25),'mechanism_off':(0,'TRIPLE')}
    start=0
    for kind,nn in zip(kinds,(144,32,32,32,32,48)):
        for idx in base_ix[start:start+nn]:
            t=list(catalogue[idx]);truth_idx=int(idx)
            if kind in offdefs:t[offdefs[kind][0]]=offdefs[kind][1];truth_idx=None
            elif kind=='support_off':t[1]=32;t[2]='LOCAL';truth_idx=None
            t=tuple(t);y=predict(t)+rng.uniform(-1,1,len(EPS))*EPS
            if kind=='hidden_bias':y[:8]+=.10*(TIMES-1)
            worlds.append((kind,t,truth_idx,y))
        start+=nn
    ck(len(worlds)==320,'world count')
    stats={k:{n:levelrec() for n in LEVELS} for k in kinds}
    plans={k:{q:{m:planrec() for m in ('exact','fixed_lambda','mc256')} for q in PLANQ} for k in kinds}
    witness=[];mc_rng=np.random.default_rng(11700031)
    for i,(kind,t,truth_idx,y) in enumerate(worlds):
        tbs=tbits(t);ok=np.abs(mat-y)<=EPS+1e-11
        masks={n:np.all(ok[:,ix],axis=1) for n,ix in LEVELS.items()}
        ck(np.array_equal(masks['micro_meso'],masks['micro']&masks['meso']),('intersect12',i))
        ck(np.array_equal(masks['all'],masks['macro']&masks['meso']&masks['micro']),('intersect123',i))
        exact={n:np.flatnonzero(z) for n,z in masks.items()}
        ebits={n:bit_hist(bits[ix]) for n,ix in exact.items()}
        ecards={n:popcounts(b) for n,b in ebits.items()}
        if kind=='nominal':
            for n in LEVELS:
                ck(masks[n][truth_idx],('exact truth',i,n))
                ck(np.all(ebits[n]&tbs),('projection truth',i,n))
        for n in LEVELS:
            r=stats[kind][n];r['sum_candidates']+=len(exact[n]);update_exact(r,ebits[n],tbs,ecards[n],len(exact[n])>0)
        if kind!='nominal' and len(exact['all']) and (np.any((ecards['all']==1)&((ebits['all']&tbs)==0))):
            if len([w for w in witness if w['kind']==kind])<3:
                wrong=[q for j,q in enumerate(QUESTIONS) if ecards['all'][j]==1 and not(ebits['all'][j]&tbs[j])]
                sols={q:[v for v,b in zip(labelvalues[j],[1<<k for k in range(len(labelvalues[j]))]) if ebits['all'][j]&b] for j,q in enumerate(QUESTIONS)}
                witness.append({'kind':kind,'truth':list(t),'catalogue_compatible_count':len(exact['all']),'wrong_singleton_questions':wrong,'projection':sols})
        # Same random permutation for each B, repetition, and all measurement levels.
        plan_mc=None
        for rep in range(12):
            sampled=mc_rng.choice(N,1024,replace=False)
            for b in (64,256,1024):
                ix=sampled[:b]
                for n in LEVELS:
                    subset=ix[masks[n][ix]]
                    if b==256 and rep==0 and n=='micro_meso':plan_mc=subset.copy()
                    z=bit_hist(bits[subset]);cards=popcounts(z);e=ebits[n];c=ecards[n];r=stats[kind][n]['mc'][str(b)];r['draws']+=1
                    r['exact_nonempty_draws']+=int(len(exact[n])>0);r['empty_when_exact_nonempty']+=int(len(subset)==0 and len(exact[n])>0)
                    if len(exact[n])>0:r['expected_empty_sum']+=pmiss(len(exact[n]),b)
                    if truth_idx is not None and masks[n][truth_idx]:
                        r['true_state_in_exact_draws']+=1;r['truth_state_missed']+=int(truth_idx not in subset)
                    if np.any(z & np.bitwise_not(e)):raise AssertionError('MC not subset')
                    for j,q in enumerate(QUESTIONS):
                        rq=r['question'][q];rq['draws']+=1;rq['mc_false_singleton']+=int(cards[j]==1 and c[j]>1);rq['mc_singletons']+=int(cards[j]==1)
                        if e[j]&tbs[j]:
                            rq['exact_truth_projection_draws']+=1;rq['truth_projection_missed_when_exact_has_truth']+=int(not(z[j]&tbs[j]))
                        rq['wrong_singleton']+=int(cards[j]==1 and not(z[j]&tbs[j]))
                        rq['same_projection']+=int(z[j]==e[j])
        # One independent supplementary acquisition chosen by minimax.
        cur=exact['micro_meso']
        if plan_mc is None: raise AssertionError()
        for q in PLANQ:
            j=QUESTIONS.index(q)
            for method in ('exact','fixed_lambda','mc256'):
                r=plans[kind][q][method];r['worlds']+=1
                if method=='exact':selected=choice(cur,mat,bits,j)
                elif method=='fixed_lambda':selected=0 if len(cur)>0 else None
                else:selected=choice(plan_mc,mat,bits,j)
                if selected is None:r['no_choice']+=1;continue
                # Evaluate all chosen observations against exact catalogue, including MC-planned sensor.
                aft=cur[ok[cur,16+selected]]
                pbits=bit_hist(bits[aft]);card=int(pbits[j]).bit_count()
                r['measured']+=1;r['sum_initial_questions']+=int(ecards['micro_meso'][j]);r['sum_final_questions']+=card;r['decided']+=int(card==1);r['wrong_conditional_singleton']+=int(card==1 and not(pbits[j]&tbs[j]));r['selection_hist'][FEATURES[selected]]+=1
                if tbs[j]:
                    r['known_truth']+=1;r['truth_after']+=int(bool(pbits[j]&tbs[j]))
                if truth_idx is not None and masks['micro_meso'][truth_idx]:
                    r['present_true_state_prior']+=1;r['true_state_present_after']+=int(truth_idx in aft)
                if kind=='nominal': ck(truth_idx in aft,('acquisition true',i,q,method,selected))
    # Exact hypergeometric probability, independent 10k draws.
    rare=[];rg=np.random.default_rng(11700043)
    for K,b in itertools.product((1,2,4,16,64),(64,256,1024)):
        p=pmiss(K,b);emp=float((rg.hypergeometric(K,N-K,b,10000)==0).mean())
        ck(abs(emp-p)<.025,('rare',K,b,p,emp))
        rare.append({'K':K,'B':b,'exact_miss':p,'empirical_10000':emp})
    r={'status':'SYNTHETIC_CONDITIONAL_COMPATIBLE_SETS_ONLY','software_changed':False,'reference4_universal':False,'N':N,'worlds':len(worlds),'levels':{n:ix.tolist() for n,ix in LEVELS.items()},'features':list(FEATURES),'eps':EPS.tolist(),'questions':list(QUESTIONS),'checks':CHECKS,'exact_aliases':alias,'stats':stats,'plans':plans,'rare_hypotheses':rare,'conditional_wrong_singleton_examples':witness,'versions':{'python':platform.python_version(),'numpy':np.__version__}}
    # Compact aggregate only, no private or individual real observations.
    args.output.write_text(json.dumps(r,sort_keys=True,allow_nan=False,separators=(',',':'))+'\n')
    print(json.dumps({'checks':CHECKS,'worlds':len(worlds),'N':N,'exact_aliases':alias,'nominal':{n:{'empty':stats['nominal'][n]['exact_empty'],'mean_candidates':stats['nominal'][n]['sum_candidates']/144,'q_singletons':{q:v['singleton'] for q,v in stats['nominal'][n]['question'].items()},'B256':{k:v for k,v in stats['nominal'][n]['mc']['256'].items() if k!='question'}} for n in LEVELS},'out_catalogue':{k:{'empty':stats[k]['all']['exact_empty'],'wrong_singletons':{q:s['wrong_singleton'] for q,s in stats[k]['all']['question'].items()}} for k in kinds if k!='nominal'},'planning':plans['nominal'],'rare':rare},indent=2))
if __name__=='__main__':main()
