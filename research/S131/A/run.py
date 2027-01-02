"""Frozen synthetic cumulative-return experiment."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import argparse,math,hashlib,json
from pathlib import Path
import numpy as np
from scipy.special import gammainc,gammaincc,gammaln
from numpy.polynomial.legendre import leggauss
SEED=1318309;EPS=.015;KC=.25
PROTO='92cf40cd6d9e7bc2f1baa349b5dee0e3813f3b8e05c6c7ffce50f32eec7ebf94'
T=np.array([32.,64.,128.,256.,512.,1024.,2048.,4096.]);K=np.array([1/32,1/16,1/8,1/4,1/2,1.])
GROUPS=('DEV','HELD_PURE','HELD_FINITE','HELD_BROKEN','HIDDEN_CUTOFF','HIDDEN_BREAK','HIDDEN_RESPONSE_GAIN','MISSING_SUPPORT')
N,W=leggauss(40)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x):Path(p).write_text(json.dumps(x,allow_nan=False,sort_keys=True,separators=(',',':'))+'\n')
def bands(a,b,c,broken,kmin,ah=None,bh=None):
    if not broken:return [(kmin,1.,a,b,c,1.)]
    ah=a+.6 if ah is None else ah;bh=b-.35 if bh is None else bh
    return [(kmin,KC,a,b,c,1.),(KC,1.,ah,bh,c*KC**(a-ah),KC**(b-bh))]
def response(D,a,b,c,kmin,broken,ah=None,bh=None):
    bb=bands(a,b,c,broken,kmin,ah,bh)
    def p(t):
        v=np.zeros_like(t)
        for kl,kh,aa,be,cc,ww in bb:
            pp=(D+be)/aa;assert pp>0
            x0=cc*t*kl**aa;x1=cc*t*kh**aa
            gg=np.maximum(gammainc(pp,x1)-gammainc(pp,x0),gammaincc(pp,x0)-gammaincc(pp,x1))
            v+=ww*np.exp(gammaln(pp)-np.log(aa)-pp*np.log(cc*t))*gg
        return v
    M=[];prev=16.;s=0.
    for x in T:
        tt=.5*(x+prev)+.5*(x-prev)*N;s+=.5*(x-prev)*float(W@(tt*p(tt)));M.append(s);prev=x
    assert np.all(np.asarray(M)>0)
    return np.log(M)
def specs():
    for sp in GROUPS:
        aa=[1.25,2.,2.75] if sp=='DEV' else [1.5,2.5,3.]
        bb=[0.,.4] if sp=='DEV' else [-.25,.8]
        oo=[-.6,0.,.6] if sp=='DEV' else [-.45,0.,.45]
        for ia,a in enumerate(aa):
            for ib,b in enumerate(bb):
                for io,o in enumerate(oo):
                    for r in range(3):yield (sp,ia,ib,io,r,a,b,o)
def gen(spec):
    sp,ia,ib,io,rep,a,b,o=spec;D=2*a-b+o
    rng=np.random.default_rng(np.random.SeedSequence([SEED,GROUPS.index(sp),ia,ib,io,rep]))
    c=float(rng.uniform(.8,1.2));ag=float(rng.uniform(-1,1));aw=float(rng.uniform(-1,1));aq=float(rng.uniform(-1,1))
    broken=sp in ('HELD_BROKEN','HIDDEN_BREAK');kmin=(1/(512*c))**(1/a) if sp in ('HELD_FINITE','HIDDEN_CUTOFF') else 0.
    x=np.log(K);xb=np.log(KC)
    G=ag+D*x
    K0=math.log(c)+a*x + (np.maximum(0,x-xb)*.6 if broken else 0)
    W0=aw+b*x + (np.maximum(0,x-xb)*(-.35) if broken else 0)
    truth=response(D,a,b,c,kmin,broken)
    bias=.25*np.log(T/32) if sp=='HIDDEN_RESPONSE_GAIN' else np.zeros(len(T))
    def measure(x,y):
        ys=np.repeat(y,2)+rng.uniform(-EPS,EPS,2*len(y))
        return {'x':np.repeat(x,2).tolist(),'y':ys.tolist(),'epsilon':EPS}
    return {'id':f'{sp}|{ia}|{ib}|{io}|{rep}','split':sp,
        'G':measure(x,G),'K':measure(x,K0),'W':measure(x,W0),'Q':measure(T,aq+truth+bias),
        'declared':{'support':'UNKNOWN' if sp=='MISSING_SUPPORT' else 'FINITE' if sp=='HELD_FINITE' else 'IR_CONTINUOUS','kmin':None if sp=='MISSING_SUPPORT' else kmin if sp=='HELD_FINITE' else 0.,'transport':'BROKEN' if sp=='HELD_BROKEN' else 'PURE','kc':KC},
        'truth':{'D':D,'a':a,'beta':b,'c':c,'a_hi':a+.6 if broken else a,'beta_hi':b-.35 if broken else b,'broken':broken,'kmin':kmin,'amplitude_log':aq,'s':(2*a-b-D)/a,'log_M':truth.tolist(),'bias':bias.tolist()}}
def main():
 p=argparse.ArgumentParser();p.add_argument('--output',required=True);args=p.parse_args();assert sha(Path(__file__).parent/'PROTOCOL_S131_A_FR.md')==PROTO
 rows=[gen(s) for s in specs()];dump(args.output,{'protocol_sha':PROTO,'groups':rows,'readings':sum(sum(len(g[k]['y']) for k in ('G','K','W','Q')) for g in rows)})
if __name__=='__main__':main()
