from pathlib import Path
from collections import Counter,defaultdict
from itertools import product
from functools import lru_cache
from fractions import Fraction as F
import ast,hashlib,json,math,random,sys
import numpy as np
import sympy as sp
ROOT=Path(__file__).resolve().parents[2]
counts=Counter()
def ck(x,k):
    if not x:raise AssertionError(k)
    counts[k]+=1
def load(p):return json.loads((ROOT/p).read_text())
def digest(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def close(x,y):return math.isclose(x,y,rel_tol=2e-12,abs_tol=2e-12)
# Independent reconstruction of finite inverse from state tuples and acquired packets.
W=list(product((-1,0,1),(-1,0,1),(-1,0,1),(-1,1)));packets=('red','m2','orient','ref','col')
predict=np.array([[s*(a+c+i),s*(-a+c+i),s,i,c] for a,c,i,s in W])
pk={'red':0,'m1':0,'m2':1,'orient':2,'ref':3,'col':4}
def lab(i,q):
 a,c,z,s=W[i]
 return {'A':a,'C':c,'I':z,'common':c+z,'joint':(a,c,z)}[q]
def rng(*a):return random.Random(int.from_bytes(hashlib.sha256(repr(a).encode()).digest()[:8],'big'))
def obs(i,k,context):
 v=int(predict[i,pk[k]])
 if context=='bounded' and k in ('ref','col'):return v+rng('noise',i,k).choice((-1,0,1)),1
 if context=='hidden_bias' and k=='ref':return v+(1 if v<=0 else -1),0
 if context=='hidden_flip' and k=='orient':return -v,0
 return v,0
def labels(U,q):return set(lab(i,q) for i in U)
def partitions(U,k):
 return [tuple(i for i in U if predict[i,pk[k]]==x) for x in sorted(set(predict[list(U),pk[k]].tolist()))]
@lru_cache(None)
def best(U,menu,q,b):
 if len(labels(U,q))==1:return len(U),None
 if not U or not b or not menu:return 0,None
 scores=[sum(best(sub,tuple(k for k in menu if k!=x),q,b-1)[0] for sub in partitions(U,x)) for x in menu]
 i=max(range(len(menu)),key=lambda i:(scores[i],-packets.index(menu[i])))
 return scores[i],menu[i]
simple={'A':('m2','orient','ref','col','red'),'C':('col','ref','orient','m2','red'),'I':('ref','col','orient','m2','red'),'common':('ref','col','m2','orient','red'),'joint':('ref','col','orient','m2','red')}
def audit_root():
 d=load('root/inverse_results.json')
 ck(digest('root/inverse_results.json')==digest('root/inverse_results_replay.json'),'root_replay')
 t=ast.parse((ROOT/'root/inverse_frame.py').read_text());node=next(x for x in t.body if isinstance(x,ast.FunctionDef) and x.name=='step')
 ck(not any(x.id in {'index','setting'} for x in ast.walk(node) if isinstance(x,ast.Name)),'root_planner_no_latent_name')
 hist={}
 for key,pols in d['rows'].items():
  context,q,B=key.split(':');B=int(B);assert len(pols)==(6 if context=='nominal' else 5)
  for policy,values in pols.items():
   stat=Counter();cost=work=kept=0;ck(len(values['rows'])==54,'root_world_grid')
   for i,r in enumerate(values['rows']):
    U=tuple(np.where(predict[:,0]==predict[i,0])[0].tolist());used=[];menu=packets if context!='absent' else ('red','m2','orient');w=0
    for k in r['packets']:
     ck(len(U)>0 and len(labels(U,q))!=1 and len(used)<B and k in menu,'root_admission')
     b=B-len(used)
     if policy=='simple':expect=next(x for x in simple[q] if x in menu)
     elif policy=='redundant':expect=menu[0]
     elif policy=='random':expect=rng('policy',U,menu,q,b,tuple(used)).choice(menu)
     elif policy=='optimal':expect=best(U,menu,q,b)[1]
     else:
      sample=tuple(sorted(rng('mc',U,menu,q,b,tuple(used)).sample(list(U),min(8,len(U))))) if policy=='mc' else U
      w+=len(sample)*len(menu)
      expect=max(menu,key=lambda p:(sum(len(x) for x in partitions(sample,p) if len(labels(x,q))==1),-packets.index(p)))
     ck(expect==k,'root_policy_rec')
     key0=(policy,U,menu,q,b,tuple(used))
     ck(hist.setdefault(key0,k)==k,'root_observable_history_nonleak')
     val,e=obs(i,k,context)
     U=tuple(j for j in U if abs(int(predict[j,pk[k]])-val)<=e);menu=tuple(x for x in menu if x!=k);used.append(k)
    L=labels(U,q)
    s='abstain' if len(L)!=1 else 'correct' if lab(i,q) in L else 'false'
    ck(not(U and len(L)!=1 and len(used)<B and menu),'root_terminal')
    for a,b in [('status',s),('available_states',len(U)),('true_retained',i in U),('cost',len(used)),('plan_evaluations',w)]:ck(r[a]==b,'root_decision')
    if context in ('nominal','bounded','absent'):ck(i in U and s!='false','root_declared_bound')
    stat[s]+=1;cost+=len(used);work+=w;kept+=i in U
   for v in ['correct','false','abstain']:ck(values[v]==stat[v],'root_summary')
   ck(values['retained']==kept and close(values['acquisition_cost'],cost/54) and close(values['plan_evaluations'],work/54),'root_summary')
  if context=='nominal':
   U0=defaultdict(list)
   for i,p in enumerate(predict[:,0]):U0[int(p)].append(i)
   bound=sum(best(tuple(U),packets,q,B)[0] for U in U0.values())
   ck(bound==pols['optimal']['correct'],'root_optimal')
 for f in (ROOT/'root/cli').glob('*.json'):
  ck(f.read_bytes()==(ROOT/'root/cli_replay'/f.name).read_bytes(),'root_cli_replay')
 for scenario in ('nominal','bounded','hidden_flip','incomplete'):
  req=load(f'root/cli/{scenario}.json');res=load(f'root/cli/{scenario}_result.json');U=tuple(range(54));ck(res['causal_inference']=='NOT_ESTABLISHED','root_no_causal')
  for k in ('m1','red','m2','orient','ref','col'):
   lo,hi=req['observations'][k]['bounds'];U=tuple(i for i in U if lo<=int(predict[i,pk[k]])<=hi)
   ck(set(res['views'][k]['not_excluded_ids'])=={str(i) for i in U},'root_cli_oracle')
 return {'decisions':35100,'histories_unique':len(hist)}
def audit_a():
 d=load('A/public/results.json');ck(digest('A/public/results.json')==digest('A/private/replay.json'),'A_replay')
 refs={'none':[], 'I':[[0,1]],'C':[[1,0]],'sum':[[1,1]],'difference':[[1,-1]],'both':[[1,0],[0,1]],'redundant':[[1,1],[2,2]],'independent_mixed':[[1,1],[1,-1]]}
 ident=Counter()
 for r in d['rank_cases']:
  n=r['n'];ones=[1]*n;v=list(range(1,n+1));alt=[(-1)**i for i in range(n)];z=[0]*n
  c,j={'equal':(ones,ones),'j_var':(ones,v),'c_var_j_alt':(v,alt),'proportional':(v,v),'c_absent':(z,ones),'j_absent':(ones,z)}[r['load']]
  H=sp.Matrix(refs[r['ref']]) if refs[r['ref']] else sp.zeros(0,2);M=sp.Matrix(np.array([c,j]).T.tolist())
  N=H.nullspace();constraints=sp.Matrix.hstack(*(M*x for x in N)).T if N else sp.zeros(0,n)
  k=n-constraints.rank()
  ck(r['rank']==n+H.rank() and r['nullity']==2-H.rank() and r['contrast_dimension']==k,'A_rank')
  ck(sum(x['target'].startswith('annihilator') for x in r['targets'])==k,'A_annihilator_count')
  for t in r['targets']:
   name=t['target'];coeff=sp.zeros(1,n+2)
   if name.startswith('annihilator'):
    expected=True
   else:
    for term in name.replace('-','+-').split('+'):
     sign=-1 if term.startswith('-') else 1;term=term.lstrip('-');i=n if term=='C' else n+1 if term=='I' else int(term[1:]);coeff[i]=sign
    rem=sp.Matrix([[coeff[n]-(coeff[:,:n]*sp.Matrix(c))[0],coeff[n+1]-(coeff[:,:n]*sp.Matrix(j))[0]]])
    expected=H.col_join(rem).rank()==H.rank()
   ck(expected==t['identifiable'],'A_targets');ident[expected]+=1
 for r in d['interval_cases']:
  n=r['n'];a=[F(0)]*n;name=r['target'];j={'equal':[1]*n,'var':list(range(1,n+1)),'alt':[(-1)**i for i in range(n)]}[r['load']]
  if name=='alternating_weighted':a=[F((-1)**i,i+1) for i in range(n)]
  else:
   for term in name.replace('-','+-').split('+'):
    a[int(term.lstrip('-')[1:])]=-1 if term.startswith('-') else 1
  ex,ec,ei=map(F,r['errors']);truth=sum(a[i]*F((-1)**i*(i+1),3) for i in range(n))
  w=sum(map(abs,a))*ex+abs(sum(a))*ec+abs(sum(x*y for x,y in zip(a,j)))*ei
  ctr=truth+sum(a[i]*ex*F((-1)**i,i+1) for i in range(n))-sum(a)*ec+sum(x*y for x,y in zip(a,j))*ei
  ck((truth,w,ctr)==tuple(map(F,[r['truth'],r['width'],r['center']])),'A_interval')
  ck(r['resolved_positive']==(ctr-w>0) and r['resolved_negative']==(ctr+w<0),'A_sign')
 for r in d['rotation_rank_cases']:
  ck(r['O_identifiable']==(r['known_independent_axes']==r['d']) and r['SO_identifiable']==(r['known_independent_axes']>=r['d']-1),'A_rotation')
 for r in d['lag_cases']:
  z,e,L,I=map(F,[r['z'],r['e'],r['L'],r['I_at_t']]);dif=L*r['delta']
  ck(tuple(map(F,r['conditional_interval']))==(z-e-dif,z+e+dif) and z-e-dif<=I<=z+e+dif,'A_lag')
 return {'targets':sum(ident.values()),'nonidentified':ident[False]}
def audit_c():
 d=load('C/public/results.json');ck(digest('C/public/results.json')==digest('C/private/replay.json'),'C_replay')
 for r in d['physical_rows']:
  T,D,q=r['T'],r['d'],r['q'];a,b=[sum(F(math.comb(2*t,t),4**t)**D*t**q for t in range(k,2*k)) for k in (T,2*T)]
  ck(hashlib.sha256(str(a).encode()).hexdigest()==r['q_shell1_exact_sha256'] and hashlib.sha256(str(b).encode()).hexdigest()==r['q_shell2_exact_sha256'],'C_shell_exact')
  h=math.log2(float(b/a));ck(close(h,r['h']),'C_shell_slope')
 for split in ('DEV','HELD'):
  for q in (0,1,2,None):
   rows=[x for x in d['physical_rows'] if x['split']==split and (q is None or x['q']==q)]
   vals={str(R):sum(abs((R-x['d'])/2-x['h']) for x in rows)/len(rows) for R in range(1,11)}
   t=d['physical_summary'][split][str(q)]
   for R,m in vals.items():ck(close(m,t['ref_mae'][R]),'C_shell_mae')
   ck(min(vals,key=vals.get)==t['best_ref'],'C_shell_best')
 rows=d['geometry_rows'];by={(x['split'],x['family'],x['d'],x['rep'],x['view']):x for x in rows};ck(len(by)==1540,'C_geometry_keys')
 for k,x in by.items():
  raw=by[k[:-1]+('raw',)];ck(x['n_retained']<=x['n_input'],'C_count')
  if x['view']=='projection':ck(x['d_observed']==max(1,x['d']//2),'C_projection')
  if x['unique_retained']==1:
   ck(all(v['value'] is None for v in x['fields'].values()),'C_collapse')
  for f,y in x['fields'].items():
   if y['value'] is not None:ck(math.isfinite(y['value']),'C_finite')
 return {'rows':len(rows),'shell_rows':len(d['physical_rows']),'best_HELD':[d['physical_summary']['HELD'][str(q)]['best_ref'] for q in range(3)]}
def audit_b():
 d=load('B/private/measurements.json');m=load('B/public/measurement_summary.json');ck(digest('B/private/measurements.json')==m['measurements_sha256']==digest('B/private/measurements_replay.json'),'B_replay')
 groups=defaultdict(list);slots=0;bat=0
 for x in d:
  groups[x['group']].append(x)
  for V in x['views'].values():
   for n in V.values():
    for a in n.values():
     bat+=1;ck(len(a['fields'])==29,'B_29')
     for k,v in a['fields'].items():
      slots+=1;ck(v['status'] is not None and v['class'] in ('C2','C3','C5','C6'),'B_field_status')
      if isinstance(v['value'],(int,float)):ck(math.isfinite(v['value']),'B_finite')
 for grp,g in groups.items():
  ck(len(g)==3 and len(set(x['label'] for x in g))==3,'B_group')
  ck(g[0]['views']['RAW']==g[1]['views']['RAW']==g[2]['views']['RAW'],'B_raw_exact_alias')
 ck(m['semantic_slots']==slots and bat==m['requested_semantic_batteries'],'B_counts')
 return {'groups':len(groups),'batteries':bat,'slots':slots}
def audit_d():
 d=load('D/public/results.json');p=load('D/public/protocol.json');ck(len(d['held'])==10,'D_blocks')
 qualify=Counter()
 for block in d['held']:
  good=min(block['coverage'])>=p['tracking']['held_min_coverage_all_markers_per_block']
  ck(good==block['all_marker_coverage_qualified'],'D_block_support')
  for c in block['cells']:
   q=good and c['common_pairs']/c['possible_pairs']>=.8
   ck(q==(c['status']=='QUALIFIED_OBJECT_NEGATIVE_CONTROL'),'D_cell_support');qualify[q]+=1
   if q:
    for v in c['metrics'].values():
     ck(close(v['rmse_nm']**2,v['mse_nm2']) and close(v['mse_nm2'],v['centered_msd_nm2']+v['drift_bias_sq_nm2']) and close(sum(x*x for x in v['signed_mean_nm']),v['drift_bias_sq_nm2']),'D_moments')
 for lag,v in d['aggregates'].items():
  ar=[]
  for b in d['held']:
   E=[c for c in b['cells'] if c['lag']==int(lag) and c['status']=='QUALIFIED_OBJECT_NEGATIVE_CONTROL']
   if len(E)==4:ar.append({k:sum(c['metrics'][k]['rmse_nm'] for c in E)/4 for k in E[0]['metrics']})
  ck(len(ar)==v['qualified_blocks'],'D_common_blocks')
  for k,val in v['macro_rmse_nm'].items():ck(close(val,sum(a[k] for a in ar)/len(ar)),'D_macro')
  ma=v['macro_rmse_nm'];ck(close(1-ma['relative']/ma['redundant'],v['relative_gain_over_redundant_fraction']),'D_gain')
 ck(qualify[True]==d['checks']['n_qualified_cells'] and qualify[False]==d['checks']['n_refused_cells'],'D_counts')
 return {'qualified':qualify[True],'refused':qualify[False],'raw_not_accessed':True}
res={k:f() for k,f in [('root',audit_root),('A',audit_a),('C',audit_c),('B',audit_b),('D',audit_d)]}
print(json.dumps({'scope':res,'checks':counts,'assertions':sum(counts.values())},sort_keys=True,indent=2))
