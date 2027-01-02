"""Independent integer-grid/Decimal audit, actual V365 finite catalogue."""
import argparse,collections,itertools,sys,importlib.util,json
from pathlib import Path
from decimal import Decimal as D,getcontext
from functools import lru_cache
from fractions import Fraction as F
import numpy as np
from run import STATES,OTHER,N,QUESTIONS,POLICIES,ACTIONS,COST,CONTEXTS,STRESS,CORE_SHA,PROTO_SHA,SEED,sha,dump
getcontext().prec=80
C=collections.Counter();SCALE=1200
def ck(k,v):
 assert bool(v),k;C[k]+=1
def label(s):
 m,a,b,q,d=s;d=F(str(d));r=F(4) if m=='RG' else (q+1)*F(str(a))-F(str(b));p=int(r>d)-int(r<d)
 return str(r),m,str(p),str(d),f'{r}|{m}|{p}|{d}'
LAB=[label(s) for s in STATES]+[('UNKNOWN',)*5]
def center(s,x):
 m,aa,bb,q,dd=s;a,b,d=map(lambda z:F(str(z)),(aa,bb,dd));r=4 if m=='RG' else (q+1)*a-b
 return {'D':d,'A':a,'B':b,'Q':F(q),'S':r-d if m=='RG' else (r-d)/a,'H':F(-1,2) if m=='RG' else F(0),'O':F(0)}[x]
def eps(cx,x):return 96 if cx=='wide' and x in ('H','B') else 18
@lru_cache(maxsize=None)
def bounds(cx,i,x):
 if i==OTHER or (cx=='missing' and x=='H' and STATES[i][0]=='RG'):return None,None
 s=STATES[i];o=cx=='outer' and x=='S' and s[0]=='SPEC' and s[1]>=2
 h=144 if o else 48;z=center(s,x)*SCALE;assert z.denominator==1;z=int(z)
 return ('outer' if o else 'exact'),(z-h,z+h)
def sets(cx,x,z):
 # z in integer grid units or exact decimal serialization times SCALE.
 u=set();l=set();k=set();lo=z-eps(cx,x);hi=z+eps(cx,x)
 for i in range(N+1):
  typ,b=bounds(cx,i,x)
  if b is None:u.add(i);continue
  if max(lo,b[0])<=min(hi,b[1]):
   u.add(i)
   if typ=='exact':
    l.add(i)
    if b[0]<=lo and hi<=b[1]:k.add(i)
 ck('nested',k<=l<=u);return u,l,k
def initial(cx):return set(range(N)) if cx!='incomplete' else {i for i,s in enumerate(STATES) if (s[0],s[1])!=('SPEC',2.5)}|{OTHER}
def proj(U):return [sorted({LAB[i][j] for i in U}) for j in range(5)]
def size(U,priority):return sum(map(len,proj(U))) if priority is None else len(proj(U)[priority])
def score(cx,x,ids,K,priority):
 scope=set(ids);e=eps(cx,x);ends=set();avg=[];loss=[]
 for i in range(N+1):
  _,p=bounds(cx,i,x)
  if p is not None:ends.update([p[0]-e,p[1]+e])
 worst=max(size(sets(cx,x,z)[0]&scope,priority) for z in ends or {0})
 for i in ids:
  _,p=bounds(cx,i,x)
  if p is None:
   avg.extend([size(sets(cx,x,0)[0]&scope,priority)]*3);loss.extend([1]*3);continue
  m=(p[0]+p[1])/2;off=(p[1]-p[0])/4
  for z in (m-off,m,m+off):
   u,l,k=sets(cx,x,z);avg.append(size(u&scope,priority));loss.append(int(not(k&K&scope)))
 aa=sum(avg)/len(avg);ll=sum(loss)/len(loss)
 return [(2*size(scope,priority)-worst-aa-2*ll)/COST[x],worst,aa,ll]
def req(m,cx,path,o):
 co=[{'id':x,'level':'micro','scale':'micro','role':'probe','field':None,'backend':'external','kind':'numeric','quantity_type':'contrast','unit':'u','support':'slots'} for x in path]
 obs={x:{'status':'declared_bound','provenance':'synthetic instrument','bounds':[o[x]['z']-o[x]['delta'],o[x]['z']+o[x]['delta']],'available_at_exclusive':128,'resolution_declared':True,'independence_declared':False} for x in path}
 def meta(b):return {'basis':b,'unit':'u','support':'slots','provenance':'synthetic declaration'}
 rows=[];pm={}
 for i in sorted(initial(cx)):
  pp={};mm={}
  for x in path:
   t,b=bounds(cx,i,x)
   if b is not None:pp[x]={'status':'declared_bound','provenance':'synthetic model','bounds':[z/SCALE for z in b],'fidelity':'robust_exact' if t=='exact' else 'fast_outer_envelope'};mm[x]=meta('declared_model_box')
  key=f'H{i:02}';rows.append({'id':key,'labels':dict(zip(QUESTIONS,LAB[i])),'predictions':pp});pm[key]=mm
 contract={'schema':'tlog-finite-inverse-certificate-v1','scope':'DECLARED_FINITE_RECTANGULAR_CATALOG_ONLY','provenance':'synthetic model','scope_description':'finite Cartesian model'}
 contract.update({k:True for k in m._S120_REQUIRED_GUARANTEES});contract['finite_catalog_scope_complete_declared']=cx!='incomplete'
 un={'schema':'tlog-finite-inverse-uncertainty-v1','available_at_exclusive':0,'provenance':'synthetic intervals','catalog_scope_complete_declared':cx!='incomplete','observation_metadata':{x:meta('instrument_interval') for x in path},'prediction_metadata':pm}
 return {'schema':'tlog-finite-inverse-v1','cutoff_exclusive':128,'questions':list(QUESTIONS),'coordinates':co,'observations':obs,'views':[{'id':'v','coordinates':path,'extends':[]}],'catalog':{'id':'s132','provenance':'synthetic declared catalogue','available_at_exclusive':0,'frozen_before_observation_declared':True,'hypotheses':rows},'certificate_contract':contract,'uncertainty_contract':un,'mc':{'draws':min(8,len(rows)),'seed':132}}
def main():
 p=argparse.ArgumentParser();p.add_argument('--core',required=True);p.add_argument('--evidence',required=True);p.add_argument('--summary',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 ck('core_sha',sha(a.core)==CORE_SHA);ck('protocol_sha',sha(Path(__file__).parent/'PROTOCOL_FR.md')==PROTO_SHA)
 spec=importlib.util.spec_from_file_location('s132_core',a.core);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
 # Verify exact mechanism measurement and reference phase; RG slope log(u)'=k-u.
 for s in STATES:
  typ,aa,bb,q,dd=s;D0=F(str(dd));A=F(str(aa));B=F(str(bb));r=F(4) if typ=='RG' else (q+1)*A-B
  ck('spectral_phase',F(label(s)[0])==r and int(label(s)[2])==int(r>D0)-int(r<D0))
  if typ=='RG':ck('RG_H',(4-D0-F(3,4))-(4-D0-F(1,4))==center(s,'H'))
  else:ck('SPEC_H',center(s,'S')-center(s,'S')==center(s,'H') and A*center(s,'S')==r-D0)
 for d in (3.5,4,4.5):
  x=('RG',1,0,3,d);y=('SPEC',1,0,3,d)
  ck('same_reference_profile_alias',all(center(x,a)==center(y,a) for a in ACTIONS if a!='H') and center(x,'H')!=center(y,'H'))
 for cx in CONTEXTS+STRESS:
  for x in ACTIONS:
   e=eps(cx,x);ends=sorted({v for i in range(N+1) for _,p in [bounds(cx,i,x)] if p is not None for v in (p[0]-e,p[1]+e)}) or [0];points=ends+[(a+b)/2 for a,b in zip(ends,ends[1:])]+[ends[0]-1,ends[-1]+1];U=initial(cx)
   for q in (None,0,1):ck('boundary_midpoints_max',max(size(sets(cx,x,z)[0]&U,q) for z in ends)==max(size(sets(cx,x,z)[0]&U,q) for z in points))
   if x=='O':ck('O_full_at_boundary',sets(cx,x,48+e)[0]&U==U)
 E=json.loads(Path(a.evidence).read_text());gs=E['groups'];S=json.loads(Path(a.summary).read_text());ck('summary_hash',S['source_sha']==sha(a.evidence));calls=0;cal=[]
 for g in gs:
  sp,rep,cx=g['split'],g['rep'],g['context'];ck('context',cx==(CONTEXTS[rep%4] if sp<2 else STRESS[rep//4]))
  ck('O_alias',len({json.dumps(w['observations']['O'],sort_keys=True) for w in g['worlds']})==1)
  if sp:
   for P in POLICIES:ck('first_action_nonlatent',len({r['path'][0] if r['path'] else None for w in g['worlds'] for r in w['policies'] if r['policy']==P})==1)
  for w in g['worlds']:
   i=w['i'];truth=tuple(w['truth']);o=w['observations'];s=STATES[i]
   ck('world',truth==((s[0],s[1],s[2]+.25,s[3],s[4]) if cx=='outside' and s[0]=='SPEC' else s))
   for x,v in o.items():
    ck('reading_mean',abs(sum(v['reads'])/4-v['z'])<2e-15)
    ck('bounded_noise',all(abs(y-v['mu']-v['eta'])<=v['delta']/2+2e-15 for y in v['reads']))
    ck('nuisance',abs(v['eta'])<=.04 and v['delta']==eps(cx,x)/SCALE)
   M={x:sets(cx,x,D(str(v['z']))*SCALE) for x,v in o.items()}
   for r in w['policies']:
    P=r['policy'];U=initial(cx);L=U-{OTHER};K=L.copy();acq=pl=0;path=[]
    unif=np.random.default_rng(np.random.SeedSequence([SEED,2,sp,rep])).random((4,8))
    for t,rec in enumerate(r['trace']):
     x=rec['action'];av=[z for z in ACTIONS if z not in path and COST[z]+acq+pl<=1200]
     if rec['scores'] is not None:
      ids=sorted(U)
      if P.startswith('MC'):
       n=4 if P=='MC4' else 8;ids=[ids[min(int(v*len(ids)),len(ids)-1)] for v in unif[t,:n]]
      debit=len(av)*len(ids);ck('debit',rec['debit']==debit);av=[z for z in av if acq+pl+debit+COST[z]<=1200]
      if i in (0,17,35):
       pr=0 if P=='MC8_REF' else 1 if P=='MC8_MECH' else None
       scores={z:score(cx,z,ids,K,pr) for z in av};ck('scoring_set',set(scores)==set(rec['scores']))
       for z in av:ck('scoring',np.allclose(scores[z],rec['scores'][z],rtol=0,atol=1e-14))
       ck('selection',x==min(av,key=lambda z:(-scores[z][0],COST[z],z)))
     else:debit=0;ck('zero_debit',rec['debit']==0)
     ck('admissible',x in av);path.append(x);acq+=COST[x];pl+=debit;u,l,k=M[x];U&=u;L&=l;K&=k
     ck('trace',rec['U']==sorted(U) and rec['L']==sorted(L) and rec['K']==sorted(K))
    ck('budget',r['acq']==acq and r['planning']==pl and r['total']==acq+pl<=1200 and r['readings']==4*len(path)<=16 and r['path']==path)
    pp=proj(U);ans=[v[0] if len(v)==1 and L and K and cx!='incomplete' and v[0]!='UNKNOWN' else None for v in pp]
    ck('answers',r['ans']==ans and r['labels']==pp)
    ck('flags',r['correct']==[x==y for x,y in zip(ans,label(truth))] and r['false']==[x is not None and x!=y for x,y in zip(ans,label(truth))])
    if sp==1:ck('truth_held',STATES.index(truth) in U and not any(r['false']))
    if cx=='incomplete':ck('UNKNOWN',OTHER in U and all(x is None for x in ans))
    if P=='OBS':ck('passive_none',all(x is None for x in ans))
    if P in ('GREEDY','MC8') and path and i in (0,35) and ((sp==1 and rep<4) or (sp==2 and rep%4==0)):
     result=m.finite_inverse_catalog(req(m,cx,path,o));calls+=1;v=result['views']['v'];un=result['uncertainty']['views']['v'];fmt=lambda z:[f'H{q:02}' for q in sorted(z)]
     ck('V365_U',v['not_excluded_ids']==fmt(U) and un['possible_ids']==fmt(U))
     ck('V365_L',v['fully_tested_compatible_ids']==fmt(L));ck('V365_K',un['robust_contained_ids']==([] if cx=='incomplete' else fmt(K)))
     ck('V365_no_causal',result['causal_inference']=='NOT_ESTABLISHED' and result['physical_qualification']=='NOT_ESTABLISHED' and not result['mc_diagnostic']['used_to_prune'])
  c=max(abs(v['z']-float(center(STATES[w['i']],x)))/v['delta'] for w in g['worlds'] for x,v in w['observations'].items());ck('cal_score',abs(c-g['cal_score'])<1e-12 and g['cal_covered']==(c<=E['calibration']['width']))
  if sp==0:cal.append(c)
 ck('cal_width',max(cal)==E['calibration']['width'])
 dump(a.output,{'assertions':sum(C.values()),'checks':dict(C),'actual_V365_calls':calls,'scope':'synthetic model and conditional catalogue, not physical causal inference'})
if __name__=='__main__':main()
