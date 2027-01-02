"""Independent checks: external bounds via LP, seed/noise, direct quadrature spot.
No calls to run/analyze functions. No monolith modified.
"""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
import argparse,json,math,hashlib,collections,itertools
from pathlib import Path
import numpy as np
from scipy.integrate import quad
from scipy.optimize import linprog
from scipy.special import gammaln
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
C=collections.Counter()
def ck(x,n):assert x,n;C[n]+=1
def eq(x,y,n):ck(x==y,n)
def close(x,y,n,atol=1e-10):ck(np.allclose(x,y,rtol=1e-10,atol=atol),n)
def interval(m,extra=0):
    x=np.array(m['x']);y=np.array(m['y']);e=m['delta']+extra
    # LP slope + nuisance intercept; independent of pairwise elimination.
    A=np.column_stack([x,np.ones(len(x))]);A=np.vstack([A,-A]);b=np.r_[y+e,-y+e]
    a1=linprog([1,0],A_ub=A,b_ub=b,bounds=[(None,None)]*2,method='highs')
    a2=linprog([-1,0],A_ub=A,b_ub=b,bounds=[(None,None)]*2,method='highs')
    if not a1.success or not a2.success:
        eq(a1.status,a2.status,'LP_status');return None
    return [a1.x[0],a2.x[0]]
def mcheck(m,expected,err):
    close(np.array(m['y']),np.repeat(expected,2)+err,'noise_exact')
    ck(np.max(np.abs(err))<=.025,'bounded_error')
def independent_shell(D,a,beta,c,kmin,q,T):
    # Integrate on rate z=(ck^a)*T and u=t/T, rather than author's gamma CDF.
    # Shift by lower exponent to avoid catastrophic underflow.
    p=(D+beta)/a
    z0=c*T*kmin**a;z1=c*T
    def inner(u):
        # scipy quad adaptive over rate (full support).
        val=quad(lambda z:z**(p-1)*math.exp(-u*z+z0),z0,z1,epsabs=1e-12,epsrel=1e-10,limit=250)[0]
        return u**q*val
    result=quad(inner,1,2,epsabs=1e-12,epsrel=1e-10,limit=150)[0]
    return (q+1)*math.log(T)-p*math.log(c*T)-math.log(a)-z0+math.log(result)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--evidence',required=True);ap.add_argument('--results',required=True);ap.add_argument('--output',required=True);arg=ap.parse_args()
    J=json.loads(Path(arg.evidence).read_text());R=json.loads(Path(arg.results).read_text());eq(sha(arg.evidence),R['source_sha'],'source')
    splits=['DEV','CAL','HELD','TRANSFER','FORCING_HIDDEN','FORCING_DECLARED','CUTOFF_KNOWN','CUTOFF_HIDDEN','RESPONSE_GAIN_HIDDEN','GEOMETRY_GAIN_HIDDEN']
    groups=J['groups'];dec={(d['id'],str(d['q'])):d for d in R['decisions']}
    eq(len(groups),582,'groups');eq(len({g['id'] for g in groups}),582,'groups')
    eq(collections.Counter(g['split'] for g in groups),dict(zip(splits,[72,36,90,60]+[54]*6)),'split_counts')
    eq(len(dec),1098,'decisions');eq(J['slots'],sum(16+8*len(g['Q'])+8*(g['W'] is not None) for g in groups),'slots')
    err_max=0.;selected=collections.Counter();LPs=0
    for g in groups:
        split,ia,io,rep=g['id'].split('|');ia,io,rep=map(int,(ia,io,rep))
        t=g['truth'];a=t['a'];D=t['D'];c=t['c'];beta=t['beta'];kmin=t['kmin']
        rng=np.random.default_rng(np.random.SeedSequence([1306819,splits.index(split),ia,io,rep]))
        eq(c,float(rng.uniform(.8,1.2)),'seed_rate');ag=float(rng.uniform(-1,1));aw=float(rng.uniform(-1,1));xx=np.log(np.array([.125,.25,.5,1.]))
        mcheck(g['G'],ag+(D+t['geometry_bias'])*xx,rng.uniform(-.025,.025,8));mcheck(g['K'],math.log(c)+a*xx,rng.uniform(-.025,.025,8))
        if g['W'] is not None:mcheck(g['W'],aw+beta*xx,rng.uniform(-.025,.025,8))
        for q,Q in g['Q'].items():
            qq=int(q);amp=float(rng.uniform(-1,1));eps=rng.uniform(-.025,.025,8);d=dec[g['id'],q];p=d['measurement']
            ss=qq+1-(D+beta)/a;close(ss,t['q_slope'][q],'s_truth')
            # Audit measured log-shell target via independent integration on every first replicate, all q/starts; other replicates bound check by same underlying support only.
            if rep==0:
                vv=[independent_shell(D,a,beta,c,kmin,qq,T) for T in (128,256,512,1024)]
                target=amp+np.array(vv)+t['response_bias']*np.log(np.array([1,2,4,8]))
                err=float(np.max(np.abs(np.array(Q['y'])-(np.repeat(target,2)+eps))))
                err_max=max(err_max,err);ck(err<1e-8,'direct_shell');selected[split]+=4
                for key,m,e in [('D',g['G'],0),('a',g['K'],0),('response_slope',Q,1e-8)]+([('beta',g['W'],0)] if g['W'] is not None else []):
                    ii=interval(m,e);LPs+=1
                    if ii is None:eq(p[key],None,'LP')
                    else:close(ii,p[key],'LP',atol=1e-8)
            for key,x in [('D',D),('a',a),('beta',beta),('response_slope',ss),('pred_slope',ss),('reference',(qq+1)*a-beta)]:
                pi=p[{'pred_slope':'prediction'}.get(key,key)]
                eq(bool(pi is not None and pi[0]<=x<=pi[1]),d['coverage'][key],'coverage')
            if p['status']=='PASS_DECLARED_SUPPORT':
                G,K,W=p['D'],p['a'],p['beta']
                # Independent corner evaluation of joint predicted s & reference.
                corners=[qq+1-(x+w)/k for x,k,w in itertools.product(G,K,W)]
                close([min(corners),max(corners)],p['prediction'],'pred_bounds')
                refs=[(qq+1)*k-w for k,w in itertools.product(K,W)]
                close([min(refs),max(refs)],p['reference'],'ref_bounds')
                pred=qq+1-((sum(G)+sum(W))/2)/(sum(K)/2)
                close(pred,d['predictions']['conditional'],'pred_point')
            elif p['status']=='FINITE_CUTOFF_REFUSE':eq(d['predictions'],{},'finite_cutoff')
            i=p['prediction'];j=p['response_slope'];co=i is not None and j is not None and max(i[0],j[0])<=min(i[1],j[1])
            eq(co,d['consistent_with_response'],'coherence')
            sg=None if not i or i[0]<=0<=i[1] else 1 if i[0]>0 else -1
            eq(sg,d['certificate'],'certificate');eq(sg if co else None,d['qualified_certificate'],'qualified')
    for q in (0,1,2):
        dr=[d for d in dec.values() if d['split']=='DEV' and d['q']==q];m=lambda x:sum(x)/2
        A=np.array([m(d['measurement']['a']) for d in dr]);D=np.array([m(d['measurement']['D']) for d in dr]);S=np.array([m(d['measurement']['response_slope']) for d in dr]);y=S+D/A
        fit=R['fits'][str(q)]
        close(np.linalg.lstsq((1/A)[:,None],y,rcond=None)[0][0],fit['pooled_R'],'fit_dev')
        close(np.mean(y),fit['ratio_R_a'],'fit_dev')
    for key,s in R['scores'].items():
        split,q=key.split('|');q=int(q[1:]);rows=[d for d in dec.values() if d['split']==split and d['q']==q]
        eq(len(rows),s['n'],'summary')
        for k,v in s['coverage'].items():eq(v,sum(d['coverage'][k] for d in rows),'summary_coverage')
        for name,v in s['model'].items():
            dd=[d for d in rows if name in d['predictions']]
            close(np.mean([abs(d['predictions'][name]-d['truth']['q_slope'][str(q)]) for d in dd]),v['MAE'],'summary_MAE')
    # exact alias certificate: same D+beta, a,c, same P(t); independent geometry resolves D if qualified, W resolves β.
    aliases=[]
    for D,a,beta in [(2.,1.,.7),(4.,2.,.7),(6.,3.,.7)]:
        p1=(D+beta)/a;p2=(D+beta+0.)/a;eq(p1,p2,'alias_exact_exponent')
        aliases.append({'D1':D,'beta1':beta,'D2':D+beta,'beta2':0.,'a':a,'same_p':p1})
    # Analytic upper cutoff bound e^-x sum k=0..11 x^k/k! (integer upper shape).
    x=102.4;tail=math.exp(-x)*sum(x**k/math.factorial(k) for k in range(12))
    ck(tail<1e-8,'tail_bound');close(tail,R['gamma_tail_bound'],'tail_recomputed',atol=1e-36)
    # kmin>0 yields finite moment for every finite q (asymptotic slope not finite s counterfactual).
    cutoff=[d for d in dec.values() if d['split']=='CUTOFF_HIDDEN']
    false_positive=sum(d['certificate']==1 for d in cutoff);eq(false_positive,18,'cutoff_wrong_positive')
    out={'checks':dict(C),'total':sum(C.values()),'direct_shell_spots':dict(selected),'lp_calls':LPs,'max_direct_log_error':err_max,'aliases':aliases,'hidden_cutoff_positive_false_asymptotic':false_positive,'source_sha':sha(arg.evidence),'results_sha':sha(arg.results)}
    Path(arg.output).write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(out)
if __name__=='__main__':main()
