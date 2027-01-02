"""Fixed finite-size comparators and independent-chain qualification."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import argparse,json,math,hashlib
from itertools import product
from collections import defaultdict
from pathlib import Path
import numpy as np
from run import get,dump,MATCH
def ess(x):
 z=x-x.mean();s=float(z@z)
 if s<=0:return 0.
 f=np.fft.rfft(z,n=2*len(z));ac=np.fft.irfft(f*np.conj(f))[:len(z)]/s
 prev=math.inf;t=1.
 for k in range(1,len(z)-1,2):
    v=float(ac[k]+ac[k+1])
    if v<=0:break
    prev=min(prev,v);t+=2*prev
 return float(len(z)/max(1.,t))
def rhat(X):
 X=np.asarray(X);n=X.shape[1]//2;A=np.concatenate((X[:,:n],X[:,n:2*n]),axis=0)
 W=float(np.mean(np.var(A,axis=1,ddof=1)));B=n*np.var(A.mean(axis=1),ddof=1)
 if W<=0:return None
 return float(np.sqrt(((n-1)/n*W+B/n)/W))
def moments(x):
 m=x[:,2]
 return np.array([x[:,1].mean(),m.mean(),np.abs(m).mean(),np.mean(m*m),np.mean(m**4),x[:,3].mean(),x[:,4].mean()])
def quantities(z,D,L,beta):
 e,m,ma,m2,m4,sk,cl=z;ch=L**D*m2;chabs=beta*L**D*(m2-ma*ma)
 U=1-m4/(3*m2*m2) if m2>0 else None
 xi=math.sqrt(ch/sk-1)/(2*L*math.sin(math.pi/L)) if sk>0 and ch>sk else None
 g4=3*U/xi**D if xi is not None and xi>0 and U is not None else None
 return dict(E=float(e),M=float(m),absM=float(ma),M2=float(m2),M4=float(m4),S_kmin=float(sk),cluster=float(cl),chi0=float(ch),chi=float(beta*ch),chiabs=float(chabs),U=float(U) if U is not None else None,xi_over_L=xi,g4=g4)
def quant_pos(q):return all(q[k] is not None and math.isfinite(q[k]) and q[k]>0 for k in ['chi0','S_kmin','U','xi_over_L','g4'])
def analyze_cells(root,plan):
 by=defaultdict(list);chains=[]
 for p in plan:
    a=get(root/'raw'/p['file'])
    assert a.shape==(p['obs'],5) and np.all(np.isfinite(a))
    x=np.stack((a[:,1],a[:,2]**2,a[:,3]));m=moments(a)
    e=[ess(v) for v in x];c={**p,'sha256':hashlib.sha256((root/'raw'/p['file']).read_bytes()).hexdigest(),'ESS':dict(zip(['E','M2','S'],e)),'moments':m.tolist(),'quantities':quantities(m,p['D'],p['L'],p['beta'])}
    chains.append(c);by[p['mode'],p['D'],p['L'],p['relative_beta']].append((p,x,m,c))
 cells=[];boots={}
 for key,rr in sorted(by.items()):
    mode,D,L,rel=key;beta=rr[0][0]['beta'];split=rr[0][0]['split'];x=np.stack([r[1] for r in rr]);m=np.stack([r[2] for r in rr])
    q=quantities(m.mean(0),D,L,beta);rh=[rhat(x[:,j]) for j in range(3)]
    rep=[quantities(m[list(k)].mean(0),D,L,beta) for k in product(range(len(rr)),repeat=len(rr))]
    valid=[u for u in rep if quant_pos(u)]
    ints={}
    for k in ['chi0','chi','chiabs','xi_over_L','U','g4']:
      v=[u[k] for u in valid if u[k] is not None]
      ints[k]=np.quantile(v,[.025,.975]).tolist() if v else None
    reasons=[]
    if len(rr)!=4:reasons.append('pilot_not_confirmatory' if mode=='PILOT' else 'missing_chain')
    if any(min(r[3]['ESS'].values())<40 for r in rr):reasons.append('ESS_LT40')
    if any(t is None or t>1.10 for t in rh):reasons.append('RHAT_GT1.10_OR_UNDEFINED')
    if not quant_pos(q):reasons.append('NOT_POSITIVE')
    if len(valid)/len(rep)<.95:reasons.append('BOOT_VALID_LT95')
    if ints['g4'] is None or ints['g4'][0]<=0:reasons.append('G4_INTERVAL_NOT_POSITIVE')
    k=f'{mode}:{D}:{L}:{rel:.6f}';boots[k]=rep
    cells.append(dict(key=k,mode=mode,D=D,L=L,relative_beta=rel,beta=beta,split=split,chains=len(rr),observables=q,rhat=dict(zip(['E','M2','S'],rh)),min_ESS=min(min(r[3]['ESS'].values()) for r in rr),intervals=ints,valid_bootstrap=len(valid),n_bootstrap=len(rep),qualified=not reasons,reasons=reasons))
 return chains,cells,boots
def fit_chi(L,y):
 L=np.asarray(L,float);y=np.log(y);x=np.log(L)
 out={}
 out['PURE2']={'a':float(np.mean(y-2*x))}
 out['LOG_HALF']={'a':float(np.mean(y-2*x-.5*np.log(x)))}
 v=np.linalg.lstsq(np.column_stack([np.ones(len(L)),x]),y,rcond=None)[0];out['POWER_FREE']={'a':float(v[0]),'p':float(v[1])}
 cand=[]
 for b in range(2,33,2):
    f=np.log(-np.expm1(-L/b));a=np.mean(y-f);cand.append((float(np.mean((y-a-f)**2)),b,float(a)))
 _,b,a=min(cand);out['SAT_EXP']={'a':a,'b':b}
 return out
def pred_chi(kind,p,L):
 x=np.log(np.asarray(L,float))
 if kind=='PURE2':return p['a']+2*x
 if kind=='LOG_HALF':return p['a']+2*x+.5*np.log(x)
 if kind=='POWER_FREE':return p['a']+p['p']*x
 return p['a']+np.log(-np.expm1(-np.asarray(L,float)/p['b']))
def fit_g(L,y):
 L=np.asarray(L,float);v=np.asarray(y,float);x=np.log(L);yy=np.log(v)
 p=np.linalg.lstsq(np.column_stack([np.ones(len(L)),x]),yy,rcond=None)[0]
 out={'CONSTANT':{'a':float(yy.mean())},'POWER_FREE':{'a':float(p[0]),'p':float(p[1])},'LOG_DECAY':{'a':float(np.mean(yy+np.log(x)))}}
 cand=[]
 for frac in [0,.25,.5,.75,1.]:
    c=frac*min(v);q=1/L;A=max(0,float(q@(v-c)/(q@q)));pred=c+A*q
    if np.all(pred>0):cand.append((float(np.mean((np.log(pred)-yy)**2)),float(c),A))
 _,c,A=min(cand);out['SAT_POS']={'floor':c,'A':A}
 return out
def pred_g(kind,p,L):
 L=np.asarray(L,float);x=np.log(L)
 if kind=='CONSTANT':return np.full(len(L),p['a'])
 if kind=='POWER_FREE':return p['a']+p['p']*x
 if kind=='LOG_DECAY':return p['a']-np.log(x)
 return np.log(p['floor']+p['A']/L)
def compare(cells,boots,D,target,seed):
 rr=sorted([r for r in cells if r['mode']=='PRIMARY' and r['D']==D],key=lambda r:r['L'])
 parts={k:[r for r in rr if r['split']==k] for k in ['DEV','CAL','HELD']}
 fit,pred=(fit_chi,pred_chi) if target=='chi0' else (fit_g,pred_g)
 if any(r['observables'][target] is None or r['observables'][target]<=0 for r in rr):return dict(status='NO_GO_NONPOSITIVE')
 ok=all(r['qualified'] for r in rr)
 def evaluate(vals):
    L=[r['L'] for r in parts['DEV']];p=fit(L,[vals[r['key']] for r in parts['DEV']]);out={}
    for k,v in p.items():
      o={'parameters':v}
      for sp in ['DEV','CAL','HELD']:
       r=parts[sp];L=[x['L'] for x in r];true=np.log([vals[x['key']] for x in r]);yp=pred(k,v,L)
       o[sp]={'L':L,'log_prediction':yp.tolist(),'mae':float(np.mean(abs(yp-true)))}
      out[k]=o
    return out
 vals={r['key']:r['observables'][target] for r in rr};score=evaluate(vals)
 rng=np.random.default_rng(seed);gain=defaultdict(list);nvalid=0
 names=('LOG_HALF',['PURE2','POWER_FREE','SAT_EXP']) if target=='chi0' else ('LOG_DECAY',['CONSTANT','POWER_FREE','SAT_POS'])
 for i in range(256):
    vv={r['key']:boots[r['key']][int(rng.integers(len(boots[r['key']])))] [target] for r in rr}
    if any(v is None or v<=0 for v in vv.values()):continue
    o=evaluate(vv);nvalid+=1
    for ref in names[1]:gain[ref].append(o[ref]['HELD']['mae']-o[names[0]]['HELD']['mae'])
 tests={}
 for ref in names[1]:
    a=score[ref]['HELD']['mae'];b=score[names[0]]['HELD']['mae'];improvement=1-b/a if a>0 else None
    tests[ref]=dict(gain=a-b,relative_gain=improvement,ci95=np.quantile(gain[ref],[.025,.975]).tolist() if gain[ref] else None,qualified=ok and nvalid>=244,gate=bool(ok and nvalid>=244 and improvement is not None and improvement>=.1))
 return dict(status='QUALIFIED' if ok else 'DESCRIPTIVE_ONLY_UNQUALIFIED_CELLS',models=score,tests=tests,valid_bootstraps=nvalid,unqualified=[r['key'] for r in rr if not r['qualified']],held_sizes=[r['L'] for r in parts['HELD']])
def main(root,out):
 p=json.loads((root/'complete_plan.json').read_text());chains,cells,boots=analyze_cells(root,p);comp={}
 for D in [2,3,4,5]:
    for target in ['chi0','g4']:comp[f'{D}:{target}']=compare(cells,boots,D,target,129090+D+(0 if target=='chi0' else 20))
 c4=comp['4:chi0'];g4=comp['4:g4'];gates={'G1':c4.get('tests',{}).get('PURE2',{}).get('gate',False),'G2':c4.get('tests',{}).get('POWER_FREE',{}).get('gate',False),'G3':all(g4.get('tests',{}).get(k,{}).get('gate',False) for k in ['CONSTANT','POWER_FREE'])}
 pair={}
 for D,ls in MATCH.items():
    q=sorted([r for r in cells if r['mode']=='MATCH' and r['D']==D],key=lambda r:r['L'])
    good=len(q)==2 and all(r['qualified'] and abs(r['observables']['xi_over_L']-.65)<=.08 for r in q)
    val=dict(status='QUALIFIED_STATE_MATCH' if good else 'NO_GO_STATE_MATCH',keys=[r['key'] for r in q],xi=[r['observables']['xi_over_L'] for r in q])
    if len(q)==2:
      a,b=q;val.update(delta_xi=b['observables']['xi_over_L']-a['observables']['xi_over_L'] if all(r['observables']['xi_over_L'] is not None for r in q) else None,chi_ratio=b['observables']['chi0']/a['observables']['chi0'],g4=[r['observables']['g4'] for r in q])
      if good:
        rng=np.random.default_rng(129100+D);delta=[]
        for i in range(256):
          x,y=[boots[r['key']][int(rng.integers(len(boots[r['key']])))] for r in q]
          if quant_pos(x) and quant_pos(y):delta.append(y['g4']-x['g4'])
        val['g4_difference_interval']=np.quantile(delta,[.025,.975]).tolist() if delta else None
    pair[str(D)]=val
 result=dict(scope='new synthetic equilibrium Ising finite-size; no Wolff physical time',chains=len(chains),cells=len(cells),qualified_primary=sum(r['qualified'] and r['mode']=='PRIMARY' for r in cells),primary_cells=sum(r['mode']=='PRIMARY' for r in cells),qualified_matches=sum(r['qualified'] and r['mode']=='MATCH' for r in cells),gates=gates,comparisons=comp,state_match=pair,pilot_choices=json.loads((root/'pilot_choices.json').read_text()),cell_results=cells)
 out.mkdir(parents=True,exist_ok=True);dump(out/'results.json',result);dump(out/'chains.json',chains);dump(out/'bootstrap.json',boots)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('out',type=Path);a=p.parse_args();main(a.root,a.out)
