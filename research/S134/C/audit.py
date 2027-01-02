"""Independent integer-grid endpoint/midpoint/decision audit, V366 scope."""
import argparse,collections,itertools,sys,importlib.util,json,math
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
import numpy as np
from scipy.stats import norm
from run import STATES,OTHER,N,QUESTIONS,POLICIES,ACTIONS,COST,CONTEXTS,STRESS,CORE_SHA,PROTO_SHA,SEED,sha,dump
C=collections.Counter();SCALE=10**6
def ck(k,v):
 assert bool(v),k;C[k]+=1
@lru_cache(None)
def labels(s):
 aa,bb,m,off,g=s;a,b,o,g=map(lambda v:F(str(v)),(aa,bb,off,g))
 r=tuple((q+1)*a-b for q in range(3));d=r[1]+a*o;ph=tuple(int(v>d)-int(v<d) for v in r);rv=','.join(map(str,r));pv=','.join(map(str,ph))
 return tuple(map(str,r))+(rv,str(d),m,pv,f'{rv}|{d}|{m}|{pv}')
LAB=[labels(s) for s in STATES]+[('UNKNOWN',)*8]
@lru_cache(None)
def center(s,x):
 aa,bb,m,off,g=s;a,b,o,g=map(lambda v:F(str(v)),(aa,bb,off,g));r=tuple((q+1)*a-b for q in range(3));d=r[1]+a*o;xx=d-a*g
 return {'D':d,'X':xx,'A':a,'B':b,'G':g,'H':F(-1,2) if m=='NONLIN' else F(0),'Q0':(r[0]-xx)/a,'Q1':(r[1]-xx)/a,'Q2':(r[2]-xx)/a}[x]
def delta(cx,x):return 90001 if cx=='wide' and x in ('D','H') else 15001
@lru_cache(None)
def bounds(cx,i,x):
 if i==OTHER or (cx=='missing' and x=='G' and STATES[i][-1]==.5):return None,None
 o=cx=='outer' and x.startswith('Q') and STATES[i][0]>=3;r=180001 if o else 60001;c=round(center(STATES[i],x)*SCALE)
 return ('outer' if o else 'exact'),(c-r,c+r)
def sets(cx,x,z):
 U=set();L=set();K=set();lo=z-delta(cx,x);hi=z+delta(cx,x)
 for i in range(N+1):
  typ,b=bounds(cx,i,x)
  if b is None:U.add(i);continue
  if max(lo,b[0])<=min(hi,b[1]):
   U.add(i)
   if typ=='exact':
    L.add(i)
    if b[0]<=lo and hi<=b[1]:K.add(i)
 ck('nested',K<=L<=U);return U,L,K
def initial(cx):return set(range(N)) if cx!='incomplete' else {i for i,s in enumerate(STATES) if not(s[2]=='NONLIN' and s[-1]==.5)}|{OTHER}
def proj(U):return [sorted({LAB[i][j] for i in U}) for j in range(8)]
@lru_cache(None)
def _size(U,p):return sum(map(len,proj(U))) if p is None else len(proj(U)[p])
def size(U,p):return _size(frozenset(U),p)
def score(cx,x,ids,K,p):
 scope=set(ids);e=delta(cx,x);ends=set();avg=[];loss=[]
 for i in range(N+1):
  _,b=bounds(cx,i,x)
  if b is not None:ends.update([b[0]-e,b[1]+e])
 worst=max(size(sets(cx,x,z)[0]&scope,p) for z in ends or {0})
 for i in ids:
  _,b=bounds(cx,i,x)
  if b is None:
   avg.extend([size(sets(cx,x,0)[0]&scope,p)]*3);loss.extend([1]*3);continue
  m=(b[0]+b[1])//2;off=(b[1]-b[0])//4
  for z in (m-off,m,m+off):
   U,L,K1=sets(cx,x,z);avg.append(size(U&scope,p));loss.append(int(not(K1&K&scope)))
 aa=sum(avg)/len(avg);ll=sum(loss)/len(loss)
 return [(2*size(scope,p)-worst-aa-2*ll)/COST[x],worst,aa,ll]
def req(m,cx,path,o):
 co=[{'id':x,'level':'micro','scale':'micro','role':'probe','field':None,'backend':'external','kind':'numeric','quantity_type':'contrast','unit':'u','support':'slots'} for x in path]
 ob={x:{'status':'declared_bound','provenance':'synthetic interval','bounds':[(o[x]['z']-o[x]['delta'])/SCALE,(o[x]['z']+o[x]['delta'])/SCALE],'available_at_exclusive':128,'resolution_declared':True,'independence_declared':False} for x in path}
 def meta(b):return {'basis':b,'unit':'u','support':'slots','provenance':'synthetic declaration'}
 rows=[];pm={}
 for i in sorted(initial(cx)):
  pp={};mm={}
  for x in path:
   t,b=bounds(cx,i,x)
   if b is not None:pp[x]={'status':'declared_bound','provenance':'synthetic model','bounds':[z/SCALE for z in b],'fidelity':'robust_exact' if t=='exact' else 'fast_outer_envelope'};mm[x]=meta('declared_model_box')
  key=f'H{i:02}';rows.append({'id':key,'labels':dict(zip(QUESTIONS,LAB[i])),'predictions':pp});pm[key]=mm
 cert={'schema':'tlog-finite-inverse-certificate-v1','scope':'DECLARED_FINITE_RECTANGULAR_CATALOG_ONLY','provenance':'synthetic model','scope_description':'finite Cartesian model'};cert.update({k:True for k in m._S120_REQUIRED_GUARANTEES});cert['finite_catalog_scope_complete_declared']=cx!='incomplete'
 un={'schema':'tlog-finite-inverse-uncertainty-v1','available_at_exclusive':0,'provenance':'synthetic intervals','catalog_scope_complete_declared':cx!='incomplete','observation_metadata':{x:meta('instrument_interval') for x in path},'prediction_metadata':pm}
 return {'schema':'tlog-finite-inverse-v1','cutoff_exclusive':128,'questions':list(QUESTIONS),'coordinates':co,'observations':ob,'views':[{'id':'v','coordinates':path,'extends':[]}],'catalog':{'id':'s134','provenance':'synthetic declared catalogue','available_at_exclusive':0,'frozen_before_observation_declared':True,'hypotheses':rows},'certificate_contract':cert,'uncertainty_contract':un,'acquisition_candidates':path,'mc':{'draws':min(8,len(rows)),'seed':134}}
def main():
 p=argparse.ArgumentParser();p.add_argument('--core',required=True);p.add_argument('--evidence',required=True);p.add_argument('--summary',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 ck('core_sha',sha(a.core)==CORE_SHA);ck('protocol_sha',sha(Path(__file__).parent/'PROTOCOL_FR.md')==PROTO_SHA)
 spc=importlib.util.spec_from_file_location('s134_core',a.core);m=importlib.util.module_from_spec(spc);sys.modules[spc.name]=m;spc.loader.exec_module(m)
 # Exact inter-mechanism aliases and the physical/observed axis alias.
 for s in STATES:
  aa,bb,t,o,g=s;other=(aa,bb,'NONLIN' if t=='LIN' else 'LIN',o,g)
  ck('passive_mechanism_alias',all(center(s,x)==center(other,x) for x in ACTIONS if x!='H') and center(s,'H')!=center(other,'H'))
  if o==g==0:
   other=(aa,bb,t,.5,.5)
   ck('axis_alias',center(s,'X')==center(other,'X') and all(center(s,x)==center(other,x) for x in ('Q0','Q1','Q2')) and center(s,'D')!=center(other,'D'))
 for cx in CONTEXTS+STRESS:
  for x in ACTIONS:
   e=delta(cx,x);ends=sorted({v for i in range(N+1) for _,b in [bounds(cx,i,x)] if b is not None for v in (b[0]-e,b[1]+e)}) or [0];points=ends+[F(a+b,2) for a,b in zip(ends,ends[1:])]+[ends[0]-1,ends[-1]+1];U=initial(cx)
   for pri in (None,3,5):ck('boundary_midpoint',max(size(sets(cx,x,z)[0]&U,pri) for z in ends)==max(size(sets(cx,x,z)[0]&U,pri) for z in points))
 E=json.loads(Path(a.evidence).read_text());S=json.loads(Path(a.summary).read_text());gs=E['groups'];ck('summary_hash',S['source_sha']==sha(a.evidence));cal=[];calls=0;scope=collections.Counter()
 for g in gs:
  sp,rep,cx=g['split'],g['rep'],g['context'];ck('context',cx==(CONTEXTS[rep%4] if sp<3 else STRESS[rep//4]))
  # Independent regeneration of null group, all 24 coordinates.
  rng=np.random.default_rng(np.random.SeedSequence([SEED,3,sp,rep]));rho=.8 if cx=='wide' else 0. if cx=='nominal' else .5;G=rng.normal();H=rng.normal(size=(8,1));e=rng.normal(size=(8,3));shift=1.5 if sp==3 and cx!='incomplete' else 0.
  z=[[math.sqrt(.4)*G+math.sqrt(.6)*(math.sqrt(rho)*H[i,0]+math.sqrt(1-rho)*e[i,j])+shift for j in range(3)] for i in range(8)]
  ck('null_replay',np.allclose(z,g['null_z'],rtol=0,atol=1e-14));ck('null_max',abs(max(abs(v) for row in z for v in row)-g['null_max'])<1e-14)
  if sp==1:cal.append(g['null_max'])
  if sp>=2:
   for P in POLICIES:ck('first_nonlatent',len({r['path'][0] if r['path'] else None for w in g['worlds'] for r in w['policies'] if r['policy']==P})==1)
  for w in g['worlds']:
   i=w['i'];s=STATES[i];o=w['observations'];ck('truth',tuple(w['truth'])==s)
   for x,v in o.items():
    mu=float(center(s,x))
    if cx=='hidden_gain' and x.startswith('Q'):mu+=.5
    if cx=='hidden_reference' and x=='Q1':mu+=.5
    if cx=='hidden_correlation' and x.startswith('Q'):mu+=.12
    ck('center',mu==v['mu'])
    ck('measurement',abs(sum(v['reads'])/4*SCALE-v['z'])<=.500001 and v['delta']==delta(cx,x) and abs(v['eta'])<=.04)
    ck('bounded_noise',all(abs(a-mu-v['eta'])<=(delta(cx,x)-1)/SCALE/2+1e-14 for a in v['reads']))
   M={x:sets(cx,x,v['z']) for x,v in o.items()}
   for r in w['policies']:
    P=r['policy'];U=initial(cx);L=U-{OTHER};K=L.copy();acq=pl=0;path=[]
    uni=np.random.default_rng(np.random.SeedSequence([SEED,2,sp,rep])).random((4,8))
    for t,rec in enumerate(r['trace']):
     x=rec['action'];av=[z for z in ACTIONS if z not in path and acq+pl+COST[z]<=1100 and not(P=='MC8_NONCAUSAL' and z=='H')]
     if P=='GREEDY' or P.startswith('MC'):
      ids=sorted(U)
      if P.startswith('MC'):
       n=4 if P=='MC4' else 8;ids=[ids[min(int(a*len(ids)),len(ids)-1)] for a in uni[t,:n]]
      debit=len(av)*len(ids);ck('debit',debit==rec['debit'] and acq+pl+debit<=1100);av=[z for z in av if acq+pl+debit+COST[z]<=1100]
      if not av:ck('stop_budget',x=='STOP' and rec['scores'] is None)
      elif i in (0,23,47):
       p=3 if P=='MC8_REF' else 5 if P in ('MC8_CAUSAL','MC8_NONCAUSAL') else None
       sc={z:score(cx,z,ids,K,p) for z in av};ck('score_set',set(sc)==set(rec['scores']))
       for z in av:ck('score',np.allclose(sc[z],rec['scores'][z],rtol=0,atol=1e-14))
       pick=min(av,key=lambda z:(-sc[z][0],COST[z],z));ck('selection',x==(pick if sc[pick][0]>0 else 'STOP'))
      if x=='STOP' and av:ck('stop_nonpositive',max(v[0] for v in rec['scores'].values())<=0)
     else:debit=0;ck('zero_debit',rec['debit']==0)
     pl+=debit
     if x=='STOP':ck('stop_last',t==len(r['trace'])-1)
     else:
      ck('admissible',x in av);path.append(x);acq+=COST[x];u,l,k=M[x];U&=u;L&=l;K&=k
     ck('trace',rec['U']==sorted(U) and rec['L']==sorted(L) and rec['K']==sorted(K))
    ck('budget',r['acq']==acq and r['planning']==pl and r['total']==acq+pl<=1100 and r['readings']==4*len(path)<=16 and r['path']==path)
    pp=proj(U);necessary=[v[0] if len(v)==1 and v[0]!='UNKNOWN' else None for v in pp];ans=[x if x is not None and K and L and cx!='incomplete' else None for x in necessary]
    ck('answers',r['labels']==pp and r['necessary']==necessary and r['ans']==ans)
    cc={','.join(x) for x in itertools.product(*[set(v for v in pp[j] if v!='UNKNOWN') for j in range(3)])};rv=set(pp[3])-{'UNKNOWN'}
    ck('joint_dependency',rv<=cc and r['unsupported_R_products']==len(cc-rv))
    ck('flags',r['correct']==[x==y for x,y in zip(ans,labels(s))] and r['false']==[x is not None and x!=y for x,y in zip(ans,labels(s))])
    if sp==2:ck('true_held',i in U and not any(r['false']))
    if cx=='incomplete':ck('unknown',OTHER in U and all(x is None for x in ans))
    if P=='MC8_NONCAUSAL':ck('no_intervention', 'H' not in path and ans[5] is None)
    if P in ('GREEDY','MC8') and path and i in (0,47) and ((sp==2 and rep<4) or (sp==3 and rep%4==0)):
     R=m.finite_inverse_catalog(req(m,cx,path,o));calls+=1;v=R['views']['v'];un=R['uncertainty']['views']['v'];fmt=lambda z:[f'H{j:02}' for j in sorted(z)]
     ck('V366_U',v['not_excluded_ids']==fmt(U) and un['possible_ids']==fmt(U))
     ck('V366_L',v['fully_tested_compatible_ids']==fmt(L));ck('V366_K',un['robust_contained_ids']==([] if cx=='incomplete' else fmt(K)))
     ck('V366_no_causal',R['causal_inference']=='NOT_ESTABLISHED' and R['physical_qualification']=='NOT_ESTABLISHED' and not R['mc_diagnostic']['used_to_prune'])
     al=R['decision_scope_alignment']['views']['v'];scope[al['status']]+=1;ck('V366_scope',not al['decision_certified'] and not R['mc_diagnostic']['scope_alignment']['uncertainty_contract_applied'])
     for q in R['acquisition_diagnostic']['views'].get('v',{}).get('candidates',[]):
      qq=q['scope_alignment'];ck('V366_C10_scope',not qq['decision_certified'] and not qq['uncertainty_contract_applied'])
 ck('null_calibration',len(cal)==24 and max(cal)==E['null_calibration']['width'] and abs(E['null_calibration']['bonferroni']-norm.ppf(1-.05/48))<1e-15)
 for key,gset in [('HELD',[g for g in gs if g['split']==2])]+[(cx,[g for g in gs if g['context']==cx and g['split']>=2]) for cx in CONTEXTS+STRESS]:
  for k,z in S['null'][key].items():
   ck('null_summary',z['false_family_groups']==sum(g['null_max']>z['threshold'] for g in gset) and z['false_points']==sum(np.count_nonzero(np.abs(g['null_z'])>z['threshold']) for g in gset))
 dump(a.output,{'assertions':sum(C.values()),'checks':dict(C),'actual_V366_calls':calls,'V366_scope_statuses':dict(scope),'scope':'synthetic conditional catalogue; true physical causal inference not established'})
if __name__=='__main__':main()
