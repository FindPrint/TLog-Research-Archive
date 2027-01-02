"""Independent full-grid spectral integration. No source function imported."""
import argparse,csv,hashlib,itertools,json,math
from functools import lru_cache
from pathlib import Path
from collections import Counter
import numpy as np
from scipy.integrate import quad
from scipy.special import roots_legendre
H=(.5,1.,1.5,2.,2.5,3.,4.);Q=(0.,.5,1.,2.);T=(.125,.25,.5,1.,2.,4.,8.,16.,32.);LO=(0.,1/128,1/32,1/8);HI=(.5,2.,8.,32.,math.inf)
C=Counter()
def ck(v,k):assert v,k;C[k]+=1
# Let t=T*v, z=T*x, w=z**h. Then
# B=T**(q+1-h)/h integral_w integral_v v**q exp(-v*w**(1/h)) dv dw.
# Integrate spectral rate first/adaptively outside; use a 64-point quadrature on v.
# This does not use the incomplete gamma or the code under review.
zz,ww=roots_legendre(64);V=1.5+.5*zz;W=.5*ww
@lru_cache(None)
def direct(h,q,T,lo,hi):
    zl=T*lo;zu=T*hi;coeff=W*V**q
    def f(w):
        z=w**(1/h)
        return float(np.dot(coeff,np.exp(-z*V)))/h
    edges=[zl]+[z for z in (.25,1,4,16,64,256) if zl<z<zu]+[zu]
    val=math.fsum(quad(f,l**h,u**h,epsabs=1e-23,epsrel=2e-11,limit=100)[0] for l,u in zip(edges[:-1],edges[1:]))
    return T**(q+1-h)*val
def sgn(x):return 1 if x>.02 else -1 if x<-.02 else 0
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--E',required=True,type=Path);ap.add_argument('--replay',required=True,type=Path);ap.add_argument('--out',required=True,type=Path);a=ap.parse_args();p=a.E
    def hs(f):return hashlib.sha256(f.read_bytes()).hexdigest()
    manifest={}
    for line in (p/'SHA256SUMS.txt').read_text().splitlines():
        h,k=line.split();ck(hs(p/k)==h,'manifest');manifest[k]=h
    ck(set(manifest)=={f.name for f in p.iterdir() if f.is_file() and f.name!='SHA256SUMS.txt'},'manifest_scope')
    h,k=(p/'PROTOCOL.sha256').read_text().split();ck(h==hs(p/'PROTOCOL.md'),'protocol_hash')
    rows=list(csv.DictReader((p/'grid.csv').open()));res=json.loads((p/'result.json').read_text());ck(len(rows)==res['cases']==5040,'row_count')
    ck((p/'grid.csv').read_bytes()==(a.replay/'grid.csv').read_bytes() and (p/'result.json').read_bytes()==(a.replay/'result.json').read_bytes(),'replay_exact')
    seen={};counts={};max_rel=0.;max_slope=0.;fullmax=0.;err_source_rows=0
    for r in rows:
        h,q,t,l,u=(float(r[k]) for k in ('h','q','T','lo','hi'));key=(h,q,t,l,u);ck(key not in seen,'unique_grid');seen[key]=float(r['slope'])
        b1,b2=direct(h,q,t,l,u),direct(h,q,2*t,l,u)
        a1,a2=float(r['band']),float(r['next_band'])
        for v,w in ((b1,a1),(b2,a2)):
            e=abs(v-w)/abs(v);max_rel=max(max_rel,e);ck(e<2e-9,'independent_band')
        s=math.log2(b2/b1);truth=q+1-h;err=abs(s-float(r['slope']));max_slope=max(max_slope,err);ck(err<1e-8,'independent_log_ratio')
        ck(float(r['truth'])==truth,'theoretical_exponent');ck(int(r['observed'])==sgn(s) and int(r['expected'])==sgn(truth),'sign_threshold')
        ck(s<=q+1-l*t/math.log(2)+1e-9,'upper_bound')
        if math.isfinite(u):ck(s>=q+1-2*u*t/math.log(2)-1e-9,'lower_bound')
        if l==0 and math.isinf(u):
            fullmax=max(fullmax,abs(s-truth));ck(abs(s-truth)<1e-9,'full_scale')
        if l==0:ck(s>=truth-1e-9,'only_high_cut')
        if math.isinf(u):ck(s<=truth+1e-9,'only_low_cut')
        typ='full' if l==0 and math.isinf(u) else 'low_only' if math.isinf(u) else 'high_only' if l==0 else 'both'
        c=counts.setdefault(typ,Counter());c['n']+=1
        c['opposite']+=sgn(s)*sgn(truth)<0;c['masked_marginal']+=sgn(truth)==0 and sgn(s)!=0;c['false_marginal']+=sgn(truth)!=0 and sgn(s)==0;c['concordant']+=sgn(truth)==sgn(s)
    ck(set(seen)==set(itertools.product(H,Q,T,LO,HI)),'complete_cartesian_grid')
    ck(counts==res['counts'],'aggregate_counts')
    for h,q,t,l in itertools.product(H,Q,T,LO):
        z=[seen[h,q,t,l,u] for u in HI]
        for v,w in zip(z,z[1:]):ck(v>=w-1e-10,'upper_monotonic')
    for h,q,t,u in itertools.product(H,Q,T,HI):
        z=[seen[h,q,t,l,u] for l in LO]
        for v,w in zip(z,z[1:]):ck(v>=w-1e-10,'lower_monotonic')
    for d in res['examples']:
        k=tuple(float(d[k]) for k in ('h','q','T','lo','hi'));ck(d['slope']==seen[k],'examples')
    out={'assertions':sum(C.values()),'checks':dict(C),'counts':counts,'max_relative_band_error':max_rel,'max_log2_slope_error':max_slope,'max_full_band_exponent_error':fullmax,'distinct_independent_integrals':direct.cache_info().currsize,'scope':'Full synthetic grid with quadrature in transformed rate and dimensionless time; mathematical conditional result; source physical data not retrieved or reanalysed.'}
    a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
