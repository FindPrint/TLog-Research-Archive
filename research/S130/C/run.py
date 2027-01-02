"""S130-C: cost-constrained conditional acquisition in a declared SCM."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import argparse,hashlib,itertools,json,math
from pathlib import Path
import numpy as np
SEED=13093071
CORE_SHA='d78ab009da529acaa4314c6780284ee75a9424d6ebd9e9b67fb5fefc3f39a83d'
PROTOCOL_SHA='f12d925f566578fadd5898735688d39ecbde6be83d00a04b339d49e36654eb71'
STATES=list(itertools.product(('N','F','R','B'),(.25,.75),(-1,1)))
N=len(STATES);OTHER=N
ACTIONS=('O','X','Y','AX','AY','T','XT','YT','G')
COST=dict(zip(ACTIONS,(1,2,2,3,3,2,2,2,2)))
CONTEXTS=('nominal','wide','outer','missing');STRESS=('hidden_frame','hidden_dependence','outside','incomplete')
POLICIES=('FIX_DIRECT','FIX_MAIN','OBS','RANDOM','EXACT','MC4','MC8','MC8_DUP','MC8_PRIOR')
QUESTIONS=('direction','loop','recovery','frame','joint')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,obj):Path(p).write_text(json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
def labels(s):
    m,r,g=s
    return (m,str(int(m=='B')),str(r),str(g),f'{m}|{r}|{g}')
LABELS=[labels(s) for s in STATES]+[('UNKNOWN',)*5]
# Sum of projected label counts, including joint as explicit fifth question.
PROJ=np.array([[q==v[j] for v in LABELS] for j in range(5) for q in sorted({v[j] for v in LABELS})],bool)
def nlabels(x):return np.sum(np.any(x[...,None,:]&PROJ,axis=-1),axis=-1)
def center(s,a):
    m,r,g=s;x=.5*(m in ('F','B'));y=.5*(m in ('R','B'))
    return dict(O=0.,X=g*x,Y=g*y,AX=x,AY=y,T=r,XT=g*r*x,YT=g*r*y,G=float(g))[a]
def eps(cx,a):return .18 if cx=='wide' and a in ('AX','AY','T') else .025
def pred(cx,i,a):
    if i==OTHER or (cx=='missing' and a in ('AX','AY')):return None,None
    s=STATES[i];mu=center(s,a);out=cx=='outer' and a in ('X','Y','XT','YT')
    r=.18 if out else .06
    return ('outer' if out else 'exact'),(mu-r,mu+r)
def mask(cx,a,z):
    lo=z-eps(cx,a);hi=z+eps(cx,a)
    U=[];L=[];K=[]
    for i in range(N+1):
        k,p=pred(cx,i,a)
        if p is None:U.append(True);L.append(False);K.append(False);continue
        u=p[0]<=hi and lo<=p[1];l=u and k=='exact';kk=l and p[0]<=lo and hi<=p[1]
        U.append(u);L.append(l);K.append(kk)
    return np.array((U,L,K),bool)
def prep(cx):
    p={}
    for a in ACTIONS:
        e=eps(cx,a);ends=set();rows=[];valid=[]
        for i in range(N+1):
            typ,b=pred(cx,i,a)
            if b is None:rows.extend([0.]*3);valid.extend([False]*3)
            else:
                ends.update([b[0]-e,b[1]+e]);mid=(b[0]+b[1])/2;off=(b[1]-b[0])/4
                rows.extend([mid-off,mid,mid+off]);valid.extend([True]*3)
        xx=np.array([mask(cx,a,z) for z in rows]);xx[~np.array(valid),1:]=False
        p[a]=(np.array([mask(cx,a,z)[0] for z in sorted(ends or {0.})]),xx)
    return p
def observations(split,rep,cx,i):
    rng=np.random.default_rng(np.random.SeedSequence([SEED,1,split,rep,i]))
    s=STATES[i];truth=(s[0],.5,s[2]) if cx=='outside' else s
    obs={}
    for a in ACTIONS:
        gen=np.random.default_rng(np.random.SeedSequence([SEED,3,split,rep])) if a=='O' else rng
        mu=center(truth,a)
        if cx=='hidden_frame' and a in ('X','Y','XT','YT'):mu=-mu
        if cx=='hidden_dependence' and a in ('X','Y','XT','YT'):mu+=.5
        eta=0. if a=='O' else float(gen.uniform(-.06,.06))
        e=eps(cx,a);noise=gen.uniform(-e,e,4);sign=gen.permutation([-1,-1,1,1])
        # Four independent physical scalar readings of declared signed arms.
        reads=sign*(mu+eta)+noise;z=float(np.dot(sign,reads)/4)
        obs[a]={'z':z,'sign':sign.tolist(),'reads':reads.tolist(),'eta':eta,'mu':mu,'eps':e}
    return truth,obs
def score(pre,a,U,K,ids):
    scope=np.zeros(N+1,bool);scope[ids]=True
    ends,xx=pre[a];rows=xx[np.array([3*i+j for i in ids for j in range(3)])]
    nw=int(np.max(nlabels(ends&scope)))
    avg=float(np.mean(nlabels(rows[:,0,:]&scope)))
    loss=float(np.mean(~np.any(rows[:,2,:]&K&scope,axis=1)))
    gain=(2*int(nlabels(scope))-nw-avg-2*loss)/COST[a]
    return [gain,nw,avg,loss]
def plan(pre,cx,split,rep,truth,obs,policy):
    U=np.array([i!=OTHER if cx!='incomplete' else i==OTHER or STATES[i][2]==1 for i in range(N+1)],bool)
    L=U.copy();L[OTHER]=False;K=L.copy();cost=0;path=[];trace=[];evals=0
    rng=np.random.default_rng(np.random.SeedSequence([SEED,2,split,rep]))
    unif=rng.random((3,8))
    fixed={'FIX_DIRECT':('AX','Y','T'),'FIX_MAIN':('X','Y','T'),'OBS':('O',)}
    for t in range(3):
        avail=[a for a in ACTIONS if a not in path and cost+COST[a]<=7]
        if not avail:break
        scores=None;ids=np.flatnonzero(U)
        if policy in fixed:
            if t>=len(fixed[policy]):break
            a=fixed[policy][t]
            if a not in avail:break
        elif policy=='RANDOM':a=avail[int(unif[t,0]*len(avail))]
        elif len(ids)==0:break
        else:
            if policy.startswith('MC'):
                cnt=4 if policy=='MC4' else 8
                weight=np.array([3 if policy=='MC8_DUP' and i!=OTHER and STATES[i][2]==1 else 4 if policy=='MC8_PRIOR' and i!=OTHER and STATES[i][0]=='N' else 1 for i in ids])
                cdf=np.cumsum(weight)/sum(weight);cdf[-1]=1.;ids=ids[np.searchsorted(cdf,unif[t,:cnt],side='right')]
            scores={a:score(pre,a,U,K,ids) for a in avail};evals+=len(avail)*len(ids)
            a=min(avail,key=lambda b:(-scores[b][0],COST[b],b))
        path.append(a);cost+=COST[a];u,l,k=mask(cx,a,obs[a]['z']);U&=u;L&=l;K&=k
        trace.append({'a':a,'U':np.flatnonzero(U).tolist(),'L':np.flatnonzero(L).tolist(),'K':np.flatnonzero(K).tolist(),'scores':scores})
    projected=[sorted({LABELS[i][j] for i in np.flatnonzero(U)}) for j in range(5)]
    answer=[v[0] if len(v)==1 and K.any() and L.any() and cx!='incomplete' and v[0]!='UNKNOWN' else None for v in projected]
    correct=[a==b for a,b in zip(answer,labels(truth))];false=[a is not None and a!=b for a,b in zip(answer,labels(truth))]
    return {'policy':policy,'path':path,'cost':cost,'readings':4*len(path),'evaluations':evals,'trace':trace,'answers':answer,'correct':correct,'false':false,'labels':projected,'truth_retained':truth in STATES and bool(U[STATES.index(truth)])}
def main():
    p=argparse.ArgumentParser();p.add_argument('--core',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    assert sha(a.core)==CORE_SHA and sha(Path(__file__).parent/'PROTOCOL_S130_C_FR.md')==PROTOCOL_SHA
    gs=[];cal=[];pre={cx:prep(cx) for cx in CONTEXTS+STRESS}
    for split,n in enumerate((12,24,12)):
        for rep in range(n):
            cx='nominal' if split==0 else CONTEXTS[rep%4] if split==1 else STRESS[rep//3]
            worlds=[]
            for i in range(N):
                truth,o=observations(split,rep,cx,i)
                pp=[] if split==0 else [plan(pre[cx],cx,split,rep,truth,o,q) for q in POLICIES]
                worlds.append({'i':i,'truth':truth,'observations':o,'policies':pp})
            # Group maximum across actions and states; each residual normalized by instrument eps (not known nuisance).
            c=max(abs(v['z']-center(STATES[w['i']],b))/v['eps'] for w in worlds for b,v in w['observations'].items())
            if split==0:cal.append(c)
            gs.append({'split':split,'rep':rep,'context':cx,'worlds':worlds,'cal_score':c})
    rank=math.ceil(13*.9);width=sorted(cal)[rank-1]
    for g in gs:g['cal_covered']=g['cal_score']<=width
    dump(a.output,{'core_sha':CORE_SHA,'protocol_sha':PROTOCOL_SHA,'calibration':{'rank':rank,'alpha':.1,'scores':cal,'width':width},'groups':gs})
if __name__=='__main__':main()
