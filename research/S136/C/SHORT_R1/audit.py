"""Independent exact box/selection/SCM audit and actual V367 scope checks."""
import argparse,collections,itertools,sys,importlib.util,json,math
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
import numpy as np
from run import STATES,OTHER,N,QUESTIONS,POLICIES,ACTIONS,ALL,COST,CONTEXTS,STRESS,CORE_SHA,PROTO_SHA,SEED,sha,dump
C=collections.Counter();SCALE=10**6
def ck(k,v):
 assert bool(v),k;C[k]+=1
@lru_cache(None)
def labels(s):
 a,b,c,m,g=s;D=f'{a},{b},{c}';p=','.join(str(int(x>3)-int(x<3)) for x in (a,b,c));future=c+(-1 if m=='LIN' else 1)
 return D,m,p,str(future),str(g),f'{D}|{m}|{p}|{future}|{g}'
LAB=[labels(s) for s in STATES]+[('UNKNOWN',)*6]
@lru_cache(None)
def center(s,x):
 a,b,c,m,g=s;h=lambda z:z if m=='LIN' else z*z
 return {'SHORT':a+g,'REPEAT':a+g,'MID':b+g,'LONG':c+g,'MID_I':b,'LONG_I':c,'G_M':g,'P':h(1),'N':h(-1),'F':c+h(-1)}[x]
def delta(cx,x):return 90001 if cx=='wide' and x in ('N','LONG_I') else 15001
@lru_cache(None)
def bounds(cx,i,x):
 if i==OTHER or (cx=='missing' and x=='G_M' and STATES[i][-1]==1):return None,None
 o=cx=='outer' and x in ('MID','LONG') and STATES[i][-1]==1;h=180001 if o else 60001;c=center(STATES[i],x)*SCALE
 return ('outer' if o else 'exact'),(c-h,c+h)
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
def initial(cx):return set(range(N)) if cx!='incomplete' else {i for i,s in enumerate(STATES) if s[-1]!=1}|{OTHER}
def proj(U):return [sorted({LAB[i][j] for i in U}) for j in range(6)]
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
   u,l,k=sets(cx,x,z);avg.append(size(u&scope,p));loss.append(int(not(k&K&scope)))
 av=sum(avg)/len(avg);ll=sum(loss)/len(loss);return [(2*size(scope,p)-worst-av-2*ll)/COST[x],worst,av,ll]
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
  k=f'H{i:02}';rows.append({'id':k,'labels':dict(zip(QUESTIONS,LAB[i])),'predictions':pp});pm[k]=mm
 cert={'schema':'tlog-finite-inverse-certificate-v1','scope':'DECLARED_FINITE_RECTANGULAR_CATALOG_ONLY','provenance':'synthetic model','scope_description':'finite Cartesian model'};cert.update({k:True for k in m._S120_REQUIRED_GUARANTEES});cert['finite_catalog_scope_complete_declared']=cx!='incomplete'
 un={'schema':'tlog-finite-inverse-uncertainty-v1','available_at_exclusive':0,'provenance':'synthetic intervals','catalog_scope_complete_declared':cx!='incomplete','observation_metadata':{x:meta('instrument_interval') for x in path},'prediction_metadata':pm}
 return {'schema':'tlog-finite-inverse-v1','cutoff_exclusive':128,'questions':list(QUESTIONS),'coordinates':co,'observations':ob,'views':[{'id':'v','coordinates':path,'extends':[]}],'catalog':{'id':'s136','provenance':'synthetic declared catalog','available_at_exclusive':0,'frozen_before_observation_declared':True,'hypotheses':rows},'certificate_contract':cert,'uncertainty_contract':un,'acquisition_candidates':path,'mc':{'draws':min(8,len(rows)),'seed':136}}
def main():
 p=argparse.ArgumentParser();p.add_argument('--core',required=True);p.add_argument('--evidence',required=True);p.add_argument('--summary',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 ck('core_sha',sha(a.core)==CORE_SHA);ck('protocol_sha',sha(Path(__file__).parent/'PROTOCOL_FR.md')==PROTO_SHA)
 spc=importlib.util.spec_from_file_location('s136_core',a.core);m=importlib.util.module_from_spec(spc);sys.modules[spc.name]=m;spc.loader.exec_module(m)
 for s in STATES:
  a0,b,c,t,g=s;other=(a0,b,c,'NONLIN' if t=='LIN' else 'LIN',g)
  ck('passive_mechanism_alias',all(center(s,x)==center(other,x) for x in ACTIONS if x!='N') and center(s,'N')!=center(other,'N'))
  # Independent exact piecewise log-mass function with continuity, arbitrary intercept.
  def f(x):
   v=F(7);v+=(a0+g)*min(x,1)
   if x>1:v+=(b+g)*min(x-1,1)
   if x>2:v+=(c+g)*(x-2)
   return v
  for k,x in enumerate(('SHORT','MID','LONG')):ck('piecewise_slope',f(F(k+1))-f(F(k))==center(s,x))
 for cx in CONTEXTS+STRESS:
  for x in ACTIONS:
   e=delta(cx,x);ends=sorted({v for i in range(N+1) for _,b in [bounds(cx,i,x)] if b is not None for v in (b[0]-e,b[1]+e)}) or [0];points=ends+[F(a+b,2) for a,b in zip(ends,ends[1:])]+[ends[0]-1,ends[-1]+1];U=initial(cx)
   for pri in (None,0,1,3):ck('boundary_midpoint',max(size(sets(cx,x,z)[0]&U,pri) for z in ends)==max(size(sets(cx,x,z)[0]&U,pri) for z in points))
 E=json.loads(Path(a.evidence).read_text());S=json.loads(Path(a.summary).read_text());gs=E['groups'];ck('summary_hash',S['source_sha']==sha(a.evidence));cal=[];calls=0;scope=collections.Counter()
 for g in gs:
  sp,rep,cx=g['split'],g['rep'],g['context'];ck('context',cx==(CONTEXTS[rep%4] if sp<3 else STRESS[rep//4]))
  if sp>=2:
   for P in POLICIES:
    rr=[r for w in g['worlds'] for r in w['policies'] if r['policy']==P]
    ck('mandatory_short',all(r['path'][0]=='SHORT' and r['trace'][0]['debit']==0 for r in rr))
    by=collections.defaultdict(set)
    for r in rr:
     t0=r['trace'][0];by[(tuple(t0['U']),tuple(t0['K']))].add(r['trace'][1]['action'] if len(r['trace'])>1 else None)
    ck('same_short_set_same_next',all(len(z)==1 for z in by.values()))
  for w in g['worlds']:
   i=w['i'];s=STATES[i];truth=tuple(w['truth']);o=w['observations']
   ck('truth',truth==((2,3,2,s[3],s[4]) if cx=='outside' and s[:3]==(2,3,4) else s))
   for x,v in o.items():
    mu=center(truth,x)+(int(cx=='hidden_gain' and x in ('MID','LONG')))+(2 if cx=='hidden_intervention' and x=='N' and s[3]=='LIN' else 0)
    ck('mu',mu==v['mu']);reads=v['reads'];z=((reads[1]-reads[0])+(reads[3]-reads[2]))/2*SCALE
    ck('tick',abs(z-v['z'])<=.500001 and v['delta']==delta(cx,x) and abs(v['eta'])<=.04)
    ck('bounded_noise',all(abs(y-v['intercept']-(j%2)*(mu+v['eta']))<=(v['delta']-1)/SCALE/2+1e-14 for j,y in enumerate(reads)))
   M={x:sets(cx,x,o[x]['z']) for x in ACTIONS}
   for r in w['policies']:
    P=r['policy'];U=initial(cx);L=U-{OTHER};K=L.copy();acq=pl=0;path=[]
    uni=np.random.default_rng(np.random.SeedSequence([SEED,2,sp,rep])).random((4,8))
    for t,rec in enumerate(r['trace']):
     x=rec['action'];av=[z for z in ACTIONS if z not in path and acq+pl+COST[z]<=1100 and not(P=='MC8_OBS' and z in ('P','N')) and not(P.endswith('_PRUNED') and z in ('REPEAT','P'))]
     if t>0 and (P.startswith('GREEDY') or P.startswith('MC')):
      ids=sorted(U)
      if P.startswith('MC'):
       n=4 if P=='MC4' else 8;ids=[ids[min(int(a*len(ids)),len(ids)-1)] for a in uni[t,:n]]
      debit=len(av)*len(ids);ck('debit',debit==rec['debit'] and acq+pl+debit<=1100);av=[z for z in av if acq+pl+debit+COST[z]<=1100]
      if not av:ck('stop_budget',x=='STOP' and rec['scores'] is None)
      elif i in (0,14,29):
       p=0 if P=='MC8_D' else 1 if P in ('MC8_M','MC8_OBS') else 3 if P=='MC8_F' else None
       sc={z:score(cx,z,ids,K,p) for z in av}
       ck('score_set',set(sc)==set(rec['scores']))
       for z in av:ck('score',np.allclose(sc[z],rec['scores'][z],rtol=0,atol=1e-14))
       pick=min(av,key=lambda z:(-sc[z][0],COST[z],z));ck('selection',x==(pick if sc[pick][0]>0 else 'STOP'))
      if x=='STOP' and av:ck('stop_nonpositive',max(v[0] for v in rec['scores'].values())<=0)
     else:debit=0;ck('zero_debit',rec['debit']==0)
     pl+=debit
     if x=='STOP':ck('stop_last',t==len(r['trace'])-1)
     else:
      ck('admissible',x in av and x!='F');path.append(x);acq+=COST[x];u,l,k=M[x];U&=u;L&=l;K&=k
     ck('trace',rec['U']==sorted(U) and rec['L']==sorted(L) and rec['K']==sorted(K))
    ck('budget',r['acq']==acq and r['planning']==pl and r['total']==acq+pl<=1100 and r['readings']==4*len(path)<=16 and r['path']==path and 'F' not in path)
    pp=proj(U);nec=[p[0] if len(p)==1 and p[0]!='UNKNOWN' else None for p in pp];ans=[v if v is not None and L and K and cx!='incomplete' else None for v in nec]
    ck('answers',r['labels']==pp and r['necessary']==nec and r['ans']==ans)
    ck('flags',r['correct']==[x==y for x,y in zip(ans,labels(truth))] and r['false']==[x is not None and x!=y for x,y in zip(ans,labels(truth))])
    if sp==2:
     ck('truth_held',i in U and not any(r['false']))
     if ans[3] is not None:ck('oracle_future_compatibility',abs(o['F']['z']-int(ans[3])*SCALE)<=o['F']['delta']+60001)
    if cx=='incomplete':ck('UNKNOWN',OTHER in U and all(x is None for x in ans))
    if P=='MC8_OBS':ck('passive_no_M','P' not in path and 'N' not in path and ans[1] is None)
    if P in ('GREEDY','MC8') and path and i in (0,29) and ((sp==2 and rep<4) or (sp==3 and rep%4==0)):
     R=m.finite_inverse_catalog(req(m,cx,path,o));calls+=1;v=R['views']['v'];un=R['uncertainty']['views']['v'];fmt=lambda z:[f'H{j:02}' for j in sorted(z)]
     ck('V367_U',v['not_excluded_ids']==fmt(U) and un['possible_ids']==fmt(U))
     ck('V367_L',v['fully_tested_compatible_ids']==fmt(L));ck('V367_K',un['robust_contained_ids']==([] if cx=='incomplete' else fmt(K)))
     ck('V367_no_causal',R['causal_inference']=='NOT_ESTABLISHED' and R['physical_qualification']=='NOT_ESTABLISHED' and not R['mc_diagnostic']['used_to_prune'])
     al=R['decision_scope_alignment']['views']['v'];scope[al['status']]+=1;ck('V367_scope',not al['decision_certified'] and not R['mc_diagnostic']['scope_alignment']['uncertainty_contract_applied'])
     for q in R['acquisition_diagnostic']['views'].get('v',{}).get('candidates',[]):ck('V367_C10_scope',not q['scope_alignment']['decision_certified'] and not q['scope_alignment']['uncertainty_contract_applied'])
  c=max(abs(v['z']-center(STATES[w['i']],x)*SCALE)/v['delta'] for w in g['worlds'] for x,v in w['observations'].items())
  ck('cal_score',abs(c-g['cal_score'])<1e-12 and g['cal_covered']==(c<=E['calibration']['width']))
  if sp==1:cal.append(c)
 ck('cal_width',len(cal)==8 and max(cal)==E['calibration']['width'])
 dump(a.output,{'assertions':sum(C.values()),'checks':dict(C),'actual_V367_calls':calls,'V367_scope_statuses':dict(scope),'scope':'synthetic conditional profiles, external oracle; no observational causal inference'})
if __name__=='__main__':main()
