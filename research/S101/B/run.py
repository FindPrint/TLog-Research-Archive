import csv, hashlib, itertools, math, pathlib, subprocess, concurrent.futures, argparse, os, json
import numpy as np
R=pathlib.Path(__file__).resolve().parent
BC={2:math.asinh(1)/2,3:.221654626,4:.149693785,5:.11391498}
SIZES={2:[12,20],3:[8,12],4:[6,9],5:[5,7]}
TARGET=.65; TOL=.10
GRID=[.94,.97,1.,1.03,1.06]
STRIDE={2:8,3:12,4:24,5:32}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def seed(*parts):return int(hashlib.sha256(('|'.join(map(str,('S101-B',*parts)))).encode()).hexdigest()[:16],16)
def csvwrite(name,rows):
    with (R/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def csvread(name):
    with (R/name).open() as f:return list(csv.DictReader(f))
def mk(D,L,split,stage,idx,beta,h,c,n,burn):
    return dict(D=D,L=L,split=split,stage=stage,idx=idx,beta=beta,h=h,chain=c,n=n,burn=burn,stride=STRIDE[D],seed=seed(stage,D,L,idx,c),init=[0,1,0,-1,0,1][c],raw=f'raw/{stage}/D{D}_L{L}_{idx}_C{c}.csv')
def pilotplan():
    return [mk(d,L,['DEV','HELD'][k],'PILOT',f'B{i}',BC[d]*v,0,c,512,2500) for d,ls in SIZES.items() for k,L in enumerate(ls) for i,v in enumerate(GRID) for c in range(2)]
def run(p,force=None):
    path=R/(force or p['raw']);path.parent.mkdir(parents=True,exist_ok=True)
    if not path.exists():
        tmp=path.with_suffix('.tmp')
        cmd=[str(R/'ising'),str(p['D']),str(p['L']),str(p['beta']),str(p['seed']),str(p['init']),str(p['burn']),str(p['stride']),str(p['n']),str(tmp),str(p['h'])]
        subprocess.check_call(cmd);os.replace(tmp,path)
    a=np.loadtxt(path,skiprows=1,delimiter=',')
    assert a.shape==(int(p['n']),5) and np.isfinite(a).all()
    assert np.array_equal(a[:,0],np.arange(len(a)))
    N=int(p['L'])**int(p['D'])
    assert np.max(np.abs(a[:,1:3]*N-np.rint(a[:,1:3]*N)))<1e-8
    assert (a[:,3]>=0).all() and ((a[:,4]>=1)&(a[:,4]<=N)).all()
    return a
def execute(plan):
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        for i,f in enumerate(concurrent.futures.as_completed([pool.submit(run,p) for p in plan]),1):
            f.result()
            if i%8==0:print('chain',i,'/',len(plan),flush=True)
def moment(a):
    e,m,s=a[:,1:4].T
    return np.array([e.mean(),m.mean(),np.mean(m*m),np.mean(m**4),s.mean()])
def obs(d,L,beta,v):
    e,m,m2,m4,sk=v;N=L**d
    chi=beta*N*m2
    U=1-m4/(3*m2*m2)
    q=math.sqrt(N*m2/sk-1)/(2*L*math.sin(math.pi/L)) if sk>0 and N*m2>sk else float('nan')
    g=3*U/q**d
    return np.array([chi,U,q,g])
def ess(y):
    z=y-y.mean();n=len(z);f=np.fft.rfft(z,n=2*n);a=np.fft.irfft(f*f.conj(),n=2*n)[:n]
    if a[0]<=0:return 0.
    a/=a[0];v=0.;last=math.inf
    for p in a[1:-1:2]+a[2::2]:
        if p<=0:break
        last=min(p,last);v+=last
    return n/max(1.,1+2*v)
def rhat(x):
    h=np.concatenate([x[:,:x.shape[1]//2],x[:,x.shape[1]//2:]],axis=0);n=h.shape[1]
    w=np.var(h,axis=1,ddof=1).mean();b=n*np.var(h.mean(axis=1),ddof=1)
    return math.sqrt((w*(n-1)/n+b/n)/w) if w>0 else math.inf
def pilot():
    rows=[];plans=[]
    for d,L in [(d,L) for d,ls in SIZES.items() for L in ls]:
        p=[p for p in pilotplan() if (p['D'],p['L'])==(d,L)]
        grid=[]
        for idx in range(len(GRID)):
            q=[x for x in p if x['idx']==f'B{idx}'];v=np.mean([moment(run(x)) for x in q],axis=0)
            b=q[0]['beta'];o=obs(d,L,b,v)
            grid.append((b,o[2],v[2]))
            rows.append(dict(D=d,L=L,beta=b,ratio=GRID[idx],xi_over_L=o[2],m2=v[2]))
        brackets=[(a,b) for a,b in zip(grid,grid[1:]) if a[1]<=TARGET<=b[1] and b[1]>a[1]]
        # only one monotonic crossing valid; no nearest value fallback
        if len(brackets)!=1:
            plans.append(dict(D=d,L=L,split=p[0]['split'],qualified_pilot=0,beta='',h='',m2_pilot='',brackets=len(brackets)));continue
        a,b=brackets[0];f=(TARGET-a[1])/(b[1]-a[1]);beta=a[0]+f*(b[0]-a[0]);m2=a[2]+f*(b[2]-a[2])
        h=.8/(beta*L**d*math.sqrt(m2))
        plans.append(dict(D=d,L=L,split=p[0]['split'],qualified_pilot=1,beta=beta,h=h,m2_pilot=m2,brackets=len(brackets)))
    csvwrite('pilot_summary.csv',rows);csvwrite('MATCH_PLAN.csv',plans)
    held=[mk(int(p['D']),int(p['L']),p['split'],p['split'],idx,p['beta'],h,c,1536,4000) for p in plans if p['qualified_pilot'] for idx,h in [('ZERO',0),('FIELD',p['h'])] for c in range(6)]
    csvwrite('CONFIRM_PLAN.csv',held)
    print('qualified pilot',len(held)//12,'/8')
def analyze():
    plan=csvread('CONFIRM_PLAN.csv');rows=[]
    for m in csvread('MATCH_PLAN.csv'):
        d,L,beta,h=int(m['D']),int(m['L']),m['beta'],m['h']
        row=dict(D=d,L=L,split=m['split'],beta=beta,h=h,qualified=0)
        if m['qualified_pilot']=='0':
            rows.append(row);continue
        beta,h=float(beta),float(h)
        arms=[];essmin=[];rh=[]
        for idx in ['ZERO','FIELD']:
            aa=np.stack([run(p) for p in plan if int(p['D'])==d and int(p['L'])==L and p['idx']==idx])
            arms.append(np.stack([moment(a) for a in aa]))
            vs=[aa[:,:,1],aa[:,:,2]**2,aa[:,:,3]]+([aa[:,:,2]] if idx=='FIELD' else [])
            essmin.extend([min(ess(x) for x in y) for y in vs]);rh.extend([rhat(y) for y in vs])
        z,f=arms
        def calc(z,f):
            v=z.mean(axis=0);ch,U,q,g=obs(d,L,beta,v)
            resp=f.mean(axis=0)[1]/h
            return np.array([q,ch,U,g,resp,resp/ch])
        v=calc(z,f);rng=np.random.default_rng(seed('boot',d,L));boot=np.stack([calc(z[rng.integers(6,size=6)],f[rng.integers(6,size=6)]) for _ in range(2048)])
        finite=np.isfinite(boot).all(axis=1);ci=np.quantile(boot[finite],[.025,.975],axis=0)
        # Require 95% bootstrap state interval lies entirely within equivalence tolerance, precision of both arms, positive direct response
        match=ci[0,0]>=TARGET-TOL and ci[1,0]<=TARGET+TOL
        qual=match and min(essmin)>=30 and max(rh)<=1.1 and finite.mean()>=.95 and ci[0,4]>0
        row.update(qualified=int(qual),match=int(match),ess_min=min(essmin),rhat_max=max(rh),boot_valid=int(finite.sum()))
        for i,k in enumerate(['xi_over_L','chi_fluct','binder','g4','response','response_ratio']):
            row[k]=v[i];row[k+'_ci_lo']=ci[0,i];row[k+'_ci_hi']=ci[1,i]
        rows.append(row)
    fields=list(dict.fromkeys(k for row in rows for k in row))
    for row in rows:
        for key in fields:row.setdefault(key,'')
    csvwrite('aggregate.csv',rows)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['plan','pilot','DEV','HELD','analyze','replay']);a=p.parse_args()
    if a.stage=='plan':csvwrite('PILOT_PLAN.csv',pilotplan())
    elif a.stage=='pilot':execute(pilotplan());pilot()
    elif a.stage in ['DEV','HELD']:execute([x for x in csvread('CONFIRM_PLAN.csv') if x['split']==a.stage])
    elif a.stage=='analyze':analyze()
    else:
        for i,p in enumerate([csvread('PILOT_PLAN.csv')[0]]+[next(x for x in csvread('CONFIRM_PLAN.csv') if x['D']==d and x['split']=='HELD' and x['idx']=='FIELD') for d in ('2','3','4','5') if any(x['D']==d and x['split']=='HELD' for x in csvread('CONFIRM_PLAN.csv'))]):
            f=f'replay_{i}.csv';run(p,f);assert sha(R/f)==sha(R/p['raw']);print(f,sha(R/f))
