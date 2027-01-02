"""S130-A. New independent log measurements; pure synthetic."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import argparse,math,json,hashlib
from pathlib import Path
import numpy as np
from scipy.special import gammainc,gammaincc,gammaln,logsumexp
from numpy.polynomial.legendre import leggauss
SEED=1306819
DELTA=.025
EPS=1e-8
PROTO='df883ea624aa7b4e20e486b93ef5883ee381813ad16b77442318ef6e95832b34'
K=np.array([1/8,1/4,1/2,1])
T=np.array([128.,256.,512.,1024.])
GL,WG=leggauss(48)
STRESSES=('FORCING_HIDDEN','FORCING_DECLARED','CUTOFF_KNOWN','CUTOFF_HIDDEN','RESPONSE_GAIN_HIDDEN','GEOMETRY_GAIN_HIDDEN')
SPLITS=('DEV','CAL','HELD','TRANSFER',*STRESSES)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x):Path(p).write_text(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
def specs():
    g=[]
    for split,aa,offsets in [('DEV',[1,2,3],[-1.2,-.6,.6,1.2]),('CAL',[1,2,3],[-.35,.35]),('HELD',[1,2,3],[-1,-.25,0,.25,1]),('TRANSFER',[1.5,2.5],[-1,-.25,0,.25,1])]:
        g += [(split,ia,io,r,float(a),float(o)) for ia,a in enumerate(aa) for io,o in enumerate(offsets) for r in range(6)]
    for split in STRESSES:
        g += [(split,ia,io,r,float(a),float(o)) for ia,a in enumerate([1,2,3]) for io,o in enumerate([-.5,0,.5]) for r in range(6)]
    return g
def log_shell(D,a,beta,c,kmin,q,t):
    p=(D+beta)/a
    ts=t*(1.5+.5*GL);v=c*ts
    if kmin==0:gamm=gammainc(p,v)
    else:gamm=gammaincc(p,v*kmin**a)-gammaincc(p,v)
    assert np.all(gamm>0)
    logs=np.log(WG)+q*np.log(ts)-math.log(a)-p*np.log(v)+gammaln(p)+np.log(gamm)
    return float(math.log(t/2)+logsumexp(logs))
def make(spec):
    split,ia,io,rep,a,off=spec;D=2*a+off
    rg=np.random.default_rng(np.random.SeedSequence([SEED,SPLITS.index(split),ia,io,rep]))
    c=float(rg.uniform(.8,1.2));amp_g=float(rg.uniform(-1,1));amp_w=float(rg.uniform(-1,1))
    beta=.7 if split.startswith('FORCING') else 0.
    kmin=.09 if split.startswith('CUTOFF') else 0.
    geo_gain=.35 if split=='GEOMETRY_GAIN_HIDDEN' else 0.
    resp_gain=.30 if split=='RESPONSE_GAIN_HIDDEN' else 0.
    def measure(x,y):
        x=np.repeat(x,2);y=np.repeat(y,2);e=rg.uniform(-DELTA,DELTA,len(y))
        return {'x':x.tolist(),'y':(y+e).tolist(),'delta':DELTA}
    G=measure(np.log(K),amp_g+(D+geo_gain)*np.log(K))
    H=measure(np.log(K),math.log(c)+a*np.log(K))
    W=measure(np.log(K),amp_w+beta*np.log(K)) if split=='FORCING_DECLARED' else None
    Q={}
    for q in ([1] if split in STRESSES else [0,1,2]):
        amp=float(rg.uniform(-1,1))
        target=np.array([log_shell(D,a,beta,c,kmin,q,t) for t in T])
        Q[str(q)]=measure(np.log(T),amp+target+resp_gain*np.log(T/128))
    return {'id':f'{split}|{ia}|{io}|{rep}','split':split,'a_label':str(a),'declared':{'kmin':kmin if split=='CUTOFF_KNOWN' else 0.,'beta_zero':W is None,'bounds_log':DELTA,'c_range':[.8,1.2]},
            'G':G,'K':H,'W':W,'Q':Q,'truth':{'D':D,'a':a,'beta':beta,'c':c,'kmin':kmin,'geometry_bias':geo_gain,'response_bias':resp_gain,'q_slope':{q:float(int(q)+1-(D+beta)/a) for q in Q}}}
def main():
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);args=p.parse_args()
    assert sha(Path(__file__).parent/'PROTOCOL_S130_A_FR.md')==PROTO
    rows=[make(s) for s in specs()];dump(args.output,{'protocol_sha':PROTO,'groups':rows,'slots':sum(16+8*(len(g['Q'])+int(g['W'] is not None)) for g in rows)})
if __name__=='__main__':main()
