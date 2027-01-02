#!/usr/bin/env python3
"""S118-A conditional interval screening, budgeted inverse exploration."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[k]='1'
from pathlib import Path
import argparse,collections,hashlib,itertools,json,math,platform
import numpy as np
H=Path(__file__).resolve().parent
N=11520
T=np.array([1.,1.25,1.5,2.,4.,8.,16.,32.,64.])
VIEWS={'micro':np.r_[0:3,8:11],'meso':np.r_[3:6,11:14],'macro':np.r_[6:8,14:16],'micro_meso':np.r_[0:6,8:14],'all':np.arange(16)}
P=list(itertools.product(('SINGLE','DUAL'),(0,16,64),('LOCAL','UNIFORM'),range(1,11),(.5,1.,1.5,2.),(.02,.08,.32),(.5,2.),(0.,.06),(0.,.03)))
Q=('M','L','A','D','alpha','lambda','kappa','c','d','R2','R4','R6','P0','P1','P2')
SONDE=('lambda','log_kappa','D_geom','alpha','c_cal','d_cal','support','protocol','reaction','Fourier_.5','Fourier_2')
EPS=np.r_[np.full(16,.03),np.array([.004,.03,.35,.06,.005,.005,.05,.1,.03,.015,.015])]
TOL=1e-11
CHECK=collections.Counter()
def ck(cond,name):
    CHECK[name]+=1
    if not cond:raise AssertionError(name)
def label(t):
    D,a=t[3:5]
    return t+tuple(int(np.sign(D-r)) for r in (2,4,6))+tuple(int(np.sign(D-a*(p+1))) for p in (0,1,2))
MAP=[{v:1<<i for i,v in enumerate(dict.fromkeys(rows))} for rows in zip(*(label(x) for x in P))]
def rowbits(t):return np.array([m.get(v,0) for m,v in zip(MAP,label(t))],dtype=np.uint16)
BITS=np.stack([rowbits(t) for t in P])
POP=np.array([i.bit_count() for i in range(1024)],dtype=np.int16)
def proj(mask):
    ix=np.flatnonzero(mask)
    return np.bitwise_or.reduce(BITS[ix],axis=0) if len(ix) else np.zeros(len(Q),dtype=np.uint16)
def counts(mask):return POP[proj(mask)]
CACHE={}
def qbounds(L,a,k,K=None):
    key=(L,a,k,K)
    if key in CACHE:return CACHE[key]
    j=np.arange(L//2+1);m=np.full(len(j),2.);m[0]=1.;m[-1]=1.
    w=(4*np.sin(np.pi*j/L)**2)**(a/2)
    end=len(j) if K is None else min(K+1,len(j))
    v=np.sum(np.exp(-k*T[:,None]*w[None,:end])*m[None,:end],axis=1)/L
    if end==len(j):u=v
    else:u=v+(L-float(m[:end].sum()))/L*np.exp(-k*T*w[end])
    CACHE[key]=(v,u)
    return v,u
def reaction(M,l,t):
    return np.exp(-l*t) if M=='SINGLE' else .7*np.exp(-l*t)+.3*np.exp(-4*l*t)
def predict(t,K=None):
    M,L,A,D,a,l,k,c,d=t
    r=reaction(M,l,T); rr=np.log(r[1:]/r[0])
    if A=='LOCAL':
        if L==0:lo=hi=-(D/a)*np.log(T[1:])
        else:
            v,u=qbounds(L,a,k,K);lo=D*(np.log(v[1:])-np.log(u[0]));hi=D*(np.log(u[1:])-np.log(v[0]))
        low=rr+lo;high=rr+hi
    else:low=high=rr
    add=np.r_[c*(T[1:]-1),(c+d)*(T[1:]-1)]
    predlo=np.tile(low,2)+add;predhi=np.tile(high,2)+add
    extra=[l,math.log(k),D,a,c,d,-1. if L==0 else math.log(L),float(A!='LOCAL'),math.log(float(reaction(M,l,np.array(8.))/reaction(M,l,np.array(1.)))),l+k*.5**a,l+k*2**a]
    return np.r_[predlo,extra],np.r_[predhi,extra]
def costs(t,K=None):
    M,L,A,*_=t;base=16+9*(1 if M=='SINGLE' else 2)
    if L==0 or A=='UNIFORM':return base,True
    full=base+9*(L//2+1)
    if K is None or K>=L//2:return full,True
    c=base+9*(K+2)+16
    return (full,True) if c>=full else (c,False)
def build():
    mat=np.stack([predict(t)[0] for t in P])
    fullc=np.array([costs(t)[0] for t in P])
    fast={}
    for K in (1,2,4,8):
        ff=[costs(t,K) for t in P];c=np.array([x[0] for x in ff]);ex=np.array([x[1] for x in ff])
        lo=[];hi=[]
        for i,t in enumerate(P):
            v,u=predict(t,None if ex[i] else K);lo.append(v);hi.append(u)
        lo=np.stack(lo);hi=np.stack(hi)
        # all coordinates, robust contained in Fast intervals across every candidate
        ck(np.all(lo<=mat+TOL) and np.all(mat<=hi+TOL),'enclosure_matrix')
        ck(np.all(lo[ex]==mat[ex]) and np.all(hi[ex]==mat[ex]),'exact_fast_cells')
        fast[K]=(lo,hi,c,ex)
    return mat,fullc,fast
def stratified():
    rng=np.random.default_rng(11800031);g=collections.defaultdict(list)
    for i,t in enumerate(P):g[t[:4]].append(i)
    buckets=[rng.permutation(g[k]) for k in sorted(g)]
    # same number of states in each (M,L,A,D) stratum
    return np.stack(buckets,axis=1).ravel()
def prefix(order,cost,budget):
    cs=np.cumsum(cost[order]);n=int(np.searchsorted(cs,budget,side='right'))
    return order[:n],int(cs[n-1]) if n else 0
def mask_views(ok):return {v:np.all(ok[:,ix],axis=1) for v,ix in VIEWS.items()}
def robust_eval(yy,exact_works,cost,order,budget):
    ix,spent=prefix(order,cost,budget)
    tested=np.zeros(N,dtype=bool);tested[ix]=True
    return {'spent':spent,'calls':len(ix),'fast_calls':0,'robust_calls':len(ix),'complete':tested,'safe':{v:(~tested)|work for v,work in exact_works.items()},'naive':{v:tested&work for v,work in exact_works.items()}}
def fast_eval(y,exact_works,fullcost,fd,K,screen,esc,budget,strat):
    lo,hi,cc,ex=fd[K]
    order=strat if screen=='strat' else strat[np.argsort(cc[strat],kind='stable')]
    ix,spent=prefix(order,cc,budget);screened=np.zeros(N,dtype=bool);screened[ix]=True
    # Fast predictions accessed only for selected (paid) indices.
    ok=(lo[ix,:16]<=y[:16]+EPS[:16]+TOL)&(hi[ix,:16]>=y[:16]-EPS[:16]-TOL)
    works_local=mask_views(ok)
    safe={v:np.ones(N,dtype=bool) for v in VIEWS}
    for v in VIEWS:safe[v][ix]=works_local[v]
    # exact Fast evaluations and full-view survivors eligible to refine
    complete=screened&ex
    eligible=screened&~ex&safe['all']
    ei=np.flatnonzero(eligible)
    if esc=='distance' and len(ei):
        discrepancy=np.max(np.abs(.5*(lo[ei,:16]+hi[ei,:16])-y[:16])/EPS[:16],axis=1)
        rank=np.argsort(-discrepancy/fullcost[ei],kind='stable');ei=ei[rank]
    elif esc=='fixed':ei=strat[eligible[strat]]
    ri,more=prefix(ei,fullcost,budget-spent);complete[ri]=True;spent+=more
    for v in VIEWS:safe[v][ri]=exact_works[v][ri]
    return {'spent':spent,'calls':len(ix)+len(ri),'fast_calls':int(np.sum(~ex[ix])),'robust_calls':len(ri)+int(np.sum(ex[ix])),'complete':complete,'safe':safe}
def score(out,exact):
    v='all';cc=counts(out['safe'][v])-counts(exact[v]);ck(np.all(cc>=0),'dev_safe_projection')
    return int(cc.sum()),int(np.sum(out['safe'][v])-np.sum(exact[v])),out['spent']
def excluded_prior():
    # prior reserve base states and independently sampled adversarial states from S117.
    z=set(map(int,np.random.default_rng(11700017).choice(N,320,replace=False)))
    a=[i for i,t in enumerate(P) if i not in z and t[0]=='SINGLE' and t[2]=='UNIFORM' and t[5]==.32 and t[7]==0 and t[3]<=9]
    z.update(map(int,np.random.default_rng(11700061).choice(a,48,replace=False)))
    return z
def generate_worlds(indices,kinds,rng):
    out=[]
    for idx,kind in zip(indices,kinds):
        t=list(P[idx]);truth=int(idx)
        if kind=='alpha_off':t[4]=1.25;truth=None
        elif kind=='support_off':t[1]=32;t[2]='LOCAL';truth=None
        t=tuple(t);y=predict(t)[0]+rng.uniform(-1,1,len(EPS))*EPS
        if kind=='hidden_common':y[:16]+=.24*np.tile(T[1:]-1,2)
        out.append((kind,t,truth,y))
    return out
def exact_works(mat,y):
    return mask_views(np.abs(mat[:,:16]-y[:16])<=EPS[:16]+TOL)
def exact_result(works,full_cost):return {'spent':full_cost,'calls':N,'fast_calls':0,'robust_calls':N,'safe':works,'complete':np.ones(N,dtype=bool)}
def summary_item():
    return {'worlds':0,'spent':0,'calls':0,'fast_calls':0,'robust_calls':0,'question':{q:{'sum_cardinality':0,'sum_oracle_excess':0,'singleton_projection':0,'decided_complete':0,'abstain_incomplete':0,'wrong_complete_singleton_vs_truth':0,'wrong_projection_singleton_vs_truth':0,'naive_false_singleton':0,'naive_wrong_singleton_vs_truth':0,'naive_singleton':0} for q in Q},'sum_set':0,'sum_extra_states':0,'empty':0,'oracle_empty':0,'naive_empty_despite_oracle_nonempty':0,'truth_state_in_safe':0,'truth_state_complete':0,'incomplete_nonempty':0}
def update(rec,out,works,tb,truth):
    for v in VIEWS:
        r=rec[v];s=out['safe'][v];e=works[v];completed=out['complete'];pr=proj(s);erp=proj(e);sc=POP[pr];ec=POP[erp]
        ck(not np.any(e&~s),'safe_superset')
        ck(not np.any(s&completed&~e),'completed_excludes_bad')
        ck(not np.any(s&completed&~e),'exact_restriction')
        fully=not np.any(s&~completed)
        r['worlds']+=1;r['spent']+=out['spent'];r['calls']+=out['calls'];r['fast_calls']+=out['fast_calls'];r['robust_calls']+=out['robust_calls']
        r['sum_set']+=int(s.sum());r['sum_extra_states']+=int(s.sum()-e.sum());r['empty']+=int(not s.any());r['oracle_empty']+=int(not e.any());r['incomplete_nonempty']+=int(s.any() and not fully)
        if truth is not None:r['truth_state_in_safe']+=int(s[truth]);r['truth_state_complete']+=int(s[truth] and completed[truth])
        naive=proj(out['naive'][v]) if 'naive' in out else np.zeros(len(Q),dtype=np.uint16)
        nc=POP[naive]
        if 'naive' in out:r['naive_empty_despite_oracle_nonempty']+=int(not out['naive'][v].any() and e.any())
        for j,q in enumerate(Q):
            a=r['question'][q];a['sum_cardinality']+=int(sc[j]);a['sum_oracle_excess']+=int(sc[j]-ec[j]);a['singleton_projection']+=int(sc[j]==1)
            a['decided_complete']+=int(sc[j]==1 and fully);a['abstain_incomplete']+=int(s.any() and not fully)
            if sc[j]==1:
                a['wrong_projection_singleton_vs_truth']+=int(not(pr[j]&tb[j]))
                a['wrong_complete_singleton_vs_truth']+=int(fully and not(pr[j]&tb[j]))
                ck(ec[j]<=1,'no_conflicting_safe_singleton')
            if 'naive' in out and nc[j]==1:
                a['naive_singleton']+=1;a['naive_false_singleton']+=int(ec[j]>1);a['naive_wrong_singleton_vs_truth']+=int(not(naive[j]&tb[j]))
    ck(not np.any(out['safe']['micro_meso'] & ~(out['safe']['micro']&out['safe']['meso'])),'monotone_12')
    ck(not np.any(out['safe']['all'] & ~(out['safe']['micro_meso']&out['safe']['macro'])),'monotone_123')
def window(v,l,eps):
    ix=np.sort(v);start=np.unique(ix);end=start+2*eps+2*TOL
    n=int(np.max(np.searchsorted(ix,end,side='right')-np.searchsorted(ix,start-TOL,side='left')))
    z=np.zeros(len(start),dtype=int)
    for x in np.unique(l):
        sv=np.sort(v[l==x]);z+=(np.searchsorted(sv,end,side='right')-np.searchsorted(sv,start-TOL,side='left'))>0
    return int(z.max()),n
def choose(mask,mat,q):
    ix=np.flatnonzero(mask)
    if not len(ix):return None
    j=Q.index(q);ls=BITS[ix,j]
    return min(range(11),key=lambda f:(*window(mat[ix,16+f],ls,EPS[16+f]),f))
def plan_eval(mask,works,mat,y,q,truthbits,truth,rec,method):
    sel=(0 if mask.any() else None) if method=='fixed_lambda' else choose(mask,mat,q)
    rec['worlds']+=1
    if sel is None:rec['no_choice']+=1;return
    rec['selection'][SONDE[sel]]+=1
    actual=works['micro_meso']&(np.abs(mat[:,16+sel]-y[16+sel])<=EPS[16+sel]+TOL)
    j=Q.index(q);bits=int(proj(actual)[j]);count=bits.bit_count()
    rec['sum_projection_after']+=count;rec['decided']+=int(count==1);rec['wrong_conditional_singleton']+=int(count==1 and not(bits&int(truthbits[j])));rec['oracle_empty_after']+=int(not actual.any())
    if truth is not None:rec['true_state_retained']+=int(actual[truth])
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output-dir',type=Path,default=H);ap.add_argument('--only-dev',action='store_true');ap.add_argument('--held-only',action='store_true');args=ap.parse_args();outdir=args.output_dir;outdir.mkdir(parents=True,exist_ok=True)
    ck(len(P)==N,'catalogue')
    mat,fullcost,fd=build();strat=stratified();cheap=strat[np.argsort(fullcost[strat],kind='stable')]
    budgets={str(v):int(v*fullcost.sum()) for v in (.25,.5,.75)}
    rng=np.random.default_rng(11800017);elig=np.array([i for i in range(N) if i not in excluded_prior()]);dev_ix=rng.choice(elig,48,replace=False);dev_worlds=generate_worlds(dev_ix,['DEV']*48,rng)
    choices={}
    for b,budget in budgets.items():
        records=[]
        for K,screen,esc in itertools.product((1,2,4,8),('strat','cost'),('distance','fixed')):
            sc=np.zeros(3,dtype=np.int64)
            for _,t,truth,y in dev_worlds:
                exact=exact_works(mat,y)
                z=fast_eval(y,exact,fullcost,fd,K,screen,esc,budget,strat)
                sc+=score(z,exact)
            records.append({'K':K,'screen':screen,'escalate':esc,'score':[int(x) for x in sc]})
        best=min(records,key=lambda r:tuple(r['score']))
        choices[b]={'selected':best,'dev_all':records}
    frozen={'scope':'DEV_ONLY','dev_worlds':48,'dev_indices_sha256':hashlib.sha256(np.asarray(dev_ix,dtype='<i8').tobytes()).hexdigest(),'budget':budgets,'selected':choices,'cost_model':'declared operation units'}
    dpath=outdir/'DEV_SELECTION.json';raw=json.dumps(frozen,sort_keys=True,allow_nan=False,separators=(',',':'))+'\n'
    if args.held_only:
        ck(dpath.read_text()==raw,'frozen_dev_replay')
    else:dpath.write_text(raw)
    # external freeze by caller before this command if --held-only; default sequential replay permitted.
    if args.only_dev:
        print(json.dumps({'selected':{k:v['selected'] for k,v in choices.items()},'checks':dict(CHECK),'budget':budgets,'full_cost':int(fullcost.sum())},indent=2));return
    elig2=np.setdiff1d(elig,dev_ix);held_ix=rng.choice(elig2,132,replace=False);kinds=['nominal']*96+['alpha_off']*12+['support_off']*12+['hidden_common']*12
    worlds=generate_worlds(held_ix,kinds,rng)
    pol=('ROBUST_STRATIFIED','ROBUST_CHEAP_FIRST','MC_UNIFORM','FAST_ROBUST','EXACT')
    agg={k:{b:{m:{v:summary_item() for v in VIEWS} for m in pol} for b in budgets} for k in sorted(set(kinds))}
    signed={b:{m:{v:{q:[0,0,0] for q in Q} for v in VIEWS} for m in pol if m not in ('FAST_ROBUST','EXACT')} for b in budgets}
    planner_methods=['EXACT','FAST_ROBUST','ROBUST_STRATIFIED','ROBUST_CHEAP_FIRST','MC_UNIFORM','MC_NAIVE','fixed_lambda']
    planq=('M','D','alpha','R4','A')
    plans={k:{q:{m:{'worlds':0,'no_choice':0,'selection':{s:0 for s in SONDE},'sum_projection_after':0,'decided':0,'wrong_conditional_singleton':0,'oracle_empty_after':0,'true_state_retained':0} for m in planner_methods} for q in planq} for k in sorted(set(kinds))}
    mc_rng=np.random.default_rng(11800043)
    alias=collections.Counter();alias_t1=('SINGLE',0,'LOCAL',2,1.,.02,.5,0.,.03);alias_t2=('SINGLE',0,'LOCAL',4,2.,.08,2.,.06,.03)
    ck(np.max(np.abs(predict(alias_t1)[0][:16]-predict(alias_t2)[0][:16]))<1e-12,'exact_alias')
    for i,(kind,t,truth,y) in enumerate(worlds):
        exact=exact_works(mat,y);tb=rowbits(t);mcorder=mc_rng.permutation(N)
        if kind=='nominal':
            ck(all(works[truth] for works in exact.values()),'nominal_truth_oracle')
        for b,budget in budgets.items():
            c=choices[b]['selected'];outs={
             'EXACT':exact_result(exact,int(fullcost.sum())),
             'ROBUST_STRATIFIED':robust_eval(y,exact,fullcost,strat,budget),
             'ROBUST_CHEAP_FIRST':robust_eval(y,exact,fullcost,cheap,budget),
             'MC_UNIFORM':robust_eval(y,exact,fullcost,mcorder,budget),
             'FAST_ROBUST':fast_eval(y,exact,fullcost,fd,c['K'],c['screen'],c['escalate'],budget,strat)}
            for m,o in outs.items():
                if m!='EXACT':ck(o['spent']<=budget,'budget')
                update(agg[kind][b][m],o,exact,tb,truth)
                if kind=='nominal':ck(all(safe[truth] for safe in o['safe'].values()),'nominal_truth_safe')
            if kind=='nominal':
                for m in signed[b]:
                    for v in VIEWS:
                        z=counts(outs['FAST_ROBUST']['safe'][v])-counts(outs[m]['safe'][v])
                        for j,q in enumerate(Q):signed[b][m][v][q][int(np.sign(z[j]))+1]+=1
            if b=='0.5':
                for q in planq:
                    for m in planner_methods:
                        if m=='fixed_lambda':mask=exact['micro_meso']
                        elif m=='MC_NAIVE':mask=outs['MC_UNIFORM']['naive']['micro_meso']
                        else:mask=outs[m]['safe']['micro_meso']
                        plan_eval(mask,exact,mat,y,q,tb,truth,plans[kind][q][m],m)
    output={'scope':'SYNTHETIC_DECLARED_COST_NO_PHYSICAL_CERTIFICATION','software_changed':False,'monolith_sha256':'4aa04a6f4fcc9ae2c433c0d68db228ac2fa7b4ccd1dba9ff667782db6373598a','N':N,'held_worlds':len(worlds),'nominal_worlds':96,'budgets':budgets,'full_robust_cost':int(fullcost.sum()),'DEV_selection_sha256':hashlib.sha256(raw.encode()).hexdigest(),'selected':{k:v['selected'] for k,v in choices.items()},'fast_costs':{str(k):int(v[2].sum()) for k,v in fd.items()},'checks':dict(CHECK),'total_checks':sum(CHECK.values()),'signed_fast_vs_robust_ORDER_minus_tie_plus':signed,'aggregate':agg,'plans':plans,'versions':{'python':platform.python_version(),'numpy':np.__version__}}
    (outdir/'results.json').write_text(json.dumps(output,allow_nan=False,sort_keys=True,separators=(',',':'))+'\n')
    print(json.dumps({'checks':output['total_checks'],'selected':output['selected'],'budgets':budgets,'costs':output['fast_costs'],'nominal_all':{b:{m:{k:v['all'][k] for k in ('spent','calls','fast_calls','robust_calls','sum_set','sum_extra_states','incomplete_nonempty','naive_empty_despite_oracle_nonempty')}|{'D':v['all']['question']['D'],'R4':v['all']['question']['R4']} for m,v in aa.items()} for b,aa in agg['nominal'].items()}},indent=2))
if __name__=='__main__':main()
