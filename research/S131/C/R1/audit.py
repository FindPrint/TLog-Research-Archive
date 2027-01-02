"""Independent geometry/cost/SCM checks, actual V365 inverse request."""
import argparse,collections,itertools,sys,importlib.util,json
from pathlib import Path
from fractions import Fraction as F
from decimal import Decimal as D
import numpy as np
from run import STATES,OTHER,N,QUESTIONS,POLICIES,ACTIONS,COST,CONTEXTS,STRESS,CORE_SHA,PROTOCOL_SHA,SEED,sha,dump
C=collections.Counter()
def ck(k,v):
 assert bool(v),k;C[k]+=1
def label(s):
 a,b,g=s;return str(a),str(b),str(g),str(int(a==b==0)),f'{a}|{b}|{g}'
LAB=[label(s) for s in STATES]+[('UNKNOWN',)*5]
def center(s,x):
 a,b,g=s;return {'O':0,'P':g*(a+b),'M':g*(-a+b),'Q':g*(a-b),'N':g*(-a-b),'A':a,'B':b,'G':g}[x]
def epsilon(cx,x):return .14 if cx=='wide' and x in ('A','B','G') else .025
def bounds(cx,i,x):
 if i==OTHER or (cx=='missing' and x in ('A','B')):return None,None
 s=STATES[i];o=cx=='outer' and x in ('P','M','Q','N') and s[2]==2;h=D('.30' if o else '.08');z=D(str(center(s,x)))
 return ('outer' if o else 'exact'),(z-h,z+h)
def sets(cx,x,z):
 U=set();L=set();K=set();z=z if isinstance(z,D) else D(str(z));e=D(str(epsilon(cx,x)));lo=z-e;hi=z+e
 for i in range(N+1):
  typ,p=bounds(cx,i,x)
  if p is None:U.add(i);continue
  if max(lo,p[0])<=min(hi,p[1]):
   U.add(i)
   if typ=='exact':
    L.add(i)
    if p[0]<=lo and hi<=p[1]:K.add(i)
 ck('nested',K<=L<=U);return U,L,K
def initial(cx):return set(range(N)) if cx!='incomplete' else {i for i,s in enumerate(STATES) if s[2]==1}|{OTHER}
def projection(U):return [sorted({LAB[i][j] for i in U}) for j in range(5)]
def size(U):return sum(map(len,projection(U)))
def score(cx,x,ids,K):
 scope=set(ids);e=D(str(epsilon(cx,x)));ends=set();avg=[];loss=[]
 for i in range(N+1):
  _,p=bounds(cx,i,x)
  if p is not None:ends.update([p[0]-e,p[1]+e])
 worst=max(size(sets(cx,x,z)[0]&scope) for z in ends or {D(0)})
 for i in ids:
  _,p=bounds(cx,i,x)
  if p is None:
   avg.extend([size(sets(cx,x,0)[0]&scope)]*3);loss.extend([1]*3);continue
  m=sum(p)/2;d=(p[1]-p[0])/4
  for z in (m-d,m,m+d):
   u,l,k=sets(cx,x,z);avg.append(size(u&scope));loss.append(int(not(k&K&scope)))
 avg=sum(avg)/len(avg);loss=sum(loss)/len(loss)
 return [(2*size(scope)-worst-avg-2*loss)/COST[x],worst,avg,loss]
def request(m,cx,path,obs):
 co=[{'id':x,'level':'micro','scale':'micro','role':'probe','field':None,'backend':'external','kind':'numeric','quantity_type':'contrast','unit':'u','support':'slots'} for x in path]
 o={x:{'status':'declared_bound','provenance':'synthetic bounded instrument','bounds':[obs[x]['z']-obs[x]['delta'],obs[x]['z']+obs[x]['delta']],'available_at_exclusive':128,'resolution_declared':True,'independence_declared':False} for x in path}
 def meta(b):return {'basis':b,'unit':'u','support':'slots','provenance':'synthetic declaration'}
 rows=[];pm={}
 for i in sorted(initial(cx)):
  pred={};mm={}
  for x in path:
   k,b=bounds(cx,i,x)
   if b is not None:pred[x]={'status':'declared_bound','provenance':'synthetic model','bounds':[float(v) for v in b],'fidelity':'robust_exact' if k=='exact' else 'fast_outer_envelope'};mm[x]=meta('declared_model_box')
  key=f'H{i:02}';rows.append({'id':key,'labels':dict(zip(QUESTIONS,LAB[i])),'predictions':pred});pm[key]=mm
 contract={'schema':'tlog-finite-inverse-certificate-v1','scope':'DECLARED_FINITE_RECTANGULAR_CATALOG_ONLY','provenance':'synthetic model','scope_description':'finite Cartesian model'}
 contract.update({k:True for k in m._S120_REQUIRED_GUARANTEES});contract['finite_catalog_scope_complete_declared']=cx!='incomplete'
 un={'schema':'tlog-finite-inverse-uncertainty-v1','available_at_exclusive':0,'provenance':'synthetic intervals','catalog_scope_complete_declared':cx!='incomplete','observation_metadata':{a:meta('instrument_interval') for a in path},'prediction_metadata':pm}
 return {'schema':'tlog-finite-inverse-v1','cutoff_exclusive':128,'questions':list(QUESTIONS),'coordinates':co,'observations':o,'views':[{'id':'v','coordinates':path,'extends':[]}],'catalog':{'id':'s131','provenance':'synthetic declared catalogue','available_at_exclusive':0,'frozen_before_observation_declared':True,'hypotheses':rows},'certificate_contract':contract,'uncertainty_contract':un,'mc':{'draws':min(8,len(rows)),'seed':131}}
def main():
 p=argparse.ArgumentParser();p.add_argument('--core',required=True);p.add_argument('--evidence',required=True);p.add_argument('--summary',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 ck('core_sha',sha(a.core)==CORE_SHA);ck('protocol_sha',sha(Path(__file__).parent/'PROTOCOL_FR.md')==PROTOCOL_SHA)
 spec=importlib.util.spec_from_file_location('s131_core',a.core);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
 for aa,bb,g in STATES:
  for x,c,z in itertools.product(map(F,(-1,0,1)),map(F,(-1,1)),map(F,(-2,0,2))):
   e=z/g-aa*x-bb*c*x*x
   f=lambda t,c:aa*t+bb*c*t*t+e
   ck('SCM_passive_alias',g*f(x,c)==z)
   ck('SCM_odd',(f(1,1)-f(-1,1))/2==aa)
   ck('SCM_even',(f(1,1)-f(1,-1))/2==bb)
   for name,xx,cc in [('P',1,1),('M',-1,1),('Q',1,-1),('N',-1,-1)]:ck('SCM_do',g*(f(xx,cc)-f(0,cc))==center((aa,bb,g),name))
 # Independent Decimal sweep, every interval boundary and open cell midpoint.
 for cx in CONTEXTS+STRESS:
  for x in ACTIONS:
   e=D(str(epsilon(cx,x)));ends=sorted({v for i in range(N+1) for _,p in [bounds(cx,i,x)] if p is not None for v in (p[0]-e,p[1]+e)})
   if not ends:ends=[D(0)]
   points=ends+[(a+b)/2 for a,b in zip(ends,ends[1:])]+[ends[0]-1,ends[-1]+1]
   allids=initial(cx)
   ck('boundary_midpoints_max',max(size(sets(cx,x,z)[0]&allids) for z in ends)==max(size(sets(cx,x,z)[0]&allids) for z in points))
 for cx in CONTEXTS:
  ck('O_worst_full',size(sets(cx,'O',D('.105'))[0]&initial(cx))==size(initial(cx))==28)
 j=json.loads(Path(a.evidence).read_text());gs=j['groups'];summ=json.loads(Path(a.summary).read_text());ck('summary_hash',summ['source_sha']==sha(a.evidence));calls=0;cal=[]
 for g in gs:
  sp,rep,cx=g['split'],g['rep'],g['context'];ck('context',cx==(CONTEXTS[rep%4] if sp<2 else STRESS[rep//4]))
  ck('O_alias',len({json.dumps(w['observations']['O'],sort_keys=True) for w in g['worlds']})==1)
  if sp:
   for P in POLICIES:ck('first_action_nonlatent',len({r['path'][0] if r['path'] else None for w in g['worlds'] for r in w['policies'] if r['policy']==P})==1)
  for w in g['worlds']:
   i=w['i'];truth=tuple(w['truth']);o=w['observations'];ck('world',truth==((.5,STATES[i][1],STATES[i][2]) if cx=='outside' else STATES[i]))
   for x,v in o.items():
    ck('contrast',abs(sum(p*q for p,q in zip(v['sign'],v['reads']))/2-v['z'])<1e-13)
    ck('balanced',sorted(v['sign'])==[-1.,-1.,1.,1.])
    ck('noise',all(abs(y-z*(v['mu']+v['eta'])/2)<=v['delta']/2+1e-13 for z,y in zip(v['sign'],v['reads'])))
    ck('nuisance',abs(v['eta'])<=.08 and v['delta']==epsilon(cx,x))
   for r in w['policies']:
    P=r['policy'];U=initial(cx);L=U-{OTHER};K=L.copy();acq=pl=0;path=[]
    uniform=np.random.default_rng(np.random.SeedSequence([SEED,2,sp,rep])).random((3,8))
    for t,rec in enumerate(r['trace']):
     x=rec['action'];av=[x for x in ACTIONS if x not in path and COST[x]+acq+pl<=800]
     if rec['scores'] is not None:
      ids=sorted(U)
      if P.startswith('MC'):
       n=4 if P=='MC4' else 8
       wt=np.array([4 if P=='MC8_PRIOR' and z!=OTHER and STATES[z][:2]==(0,0) else 3 if P=='MC8_DUP' and z!=OTHER and STATES[z][2]==1 else 1 for z in ids])
       cd=np.cumsum(wt)/sum(wt);cd[-1]=1.;ids=np.array(ids)[np.searchsorted(cd,uniform[t,:n],side='right')].tolist()
      debit=len(av)*len(ids);ck('planning_debit',debit==rec['debit'])
      av=[z for z in av if COST[z]+acq+pl+debit<=800]
      if i in (0,9,17):
       sc={z:score(cx,z,ids,K) for z in av}
       ck('scoring_set',set(sc)==set(rec['scores']))
       for z in av:ck('scoring',np.allclose(sc[z],rec['scores'][z],rtol=0,atol=1e-14))
       ck('score_selection',x==min(av,key=lambda z:(-sc[z][0],COST[z],z)))
     else:debit=0;ck('fixed_zero_debit',rec['debit']==0)
     ck('admissible',x in av);path.append(x);acq+=COST[x];pl+=debit
     u,l,k=sets(cx,x,o[x]['z']);U&=u;L&=l;K&=k
     ck('set_trace',rec['U']==sorted(U) and rec['L']==sorted(L) and rec['K']==sorted(K))
    ck('budget',r['acq']==acq and r['planning']==pl and r['total']==acq+pl<=800 and r['readings']==4*len(path)<=12 and r['path']==path)
    pp=projection(U);ans=[v[0] if len(v)==1 and K and L and cx!='incomplete' and v[0]!='UNKNOWN' else None for v in pp]
    ck('questions',r['labels']==pp and r['ans']==ans)
    ck('flags',r['correct']==[x==y for x,y in zip(ans,label(truth))] and r['false']==[x is not None and x!=y for x,y in zip(ans,label(truth))])
    if sp==1:ck('truth_held',STATES.index(truth) in U and not any(r['false']))
    if cx=='incomplete':ck('unknown',OTHER in U and all(x is None for x in ans))
    if P=='OBS':ck('obs_only',all(x is None for x in ans))
    if P in ('GREEDY','MC8') and path and i in (0,17) and ((sp==1 and rep<4) or (sp==2 and rep%4==0)):
     res=m.finite_inverse_catalog(request(m,cx,path,o));calls+=1;v=res['views']['v'];unc=res['uncertainty']['views']['v'];fmt=lambda z:[f'H{q:02}' for q in sorted(z)]
     ck('V365_U',v['not_excluded_ids']==fmt(U) and unc['possible_ids']==fmt(U))
     ck('V365_L',v['fully_tested_compatible_ids']==fmt(L));ck('V365_K',unc['robust_contained_ids']==([] if cx=='incomplete' else fmt(K)))
     ck('V365_no_causal',res['causal_inference']=='NOT_ESTABLISHED' and res['physical_qualification']=='NOT_ESTABLISHED' and not res['mc_diagnostic']['used_to_prune'])
  c=max(abs(v['z']-center(STATES[w['i']],x))/v['delta'] for w in g['worlds'] for x,v in w['observations'].items())
  ck('cal_score',abs(c-g['cal_score'])<1e-12 and g['cal_covered']==(c<=j['calibration']['width']))
  if sp==0:cal.append(c)
 ck('cal_width',max(cal)==j['calibration']['width'])
 dump(a.output,{'assertions':sum(C.values()),'checks':dict(C),'actual_V365_calls':calls,'scope':'SCM synthetic; no observational causal inference'})
if __name__=='__main__':main()
