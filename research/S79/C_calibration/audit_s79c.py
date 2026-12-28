"""Independent recomputation from archived groups and frozen fit. No runner/monolith imports."""
import json,hashlib,math,argparse
from pathlib import Path
import numpy as np
from scipy.spatial.distance import cdist
from scipy.special import expit
from scipy.stats import norm
P=Path(__file__).resolve().parent
def load(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
cnt=0
def ck(x):
 global cnt
 assert x
 cnt+=1
def match(x,y,tol=1e-11):
 ck(np.allclose(x,y,rtol=tol,atol=tol,equal_nan=True))
def dh(x):return hashlib.sha256(np.ascontiguousarray(x,dtype='<f8').tobytes()).hexdigest()
def newcloud(g,prot):
 # Replay explicitly documented geometry generator with independent matrix-distance estimates below.
 rng=np.random.default_rng(g['seed']);fam=g['family'];d=g['d_true'];n=max(v['n'] for v in g['views']);Ls=prot['geometry'][g['part']+'_L'];L=Ls[int(rng.integers(len(Ls)))];ck(L==g['L'])
 if fam in ('box_linear','smooth_graph'):z=rng.uniform(-1,1,(n,d))
 elif fam=='normal_linear':z=rng.normal(0,.5,(n,d))
 elif fam=='laplace_linear':z=rng.laplace(0,.45,(n,d))*np.linspace(.55,1.45,d)
 else:raise ValueError
 if fam=='smooth_graph':
  B=rng.normal(size=(d,8-d));V=np.c_[z,.35*np.sin(z@B)];Q=np.linalg.qr(rng.normal(size=(8,8)))[0]
  # Hash requires original multiplication association (L * (V@Q)).
  X=L*(V@Q)
 else:
  Q=np.linalg.qr(rng.normal(size=(8,d)))[0];X=L*(z@Q.T)
 ck(dh(X)==g['max_cloud_sha']);return X
def dimension_est(x):
 n,m=x.shape
 d=cdist(x,x);np.fill_diagonal(d,np.inf);r=np.sort(d,axis=1)
 rs=r[:,:10]
 # Native local nearest-neighbor formulas (qualified finite positive supports here).
 v=np.sort(np.log(r[:,1]/r[:,0]));nk=max(10,round(.9*len(v)));y=-np.log1p(-np.arange(1,nk+1)/(len(v)+1))
 tw=float(v[:nk]@y/(v[:nk]@v[:nk]))
 lb=float(np.median(1/np.mean(np.log(rs[:,-1,None]/rs[:,:-1]),axis=1)))
 # F3 caps 420 via stride and standardizes columns.
 sub=x[::max(1,math.ceil(n/420))]
 col=sub/np.max(np.abs(sub),axis=0);col-=col.mean(axis=0);col/=col.std(axis=0)
 d=cdist(col,col);np.fill_diagonal(d,np.inf);r=np.sort(d,axis=1)
 v=np.sort(np.log(r[:,1])-np.log(r[:,0]));rank=(np.arange(len(v))+.5)/len(v);keep=(rank>=.1)&(rank<=.9)
 ft=float(v[keep]@(-np.log1p(-rank[keep]))/(v[keep]@v[keep]))
 fl=float(9/np.mean(np.sum(np.log(r[:,9,None])-np.log(r[:,:9]),axis=1)))
 return {'native_TwoNN':tw,'native_LB':lb,'F3_TwoNN':ft,'F3_LB':fl}
def mapval(x,x0,m):
 return {'log':lambda:math.log(x)/math.log(x0),'linear':lambda:x/x0,'sqrt':lambda:math.sqrt(x/x0),'saturating':lambda:x/(x+x0)*2,'constant':lambda:1.}[m]()
def calibrate(a,g,v,f):
 if a=='truth':return float(g['d_true'])
 val=v['estimates'][a]['value'];c=f['geometry'][a]
 if val is None or not c['available']:return np.nan
 coeff=np.asarray(c['coefs']);return float(coeff@np.array([val,1,math.log(v['n']/256)]))
def rowfeat(g,v,r,i,sp,f):
 inst=r['instruments'][i];z=inst['response_features'].copy();typ=sp['kind']
 if typ=='plus29':
  fields=inst['battery']['192']['fields']
  for k in sp['keys']:
   x=fields[k]['value'];val=x if isinstance(x,(float,int)) and np.isfinite(x) else np.nan
   z += [val,float(not np.isfinite(val))]
  c=str(fields['SpectralRegime']['value']);z+=[float(c==cat) for cat in sp['cats']]
 elif typ!='base':
  d=calibrate(sp['anchor'],g,v,f)
  x,x0=(v['n'],256) if sp['size']=='n_observation' else (g['L'],4)
  size=mapval(x,x0,sp['map']);z += [d,size,float(not np.isfinite(d))]
  if typ=='T':z += [(d-sp['ref'])*size]
 return z
def stats(v,seed):
 v=np.array(v);rng=np.random.default_rng(seed);bs=rng.choice(v,size=(2000,len(v)),replace=True);low,high=np.quantile(bs.mean(1),[.025,.975]);sg=rng.choice([-1,1],size=(9999,len(v)));p=(1+np.sum((sg*v).mean(1)>=v.mean()-1e-14))/10000
 return float(v.mean()),[float(low),float(high)],float(p)
def ntest(x,s=.35):
 ps=[float(2*norm.cdf(-abs(np.mean(x[:w]))*np.sqrt(w)/s)) for w in [64,128,192]]
 return ps,min(ps)*3<=.05
def audit(root):
 global cnt
 prot=load(root/'protocol.json');dev=load(root/'dev/groups.json');held=load(root/'held/groups.json');f=load(root/'dev/fit.json');scores=load(root/'held/summary.json');prs=load(root/'held/predictions.json');geo=load(root/'held/geometry.json');losses=load(root/'held/losses.json');null=load(root/'held/null.json')
 for l in (root/'FROZEN.sha256').read_text().splitlines():
  h,p=l.split(maxsplit=1);ck(sha(root/p)==h)
 ck(set(g['seed'] for g in dev).isdisjoint(g['seed'] for g in held))
 ck(len(dev)==60 and len(held)==80)
 # Check external metrology fit against weighted least-squares normal equations.
 for a,cal in f['geometry'].items():
  rows=[]
  for g in dev:
   vv=[v for v in g['views'] if v['estimates'][a]['value'] is not None]
   for v in vv:rows.append([v['estimates'][a]['value'],1,math.log(v['n']/256),g['d_true'],1/len(vv)])
  a1=np.array(rows);x=a1[:,:3];coef=np.array(cal['coefs']);ck(coef[0]>0)
  match(x.T@((x@coef-a1[:,3])*a1[:,4]),0,1e-8)
 maxdim=0.
 for g in held:
  X=newcloud(g,prot)
  for v in g['views']:
   ck(dh(X[:v['n']])==v['sha']);actual=dimension_est(X[:v['n']])
   for a,z in actual.items():
    old=v['estimates'][a]['value']
    if old is not None:match(z,old,1e-9);maxdim=max(maxdim,abs(z-old))
  ck(g['response'][0]['mu']==-g['response'][1]['mu'])
  ck([r['label'] for r in g['response']]==[0,1])
  for r in g['response']:
   t=np.linspace(0,8,192);mu=r['mu'];p=r['p'];b=r['b'];x0=.25
   true=.25*np.exp(mu*t)/(1+b*x0**p*np.expm1(p*mu*t)/mu)**(1/p)
   match(true,r['true'])
   noise=[]
   for i in [0,1]:
    inst=r['instruments'][i];obs=np.array(inst['obs']);match(np.mean(inst['calibration']),inst['gain_est'])
    ck(inst['C8_qualified']==(abs(inst['gain_est']-1)<=.25));ps,reject=ntest(obs);match(ps,inst['C7']['p_values']);ck(reject==inst['C7']['reject'])
    noise.append(obs-inst['actual_gain']*true)
    z=np.array_split(obs,12);target=[x.mean() for x in z]+[x.std() for x in z]+[np.polyfit(t,obs,1)[0],np.corrcoef(obs[:-1],obs[1:])[0,1]]
    match(target,inst['response_features'])
    if i==0:
     for w in ('64','128','192'):ck(len(inst['battery'][w]['fields'])==29)
   match(noise[0],noise[1])
 for n in null:
  rng=np.random.default_rng(n['seed']);x=rng.normal(0,.35,192);ck(dh(x)==n['sha']);ps,rej=ntest(x);match(ps,n['C7']['p_values']);ck(rej==n['C7']['reject'])
 # All frozen predictions without replaying any fitting code.
 delta=0.;predcount=0
 R=[(g,v,r) for g in held for v in g['views'] for r in g['response']]
 y=np.array([r['label'] for _,_,r in R]);gid=np.array([g['seed'] for g,_,_ in R]);unique=np.unique(gid)
 for i,condition in enumerate(['clean','alias']):
  for k,sp in f['specs'].items():
   if i and sp['kind']=='plus29':continue
   X=np.array([rowfeat(g,v,r,i,sp,f) for g,v,r in R],float);a=f['models'][k];mu=np.array(a['mu']);X=np.where(np.isfinite(X),X,mu);Z=(X-mu)/np.array(a['scale']);Z[:,~np.array(a['active'],bool)]=0
   pred=expit(Z@np.array(a['coef'])+a['intercept']);old=np.array(prs[condition+':'+k]);match(old,pred,1e-11);delta=max(delta,float(np.max(abs(old-pred))));predcount+=len(y)
   L=(old-y)**2;match(L.mean(),scores['scores'][condition][k]['brier']);ck(int(np.sum((old>=.5)!=y))==scores['scores'][condition][k]['errors'])
   match([L[gid==s].mean() for s in unique],losses[condition][k])
 tests={}
 for ai,a in enumerate(prot['geometry']['estimators']):
  rows=geo[a]['rows'];err=[]
  for g in held:
   rs=[x for x in rows if x['seed']==g['seed'] and x['raw'] is not None and x['cal'] is not None]
   for v in g['views']:
    x=next(x for x in rows if x['seed']==g['seed'] and x['n']==v['n'])
    match(calibrate(a,g,v,f),x['cal'])
   if rs:err.append(np.mean([abs(x['raw']-g['d_true'])-abs(x['cal']-g['d_true']) for x in rs]))
  tests['G1_'+a]=stats(err,prot['seeds']['BOOTSTRAP']+ai)
  k=f'{a}:n_observation:log';err=np.asarray(losses['clean'][k+':D_G'])-np.asarray(losses['clean'][k+':T4'])
  tests['G4_'+a]=stats(err,prot['seeds']['BOOTSTRAP']+10+ai)
  d4=[x for x in rows if x['d_true']==4];good=sum(x['cal'] is not None and abs(x['cal']-4)<=.25 for x in d4);ck(good==geo[a]['d4_cal_near'])
  ck(scores['gates']['G2_'+a]==(good/len(d4)>=.8 and geo[a]['coverage']>=.9))
 adj={};m=0
 for j,k in enumerate(sorted(tests,key=lambda k:tests[k][2])):
  m=max(m,min(1.,(len(tests)-j)*tests[k][2]));adj[k]=m
 for k,(gain,ci,p) in tests.items():
  t=scores['tests'][k];match(gain,t['gain']);match(ci,t['ci95']);match(p,t['p_one_sided']);match(adj[k],t['holm'])
  ck(scores['gates'][k]==(gain>=(.10 if k.startswith('G1') else .01) and ci[0]>0 and adj[k]<.05))
 ck(sum(n['C7']['reject'] for n in null)==scores['C7_null']['reject'])
 return {'checks':cnt,'predictions_verified':predcount,'max_direct_dimension_delta':maxdim,'max_probability_delta':delta,'groups':len(held),'method':'Independent cdist neighbors, analytic pulse/known null, frozen model matrix/predictions, grouped gates and Holm; no runner import and no refit'}
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,default=P);args=ap.parse_args()
 print(json.dumps(audit(args.root),sort_keys=True))
