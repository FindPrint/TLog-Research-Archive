import csv,json,math,subprocess,sys,tempfile,hashlib
from pathlib import Path
import numpy as np
from scipy.stats import t as student
HERE=Path(__file__).resolve().parent
src=Path(sys.argv[2]).resolve() if len(sys.argv)>2 else HERE/'ising_frozen.cpp';exe=HERE/'validation_kernel'
def main():
    expected=json.loads(Path(sys.argv[1]).read_text())
    exact={(q['D'],q['L'],q['beta']):q for q in expected['ensemble']}
    subprocess.run(['g++','-O3','-std=c++17',str(src),'-o',str(exe)],check=True)
    rows=[];audit=0
    for i,(D,L) in enumerate([(2,4),(3,2),(4,2)]):
        N=L**D
        for j,beta in enumerate([.1,.2,.4]):
            x=exact[D,L,beta];m2=x['S0'];m4=3*(1-x['U'])*m2*m2
            truth=np.array([x['E']/N,m2,m4,x['Smin']])
            estimates=[];dig=[]
            for k in range(8):
                seed=991901+i*24+j*8+k;init=[0,1,-1][k%3]
                with tempfile.TemporaryDirectory() as tmp:
                    f=Path(tmp)/'sample.csv'
                    subprocess.run([str(exe),str(D),str(L),str(beta),str(seed),str(init),'2000','4','8192',str(f)],check=True)
                    raw=f.read_bytes();dig.append(hashlib.sha256(raw).hexdigest())
                    a=np.loadtxt(f,delimiter=',',skiprows=1)
                    assert a.shape==(8192,5) and np.array_equal(a[:,0],np.arange(8192))
                    assert np.all(np.isfinite(a)) and np.max(abs(a[:,2]))<=1 and np.max(a[:,1])<=D and np.min(a[:,1])>=-D and np.min(a[:,3])>=0
                    audit+=2
                    M2=N*a[:,2]**2
                    estimates.append([float(np.mean(a[:,1])),float(np.mean(M2)),float(np.mean(M2**2)),float(np.mean(a[:,3]))])
            z=np.array(estimates)
            mean=z.mean(axis=0);sem=z.std(axis=0,ddof=1)/np.sqrt(8);hw=student.ppf(.975,7)*sem
            err=abs(mean-truth);tolerance=np.r_[.05*np.maximum(abs(truth[:3]),.1),max(.01,.05*truth[3])]
            U=1-mean[2]/(3*mean[1]**2);rr=mean[1]/mean[3]-1
            xi=np.sqrt(rr)/(2*np.sin(np.pi/L)) if rr>0 else None
            u=3*U*(L/xi)**D if xi and U>0 else None
            rows.append(dict(D=D,L=L,beta=beta,truth=truth.tolist(),estimated=mean.tolist(),errors=err.tolist(),tolerances=tolerance.tolist(),within_gate=(err<=tolerance).tolist(),exact_in_nominal_t95=(err<=hw).tolist(),t_ci=np.c_[mean-hw,mean+hw].tolist(),chain_estimates=estimates,raw_stream_sha256=dig,xi=float(xi) if xi else None,exact_u=x['u'],u=float(u) if u is not None else None))
    print(json.dumps(dict(source_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),raw_chains=72,audit=audit,metrics=['E_per_spin','M2_over_N','M4_over_N2','S_kmin'],gates_passed=sum(sum(x['within_gate']) for x in rows),gates_total=36,nominal_t95_containing_exact=sum(sum(x['exact_in_nominal_t95']) for x in rows),rows=rows,scope='tiny-lattice software simulation only'),indent=2,sort_keys=True,allow_nan=False))
if __name__=='__main__':main()
