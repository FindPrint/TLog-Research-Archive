"""Independent return sums, bound/STOP/cost and actual V365 interface audit."""
import argparse,collections,itertools,sys,importlib.util,json,math
from functools import lru_cache
from pathlib import Path
from fractions import Fraction as F
import numpy as np
from run import STATES,OTHER,N,QUESTIONS,POLICIES,ACTIONS,COST,READ,CONTEXTS,STRESS,CORE_SHA,PROTO_SHA,SEED,sha,dump
C=collections.Counter();SCALE=10**6
def ck(k,v):
 assert bool(v),k;C[k]+=1
def label(s):
 p,l,g=s;form='CUTOFF' if l else 'MARGINAL' if p==2 else 'POWER';phase='CUTOFF' if l else str(int(2>p)-int(2<p))
 return str(float(p)),form,str(float(g)),phase,f'{float(p)}|{form}|{float(g)}|{phase}'
LAB=[label(s) for s in STATES]+[('UNKNOWN',)*5]
def spec(x):
 q=0 if x=='R0' else 2 if x=='R2' else 1;t=128 if x in ('L1','F1','I1') else 16;n=8 if x=='F1' else 4
 grid=[.1,.3,.7,.9] if x=='I1' else [(j+.5)/n for j in range(n)]
 return q,t,n,grid
def calc(s,x,u=None,v=None):
 p,l,g=s
 if x=='G':return float(g)
 q,T,n,grid=spec(x);u=grid if u is None else u;v=grid if v is None else v
 if not l and u==v:return q+1-p+g
 def summ(w,t):
  a=[(q-p)*math.log(t*(1+y))-l*t*(1+y) for y in w];m=max(a)
  return math.log(t/n)+m+math.log(math.fsum(math.exp(b-m) for b in a))
 return (summ(v,2*T)-summ(u,T))/math.log(2)+g
@lru_cache(None)
def cent(i,x):return round(calc(STATES[i],x)*SCALE)
@lru_cache(None)
def delta(cx,x):
 if x=='G':return 8002
 q,T,n,_=spec(x);v=(.035 if cx=='wide' else .005)/n
 return math.ceil((2*max(abs(q-1),abs(q-3))*(-math.log1p(-v))/math.log(2)+3*T*v/(256*math.log(2))+.008)*SCALE)+2
@lru_cache(None)
def bounds(cx,i,x):
 if i==OTHER or (cx=='missing' and x=='G' and STATES[i][2]==.5):return None,None
 outer=cx=='outer' and x in ('L1','F1','I1') and STATES[i][1]>0;r=200001 if outer else 75001;c=cent(i,x)
 return ('outer' if outer else 'exact'),(c-r,c+r)
def sets(cx,x,z):
 u=set();l=set();k=set();lo=z-delta(cx,x);hi=z+delta(cx,x)
 for i in range(N+1):
  typ,b=bounds(cx,i,x)
  if b is None:u.add(i);continue
  if max(lo,b[0])<=min(hi,b[1]):
   u.add(i)
   if typ=='exact':
    l.add(i)
    if b[0]<=lo and hi<=b[1]:k.add(i)
 ck('nested',k<=l<=u);return u,l,k
def initial(cx):return set(range(N)) if cx!='incomplete' else {i for i,s in enumerate(STATES) if s[2]!=.5}|{OTHER}
def proj(U):return [sorted({LAB[i][j] for i in U}) for j in range(5)]
def size(U,pri):return sum(map(len,proj(U))) if pri is None else len(proj(U)[pri])
def score(cx,x,ids,K,pri):
 scope=set(ids);e=delta(cx,x);ends=set();avg=[];loss=[]
 for i in range(N+1):
  _,b=bounds(cx,i,x)
  if b is not None:ends.update([b[0]-e,b[1]+e])
 worst=max(size(sets(cx,x,z)[0]&scope,pri) for z in ends or {0})
 for i in ids:
  _,b=bounds(cx,i,x)
  if b is None:
   avg.extend([size(sets(cx,x,0)[0]&scope,pri)]*3);loss.extend([1]*3);continue
  m=(b[0]+b[1])//2;off=(b[1]-b[0])//4
  for z in (m-off,m,m+off):
   u,l,k=sets(cx,x,z);avg.append(size(u&scope,pri));loss.append(int(not(k&K&scope)))
 av=sum(avg)/len(avg);ll=sum(loss)/len(loss)
 return [(2*size(scope,pri)-worst-av-2*ll)/COST[x],worst,av,ll]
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
 return {'schema':'tlog-finite-inverse-v1','cutoff_exclusive':128,'questions':list(QUESTIONS),'coordinates':co,'observations':ob,'views':[{'id':'v','coordinates':path,'extends':[]}],'catalog':{'id':'s133','provenance':'synthetic declared catalog','available_at_exclusive':0,'frozen_before_observation_declared':True,'hypotheses':rows},'certificate_contract':cert,'uncertainty_contract':un,'mc':{'draws':min(8,len(rows)),'seed':133}}
def main():
 p=argparse.ArgumentParser();p.add_argument('--core',required=True);p.add_argument('--evidence',required=True);p.add_argument('--summary',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 ck('core_sha',sha(a.core)==CORE_SHA);ck('protocol_sha',sha(Path(__file__).parent/'PROTOCOL_FR.md')==PROTO_SHA)
 specm=importlib.util.spec_from_file_location('s133_core',a.core);m=importlib.util.module_from_spec(specm);sys.modules[specm.name]=m;specm.loader.exec_module(m)
 for i,s in enumerate(STATES):
  if s[1]==0:
   for x in ACTIONS:
    if x!='G':ck('power_exact_doubling',cent(i,x)==round((spec(x)[0]+1-s[0]+s[2])*SCALE))
 for cx in CONTEXTS+STRESS:
  for x in ACTIONS:
   e=delta(cx,x);ends=sorted({v for i in range(N+1) for _,b in [bounds(cx,i,x)] if b is not None for v in (b[0]-e,b[1]+e)}) or [0];points=ends+[F(a+b,2) for a,b in zip(ends,ends[1:])]+[ends[0]-1,ends[-1]+1];U=initial(cx)
   for pri in (None,1):ck('boundary_midpoint',max(size(sets(cx,x,z)[0]&U,pri) for z in ends)==max(size(sets(cx,x,z)[0]&U,pri) for z in points))
 E=json.loads(Path(a.evidence).read_text());S=json.loads(Path(a.summary).read_text());gs=E['groups'];ck('summary_hash',S['source_sha']==sha(a.evidence));cal=[];calls=0
 for g in gs:
  sp,rep,cx=g['split'],g['rep'],g['context'];ck('context',cx==(CONTEXTS[rep%4] if sp<3 else STRESS[rep//4]))
  if sp>=2:
   for P in POLICIES:ck('first_nonlatent',len({r['path'][0] if r['path'] else None for w in g['worlds'] for r in w['policies'] if r['policy']==P})==1)
  for w in g['worlds']:
   i=w['i'];s=STATES[i];truth=tuple(w['truth']);o=w['observations'];ck('world',truth==((s[0],1/512,s[2]) if cx=='outside' and s[1]>0 else s))
   for x,v in o.items():
    ck('nominal_independent',abs(calc(truth,x)-v['nominal'])<2e-13)
    actual=calc(truth,x,v['u'],v['v']) if x!='G' else calc(truth,x)
    if cx=='hidden_gain' and x!='G':actual+=.35
    ck('actual_independent',abs(actual-v['actual'])<2e-13)
    ck('z_tick',abs((actual+v['eta']+v['noise'])*SCALE-v['z'])<=.500001)
    ck('delta',v['delta']==delta(cx,x) and abs(v['eta'])<=.02 and abs(v['noise'])<=.008)
    ck('reading_count',len(v['readings'])==READ[x])
    if x!='G':
     q,T,n,grid=spec(x);j=(.035 if cx=='wide' else .005)/n
     off=.15 if cx=='hidden_cadence' and x in ('L1','F1','I1') else 0.
     ck('local_jitter',all(abs(a-b)<=j+1e-15 for a,b in zip(v['u'],grid)) and all(abs(a-b-off)<=j+1e-15 for a,b in zip(v['v'],grid)))
     p,l,_=truth;ts=[T*(1+z) for z in v['u']]+[2*T*(1+z) for z in v['v']]
     ck('raw_return_reads',np.allclose(v['readings'],[t**(q-p)*math.exp(-l*t) for t in ts],rtol=2e-15,atol=1e-20))
    if sp<3:
     ck('localization_coverage',abs(v['z']-(v['nominal']+v['eta'])*SCALE)<=v['delta'])
     ck('declared_model_inclusion',i in sets(cx,x,v['z'])[0])
   M={x:sets(cx,x,v['z']) for x,v in o.items()}
   for r in w['policies']:
    P=r['policy'];U=initial(cx);L=U-{OTHER};K=L.copy();acq=pl=reads=0;path=[]
    unif=np.random.default_rng(np.random.SeedSequence([SEED,2,sp,rep])).random((4,8))
    for t,rec in enumerate(r['trace']):
     x=rec['action'];av=[z for z in ACTIONS if z not in path and acq+pl+COST[z]<=900 and reads+READ[z]<=32]
     if P in ('GREEDY','MC4','MC8','MC8_FORM'):
      ids=sorted(U)
      if P.startswith('MC'):
       n=4 if P=='MC4' else 8;ids=[ids[min(int(v*len(ids)),len(ids)-1)] for v in unif[t,:n]]
      debit=len(av)*len(ids);ck('debit',debit==rec['debit'] and acq+pl+debit<=900)
      av=[z for z in av if acq+pl+debit+COST[z]<=900]
      if not av:ck('no_avail_stop',x=='STOP' and rec['scores'] is None)
      elif i in (0,14,29):
       pri=1 if P=='MC8_FORM' else None;sc={z:score(cx,z,ids,K,pri) for z in av};ck('score_set',set(sc)==set(rec['scores']))
       for z in av:ck('score',np.allclose(sc[z],rec['scores'][z],rtol=0,atol=1e-14))
       pick=min(av,key=lambda z:(-sc[z][0],COST[z],z))
       ck('selection',x==(pick if sc[pick][0]>0 else 'STOP'))
      if x=='STOP' and av:ck('nonpositive_stop',max(v[0] for v in rec['scores'].values())<=0)
     else:debit=0;ck('zero_debit',rec['debit']==0)
     pl+=debit
     if x=='STOP':ck('stop_last',t==len(r['trace'])-1)
     else:
      ck('admissible',x in av);path.append(x);acq+=COST[x];reads+=READ[x];u,l,k=M[x];U&=u;L&=l;K&=k
     ck('trace',rec['U']==sorted(U) and rec['L']==sorted(L) and rec['K']==sorted(K))
    ck('budget',r['total']==acq+pl<=900 and r['readings']==reads<=32 and r['acq']==acq and r['planning']==pl and r['path']==path)
    pp=proj(U);ans=[v[0] if len(v)==1 and L and K and cx!='incomplete' and v[0]!='UNKNOWN' else None for v in pp]
    ck('answers',r['ans']==ans and r['labels']==pp)
    ck('flags',r['correct']==[x==y for x,y in zip(ans,label(truth))] and r['false']==[x is not None and x!=y for x,y in zip(ans,label(truth))])
    if sp==2:ck('truth_held',STATES.index(truth) in U and not any(r['false']))
    if cx=='incomplete':ck('UNKNOWN',OTHER in U and all(x is None for x in ans))
    if P in ('GREEDY','MC8') and path and i in (0,29) and ((sp==2 and rep<4) or (sp==3 and rep%4==0)):
     R=m.finite_inverse_catalog(req(m,cx,path,o));calls+=1;v=R['views']['v'];un=R['uncertainty']['views']['v'];fmt=lambda z:[f'H{j:02}' for j in sorted(z)]
     ck('V365_U',v['not_excluded_ids']==fmt(U) and un['possible_ids']==fmt(U))
     ck('V365_L',v['fully_tested_compatible_ids']==fmt(L));ck('V365_K',un['robust_contained_ids']==([] if cx=='incomplete' else fmt(K)))
     ck('V365_no_causal',R['causal_inference']=='NOT_ESTABLISHED' and R['physical_qualification']=='NOT_ESTABLISHED' and not R['mc_diagnostic']['used_to_prune'])
  c=max(abs(v['z']-cent(w['i'],x))/v['delta'] for w in g['worlds'] for x,v in w['observations'].items());ck('cal_score',abs(c-g['cal_score'])<1e-12 and g['cal_covered']==(c<=E['calibration']['width']))
  if sp==1:cal.append(c)
 ck('cal_width',max(cal)==E['calibration']['width'])
 dump(a.output,{'assertions':sum(C.values()),'checks':dict(C),'actual_V365_calls':calls,'scope':'synthetic return boxes, conditional qualification only'})
if __name__=='__main__':main()
