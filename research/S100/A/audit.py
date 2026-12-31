"""Independent arithmetic audit based on raw trajectories, not importing simulator/driver."""
import sys, pathlib, csv, math, hashlib, itertools, json
import numpy as np
R=pathlib.Path(sys.argv[1]).resolve() if len(sys.argv)>1 else pathlib.Path(__file__).parent
EXT=(R.name=="extension_D4_L20")
SFX="_HELD" if EXT else ""
NCHAINS=6; NOBS=1536; BOOT=2048
def load(name):
    with open(R/name,newline='') as f:return list(csv.DictReader(f))
def avg(v):return math.fsum(v)/len(v)
def approx(a,b,tol=2e-10):
    assert math.isclose(float(a),float(b),rel_tol=tol,abs_tol=tol),(a,b)
def eess(v):
    v=np.asarray(v,dtype=float);v-=avg(v.tolist());den=float(v@v)
    if den<=0:return 0
    total=0;prev=float('inf')
    for k in range(1,len(v)-1,2):
        pair=float(v[:-k]@v[k:])/den+float(v[:-k-1]@v[k+1:])/den
        if pair<=0:break
        prev=min(prev,pair);total+=prev
    return len(v)/(1+2*total)
def srhat(vs):
    halves=[list(v[:len(v)//2]) for v in vs]+[list(v[len(v)//2:]) for v in vs]
    n=len(halves[0]);mus=[avg(h) for h in halves];mu=avg(mus)
    w=avg([math.fsum((x-a)**2 for x in h)/(n-1) for a,h in zip(mus,halves)])
    b=n*math.fsum((a-mu)**2 for a in mus)/(len(mus)-1)
    return math.sqrt((1-1/n)+b/(n*w)) if w>0 else None
def calc(D,L,beta,m):
    N=L**D;e,ma,mabs,m2,m4,sk,csize=m
    chi=N*m2; U=1-m4/(3*m2*m2) if m2 else None
    xi=math.sqrt(chi/sk-1)/(2*math.sin(math.pi/L)) if sk>0 and chi/sk>1 else None
    ret=dict(chi=chi,chi_beta=beta*chi,chi_abs_beta=beta*N*(m2-mabs*mabs),binder=U,xi=xi,xi_over_L=xi/L if xi else None,g4=3*U*(L/xi)**D if U is not None and xi else None)
    return ret
def check_physical(row,phys):
    for k,x in phys.items():
        if x is None:assert row[k]==''
        else:approx(row[k],x)
stats={'chains_verified':0,'observations_verified':0,'integer_energy_magnetization':0,'moments_checked':0,'physical_checked':0,'ess_checked':0,'cells_verified':0,'rhat_checked':0,'bootstrap_replicates_verified':0,'qualified_chain_count':0,'qualified_cell_count':0}
rows=load(f'summary{SFX}.csv');plan=load('PLAN.csv');cells=load(f'aggregate{SFX}.csv')
assert len(rows)==len(plan)==(6 if EXT else 96) and len(cells)==(1 if EXT else 16)
assert {x['raw'] for x in plan}=={r['raw'] for r in rows}; plan=sorted(plan,key=lambda x:x['raw']);rows=sorted(rows,key=lambda x:x['raw'])
assert len({x['seed'] for x in plan})==len(plan)
names=['e_mean','m_mean','m_abs_mean','m2_mean','m4_mean','sk_mean','cluster_size_mean']
signals=['E','m2','S']
cache={}
for p,r in zip(plan,rows):
    assert all(r[k]==v for k,v in p.items()), (p,r)
    path=R/r['raw'];data=load(r['raw']);assert len(data)==int(r['n'])==NOBS
    assert hashlib.sha256(path.read_bytes()).hexdigest()==r['sha256']
    D,L,beta=int(r['D']),int(r['L']),float(r['beta']); N=L**D
    e=[];m=[];sk=[];cs=[]
    for i,row in enumerate(data):
        assert int(row['t'])==i
        ef,mf,sf,cluster=float(row['E']),float(row['M']),float(row['S_kmin']),int(row['cluster_size'])
        E,M=round(ef*N),round(mf*N);approx(ef*N,E);approx(mf*N,M)
        assert ((E+D*N)%4==0) and ((M+N)%2==0)
        assert -D*N<=E<=D*N and abs(M)<=N and 0<=sf<=N+1e-10 and 1<=cluster<=N
        e.append(ef);m.append(mf);sk.append(sf);cs.append(cluster);stats['integer_energy_magnetization']+=1
    m2=[v*v for v in m];m4=[v*v for v in m2]
    mms=[avg(v) for v in [e,m,[abs(v) for v in m],m2,m4,sk,cs]]
    for k,v in zip(names,mms):approx(r[k],v);stats['moments_checked']+=1
    phys=calc(D,L,beta,mms);check_physical(r,phys);stats['physical_checked']+=7
    vv=[e,m2,sk];ee=[eess(v) for v in vv]
    for k,v in zip(signals,ee):approx(r['ess_'+k],v,1e-8);stats['ess_checked']+=1
    qual=phys['xi'] is not None and phys['g4'] is not None and phys['xi']>0 and phys['g4']>0 and min(ee)>=30
    assert int(r['qualified'])==qual
    stats['qualified_chain_count']+=qual
    cache[D,L,r['regime'],int(r['chain'])]=(mms,vv,ee)
    stats['chains_verified']+=1;stats['observations_verified']+=len(data)
for r in cells:
    D,L,beta=int(r['D']),int(r['L']),float(r['beta']);key=D,L,r['regime']
    rep=[cache[(*key,c)] for c in range(NCHAINS)];mom=[avg([v[0][k] for v in rep]) for k in range(7)]
    for k,v in zip(names,mom):approx(r[k],v);stats['moments_checked']+=1
    phys=calc(D,L,beta,mom);check_physical(r,phys);stats['physical_checked']+=7
    rh=[srhat([v[1][j] for v in rep]) for j in range(3)]
    for k,v in zip(signals,rh): approx(r['rhat_'+k],v);stats['rhat_checked']+=1
    ee=[min(v[2][j] for v in rep) for j in range(3)]
    for k,v in zip(signals,ee):approx(r['ess_'+k],v,1e-8)
    boots=[]
    boot_seed=int(hashlib.sha256(f'S100-A|BOOT|{D}|{L}|{r["regime"]}'.encode()).hexdigest()[:16],16)
    assert int(r['boot_seed'])==boot_seed
    rng=np.random.Generator(np.random.PCG64(boot_seed))
    for ii in rng.integers(0,NCHAINS,size=(BOOT,NCHAINS)):
        boots.append(calc(D,L,beta,[avg([rep[i][0][k] for i in ii]) for k in range(7)]))
    for k in phys:
        values=[a[k] for a in boots if a[k] is not None and math.isfinite(a[k])]
        # linear interpolation like quantile(type=7), implemented directly
        vv=sorted(values)
        if vv:
            for q,lab in [(.025,'lo'),(.975,'hi')]:
                pos=(len(vv)-1)*q;i=math.floor(pos);f=pos-i;val=vv[i]*(1-f)+vv[min(i+1,len(vv)-1)]*f
                approx(r[k+'_ci_'+lab],val)
        else:
            assert r[k+'_ci_lo']==r[k+'_ci_hi']==''
    boot_n=sum(1 for b in boots if b['xi'] is not None and b['g4'] is not None and b['xi']>0 and b['g4']>0)
    assert int(r['boot_g4_valid'])==boot_n and int(r['boot_n'])==BOOT
    qual=phys['xi'] is not None and phys['g4'] is not None and phys['xi']>0 and phys['g4']>0 and min(ee)>=30 and max(rh)<=1.1 and boot_n>=.95*BOOT and float(r['g4_ci_lo'])>0
    assert int(r['qualified'])==qual
    stats['qualified_cell_count']+=qual
    stats['cells_verified']+=1;stats['bootstrap_replicates_verified']+=BOOT
print(json.dumps(stats,indent=2,sort_keys=True))
