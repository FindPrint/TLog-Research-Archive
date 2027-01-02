"""S130 independent read-only review A and F; no imports of primary analysis for arithmetic."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import collections,hashlib,math,json,itertools,sys,zipfile
from pathlib import Path
import numpy as np
from scipy.special import gammainc,gammaincc,gammaln
from scipy.integrate import quad
BASE=Path(__file__).resolve().parents[2]
A=BASE/'A/public';FF=BASE/'root/F'
C=collections.Counter()
def ck(k,v):
 assert bool(v),k;C[k]+=1
def load(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def close(x,y,atol=1e-12):return np.allclose(x,y,rtol=0,atol=atol)
def manifest(folder,name):
 for line in (folder/name).read_text().splitlines():
  h,p=line.split(maxsplit=1);ck('manifest_'+name,sha(folder/p.strip())==h)
def slope(m,extra=0):
 # Regression feasibility from all lower-bound vs upper-bound intercept inequalities.
 lo=-math.inf;hi=math.inf;d=m['delta']+extra
 for x,y in zip(m['x'],m['y']):
  for z,w in zip(m['x'],m['y']):
   a=z-x;b=w-y+2*d
   if a>0:hi=min(hi,b/a)
   elif a<0:lo=max(lo,b/a)
   elif b<0:return None
 return [lo,hi] if lo<=hi and math.isfinite(lo+hi) else None
def mid(i):return math.fsum(i)/2
def contain(i,x):return i is not None and i[0]<=x<=i[1]
def sgn(i):return None if i is None or i[0]<=0<=i[1] else 1 if i[0]>0 else -1
def sh(D,a,beta,c,kmin,q,t):
 p=(D+beta)/a
 # Independent adaptive integration of response over log t; factor out t power.
 def f(v):
  tt=t*math.exp(v);ct=c*tt
  g=gammainc(p,ct) if kmin==0 else gammaincc(p,ct*kmin**a)-gammaincc(p,ct)
  return math.exp((q+1-p)*v)*g
 val=quad(f,0,math.log(2),epsabs=1e-40,epsrel=1e-11)[0]
 return (q+1-p)*math.log(t)-math.log(a)-p*math.log(c)+gammaln(p)+math.log(val)
def section_a():
 manifest(A,'GEL_PROTOCOL.sha256');manifest(A,'SOURCE_GEL.sha256')
 E=load(A/'evidence.json');R=load(A/'results.json');Q=load(A/'qualification.json');M=load(A/'measured_response.json')
 ck('A_evidence_hash',R['source_sha']==sha(A/'evidence.json'))
 rows=E['groups'];dec=R['decisions'];D={(d['id'],d['q']):d for d in dec}
 splits=('DEV','CAL','HELD','TRANSFER','FORCING_HIDDEN','FORCING_DECLARED','CUTOFF_KNOWN','CUTOFF_HIDDEN','RESPONSE_GAIN_HIDDEN','GEOMETRY_GAIN_HIDDEN')
 expn=dict(zip(splits,(72,36,90,60,54,54,54,54,54,54)))
 ck('A_group_unique',len({g['id'] for g in rows})==len(rows)==582)
 ck('A_group_counts',collections.Counter(g['split'] for g in rows)==expn)
 ck('A_decisions',len(dec)==len(D)==1098)
 ck('A_slots',E['slots']==sum(len(g['G']['y'])+len(g['K']['y'])+sum(len(q['y']) for q in g['Q'].values())+(len(g['W']['y']) if g['W'] else 0) for g in rows))
 errors=[];stats=collections.defaultdict(list)
 x=np.log(np.array([.125,.25,.5,1]))
 for g in rows:
  sp,ia,io,rep=g['id'].split('|');ia,io,rep=map(int,(ia,io,rep));t=g['truth'];a=t['a'];d=t['D'];beta=t['beta'];c=t['c'];k=t['kmin']
  aa=([1.5,2.5] if sp=='TRANSFER' else [1,2,3])[ia]
  off=([-1.2,-.6,.6,1.2] if sp=='DEV' else [-.35,.35] if sp=='CAL' else [-1,-.25,0,.25,1] if sp in ('HELD','TRANSFER') else [-.5,0,.5])[io]
  ck('A_truth_grid',a==aa and d==2*a+off and 0<=rep<6 and .8<=c<=1.2)
  rg=np.random.default_rng(np.random.SeedSequence([1306819,splits.index(sp),ia,io,rep]))
  cc=rg.uniform(.8,1.2);ag=rg.uniform(-1,1);aw=rg.uniform(-1,1);ck('A_c_rng',c==cc)
  for name,y in [('G',ag+(d+t['geometry_bias'])*x),('K',math.log(c)+a*x)]+([('W',aw+beta*x)] if g['W'] else []):
   o=g[name];err=rg.uniform(-.025,.025,8)
   ck('A_GKW_axis',close(o['x'],np.repeat(x,2)) and o['delta']==.025)
   ck('A_GKW_reconstruction',close(o['y'],np.repeat(y,2)+err))
  for q,o in sorted(g['Q'].items()):
   q=int(q);amp=rg.uniform(-1,1);err=rg.uniform(-.025,.025,8)
   ts=np.array([128,256,512,1024]);target=np.array([sh(d,a,beta,c,k,q,z) for z in ts])+t['response_bias']*np.log(ts/128)
   z=np.repeat(amp+target,2)+err;errquad=max(abs(z-o['y']));errors.append(float(errquad))
   ck('A_Q_adaptive_integral',errquad<1e-9)
   ck('A_Q_axes',close(o['x'],np.repeat(np.log(ts),2)) and o['delta']==.025)
   r=D[g['id'],q];m=r['measurement'];G=slope(g['G']);K=slope(g['K']);W=slope(g['W']) if g['W'] else [0.,0.];Qq=slope(o,1e-8)
   for n,v in [('D',G),('a',K),('beta',W),('response_slope',Qq)]:ck('A_interval_'+n,m[n]==v or (v is not None and m[n] is not None and close(m[n],v)))
   true=q+1-(d+beta)/a
   ck('A_truth_formula',t['q_slope'][str(q)]==true)
   if G and K and W and min(G[0],K[0],G[0]+W[0])>0:
    s=[q+1-(G[1]+W[1])/K[0],q+1-(G[0]+W[0])/K[1]]
    ref=[(q+1)*K[0]-W[1],(q+1)*K[1]-W[0]]
    status='FINITE_CUTOFF_REFUSE' if g['declared']['kmin']>0 else 'NO_ASYMPTOTIC_TAIL_BOUND' if (G[1]+W[1])/K[0]>12 else 'PASS_DECLARED_SUPPORT'
   else:s=None;ref=None;status='NO_SUPPORT'
   ck('A_status',status==m['status'])
   if status=='PASS_DECLARED_SUPPORT':
    ck('A_prediction_bounds',close(m['prediction'],s) and close(m['reference'],ref))
   else:s=None;ref=None;ck('A_refusal',m['prediction'] is None and m['reference'] is None)
   cover={'D':contain(G,d),'a':contain(K,a),'beta':contain(W,beta),'response_slope':contain(Qq,true),'pred_slope':contain(s,true),'reference':contain(ref,(q+1)*a-beta)}
   ck('A_cover',cover==r['coverage'])
   comp=s is not None and Qq is not None and max(s[0],Qq[0])<=min(s[1],Qq[1]);sg=sgn(s)
   ck('A_certificates',r['certificate']==sg and r['qualified_certificate']==(sg if comp else None) and r['consistent_with_response']==comp)
   stats[f'{sp}|q{q}'].append(r)
 # Independent fits using slope values and explicit scalar sums, DEV only.
 for q in (0,1,2):
  train=stats[f'DEV|q{q}']
  def coef(rr,ratio=False):
   v=[(1 if ratio else 1/mid(r['measurement']['a']),mid(r['measurement']['response_slope'])+mid(r['measurement']['D'])/mid(r['measurement']['a'])) for r in rr]
   return math.fsum(x*y for x,y in v)/math.fsum(x*x for x,y in v)
  f=R['fits'][str(q)];ck('A_DEV_fit',close(f['pooled_R'],coef(train)) and close(f['ratio_R_a'],coef(train,True)))
  for a in f['per_a']:ck('A_DEV_per_a',close(f['per_a'][a],coef([r for r in train if r['a_label']==a])))
 for key,rs in stats.items():
  s=R['scores'][key];q=rs[0]['q'];ck('A_score_n',s['n']==len(rs))
  for k in s['coverage']:ck('A_score_cover',s['coverage'][k]==sum(r['coverage'][k] for r in rs))
  for k in ('certificate','qualified_certificate'):
   sel=[r for r in rs if r[k] is not None];ck('A_score_cert',s[k]=={'n':len(sel),'errors':sum(r[k]!=np.sign(r['truth']['q_slope'][str(q)]) for r in sel)})
  for r in rs:
   if not r['predictions']:continue
   m=r['measurement'];D0=mid(m['D']);aa=mid(m['a']);beta=mid(m['beta']);f=R['fits'][str(q)]
   p={'conditional':q+1-(D0+beta)/aa,'R2':(2-D0)/aa,'R4':(4-D0)/aa,'R6':(6-D0)/aa,'free_pooled':(f['pooled_R']-D0)/aa,'DEV_ratio':f['ratio_R_a']-D0/aa}
   if r['a_label'] in f['per_a']:p['free_per_a']=(f['per_a'][r['a_label']]-D0)/aa
   ck('A_predictions_no_Q',set(p)==set(r['predictions']) and all(close(p[k],r['predictions'][k]) for k in p))
  for k,v in s['model'].items():
   rr=[r for r in rs if k in r['predictions']];err=math.fsum(abs(r['predictions'][k]-r['truth']['q_slope'][str(q)]) for r in rr)/len(rr)
   ck('A_score_MAE',close(v['MAE'],err))
   rq=[r for r in rr if r['measurement']['response_slope'] is not None]
   if not rq:ck('A_Q_absent',k not in M[key]['response_MAE']);continue
   qerr=math.fsum(abs(r['predictions'][k]-mid(r['measurement']['response_slope'])) for r in rq)/len(rq)
   ck('A_observed_Q_MAE',close(qerr,M[key]['response_MAE'][k]['MAE']))
 # Proof of uniform upper tail: gamma tail monotone in p, decreasing in ct.
 tail=float(gammaincc(12,102.4));ck('A_tail_bound',tail<1e-8 and close(tail,R['gamma_tail_bound']))
 test=[R['scores'][f'{s}|q1'] for s in ('HELD','TRANSFER')]
 g1=all(all(s['coverage'][k]==s['n'] for k in ('D','a','response_slope','pred_slope','reference')) and s['certificate']['errors']==0 for s in test)
 g2=all(all(s['model']['conditional']['MAE']<s['model'][m]['MAE'] for m in ('R2','R4','R6','free_pooled')) for s in test)
 z=R['scores']['FORCING_DECLARED|q1'];g3=all(z['coverage'][k]==z['n'] for k in ('D','a','beta','pred_slope','reference','response_slope')) and z['certificate']['errors']==0
 ck('A_gates',R['gates']=={'G1':g1,'G2':g2,'G3':g3,'G4':'DOCUMENTED_NOT_CONFIRMATORY'})
 # Hidden forcing vs geometry exact integral alias for three q and both supports.
 for a,d,beta,c,k,q,t in itertools.product((1.,2.,3.),(2.,4.),(.7,-.3),(.8,1.2),(0.,.09),(0,1,2),(128.,1024.)):
  ck('A_forcing_exact_alias',abs(sh(d,a,beta,c,k,q,t)-sh(d+beta,a,0.,c,k,q,t))<1e-13)
 return {'groups':len(rows),'decisions':len(dec),'slots':E['slots'],'max_independent_Q_error':max(errors),'gamma_tail':tail,'gates':R['gates'],'qualification_primary':Q['passed'],'primary_held':test,'stress':{k:{x:v[x] for x in ('status','coverage','certificate','qualified_certificate','compatible')} for k,v in R['scores'].items() if k.split('|')[0] in splits[4:]}}
def section_f():
 manifest(FF,'GEL.sha256');manifest(FF,'SHA256SUMS.txt')
 J=load(FF/'results.json');rows=J['rows'];ck('F_rows',len(rows)==8192)
 agg=collections.defaultdict(list);grp=collections.defaultdict(list)
 for r in rows:
  n=(16,32)[r['group']%2];k=r['k'];a=.05/(16 if r['scope']=='family16' else 1);d={'weak_pos':.012,'strong_pos':.12,'weak_neg':-.012,'zero':0.}[r['world']]
  # Extremal values of deterministic eigenspectra are known from construction.
  rad=.09*math.sqrt(math.log(2/a)/(2*k)) if r['method']!='separate' else (2.1+2.19)*math.sqrt(math.log(4/a)/(2*k))
  ck('F_rad',close(r['radius'],rad));ck('F_truth',r['n']==n and close(r['delta'],d) and r['truth']==np.sign(d))
  lo=r['est']-rad;hi=r['est']+rad;sg=1 if lo>0 else -1 if hi<0 else 0
  ck('F_interval',close(r['lo'],lo) and close(r['hi'],hi))
  ck('F_decision',r['cover']==(r['lo']<=r['delta']<=r['hi']) and r['sign']==sg and r['wrong']==bool(sg and sg!=np.sign(d)))
  agg[k,r['scope'],r['method']].append(r);grp[r['scope'],r['method'],r['group']].append(r)
 for q in J['summary']:
  rr=agg[q['k'],q['scope'],q['method']];ck('F_summary',q['n']==len(rr)==256 and q['cover']==sum(r['cover'] for r in rr) and q['wrong']==sum(r['wrong'] for r in rr) and q['sign_certified']==sum(r['sign']!=0 for r in rr) and close(q['mae'],math.fsum(abs(r['delta']-r['est']) for r in rr)/len(rr)))
 for q in J['group_coverage']:
  ss=[grp[q['scope'],q['method'],g] for g in range(64)];ck('F_group_summary',all(len(x)==16 for x in ss) and q['simultaneous_cover']==sum(all(r['cover'] for r in x) for x in ss))
 # Recompute three independent probe groups using matrix-vector multiplications instead of einsum.
 for gg in (0,31,63):
  n=(16,32)[gg%2];rng=np.random.default_rng(13060000+gg);V,_=np.linalg.qr(rng.normal(size=(n,n)));s=np.geomspace(.4,2.5,n);M=(V*s)@V.T
  dd=np.linspace(-.045,.045,n);dd-=dd.mean();z=rng.choice((-1.,1.),size=(512,n));w=rng.choice((-1.,1.),size=z.shape)
  r0=np.sum((z@M)*z,axis=1)/n
  for name,d in [('weak_pos',.012),('strong_pos',.12),('weak_neg',-.012),('zero',0.)]:
   S=(V*(s+dd+d))@V.T;yp=np.sum((z@S)*z,axis=1)/n-r0;ys=np.sum((w@S)*w,axis=1)/n-r0
   ck('F_SPD',np.linalg.eigvalsh(S)[0]>0)
   ck('F_spectral_bound',np.min(yp)>=d-.045-1e-13 and np.max(yp)<=d+.045+1e-13)
   for r in rows:
    if r['group']!=gg or r['world']!=name:continue
    k=r['k'];B=.045 if d<=0 else -.045
    est=np.mean(yp[:k])+(B if r['method']=='hidden_bias' else 0) if r['method'] in ('paired','hidden_bias') else np.mean(ys[:k])
    ck('F_independent_probe',close(est,r['est'],2e-14))
 return {'rows':len(rows),'group_coverage':J['group_coverage'],'summary_family16':[r for r in J['summary'] if r['scope']=='family16']}
if __name__=='__main__':
 a=section_a();f=section_f()
 out={'checks':dict(C),'assertions':sum(C.values()),'A':a,'F':f}
 Path(sys.argv[1]).write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
 print(out['assertions'])
