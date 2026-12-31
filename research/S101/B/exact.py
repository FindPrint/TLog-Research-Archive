import numpy as np, pathlib, subprocess, hashlib, json, math
R=pathlib.Path(__file__).resolve().parent
def exact(d,L,b,h):
    N=L**d;ids=np.arange(N);s=2*((np.arange(2**N,dtype=np.uint64)[:,None]>>np.arange(N,dtype=np.uint64))&1).astype(np.int8)-1
    E=np.zeros(len(s));M=s.sum(axis=1)
    for j in range(d):
        stride=L**j;x=(ids//stride)%L;k=ids+np.where(x==L-1,-(L-1)*stride,stride);E-=np.sum(s*s[:,k],axis=1)
    w=np.exp(-b*(E-h*M)-np.max(-b*(E-h*M)));w/=w.sum()
    return np.array([w@(E/N),w@(M/N),w@((M/N)**2)])
rows=[]
for d,L,b,h in [(2,3,.25,.1),(2,3,.44,.1),(3,2,.22,.1),(4,2,.15,.1)]:
    truth=exact(d,L,b,h);arr=[]
    for c in range(6):
        seed=int(hashlib.sha256(f'S101-B-exact-{d}-{c}'.encode()).hexdigest()[:16],16)
        p=R/f'exact_{d}_{b}_{c}.csv'
        subprocess.check_call([str(R/'ising'),str(d),str(L),str(b),str(seed),str(c%2), '3000','4','8192',str(p),str(h)])
        a=np.loadtxt(p,delimiter=',',skiprows=1);arr.append([a[:,1].mean(),a[:,2].mean(),np.mean(a[:,2]**2)])
    ar=np.array(arr);mu=ar.mean(axis=0);se=ar.std(axis=0,ddof=1)/np.sqrt(6)
    # gross error acceptance 4 SE + absolute .005
    ok=(abs(mu-truth)<=4*se+.005)
    rows.append(dict(D=d,L=L,beta=b,h=h,truth=truth.tolist(),mean=mu.tolist(),se=se.tolist(),passes=ok.tolist()))
assert all(all(x['passes']) for x in rows)
(R/'EXACT_AUDIT.json').write_text(json.dumps(rows,indent=2)+'\n')
print(rows)
