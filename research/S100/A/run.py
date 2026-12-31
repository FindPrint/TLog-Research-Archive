import numpy as np, csv, math, hashlib, json, os, pathlib, concurrent.futures, subprocess, argparse, itertools, sys
R=pathlib.Path(__file__).resolve().parent
SIZES={2:[24,32,40,48],3:[14,16,20,24],4:[12,14,16,18],5:[8,9,10,11]}
BC={2:math.asinh(1)/2,3:.221654626,4:.149693785,5:.11391498}
REGIMES={'critical':1.}
SPLITS=['DEV','DEV','CAL','HELD']
NOBS=1536; BURN=4000; STRIDES={2:8,3:16,4:32,5:32}; CHAINS=6; BOOT=2048
METRICS=['chi','chi_beta','chi_abs_beta','binder','xi','xi_over_L','g4']
def seed(D,L,regime,chain):return int(hashlib.sha256(f'S100-A|{D}|{L}|{regime}|{chain}'.encode()).hexdigest()[:16],16)
def all_plan():
    return [dict(D=D,L=L,beta_c=BC[D],beta=BC[D]*ratio,beta_ratio=ratio,regime=regime,split=SPLITS[k],chain=C,seed=seed(D,L,regime,C),init=[0,1,0,-1,0,1][C],n=NOBS,burn=BURN,stride=STRIDES[D],raw=f'raw/{SPLITS[k]}/D{D}_L{L}_{regime}_C{C}.csv')
            for D,sizes in SIZES.items() for k,L in enumerate(sizes)
            for regime,ratio in REGIMES.items() for C in range(CHAINS)]
def write_csv(path, rows):
    path=R/path;path.parent.mkdir(parents=True,exist_ok=True)
    assert rows
    with open(path,'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run_one(p):
    path=R/p['raw'];path.parent.mkdir(parents=True,exist_ok=True);tmp=path.with_suffix('.tmp')
    cmd=[str(R/'ising'),str(p['D']),str(p['L']),format(p['beta'],'.17g'),str(p['seed']),str(p['init']),str(p['burn']),str(p['stride']),str(p['n']),str(tmp)]
    if not path.exists():
        subprocess.check_call(cmd);os.replace(tmp,path)
    a=np.loadtxt(path,delimiter=',',skiprows=1)
    n=p['n'];D=p['D'];N=p['L']**D
    assert a.shape==(n,5) and np.all(np.isfinite(a))
    assert np.array_equal(a[:,0],np.arange(n))
    assert np.all(abs(a[:,1])<=D) and np.all(abs(a[:,2])<=1)
    assert np.all(a[:,3]>=0) and np.all((a[:,4]>=1)&(a[:,4]<=N))
    for i in [1,2]:
        assert np.max(abs(a[:,i]*N-np.rint(a[:,i]*N))) < 1e-8
    return p
def ess(y):
    n=len(y);y=np.asarray(y,float)-np.mean(y)
    if not np.any(y):return 0.
    f=np.fft.rfft(y, n=2*n)
    ac=np.fft.irfft(f*np.conjugate(f),n=2*n)[:n]
    if not ac[0]>0:return 0.
    ac/=ac[0]
    pair=ac[1:-1:2]+ac[2::2]
    acc=[];last=math.inf
    for v in pair:
        if v<=0:break
        last=min(last,v);acc.append(last)
    return float(n/max(1.,1+2*sum(acc)))
def rhat(arr):
    halves=np.vstack((arr[:,:NOBS//2],arr[:,NOBS//2:]))
    n=halves.shape[1]
    w=np.var(halves,axis=1,ddof=1).mean();b=n*np.var(halves.mean(axis=1),ddof=1)
    if not w>0:return None
    return float(np.sqrt(((n-1)/n*w+b/n)/w))
def record_moment(a):
    e,m,S=a[:,1:4].T
    return dict(e_mean=float(e.mean()),m_mean=float(m.mean()),m_abs_mean=float(np.abs(m).mean()),
        m2_mean=float(np.mean(m*m)),m4_mean=float(np.mean(m**4)),sk_mean=float(S.mean()),cluster_size_mean=float(a[:,4].mean()))
def physical(D,L,beta,mom):
    N=L**D;m2=mom['m2_mean'];m4=mom['m4_mean'];sk=mom['sk_mean'];mabs=mom['m_abs_mean']
    chi=N*m2
    out=dict(chi=chi,chi_beta=beta*chi,chi_abs_beta=beta*N*(m2-mabs*mabs),binder=None,xi=None,xi_over_L=None,g4=None)
    if m2>0:
        U=1-m4/(3*m2*m2);out['binder']=U
        if sk>0 and chi/sk>1:
            xi=math.sqrt(chi/sk-1)/(2*math.sin(math.pi/L));out['xi']=xi;out['xi_over_L']=xi/L
            g4=3*U*(L/xi)**D
            if math.isfinite(g4):out['g4']=g4 # negative explicitly reported, rejected by qualification
    return out
def qualified_metrics(r):return all(r[k] is not None and math.isfinite(r[k]) and r[k]>0 for k in ['xi','g4'])
def pooled(ms):return {k:float(np.mean([m[k] for m in ms])) for k in ms[0]}
def summarize(split):
    plan=[x for x in all_plan() if x['split']==split]
    rows=[];cells=[];cached={}
    for p in plan:
        a=np.loadtxt(R/p['raw'],delimiter=',',skiprows=1);m=record_moment(a);phys=physical(p['D'],p['L'],p['beta'],m)
        ve=[a[:,1],a[:,2]**2,a[:,3]];eq={k:ess(v) for k,v in zip(['ess_E','ess_m2','ess_S'],ve)}
        q=qualified_metrics(phys) and min(eq.values())>=30
        rows.append({**p,**m,**phys,**eq,'qualified':int(q),'sha256':sha(R/p['raw'])})
        cached[(p['D'],p['L'],p['regime'],p['chain'])]=(m,ve,eq)
    for K,giter in itertools.groupby(plan,key=lambda x:(x['D'],x['L'],x['regime'])):
        group=list(giter);D,L,reg=K;beta=group[0]['beta'];assert len(group)==CHAINS
        all4=[cached[D,L,reg,C] for C in range(CHAINS)];ms=[v[0] for v in all4]
        moments=pooled(ms);phys=physical(D,L,beta,moments)
        rh={f'rhat_{k}':rhat(np.array([v[1][j] for v in all4])) for j,k in enumerate(['E','m2','S'])}
        eq={k:min(v[2][k] for v in all4) for k in ['ess_E','ess_m2','ess_S']}
        boot_seed=int(hashlib.sha256(f'S100-A|BOOT|{D}|{L}|{reg}'.encode()).hexdigest()[:16],16)
        rng=np.random.Generator(np.random.PCG64(boot_seed)); indices=rng.integers(0,CHAINS,size=(BOOT,CHAINS))
        boot=[physical(D,L,beta,pooled([ms[i] for i in idx])) for idx in indices]
        ci={}
        for k in METRICS:
            b=[r[k] for r in boot if r[k] is not None and math.isfinite(r[k])]
            ci[k+'_ci_lo']=float(np.quantile(b,.025)) if b else None
            ci[k+'_ci_hi']=float(np.quantile(b,.975)) if b else None
        bp=sum(qualified_metrics(b) for b in boot)
        gate=qualified_metrics(phys) and min(eq.values())>=30 and all(x is not None and x<=1.1 for x in rh.values()) and bp>=.95*len(boot) and ci['g4_ci_lo'] is not None and ci['g4_ci_lo']>0
        cells.append(dict(D=D,L=L,beta=beta,beta_c=group[0]['beta_c'],beta_ratio=group[0]['beta_ratio'],regime=reg,split=split,n_chains=CHAINS,obs_per_chain=NOBS,**moments,**phys,**eq,**rh,**ci,boot_g4_valid=bp,boot_n=len(boot),boot_seed=boot_seed,qualified=int(gate)))
    write_csv(f'summary_{split}.csv',rows);write_csv(f'aggregate_{split}.csv',cells)
    print(f'{split} summary rows {len(rows)} cells {len(cells)}, qualified cells {sum(c["qualified"] for c in cells)}',flush=True)
    return rows,cells
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--plan',action='store_true');p.add_argument('--split',choices=['DEV','CAL','HELD'])
    p.add_argument('--workers',type=int,default=4);p.add_argument('--combine',action='store_true');p.add_argument('--replay',action='store_true')
    args=p.parse_args();plan=all_plan()
    assert len(plan)==96 and len({p['seed'] for p in plan})==96
    if args.plan:write_csv('PLAN.csv',plan);return
    if args.split:
        group=[p for p in plan if p['split']==args.split]
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
            for i,f in enumerate(concurrent.futures.as_completed([pool.submit(run_one,p) for p in group]),1):
                f.result()
                if i%12==0:print(f'{args.split}: {i}/{len(group)} chains',flush=True)
        summarize(args.split)
    if args.combine:
        rows=[];cells=[]
        for s in ['DEV','CAL','HELD']:
            a,b=summarize(s);rows.extend(a);cells.extend(b)
        write_csv('summary.csv',rows);write_csv('aggregate.csv',cells)
    if args.replay:
        sent=[(2,'DEV','critical'),(3,'CAL','critical'),(4,'HELD','critical'),(5,'HELD','critical')]
        for d,s,r in sent:
            p=next(x for x in plan if (x['D'],x['split'],x['regime'])==(d,s,r) and x['chain']==0)
            path=R/p['raw'];tmp=R/f'replay_D{d}_{s}_{r}.csv'
            subprocess.check_call([str(R/'ising'),str(p['D']),str(p['L']),format(p['beta'],'.17g'),str(p['seed']),str(p['init']),str(p['burn']),str(p['stride']),str(p['n']),str(tmp)])
            assert tmp.read_bytes()==path.read_bytes()
            print('replay exact',path.name,sha(path),flush=True)
if __name__=='__main__':main()
