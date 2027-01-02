"""Independent set/SCM audit and actual V364 representative entrypoint."""
import argparse,collections,importlib.util,sys,itertools,json
from pathlib import Path
from fractions import Fraction as F
import numpy as np
from run import STATES,OTHER,N,QUESTIONS,POLICIES,ACTIONS,COST,CONTEXTS,STRESS,CORE_SHA,PROTOCOL_SHA,SEED,sha,dump
C=collections.Counter()
def ck(k,v):
 assert bool(v),k;C[k]+=1
def label(s):
 m,r,g=s;return (m,str(int(m=='B')),str(r),str(g),f'{m}|{r}|{g}')
LAB=[label(s) for s in STATES]+[('UNKNOWN',)*5]
def center(s,a):
 m,r,g=s;X=.5 if m in 'FB' else 0.;Y=.5 if m in 'RB' else 0.
 return {'O':0,'X':g*X,'Y':g*Y,'AX':X,'AY':Y,'T':r,'XT':g*X*r,'YT':g*Y*r,'G':g}[a]
def bounds(cx,i,a):
 if i==OTHER or (cx=='missing' and a in ('AX','AY')):return None,None
 z=center(STATES[i],a);o=cx=='outer' and a in ('X','Y','XT','YT');d=.18 if o else .06
 return ('outer' if o else 'exact'),(z-d,z+d)
def epsilon(cx,a):return .18 if cx=='wide' and a in ('AX','AY','T') else .025
def sets(cx,a,z):
 u=set();l=set();k=set();lo=z-epsilon(cx,a);hi=z+epsilon(cx,a)
 for i in range(N+1):
  kind,b=bounds(cx,i,a)
  if b is None:u.add(i);continue
  if max(lo,b[0])<=min(hi,b[1]):
   u.add(i)
   if kind=='exact':
    l.add(i)
    if lo>=b[0] and hi<=b[1]:k.add(i)
 ck('K_subset_L_U',k<=l<=u);return u,l,k
def initial(cx):return set(range(N)) if cx!='incomplete' else {i for i,s in enumerate(STATES) if s[2]==1}|{OTHER}
def projection(U):return [sorted({LAB[i][j] for i in U}) for j in range(5)]
def size(U):return sum(map(len,projection(U)))
def score(cx,a,U,K,ids):
 scope=set(ids);e=epsilon(cx,a);ends=set();avg=[];loss=[]
 for i in range(N+1):
  _,b=bounds(cx,i,a)
  if b is not None:ends.update([b[0]-e,b[1]+e])
 worst=max(size(sets(cx,a,z)[0]&scope) for z in ends or {0})
 for i in ids:
  _,b=bounds(cx,i,a)
  if b is None:
   avg.extend([size(sets(cx,a,0)[0]&scope)]*3);loss.extend([1]*3);continue
  mid=(b[0]+b[1])/2;off=(b[1]-b[0])/4
  for z in (mid-off,mid,mid+off):
   u,l,k=sets(cx,a,z);avg.append(size(u&scope));loss.append(int(not(k&K&scope)))
 av=sum(avg)/len(avg);ls=sum(loss)/len(loss)
 return [(2*size(scope)-worst-av-2*ls)/COST[a],worst,av,ls]
def request(m,cx,path,obs):
 co=[{'id':a,'level':'micro','scale':'micro','role':'probe','field':None,'backend':'external','kind':'numeric','quantity_type':'contrast','unit':'u','support':'slots'} for a in path]
 o={a:{'status':'declared_bound','provenance':'synthetic bounded instrument','bounds':[obs[a]['z']-obs[a]['eps'],obs[a]['z']+obs[a]['eps']],'available_at_exclusive':128,'resolution_declared':True,'independence_declared':False} for a in path}
 rows=[];pm={}
 def meta(basis):return {'basis':basis,'unit':'u','support':'slots','provenance':'synthetic declaration'}
 for i in sorted(initial(cx)):
  pred={};mm={}
  for a in path:
   k,b=bounds(cx,i,a)
   if b is None:continue
   pred[a]={'status':'declared_bound','provenance':'synthetic model box','bounds':list(b),'fidelity':'robust_exact' if k=='exact' else 'fast_outer_envelope'}
   mm[a]=meta('declared_model_box')
  name=f'H{i:02}';rows.append({'id':name,'labels':dict(zip(QUESTIONS,LAB[i])),'predictions':pred});pm[name]=mm
 contract={'schema':'tlog-finite-inverse-certificate-v1','scope':'DECLARED_FINITE_RECTANGULAR_CATALOG_ONLY','provenance':'synthetic model','scope_description':'finite Cartesian model'}
 contract.update({k:True for k in m._S120_REQUIRED_GUARANTEES});contract['finite_catalog_scope_complete_declared']=cx!='incomplete'
 un={'schema':'tlog-finite-inverse-uncertainty-v1','available_at_exclusive':0,'provenance':'synthetic intervals','catalog_scope_complete_declared':cx!='incomplete','observation_metadata':{a:meta('instrument_interval') for a in path},'prediction_metadata':pm}
 return {'schema':'tlog-finite-inverse-v1','cutoff_exclusive':128,'questions':list(QUESTIONS),'coordinates':co,'observations':o,'views':[{'id':'v','coordinates':path,'extends':[]}],'catalog':{'id':'s130','provenance':'synthetic declared catalogue','available_at_exclusive':0,'frozen_before_observation_declared':True,'hypotheses':rows},'certificate_contract':contract,'uncertainty_contract':un,'mc':{'draws':min(8,len(rows)),'seed':130}}
def main():
 p=argparse.ArgumentParser();p.add_argument('--core',required=True);p.add_argument('--evidence',required=True);p.add_argument('--summary',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 ck('core_sha',sha(a.core)==CORE_SHA);ck('protocol_sha',sha(Path(__file__).parent/'PROTOCOL_S130_C_FR.md')==PROTOCOL_SHA)
 spec=importlib.util.spec_from_file_location('s130_core',a.core);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
 for s in STATES:
  typ,r,g=s;b=F(1,2) if typ in 'FB' else F(0);c=F(1,2) if typ in 'RB' else F(0)
  for x,y in itertools.product(map(F,(-2,-1,0,1,2)),repeat=2):
   ex=x-c*y;ey=y-b*x;det=1-b*c
   ck('exact_passive_alias',(ex+c*ey)/det==x and (ey+b*ex)/det==y)
   ck('directional_randomized_contrast',((b+ey)-(-b+ey))/2==b and ((c+ex)-(-c+ex))/2==c)
   ck('delayed_contrast',F(r)*b==F(r*b) and F(r)*c==F(r*c))
 e=json.loads(Path(a.evidence).read_text());gs=e['groups'];s=json.loads(Path(a.summary).read_text());ck('source_summary',s['source_sha']==sha(a.evidence))
 calls=0;cal=[]
 for g in gs:
  split,rep,cx=g['split'],g['rep'],g['context'];ck('context',cx==('nominal' if split==0 else CONTEXTS[rep%4] if split==1 else STRESS[rep//3]))
  ck('O_alias',len({json.dumps(w['observations']['O'],sort_keys=True) for w in g['worlds']})==1)
  if split:
   for P in POLICIES:
    ck('first_action_nonlatent',len({p['path'][0] for w in g['worlds'] for p in w['policies'] if p['policy']==P})==1)
  for w in g['worlds']:
   i=w['i'];truth=tuple(w['truth']);obs=w['observations'];ck('world',truth==((STATES[i][0],.5,STATES[i][2]) if cx=='outside' else STATES[i]))
   for b,o in obs.items():
    ck('contrast',abs(sum(x*y for x,y in zip(o['sign'],o['reads']))/4-o['z'])<1e-13)
    ck('arm_balance',sum(o['sign'])==0 and sorted(o['sign'])==[-1,-1,1,1])
    ck('bounded_instrument',all(abs(x-v*(o['mu']+o['eta']))<=o['eps']+1e-13 for v,x in zip(o['sign'],o['reads'])))
    ck('nuisance_bound',abs(o['eta'])<=.06 and o['eps']==epsilon(cx,b))
   for q in w['policies']:
    P=q['policy'];U=initial(cx);L=U-{OTHER};K=L.copy();cost=0;path=[]
    rng=np.random.default_rng(np.random.SeedSequence([SEED,2,split,rep]));unif=rng.random((3,8))
    for t,step in enumerate(q['trace']):
     b=step['a'];available=[a for a in ACTIONS if a not in path and cost+COST[a]<=7];ck('admissible',b in available)
     if step['scores'] is not None and i in (0,5,11,15):
      ids=sorted(U)
      if P.startswith('MC'):
       c=4 if P=='MC4' else 8
       wt=np.array([3 if P=='MC8_DUP' and ii!=OTHER and STATES[ii][2]==1 else 4 if P=='MC8_PRIOR' and ii!=OTHER and STATES[ii][0]=='N' else 1 for ii in ids])
       cd=np.cumsum(wt)/sum(wt);cd[-1]=1.;ids=np.array(ids)[np.searchsorted(cd,unif[t,:c],side='right')].tolist()
      scores={z:score(cx,z,U,K,ids) for z in available}
      for z in available:ck('score',np.allclose(scores[z],step['scores'][z],atol=1e-14,rtol=0))
      ck('scoring_choice',b==min(available,key=lambda z:(-scores[z][0],COST[z],z)))
     path.append(b);cost+=COST[b];u,l,k=sets(cx,b,obs[b]['z']);U&=u;L&=l;K&=k
     ck('trace_sets',step['U']==sorted(U) and step['L']==sorted(L) and step['K']==sorted(K))
    ck('budget',q['cost']==cost<=7 and q['readings']==4*len(path)<=12 and q['path']==path)
    pp=projection(U);ans=[v[0] if len(v)==1 and L and K and cx!='incomplete' and v[0]!='UNKNOWN' else None for v in pp]
    ck('questions',q['answers']==ans and q['labels']==pp)
    ck('correct_flags',q['correct']==[x==y for x,y in zip(ans,label(truth))] and q['false']==[x is not None and x!=y for x,y in zip(ans,label(truth))])
    if split==1:ck('nominal_truth',STATES.index(truth) in U and not any(q['false']))
    if cx=='incomplete':ck('incomplete_unknown',OTHER in U and all(x is None for x in ans))
    if P=='OBS':ck('passive_no_certificate',all(x is None for x in ans))
    if P in ('EXACT','MC8') and i in (0,15) and ((split==1 and rep<4) or (split==2 and rep%3==0)):
     req=request(m,cx,path,obs);res=m.finite_inverse_catalog(req);calls+=1
     rr=res['views']['v'];uu=res['uncertainty']['views']['v'];fmt=lambda z:[f'H{j:02}' for j in sorted(z)]
     ck('V364_U',rr['not_excluded_ids']==fmt(U) and uu['possible_ids']==fmt(U))
     ck('V364_L',rr['fully_tested_compatible_ids']==fmt(L));ck('V364_K',uu['robust_contained_ids']==([] if cx=='incomplete' else fmt(K)))
     ck('V364_no_causal',res['causal_inference']=='NOT_ESTABLISHED' and res['physical_qualification']=='NOT_ESTABLISHED')
     ck('V364_MC_no_prune',not res['mc_diagnostic']['used_to_prune'])
  cs=max(abs(v['z']-center(STATES[w['i']],b))/v['eps'] for w in g['worlds'] for b,v in w['observations'].items())
  ck('cal_score',abs(cs-g['cal_score'])<1e-12)
  if split==0:cal.append(cs)
  ck('cal_decision',g['cal_covered']==(cs<=e['calibration']['width']))
 ck('cal_width',max(cal)==e['calibration']['width'])
 dump(a.output,{'assertions':sum(C.values()),'checks':dict(C),'actual_V364_calls':calls,'scope':'synthetic conditional SCM; no physical causal inference; actual V364 no causal contract'})
if __name__=='__main__':main()
