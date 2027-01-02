"""Independent checks of synthetic A and B, no imports from authors."""
import argparse,json,hashlib,collections,itertools,math
from pathlib import Path
import numpy as np
from scipy.integrate import quad
p=argparse.ArgumentParser();p.add_argument('--root',default='../..');p.add_argument('--output',default='review.json');a=p.parse_args()
P=Path(a.root);C=collections.Counter()
def ck(x,k):assert x,k;C[k]+=1
def near(a,b,rt=1e-10):return abs(a-b)<=rt*max(1e-30,abs(a),abs(b))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def seals(d):
 for q in d.glob('*.sha256'):
  for l in q.read_text().splitlines():
   h,n=l.split(maxsplit=1);n=n.lstrip('* ');f=d/n
   if f.exists():ck(sha(f)==h,'sealed_files')
A=P/'A/private/first';AP=P/'A/public';BP=P/'B/public'
seals(AP);seals(BP)
r=json.loads((A/'results.json').read_text());ch=json.loads((A/'chains.json').read_text());plan=json.loads((A/'complete_plan.json').read_text())
ck(len(ch)==len(plan)==r['chains']==184,'A_chain_count')
seen=set();groups=collections.defaultdict(list)
def ess(x):
 z=x-x.mean();den=z@z
 if den<=0:return 0
 tau=1.;prev=float('inf')
 for k in range(1,len(z)-1,2):
  v=(z[k:]@z[:-k]+z[k+1:]@z[:-(k+1)])/den
  if v<=0:break
  prev=min(prev,v);tau+=2*prev
 return len(z)/max(1.,tau)
for q in ch:
 f=A/'raw'/q['file'];ck(sha(f)==q['sha256'],'A_trace_sha')
 x=np.loadtxt(f,delimiter=',',skiprows=1);ck(x.shape==(q['obs'],5) and np.isfinite(x).all(),'A_trace_shape')
 y=x[:,2];m=[np.mean(x[:,1]),np.mean(y),np.mean(abs(y)),np.mean(y*y),np.mean(y**4),np.mean(x[:,3]),np.mean(x[:,4])]
 for u,v in zip(m,q['moments']):ck(near(u,v,1e-8) or abs(u-v)<1e-15,'A_moments')
 xx=[x[:,1],y*y,x[:,3]]
 for field,v in zip(('E','M2','S'),xx):ck(near(ess(v),q['ESS'][field],1e-9),'A_ESS')
 k=f"{q['mode']}:{q['D']}:{q['L']}:{q['relative_beta']:.6f}"
 groups[k].append((q,m,xx))
 # unique raw file, distinct seed (varies by run declaration).
 ck(q['file'] not in seen,'A_no_duplicate_trace');seen.add(q['file'])
def quantities(m,D,L,beta):
 e,m,ma,m2,m4,sk,cl=m;chi=L**D*m2;U=1-m4/(3*m2*m2);xi=math.sqrt(chi/sk-1)/(2*L*math.sin(math.pi/L)) if chi>sk>0 else None
 return {'chi0':chi,'chi':beta*chi,'chiabs':beta*L**D*(m2-ma*ma),'U':U,'xi_over_L':xi,'g4':3*U/xi**D if xi else None,'S_kmin':sk}
def rhat(data):
 x=np.asarray(data);n=x.shape[1]//2;u=np.concatenate((x[:,:n],x[:,n:2*n]));W=np.var(u,axis=1,ddof=1).mean()
 return math.sqrt(1-1/n+np.var(u.mean(1),ddof=1)/W) if W>0 else None
cells={x['key']:x for x in r['cell_results']};ck(set(cells)==set(groups),'A_cell_count')
for k,v in cells.items():
 q=groups[k];m=np.asarray([x[1] for x in q]);z=quantities(m.mean(0),v['D'],v['L'],v['beta'])
 for f,x in z.items():
  y=v['observables'][f];ck((x is None and y is None) or (x is not None and y is not None and near(x,y,1e-8)),'A_cell_observable')
 rh=[rhat([x[2][j] for x in q]) for j in range(3)];mi=min(min(x[0]['ESS'].values()) for x in q)
 for i,field in enumerate(('E','M2','S')):ck((rh[i] is None and v['rhat'][field] is None) or near(rh[i],v['rhat'][field]),'A_rhat')
 ck(near(mi,v['min_ESS']),'A_min_ESS')
 qualified=len(q)==4 and mi>=40 and all(x is not None and x<=1.1 for x in rh) and all(z[f] is not None and z[f]>0 for f in ('chi0','S_kmin','U','xi_over_L','g4')) and v['valid_bootstrap']/v['n_bootstrap']>=.95 and v['intervals']['g4'] is not None and v['intervals']['g4'][0]>0
 ck(qualified==v['qualified'],'A_qualification')
for key,v in r['comparisons'].items():
 D,target=key.split(':');D=int(D);rr=[z for z in cells.values() if z['mode']=='PRIMARY' and z['D']==D];tr=sorted([z for z in rr if z['split']=='DEV'],key=lambda x:x['L']);L=np.array([z['L'] for z in tr]);Y=np.log([z['observables'][target] for z in tr]);X=np.log(L)
 for name,model in v['models'].items():
  pars=model['parameters']
  if name=='PURE2':f=lambda l:pars['a']+2*np.log(l);ck(near(pars['a'],np.mean(Y-2*X)),'A_fit_dev')
  elif name=='LOG_HALF':f=lambda l:pars['a']+2*np.log(l)+.5*np.log(np.log(l));ck(near(pars['a'],np.mean(Y-2*X-.5*np.log(X))),'A_fit_dev')
  elif name=='LOG_DECAY':f=lambda l:pars['a']-np.log(np.log(l));ck(near(pars['a'],np.mean(Y+np.log(X))),'A_fit_dev')
  elif name=='CONSTANT':f=lambda l:np.full(len(l),pars['a']);ck(near(pars['a'],Y.mean()),'A_fit_dev')
  elif name=='POWER_FREE':
   p0=np.dot(X-X.mean(),Y-Y.mean())/np.dot(X-X.mean(),X-X.mean());a0=Y.mean()-p0*X.mean()
   ck(near(pars['p'],p0) and near(pars['a'],a0),'A_fit_dev');f=lambda l:pars['a']+pars['p']*np.log(l)
  elif name=='SAT_EXP':f=lambda l:pars['a']+np.log(-np.expm1(-l/pars['b']))
  elif name=='SAT_POS':f=lambda l:np.log(pars['floor']+pars['A']/l)
  for split in ('DEV','CAL','HELD'):
   z=sorted([z for z in rr if z['split']==split],key=lambda x:x['L']);ls=np.array([x['L'] for x in z]);v0=np.log([x['observables'][target] for x in z]);pred=f(ls)
   ck(near(np.mean(abs(v0-pred)),model[split]['mae']),'A_model_mae')
   ck(np.allclose(pred,model[split]['log_prediction'],rtol=1e-12,atol=1e-12),'A_prediction')
 for k,test in v['tests'].items():
  b=v['models']['LOG_HALF' if target=='chi0' else 'LOG_DECAY']['HELD']['mae'];a0=v['models'][k]['HELD']['mae']
  ck(near(a0-b,test['gain']) and near(1-b/a0,test['relative_gain']),'A_held_gain')
  ck(test['gate']==(all(z['qualified'] for z in rr) and v['valid_bootstraps']>=244 and 1-b/a0>=.1),'A_gate')
for q in r['pilot_choices']:
 valid=[z for z in q['pilots'] if z['xi_over_L'] is not None];best=min(valid,key=lambda x:(abs(x['xi_over_L']-.65),x['relative_beta']))
 # match results must use the nearest pilot when allowed.
 chosen=[v for v in cells.values() if v['mode']=='MATCH' and v['D']==q['D'] and v['L']==q['L']]
 ck((len(chosen)==1 and chosen[0]['relative_beta']==best['relative_beta']) if abs(best['xi_over_L']-.65)<=.12 else not chosen,'A_pilot_selection')
for D,rec in r['state_match'].items():
 vals=[cells[k] for k in rec['keys']];ck((rec['status']=='QUALIFIED_STATE_MATCH')==(len(vals)==2 and all(v['qualified'] and abs(v['observables']['xi_over_L']-.65)<=.08 for v in vals)),'A_match')
for key in ('results','chains','bootstrap'):
 ck(sha(A/(key+'.json'))==sha(P/'A/private/replay'/(key+'.json')),'A_replay')
B=json.loads((BP/'results.json').read_text());ck(B['protocol_sha256']==sha(BP/'PROTOCOL_S129_B_FR.md'),'B_protocol')
# counts by recursion of shell radii, independent integer enumeration instead of convolve
gr={'LINE':(1,0),'GRID2':(2,0),'COMB':(0,1),'COMB2':(0,2),'COMB2_LINE':(1,2),'COMB3':(0,3),'GRID4':(4,0)}
for name,counts in B['mass_counts'].items():
 a0,b=gr[name];shells=[1]+[0]*64
 for dim in [1]*a0+[2]*b:
  new=[0]*65
  for i in range(65):
   for j in range(65-i):
    new[i+j]+=shells[i]*(1 if j==0 else 2 if dim==1 else 4*j)
  shells=new
 for radius,n in counts.items():ck(sum(shells[:int(radius)+1])==n,'B_mass_count')
drows=B['held'];summary=collections.Counter();allerr=collections.defaultdict(list)
for row in drows:
 name=row['name'];T=row['T'];r0=B['spectra_returns'][name];he,cal,dev=r0['HELD'],r0['CAL'],r0['DEV']
 get=lambda q,t,field,k=None:q['vals'][str(t)][field] if k is None else q['vals'][str(t)][field][str(k)]
 p=[abs(get(cal,t,'p')/get(he,t,'p')-1) for t in (T,2*T,4*T)]
 aa=[abs(get(cal,t,'bands',1)/get(he,t,'bands',1)-1) for t in (T,2*T)]
 pm=get(he,4*T,'p')*he['volume'];inf=[]
 if name.startswith('F_'):
  alpha=float(name.split('_')[-1])
  # Rescaled k quadrature, avoiding overconcentration of narrow Fourier peak at large t.
  for t in (T,2*T,4*T):
   scale=t**(-1/(2*alpha));maxk=min(np.pi/scale,100**(1/(2*alpha)))
   # integration split into logarithmic subranges since peak widths vary.
   fun=lambda u:math.exp(-t*(2*math.sin(u*scale/2))**(2*alpha))
   points=[0,1]+[float(2**j) for j in range(1,40) if 2**j<maxk]+[maxk]
   v=scale/math.pi*sum(quad(fun,x,y,epsabs=1e-12,limit=200)[0] for x,y in zip(points,points[1:]))
   inf.append(abs(get(he,t,'p')/v-1))
  ck(np.allclose(inf,row['infinite_return_relative_error'],rtol=1e-4,atol=1e-8),'B_independent_infinite')
 ck(np.allclose(p,row['p_delta_cal_rel']) and np.allclose(aa,row['A_delta_cal_rel']) and near(pm,row['p_times_volume_at_4T']),'B_guard_terms')
 valid=max(p+aa+inf+[0])<=.05 and pm>=20;ck(valid==row['qualified'],'B_guard')
 ds=row['DS'];dh=row['DH'];ds0=-2*math.log2(get(he,2*T,'p')/get(he,T,'p'));ck(near(ds0,row['estimated_spectral_dimension']),'B_ds')
 for k in (0,1,2):ck(near(math.log2(get(he,2*T,'bands',k)/get(he,T,'bands',k)),row['band_log2_ratios'][str(k)]),'B_band_ratio')
 ratio=row['band_log2_ratios']['1'];pred={'spectral':2-ds/2,'mass':2-dh/2,'constant':0.}
 X=np.arange(5);Y=np.log2([get(dev,2**i,'bands',1) for i in range(5)]);pred['free_DEV']=np.dot(X-X.mean(),Y-Y.mean())/np.dot(X-X.mean(),X-X.mean())
 for k,val in pred.items():ck(near(val,row['predictions'][k]) or abs(val-row['predictions'][k])<1e-12,'B_prediction');ck(near(abs(val-ratio),row['errors'][k]) or abs(abs(val-ratio)-row['errors'][k])<1e-12,'B_error')
 summary['groups_total']+=1
 if valid:
  summary['groups_qualified']+=1
  summary['dimension_tol_qualified']+=abs(ds0-ds)<=.25
  summary['slope_tol_qualified']+=abs(ratio-pred['spectral'])<=.125
  target='marginal' if ds==4 else ('positive' if ds<4 else 'negative');sgn='marginal' if abs(ratio)<=.125 else ('positive' if ratio>0 else 'negative');summary['sign_correct_qualified']+=sgn==target
  if ds!=dh:summary['spectral_mass_different_qualified']+=1;summary['spectral_beats_mass_count']+=row['errors']['spectral']<row['errors']['mass']
  for k,v in row['errors'].items():allerr[k].append(v)
for k,v in summary.items():ck(v==B['summary'][k],'B_summary')
for k,v in allerr.items():ck(near(np.mean(v),B['summary']['mean_abs_error'][k]),'B_summary_MAE')
out={'assertions':sum(C.values()),'checks':dict(C),'A':{'gates':r['gates'],'qualified_primary':r['qualified_primary'],'primary_cells':r['primary_cells'],'refused_primary':[(v['key'],v['reasons']) for v in cells.values() if v['mode']=='PRIMARY' and not v['qualified']], 'state_match':{k:v['status'] for k,v in r['state_match'].items()}},'B':dict(summary),'scope':'independent data, finite guards, moments and scores; conditional synthetic models only'}
Path(a.output).write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(out)
