"""Independent direct covariance, integer bounds, moments, bootstrap and held scores."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
from collections import defaultdict
from itertools import product
import argparse,json,hashlib,math,csv
import numpy as np
def main(root,out):
 p=json.loads((root/'complete_plan.json').read_text());ch=json.loads((root/'chains.json').read_text());d=json.loads((root/'results.json').read_text());bt=json.loads((root/'bootstrap.json').read_text())
 ckcount=0
 def ck(x):
  nonlocal ckcount
  assert bool(x);ckcount+=1
 def eq(x,y,tol=2e-10):return math.isclose(x,y,abs_tol=tol,rel_tol=tol)
 def direct_ess(x):
    z=x-x.mean();s=np.dot(z,z)
    if s==0:return 0.
    ac=np.correlate(z,z,mode='full')[len(z)-1:]/s
    total=1.;past=math.inf
    for i in range(1,len(z)-1,2):
       v=ac[i]+ac[i+1]
       if v<=0:break
       past=min(past,v);total+=2*past
    return len(z)/max(total,1.)
 def qty(v,D,L,beta):
    E,M,ab,m2,m4,S,C=v;N=L**D;chi=N*m2;U=1-m4/(3*m2*m2) if m2>0 else None
    ratio=math.sqrt(chi/S-1)/(2*L*math.sin(math.pi/L)) if S>0 and chi>S else None
    g=3*U/ratio**D if U is not None and ratio is not None and ratio>0 else None
    return {'E':E,'M':M,'absM':ab,'M2':m2,'M4':m4,'S_kmin':S,'cluster':C,'chi0':chi,'chi':beta*chi,'chiabs':beta*N*(m2-ab*ab),'U':U,'xi_over_L':ratio,'g4':g}
 def same(a,b):
    for k in a:ck((a[k] is None and b[k] is None) or (a[k] is not None and b[k] is not None and eq(a[k],b[k])))
 def pos(q):return all(q[k] is not None and q[k]>0 for k in ['chi0','S_kmin','U','xi_over_L','g4'])
 groups=defaultdict(list);nobs=0
 ck(len(p)==len(ch)==184);ck(len({r['seed'] for r in p})==len(p));ck(len({r['file'] for r in p})==len(p))
 for r,c in zip(p,ch):
    path=root/'raw'/r['file'];raw=path.read_bytes();ck(hashlib.sha256(raw).hexdigest()==c['sha256']);ck(r['file']==c['file'])
    x=np.loadtxt(path,delimiter=',',skiprows=1);D,L=r['D'],r['L'];N=L**D
    ck(x.shape==(r['obs'],5));ck(np.array_equal(x[:,0],np.arange(r['obs'])));ck(np.isfinite(x).all())
    m=x[:,2];E=x[:,1];S=x[:,3];cl=x[:,4];mt=m*N;et=E*N
    ck(np.all(np.abs(mt-np.rint(mt))<1e-7));ck(np.all(np.abs(et-np.rint(et))<1e-7))
    ck(np.all((np.rint(mt).astype(int)-N)%2==0));ck(np.all((np.rint(et).astype(int)+D*N)%4==0))
    ck(np.all(np.abs(m)<=1));ck(np.all(np.abs(E)<=D));ck(np.all(S>=0)&np.all(S<=N+1e-9));ck(np.all((cl>=1)&(cl<=N)&(cl==np.rint(cl))))
    nobs+=len(x)
    v=np.array([sum(E)/len(E),sum(m)/len(m),sum(abs(m))/len(m),sum(m*m)/len(m),sum(m**4)/len(m),sum(S)/len(S),sum(cl)/len(cl)])
    for a,b in zip(v,c['moments']):ck(eq(a,b))
    same(qty(v,D,L,r['beta']),c['quantities'])
    series=[E,m*m,S];es=[direct_ess(a) for a in series]
    for k,a in zip(['E','M2','S'],es):ck(eq(a,c['ESS'][k],1e-7))
    key=f"{r['mode']}:{D}:{L}:{r['relative_beta']:.6f}";groups[key].append((r,v,series,es))
 ck(nobs==278528)
 for row in d['cell_results']:
    key=row['key'];g=groups[key];r=g[0][0];D,L,beta=r['D'],r['L'],r['beta'];m=np.stack([a[1] for a in g])
    q=qty(np.mean(m,axis=0),D,L,beta);same(q,row['observables'])
    errs=[];rh=[]
    for j in range(3):
       xx=np.stack([a[2][j] for a in g]);n=len(xx[0])//2
       a=np.vstack([xx[:,:n],xx[:,n:2*n]])
       W=np.var(a,axis=1,ddof=1).mean();B=n*np.var(a.mean(1),ddof=1)
       v=float(np.sqrt((n-1)/n+B/(n*W))) if W>0 else None;rh.append(v)
       key0=['E','M2','S'][j];ck(eq(v,row['rhat'][key0]))
    if len(g)!=4:errs.append('pilot_not_confirmatory')
    if min(min(a[3]) for a in g)<40:errs.append('ESS_LT40')
    if any(x is None or x>1.10 for x in rh):errs.append('RHAT_GT1.10_OR_UNDEFINED')
    if not pos(q):errs.append('NOT_POSITIVE')
    # Every chain bootstrap moment combination independently aggregated and compared.
    valid=[]
    for idx,z in enumerate(product(range(len(g)),repeat=len(g))):
       x=qty(sum(m[i] for i in z)/len(z),D,L,beta);same(x,bt[key][idx])
       if pos(x):valid.append(x)
    ck(len(valid)==row['valid_bootstrap'])
    if len(valid)/len(bt[key])<.95:errs.append('BOOT_VALID_LT95')
    for k in ['chi0','chi','chiabs','xi_over_L','U','g4']:
       yy=[x[k] for x in valid if x[k] is not None]
       ci=np.quantile(yy,[.025,.975]).tolist() if yy else None
       ck(ci==row['intervals'][k] if ci is None else all(eq(a,b) for a,b in zip(ci,row['intervals'][k])))
    if row['intervals']['g4'] is None or row['intervals']['g4'][0]<=0:errs.append('G4_INTERVAL_NOT_POSITIVE')
    ck(errs==row['reasons']);ck(row['qualified']==(not errs))
 # Independently reconstruct pilot selection from aggregate pilot quantities (not confirmation).
 for v in d['pilot_choices']:
    a=[r for r in d['cell_results'] if r['mode']=='PILOT' and r['D']==v['D'] and r['L']==v['L']]
    w=[(abs(r['observables']['xi_over_L']-.65),r['relative_beta']) for r in a if r['observables']['xi_over_L'] is not None]
    b=min(w) if w else None
    ck(v['selected']==(b[1] if b and b[0]<=.12 else None))
 # Independently verify fitted DEV intercept/power and held predictions for each model.
 for k,v in d['comparisons'].items():
    D,target=k.split(':');D=int(D)
    if 'models' not in v:continue
    rr=[r for r in d['cell_results'] if r['mode']=='PRIMARY' and r['D']==D]
    dv=[r for r in rr if r['split']=='DEV'];xx=np.log([r['L'] for r in dv]);yy=np.log([r['observables'][target] for r in dv])
    for name,x in v['models'].items():
       par=x['parameters']
       if name=='POWER_FREE':
         slope=sum((xx-xx.mean())*(yy-yy.mean()))/sum((xx-xx.mean())**2)
         ck(eq(slope,par['p']));ck(eq(yy.mean()-slope*xx.mean(),par['a']))
       elif name=='PURE2':ck(eq(np.mean(yy-2*xx),par['a']))
       elif name=='LOG_HALF':ck(eq(np.mean(yy-2*xx-.5*np.log(xx)),par['a']))
       elif name=='CONSTANT':ck(eq(yy.mean(),par['a']))
       elif name=='LOG_DECAY':ck(eq(np.mean(yy+np.log(xx)),par['a']))
       for sp in ['DEV','CAL','HELD']:
          rs=[r for r in rr if r['split']==sp];L=np.array([r['L'] for r in rs]);t=np.log([r['observables'][target] for r in rs])
          if name=='POWER_FREE':pr=par['a']+par['p']*np.log(L)
          elif name=='PURE2':pr=par['a']+2*np.log(L)
          elif name=='LOG_HALF':pr=par['a']+2*np.log(L)+.5*np.log(np.log(L))
          elif name=='CONSTANT':pr=np.full(len(L),par['a'])
          elif name=='LOG_DECAY':pr=par['a']-np.log(np.log(L))
          elif name=='SAT_EXP':pr=par['a']+np.log(1-np.exp(-L/par['b']))
          else:pr=np.log(par['floor']+par['A']/L)
          ck(all(eq(a,b) for a,b in zip(pr,x[sp]['log_prediction'])));ck(eq(np.mean(abs(pr-t)),x[sp]['mae']))
    for ref,z in v['tests'].items():
       targetname='LOG_HALF' if target=='chi0' else 'LOG_DECAY'
       a=v['models'][ref]['HELD']['mae'];b=v['models'][targetname]['HELD']['mae']
       ck(eq(a-b,z['gain']));ck(eq(1-b/a,z['relative_gain']))
       ck(z['gate']==(z['qualified'] and 1-b/a>=.1))
 for D,v in d['state_match'].items():
    q=[r for r in d['cell_results'] if r['mode']=='MATCH' and r['D']==int(D)]
    ck((v['status']=='QUALIFIED_STATE_MATCH')==(len(q)==2 and all(r['qualified'] and abs(r['observables']['xi_over_L']-.65)<=.08 for r in q)))
 out.write_text(json.dumps(dict(assertions=ckcount,chains=len(p),observations=nobs,cells=len(groups),scope='independent direct ESS and moments, quantification, bootstrap and predictive score'),sort_keys=True,indent=2)+'\n')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('out',type=Path);a=p.parse_args();main(a.root,a.out)
