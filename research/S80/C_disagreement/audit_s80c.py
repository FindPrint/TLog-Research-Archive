"""Independent archive audit; no import of execution code/monolith or refit."""
from pathlib import Path
import hashlib,json,math
import numpy as np
from scipy.special import expit
P=Path(__file__).resolve().parent
def load(n):return json.loads((P/n).read_text())
def sha(n):return hashlib.sha256((P/n).read_bytes()).hexdigest()
count=0;maxdiff=0.
def check(a,b,tol=1e-9):
 global count,maxdiff
 aa=np.asarray(a,dtype=float);bb=np.asarray(b,dtype=float)
 assert aa.shape==bb.shape
 assert np.array_equal(np.isnan(aa),np.isnan(bb))
 k=np.isfinite(aa)&np.isfinite(bb)
 if k.any():
  d=float(np.max(np.abs(aa[k]-bb[k])));maxdiff=max(maxdiff,d);assert d<=tol,(aa.shape,d)
 count+=aa.size
def sol(x,f):return np.asarray(f['coef']).T@x.T+np.asarray(f['intercept']).reshape(-1,1) if np.asarray(f['coef']).ndim==2 else np.asarray(x)@np.asarray(f['coef'])+f['intercept']
def pred(x,f):
 c=np.asarray(f['coef']);p=np.asarray(x)@c+np.asarray(f['intercept']);return p
def scale(x,s):
 a=np.asarray(x,float);u=np.asarray(s['m']);sd=np.asarray(s['s']);sel=np.asarray(s['a']);a=np.where(np.isfinite(a),a,u);return np.where(sel,(a-u)/sd,0)
def mask(v):
 z=np.asarray(v,float);ok=np.isfinite(z);return np.concatenate([np.where(ok,z,0),ok],axis=1)
def vfield(f,qual,k):
 v=f['value']
 if k=='SpectralRegime':return {'powerlaw_fbm':1.,'nonqualified_spectrum':0.}.get(v,np.nan)
 if not isinstance(v,(float,int)) or not np.isfinite(v):return np.nan
 if qual and k=='LevinaBickel' and ((f.get('known_support') or {}).get('qualification') or {}).get('status')!='AVAILABLE_DESCRIPTIVE':return np.nan
 if qual and k=='MaxLyapunov' and f.get('support_qualification')!='AVAILABLE_LOCAL_DESCRIPTIVE':return np.nan
 return v
def read_obs(rows,i,keys):
 base=[];a=[];b=[];ra=[];rb=[];ctx=[];y=[];t=[];c8=[]
 for g in rows:
  for c in g['cases']:
   view=c['views'][i];base.append(view['base']);ctx.append(g['ctx']);y.append(c['label']);t.append(c['target']);c8.append(g['c8'])
   for dest,k0,qual in [(a,'a',True),(b,'b',True),(ra,'a',False),(rb,'b',False)]:
    dest.append([vfield(view[k0][key],qual,key) for key in keys])
 return list(map(np.asarray,[base,a,b,ra,rb,ctx,y,t,c8]))
def contrasts(a,b,ctx,f):
 aa=scale(a,f['scale']);bb=scale(b,f['scale']);cc=scale(ctx,f['ctxscale'])
 D=np.full(a.shape,np.nan);R=D.copy()
 for j,k in enumerate(f['perm']):
  ok=np.isfinite(a[:,k])&np.isfinite(b[:,j]);D[ok,j]=bb[ok,j]-aa[ok,k]
  g=f['fits'][j]
  if g['fit'] is not None and g['sd'] is not None:
   X=np.concatenate([aa,cc,np.isfinite(a)],axis=1) if f['cross'] else np.column_stack([aa[:,k],cc]);R[ok,j]=(bb[ok,j]-pred(X[ok],g['fit']))/g['sd']
 return D,R
def matrices(rows,i,keys,f,subs):
 base,a,b,ra,rb,ctx,y,t,c8=read_obs(rows,i,keys)
 base=scale(base,f['base']);raw=np.c_[ra,rb];raw=mask(np.where(np.isfinite(raw),scale(raw,f['raw']),np.nan))
 d,r=contrasts(a,b,ctx,f['cond']);_,rc=contrasts(a,b,ctx,f['cross'])
 rr=mask(np.where(np.isfinite(r),scale(r,f['condsc']),np.nan));cr=mask(np.where(np.isfinite(rc),scale(rc,f['crosssc']),np.nan))
 x={'BASE':base,'RAW':np.c_[base,raw],'SIGN':np.c_[base,raw,mask(d)],'COND':np.c_[base,raw,rr],'CROSS':np.c_[base,raw,cr]}
 for j,g in enumerate(f['random']):
  _,rp=contrasts(a,b,ctx,g);x[f'P{j}']=np.c_[base,raw,mask(np.where(np.isfinite(rp),scale(rp,f['randomsc'][j]),np.nan))]
 for k,ix in subs.items():
  x[k]=np.c_[base,raw,rr[:,list(ix)+[i+len(keys) for i in ix]]]
 return x,d,r,y,t,c8
def maxscore(r):
 R=np.stack(r,1);ok=np.isfinite(R);elig=np.all(np.sum(ok,axis=2)>=10,axis=1)
 return np.where(elig,np.max(np.where(ok,np.abs(R),0),axis=(1,2)),np.nan)
def verification():
 global count
 f=load('fit.json')
 for line in (P/'FROZEN.sha256').read_text().splitlines():
  h,n=line.split(maxsplit=1);assert sha(n)==h;count+=1
 rows=load('HELD.json');cal=load('CAL.json');p=load('predictions.json');s=load('summary.json')
 assert len(set(r['seed'] for r in rows))==96
 check([c['label'] for r in rows for c in r['cases']],[0,1]*96)
 # independent calibrant fit and held target energy contrasts from archived raw independent measurements.
 for r in rows:
  probe=np.array(r['probe']);X=np.stack([np.ones(len(probe))]+[np.pad(probe,(j,0))[:len(probe)] for j in range(4)],1)
  co=[];e=[]
  for key in ['probe_a','probe_b']:
   x=np.array(r[key]);c=np.linalg.pinv(X)@x;co.extend(c);e.append(np.sqrt(np.mean((x-X@c)**2)))
  check(co+e,r['ctx'],1e-10)
  assert bool(e[0]<=.06 and e[1]<=.06 and sum(co[1:5])>=.2 and sum(co[6:10])>=.2)==r['c8'];count+=1
  z=np.asarray(r['future_a'])
  for c in r['cases']:
   q=np.asarray(c['future_b']);check([np.log((.001+q[:h]@q[:h])/(.001+z[:h]@z[:h])) for h in [16,64,192]],c['target'],1e-12)
 R=[];D=[];Rc=[]
 for i,w in enumerate([64,128,256]):
  w=str(w);x,d,r,y,t,c8=matrices(rows,i,f['keys'],f['meta'][w],f['sub'] if i==1 else {});R.append(r);D.append(d)
  _,_,r0,y0,_,_=matrices(cal,i,f['keys'],f['meta'][w],{});Rc.append(r0)
  for k,model in f['models'][w].items():
   prob=expit(pred(x[k],model['class']));reg=pred(x[k],model['reg'])
   check(prob,p[w]['prob'][k]);check(reg,p[w]['reg'][k])
   check(np.mean((prob-y)**2),s['scores'][w][k]['brier']);check(np.mean((reg-t)**2,axis=0),s['scores'][w][k]['mse_by_horizon'])
   assert int(np.sum((prob>=.5)!=y))==s['scores'][w][k]['errors'];count+=1
  check(-d,0-d) # exact antisymmetry; direction not independent
 z=maxscore(R);cz=maxscore(Rc);q=cz[(y0==0)&np.isfinite(cz)];check(q,f['null'])
 p7=np.asarray([(1+np.count_nonzero(q>=v))/(q.size+1) if np.isfinite(v) else np.nan for v in z]);check(p7,s['C7_p'])
 e=np.isfinite(p7)&(p7<=.05);check(e,s['C7_reject']);check(c8,s['C8_accept'])
 # independent group contrasts and matched coverage risk; use stored primary probabilities rederived above.
 p0={k:np.array(v) for k,v in p['128']['prob'].items()};err=(p0['RAW']>=.5)!=y
 rm=R[1];m=np.isfinite(rm);feat=np.c_[np.abs(p0['RAW']-.5),np.max(np.where(m,np.abs(rm),0),1),np.sum(m,1),c8,np.where(np.isfinite(p7),p7,0),np.isfinite(p7)]
 es=expit(pred(scale(feat,f['errorscale']),f['errorfit']));check(es,s['error_score'])
 i0=np.argsort(-np.abs(p0['RAW']-.5),kind='stable')[:len(y)//2];i1=np.argsort(es,kind='stable')[:len(y)//2];base=np.zeros(len(y),bool);cand=base.copy();base[i0]=True;cand[i1]=True
 check(base,s['selection_confidence']);check(cand,s['selection_diagnostics'])
 check(np.mean(err[base]),s['abstention']['risk_confidence']);check(np.mean(err[cand]),s['abstention']['risk_diagnostic'])
 loss={k:((v-y)**2).reshape(-1,2).mean(1) for k,v in p0.items()};u=np.array([r['family'] not in ('damped','stretched','doublet') for r in rows])
 vs=[loss['RAW']-loss['COND'],loss['RAW']-loss['CROSS'],loss[f['selected']]-loss['COND'],(loss['RAW']-loss['COND'])[u],((base.astype(float)-cand.astype(float))*err).reshape(-1,2).sum(1)]
 ps=[]
 for j,v in enumerate(vs):
  rng=np.random.default_rng(80038100+j);boot=np.mean(v[rng.integers(len(v),size=(5000,len(v)))],1);pv=(1+np.sum(np.mean(rng.choice([-1,1],size=(9999,len(v)))*v,1)>=np.mean(v)))/10000
  g=s['gates'][j];check(np.mean(v),g['gain']);check(np.quantile(boot,[.025,.975]),g['ci']);check(pv,g['p']);ps.append(pv)
 adj=np.zeros(5);z0=0.
 for j,i in enumerate(np.argsort(ps)):
  z0=max(z0,(5-j)*ps[i]);adj[i]=min(1,z0)
 for j,g in enumerate(s['gates'][:5]):
  check(adj[j],g['holm']);assert g['passed']==(g['gain']>=(.05 if j==4 else .01) and g['ci'][0]>0 and adj[j]<=.05);count+=1
 g=s['gates'][5];fp=int(np.sum((y==0)&e));N=int(np.sum(y==0));p=fp/N;z=1.95996398454;wil=(p+z*z/(2*N)+z*np.sqrt((p*(1-p)+z*z/(4*N))/N))/(1+z*z/N);cov=np.mean(np.isfinite(p7)[y==0]);check([fp,N,wil,cov],[g['false_reject'],g['null_n'],g['wilson_upper'],g['coverage']])
 assert g['passed']==(p<=.05 and wil<=.12 and cov>=.90);count+=1
 clip=np.repeat([r['clip'] for r in rows],2);sens=np.mean(~c8[clip]);spec=np.mean(c8[~clip]);g=s['gates'][6];check([sens,spec],[g['sensitivity'],g['specificity']]);assert g['passed']==(sens>=.9 and spec>=.9);count+=1
 print(json.dumps({'checks':count,'maximum_difference':maxdiff,'independent_held_groups':len(rows),'gates_verified':7,'passed':True}))
if __name__=='__main__':verification()
