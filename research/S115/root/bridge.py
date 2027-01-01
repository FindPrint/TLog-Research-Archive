"""S115-C conditional spatiotemporal recovery identities; no empirical certification."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import argparse,collections,gzip,hashlib,itertools,json,math,sys,warnings
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.integrate import quad
from scipy.linalg import solve_banded,expm
from scipy.special import gammaln
H=Path(__file__).resolve().parent
CORE=Path(os.environ.get('TLOG_V350',H/'../../s110/D/R1/TLog_V3_5_0_Universel_Candidate.py')).resolve()
sha=lambda x:hashlib.sha256(x).hexdigest()
assert sha(CORE.read_bytes())=='8c5293e6cbb758c1d6ed498fdcf310a94547f7009aaaf76e4727dd33066673be'
sys.path.insert(0,str(CORE.parent));import TLog_V3_5_0_Universel_Candidate as core
FIELDS=tuple(core.V25_BATTERY_NAMES);REG=core.h8_registry()['fields'];assert set(FIELDS)==set(REG) and len(FIELDS)==29
DIMS=range(1,11);ALPHAS=(.5,1.,1.5,2.);LAM=(.02,.08,.32);KAP=(.5,2.);N=(128,256,512);REF=(2,4,6,8)
def dump(n,o):
 b=(json.dumps(o,sort_keys=True,allow_nan=False,separators=(',',':'))+'\n').encode();(H/n).write_bytes(gzip.compress(b,mtime=0) if n.endswith('.gz') else b)
def logG(D,a,k,l,t):
 # radial Fourier integral at origin, units length^-D. Never compare bare densities across D.
 logSurf=math.log(2)+D/2*math.log(math.pi)-gammaln(D/2)
 return float(logSurf-D*math.log(2*math.pi)+gammaln(D/a)-math.log(a)-(D/a)*math.log(k*t)-l*t)
def continuum():
 checks=0;maxerr=0.;naive=[];wrong=[];tlogerr=0.;correrr=0.;rows=0;quaderr=0.
 for D,a,k,l,t1,b in itertools.product(DIMS,ALPHAS,KAP,LAM,(1.,2.,4.),(2.,4.,8.)):
  t2=t1*b;delta=logG(D,a,k,l,t2)-logG(D,a,k,l,t1);est=-a*(delta+l*(t2-t1))/math.log(b);err=abs(est-D);maxerr=max(maxerr,err);assert err<1e-10;checks+=1
  naive.append(abs(-a*delta/math.log(b)-D))
  wrong.append(abs(-2*(delta+l*(t2-t1))/math.log(b)-D))
  for R in REF:
   v=logG(R,a,k,l,t2)-logG(R,a,k,l,t1);z=-a*(delta-v);tru=(D-R)*math.log(b);e=abs(z-tru);tlogerr=max(tlogerr,e);assert e<1e-10;checks+=1
   lref=.08;w=logG(R,a,k,lref,t2)-logG(R,a,k,lref,t1)
   e=abs(-a*(delta-w)-a*(l-lref)*(t2-t1)-tru);correrr=max(correrr,e);assert e<1e-10;checks+=1
  rows+=1
 # independent quadrature of radial return, shift log radius to avoid under/overflow.
 for D,a,k,t in itertools.product((1,4,10),(.5,1.,2.),KAP,(1.,3.)):
  q=D/a;z0=(math.log(q)-math.log(k*t))/a
  def f(z):return math.exp(q*(z-math.expm1(z)))
  integral=quad(f,-100,10,epsabs=1e-11,epsrel=1e-11,limit=300)[0]
  lograd=D*z0-q+math.log(integral/a)
  logsurf=math.log(2)+D/2*math.log(math.pi)-gammaln(D/2)
  numerical=logsurf-D*math.log(2*math.pi)+lograd-.08*t
  er=abs(numerical-logG(D,a,k,.08,t));quaderr=max(quaderr,er);assert er<1e-9;checks+=1
 # exact normalized shape alias of geometry and transport exponent
 alias=[]
 for t in (1.,2.,4.,8.,16.,64.):
  x=logG(2,1,1,.08,t)-logG(2,1,1,.08,1.)
  y=logG(4,2,1,.08,t)-logG(4,2,1,.08,1.)
  assert abs(x-y)<1e-12;checks+=1;alias.append(dict(t=t,log_ratio_D2_a1=x,log_ratio_D4_a2=y))
 # two-time alias differing D and lambda; 3rd time separates under fixed model
 l1=1.;l2=l1-math.log(2.)
 def rel(D,l,t):return logG(D,2,1,l,t)-logG(D,2,1,l,1.)
 tw={'D2_lambda':l1,'D4_lambda':l2,'difference_t2':rel(2,l1,2)-rel(4,l2,2),'difference_t4':rel(2,l1,4)-rel(4,l2,4)}
 assert abs(tw['difference_t2'])<1e-12 and abs(tw['difference_t4'])>0.1;checks+=2
 condition=[]
 for b in (1.001,1.01,1.1,2,4,16):
  t=np.geomspace(1,b,3);M=np.column_stack((np.ones(3),np.log(t),t))
  assert np.linalg.matrix_rank(M)==3;coef=np.linalg.solve(M,np.array([logG(4,2,1,.08,float(j)) for j in t]))
  ck=abs(-2*coef[1]-4);assert ck<1e-5;checks+=1
  # max coefficient perturbation from independent bounded errors |e|≤.001, exact linear bound
  row=np.linalg.inv(M)[1];condition.append({'b':b,'condition':float(np.linalg.cond(M)),'max_dimension_error_at_log_noise_0_001':float(2*.001*np.sum(np.abs(row))),'noiseless_error':float(ck)})
 return {'checks':checks,'cells':rows,'max_D_flow_error':maxerr,'max_Tlog_reference_error':tlogerr,'max_corrected_lambda_reference_error':correrr,'quadrature_max_log_error':quaderr,'naive_ignore_lambda_median_abs_D_error':float(np.median(naive)),'wrong_assume_a2_median_abs_D_error':float(np.median(wrong)),'wrong_assume_a2_max_D_error':max(wrong),'fractional_normalized_alias':alias,'two_time_alias':tw,'three_time_condition':condition}
def spatial():
 rows=[];checks=0;maxabs=0.;maxlocal=0.
 for h,l,k,n in itertools.product((.25,.5,1.,2.),LAM,KAP,(16,64,256)):
  alpha=2*math.asinh(h*math.sqrt(l/k)/2);i=np.arange(n+1,dtype=float)
  v=np.exp(-i*alpha)*(-np.expm1(-2*(n-i)*alpha))/(-math.expm1(-2*n*alpha))
  rate=k/h**2;band=np.zeros((3,n-1));band[0,1:]=-rate;band[1,:]=2*rate+l;band[2,:-1]=-rate;rhs=np.zeros(n-1);rhs[0]=rate
  sol=np.r_[1,solve_banded((1,1),band,rhs),0];err=float(np.max(np.abs(v-sol)));maxabs=max(maxabs,err);assert err<1e-10;checks+=1
  rec=rate*(sol[0]+sol[2]-2*sol[1])/sol[1];e=abs(rec-l)/l;maxlocal=max(maxlocal,e);assert e<1e-8;checks+=1
  exact=4*rate*math.sinh(alpha/2)**2;assert abs(exact-l)<1e-12;checks+=1
  ellh=h/alpha;ell=math.sqrt(k/l)
  naive_first=k*(math.log(sol[1])/h)**2
  rows.append({'h':h,'lambda':l,'kappa':k,'N':n,'tau':1/l,'ell_cont':ell,'ell_discrete':ellh,'L_over_ell':n*h/ell,'naive_first_relative_lambda_error':abs(naive_first-l)/l,'finite_solution_abs_error':err,'recurrence_relative_lambda_error':e})
 # continuum covariance of space-time scales under changing kappa
 examples=[]
 for k2 in (1.,.25,.0625):
  l1=.32;l2=.08;k1=1.
  tr=(1/l2)/(1/l1);er=math.sqrt(k2/l2)/math.sqrt(k1/l1)
  assert abs(er**2/tr-k2/k1)<1e-15;checks+=1
  examples.append({'kappa_after':k2,'tau_ratio':tr,'ell_ratio':er})
 return {'checks':checks,'cells':len(rows),'max_tridiagonal_abs_error':maxabs,'max_local_lambda_relative_error':maxlocal,'rows':rows,'transport_counterexamples':examples}
def ring_return(m,k,t):
 a=-4*k*t*np.sin(np.pi*np.arange(m)/m)**2;return float(np.log(np.mean(np.exp(a))))
def ring():
 rows=[];checks=0;err=0.
 for m,k,t in itertools.product((16,32,64),KAP,(.125,1.,4.,16.,64.)):
  M=np.zeros((m,m))
  for j in range(m):M[j,j]=-2*k;M[j,(j+1)%m]=k;M[j,(j-1)%m]=k
  a=float(math.log(expm(M*t)[0,0]));b=ring_return(m,k,t);e=abs(a-b);err=max(err,e);assert e<1e-11;checks+=1
 for m,D,k,l,t1,b in itertools.product((16,32,64),DIMS,KAP,LAM,(.125,1.,4.,16.,64.),(2.,4.)):
  t2=t1*b;delta=D*(ring_return(m,k,t2)-ring_return(m,k,t1))-l*(t2-t1)
  est=-2*(delta+l*(t2-t1))/math.log(b);rows.append({'m':m,'D':D,'kappa':k,'lambda':l,'t1':t1,'b':b,'D_flow':est,'relative_error':abs(est-D)/D})
  assert math.isfinite(est);checks+=1
 by={}
 for t in (.125,1.,4.,16.,64.):
  e=[r['relative_error'] for r in rows if r['t1']==t];by[str(t)]={'median_relative_error':float(np.median(e)),'max':max(e),'within_10pct':sum(v<=.1 for v in e),'cells':len(e)}
 return {'checks':checks,'cells':len(rows),'max_expm_vs_fourier_log_error':err,'by_t1':by,'rows':rows}
def values(D,l,k,n,mode):
 if mode=='space':
  x=np.arange(n)*.25;return np.exp(-x*math.sqrt(l/k))
 u=np.arange(n)*.125
 if mode=='uniform':return np.exp(-l*u)
 return np.exp(-l*u-(D/2)*np.log1p(u))
def measure(task):
 h,mode,v=task;order='undeclared' if mode=='space' else 'ordered_time';dt=None if mode=='space' else .125;prov=None if mode=='space' else 'exact synthetic temporal mesh'
 with warnings.catch_warnings():
  warnings.simplefilter('ignore');r=core.s57_qualified_battery(v,backend='f3',order=order,dt=dt,clock_provenance=prov)
 f={}
 for k,z in r['fields'].items():
  val=z['value'];assert val is None or isinstance(val,str) or math.isfinite(float(val))
  f[k]={'v':val,'status':z['status'],'class':REG[k]['h8_class'],'support':z.get('support_qualification'),'temporal':z['temporal_qualification']}
 assert set(f)==set(FIELDS);return h,{'29':f,'C8':r['status'],'axis':'declared_space_order_not_temporal' if mode=='space' else 'declared_time','C1':{'range':float(np.ptp(v)),'min':float(v.min()),'max':float(v.max())}}
def process(jobs,suffix):
 req={};unique={}
 for D,l,k,n,mode in itertools.product(DIMS,LAM,KAP,N,('space','uniform','point')):
  v=values(D,l,k,n,mode);h=sha(mode.encode()+v.astype('<f8').tobytes());req[(D,l,k,n,mode)]=h;unique.setdefault(h,(h,mode,v))
 # Exact controlled aliases identified in arrays independently of battery.
 checks=0
 for l,k,n,mode in itertools.product(LAM,KAP,N,('space','uniform')):
  assert len({req[D,l,k,n,mode] for D in DIMS})==1;checks+=1
 for D,l,n,mode in itertools.product(DIMS,LAM,N,('point','uniform')):
  assert req[D,l,KAP[0],n,mode]==req[D,l,KAP[1],n,mode];checks+=1
 # kappa/lambda paired alias, including different physical tau.
 for D,n in itertools.product(DIMS,N):
  assert req[D,.02,.5,n,'space']==req[D,.08,2.,n,'space'];checks+=1
 with ProcessPoolExecutor(max_workers=jobs) as ex:
  rows=dict(ex.map(measure,unique.values()))
 dump('batteries'+suffix+'.json.gz',rows);dump('profile_index'+suffix+'.json', [{'key':list(k),'hash':v,'C4_tau':1/k[1],'C4_ell':math.sqrt(k[2]/k[1])} for k,v in sorted(req.items())])
 pairs=collections.Counter();counts=collections.defaultdict(collections.Counter);status=collections.Counter();class_counts=collections.defaultdict(collections.Counter)
 mode_idx=4
 for key,h in req.items():
  for f,z in rows[h]['29'].items():status[(key[4],f,z['status'])]+=1
  # Raw field descriptive contrasts, support flags explicit; no physical claim.
  for axis,ind,ls in [('D',0,list(DIMS)),('lambda',1,list(LAM)),('kappa',2,list(KAP)),('n',3,list(N))]:
   at=ls.index(key[ind])
   if at+1==len(ls):continue
   key2=list(key);key2[ind]=ls[at+1];key2=tuple(key2);h2=req[key2]
   pairs[(key[4],axis)]+=1
   for f in FIELDS:
    a,b=rows[h]['29'][f],rows[h2]['29'][f]
    def usable(z):
     if z['status'] not in ('AVAILABLE_POINT','AVAILABLE_ZERO','AVAILABLE_CATEGORY'):return False
     st=z.get('support')
     return not (isinstance(st,str) and any(x in st.upper() for x in ('REFUS','NON_ESTIMABLE','UNRESOLVED','INVALID','DEGENERATE','INSUFFICIENT')))
    v,w=a['v'],b['v']
    if not usable(a) or not usable(b) or v is None or w is None:s='refused'
    elif isinstance(v,str) or isinstance(w,str):s='same_category' if v==w else 'changed_category'
    elif math.isclose(v,w,rel_tol=1e-10,abs_tol=1e-13):s='same'
    else:s='up' if w>v else 'down'
    counts[(key[4],axis,f)][s]+=1;class_counts[(key[4],axis,REG[f]['h8_class'])][s]+=1
    checks+=1
 # TLog using declared D at fixed ratio b cannot distinguish varying lambda.
 for D,b in itertools.product(DIMS,(2.,4.,8.)):
  assert len(set((D-4)*math.log(b) for l in LAM))==1;checks+=1
 return {'checks':checks,'requests':len(req),'unique_batteries':len(rows),'field_requests':len(req)*29,'unique_fields':len(rows)*29,'pair_counts':[{'mode':k[0],'axis':k[1],'pairs':v} for k,v in sorted(pairs.items())],
 'responses':[{'mode':k[0],'axis':k[1],'field':k[2],'class':REG[k[2]]['h8_class'],'counts':dict(v)} for k,v in sorted(counts.items())],
 'class_slot_counts':[{'mode':k[0],'axis':k[1],'class':k[2],'counts':dict(v)} for k,v in sorted(class_counts.items())],
 'status_counts':[{'mode':k[0],'field':k[1],'status':k[2],'count':v} for k,v in sorted(status.items())],
 'geometry_alias_uniform_planar':True,'transport_alias_plane':True,'local_normalized_kappa_alias':True,'physical_dimension_established_by_estimators':False}
def main():
 p=argparse.ArgumentParser();p.add_argument('--jobs',type=int,default=5);p.add_argument('--suffix',default='');o=p.parse_args()
 a=continuum();b=spatial();c=ring();print('analytic checks',a['checks'],b['checks'],c['checks'],flush=True);d=process(o.jobs,o.suffix)
 res={'scope':'CONDITIONAL_MATHEMATICAL_MODEL_NOT_REAL_VALIDATION','continuum':a,'spatial':b,'periodic_lattice':c,'profile_cartography':d,'total_checks':a['checks']+b['checks']+c['checks']+d['checks'],'reference4_universal':False,'monolith_changed':False};dump('results'+o.suffix+'.json',res)
 print(json.dumps({'checks':res['total_checks'],'unique_batteries':d['unique_batteries'],'requests':d['requests'],'continuum_max_error':a['max_D_flow_error'],'spatial_max_error':b['max_tridiagonal_abs_error'],'periodic':c['by_t1'],'transport_examples':b['transport_counterexamples'],'conditioning':a['three_time_condition']},indent=2))
if __name__=='__main__':main()
