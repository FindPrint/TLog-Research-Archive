#!/usr/bin/env python3
"""Independent review of S126-B/C archived evidence; no import of original implementation."""
import json,hashlib,itertools,collections,math,zipfile
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
C=collections.Counter()
def check(k,ok):
 if not bool(ok):raise AssertionError(k)
 C[k]+=1
def load(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def manifest(p):
 for line in p.read_text().splitlines():
  if not line.strip():continue
  h,n=line.split(maxsplit=1);n=n.lstrip('*')
  check('manifest',sha(p.parent/n)==h)
def archive(p):
 with zipfile.ZipFile(p) as z:
  check('zip_crc',z.testzip() is None)
  ns=z.namelist()
  mf=next((n for n in ns if Path(n).name in ('ARCHIVE_SHA256SUMS','ARCHIVE_SHA256SUMS.txt')),None) or next(n for n in ns if Path(n).name in ('SHA256SUMS','SHA256SUMS.txt'))
  for line in z.read(mf).decode().splitlines():
   h,n=line.split(maxsplit=1);n=n.lstrip('*');base=str(Path(mf).parent/n)
   if base not in ns:base=n
   check('archive_hash',hashlib.sha256(z.read(base)).hexdigest()==h)
def robust_compare(a,b):return np.allclose(a,b,rtol=1e-12,atol=1e-12)
def check_b():
 base=ROOT/'B';r=load(base/'private/first/results.json');l=load(base/'private/first/ledger.json');m=load(base/'private/first/mc_ledger.json')
 manifest(base/'public/SHA256SUMS.txt')
 for n in ('results.json','ledger.json','mc_ledger.json'):check('B_replay',sha(base/'private/first'/n)==sha(base/'private/replay'/n))
 for p in sorted(base.glob('*.zip')):archive(p)
 with zipfile.ZipFile(next(base.glob('*Public.zip'))) as pub,zipfile.ZipFile(next(base.glob('*Private.zip'))) as priv:
  for n in pub.namelist():check('B_public_subset_private',pub.read(n)==priv.read('public/'+n))
 R=np.array([(-1,0,-1,0),(-1,0,1,0),(0,1,-1,0),(0,1,1,0),(1,-1,-1,0),(1,1,1,0)],float)
 rng=np.random.default_rng(1262027)
 def meas(label,stress):
  pos=R[label].copy() if label<6 else np.array([2.8,2.9,0,0])
  if stress=='bias':pos[:2]+=1
  return pos+rng.normal(0,.23,(3,4)).mean(axis=0)+rng.normal(0,.085,4)
 centers=np.stack([np.mean([meas(k,'nominal') for i in range(40)],axis=0) for k in range(6)])
 ids=rng.integers(0,6,60);cal=np.stack([meas(k,'nominal') for k in ids]);rad=np.partition(np.max(abs(cal-centers[ids]),axis=1),57)[57]
 prior=np.bincount(rng.integers(0,6,240),minlength=6)+1
 check('B_DEV_center',np.array_equal(centers,r['center']))
 check('B_CAL_radius',rad==r['radius']);check('B_DEV_prior',np.array_equal(prior,r['dev_prior']))
 w={'uniform':np.ones(6),'duplicate0':np.array([32,1,8,1,1,1]),'duplicate1':np.array([1,32,1,8,1,1]),'DEV_prevalence':prior,'alias_balance':np.array([.5,.5,.5,.5,1,1])}
 for k,v in w.items():check('B_weights',np.array_equal(v,r['weights'][k]))
 ldict={(x['stress'],x['g'],x['action'],x['weight']):x for x in l}
 mdict={(x['stress'],x['g'],x['action'],x['proposal'],x['n']):x for x in m}
 check('B_records_unique',len(ldict)==16000 and len(mdict)==25600)
 acc=collections.defaultdict(list);mcacc=collections.defaultdict(list)
 def norm(v):
  s=sum(v);return v/s if s else np.full(6,1/6)
 for stress in ('nominal','prevalence','bias','ood','missing'):
  for g in range(160):
   y=6 if stress=='ood' else int(rng.choice(6,p=[.6,.08,.08,.08,.08,.08] if stress=='prevalence' else None));x=meas(y,stress)
   initial=np.array([abs(x[:2]-z[:2]).max()<=rad+.05 for z in centers])
   macro=np.array([abs(x[2]-z[2])<=rad+.05 for z in centers]);draws={}
   for ty,rr in [('row',np.repeat(np.arange(6),w['duplicate0'])),('group',np.arange(6))]:
    st=rr[rng.integers(0,len(rr),256)]
    for n in (4,16,64,256):draws[ty,n]=np.bincount(st[:n],minlength=6)
   hit16=initial&(draws['row',16]>0)
   for action in ('none','fixed','simple','mc16'):
    take=action=='fixed' or (action=='simple' and initial.sum()>1) or (action=='mc16' and hit16.sum()>1)
    final=initial&macro if take and stress!='missing' else initial
    for wt,v in w.items():
     row=ldict[stress,g,action,wt];p=norm(final*v);loss=float(np.sum((p-np.eye(6)[y])**2)) if y<6 else None
     check('B_observed_reconstruction',y==row['y'] and np.array_equal(x,row['x']))
     check('B_exact_decision_no_y',row['attempt']==take and row['initial']==np.flatnonzero(initial).tolist() and row['final']==np.flatnonzero(final).tolist())
     check('B_exact_weighted',robust_compare(p,row['p']) and (row['brier']==None if loss is None else math.isclose(loss,row['brier'],abs_tol=1e-12)))
     check('B_qualification_cost',row['cover']==bool(y<6 and final[y]) and row['out_of_catalog']==(not final.any()) and row['conditional_singleton']==bool(final.sum()==1 and take and stress!='missing') and row['naive_wrong']==bool(y<6 and final.sum()==1 and not final[y]) and row['comparisons']==88+(initial.sum() if take and stress!='missing' else 0) and row['planning']==16*(action=='mc16'))
     acc[stress,action,wt].append((loss,take,final.sum(),bool(y<6 and final[y]),bool(y<6 and final.sum()==1 and not final[y])))
    for (ty,n),ct in draws.items():
     row=mdict[stress,g,action,ty,n];v=w['duplicate0' if ty=='row' else 'uniform'];exact=final*v/v.sum();emp=ct*final/n;hit=final&(ct>0);p=norm(ct*final);loss=float(np.sum((p-np.eye(6)[y])**2)) if y<6 else None
     check('B_replayed_MC_counts',np.array_equal(ct,row['counts']) and sum(ct)==n)
     check('B_MC_full_denominator',robust_compare(exact,row['exact']) and robust_compare(emp,row['empirical']) and math.isclose(max(abs(exact-emp)),row['maxerr'],abs_tol=1e-12))
     check('B_MC_flags',row['missed']==int(final.sum()-hit.sum()) and row['zero_hit']==(not hit.any()) and row['complete']==np.array_equal(hit,final) and row['naive_false_single']==bool(y<6 and hit.sum()==1 and not hit[y]))
     check('B_MC_weighted_loss',row['brier'] is None if loss is None else math.isclose(loss,row['brier'],abs_tol=1e-12))
     mcacc[stress,action,ty,n].append(row)
 for k,rr in acc.items():
  o=r['summary'][':'.join(k)];loss=[x[0] for x in rr if x[0] is not None]
  check('B_aggregate',len(rr)==o['n'] and (o['brier'] is None if not loss else math.isclose(np.mean(loss),o['brier'],abs_tol=1e-12)) and math.isclose(2+np.mean([x[1] for x in rr]),o['mean_cost']) and sum(x[4] for x in rr)==o['naive_wrong'])
 for k,rr in mcacc.items():
  o=r['mc'][':'.join(map(str,k))]
  check('B_MC_aggregate',len(rr)==o['n'] and sum(x['missed']>0 for x in rr)==o['any_miss'] and sum(x['naive_false_single'] for x in rr)==o['naive_false_single'] and sum(x['zero_hit'] for x in rr)==o['zero_hit'])
 return {'gates':r['gates'],'nominal_actions':{a:r['summary'][f'nominal:{a}:uniform'] for a in ('none','fixed','simple','mc16')},'nominal_MC64':{a:r['mc'][f'nominal:none:{a}:64'] for a in ('row','group')},'bias_fixed':r['summary']['bias:fixed:uniform']}
def check_c():
 base=ROOT/'C';ev=load(base/'public/evidence.json');rr=load(base/'public/results.json')
 check('C_evidence_replay',sha(base/'public/evidence.json')==sha(base/'private/evidence_replay.json'))
 check('C_results_replay',sha(base/'public/results.json')==sha(base/'private/results_replay.json'))
 for p in base.glob('*.zip'):archive(p)
 if (base/'public/SHA256SUMS.txt').exists():manifest(base/'public/SHA256SUMS.txt')
 if len(list(base.glob('*.zip')))==2:
  with zipfile.ZipFile(next(base.glob('*Public.zip'))) as pub,zipfile.ZipFile(next(base.glob('*Private.zip'))) as priv:
   for n in pub.namelist():check('C_public_subset_private',pub.read(n)==priv.read('public/'+n))
   check('C_frozen_core',hashlib.sha256(priv.read('core/TLog_V3_6_3_Universel_Candidate.py')).hexdigest()=='cdad29e3536431c08cfa080cf4b96793baf575ba41c575f4fe096720e7acc5d4')
   for n in ('evidence','results','audit','stress_policy','summary'):check('C_private_replay_'+n,priv.read('public/'+n+'.json')==priv.read('replay/'+n+'_replay.json'))
 S=list(itertools.product(range(3),repeat=2));A=('X_PAIR','X_VAR','Y_PAIR','Y_VAR');P=('EXACT','MC4','MC16','FIX_PAIR','FIX_VAR','RANDOM','INCOMPLETE','UNSAFE_MC_VERIFY');idx=np.arange(1,128,2)
 stats=collections.defaultdict(list);held=[];gg=[];seen=collections.Counter();post=load(base/'public/stress_policy.json') if (base/'public/stress_policy.json').exists() else None;postmap={(v['group'],v['policy'],v['state']):v for v in post['rows']} if post else {};postcount=0
 for g in ev['groups']:
  cx=g['context'];sp=g['split'];rep=g['rep'];rho=g['rho'];seed=[12663004,('DEV','HELD','STRESS').index(sp),rep]
  check('C_independent_group',g['group']==f'{sp}|{rep}');seen[g['group']]+=1
  check('C_context_sign',rho>0 if rep%2==0 else rho<0)
  opts=g['evidence'];pred={};resp={};eps={};cliques={}
  # Reconstruct group random stream, not merely compare ideal responses.
  gen=np.random.default_rng(np.random.SeedSequence(seed))
  check('C_random_rho',rho==gen.uniform(.45,.75)*(1 if rep%2==0 else -1))
  u=gen.normal(size=(128,2));x=np.zeros(128);v=np.zeros(128);x[0],v[0]=u[0]
  for t in range(1,128):x[t]=.73*x[t-1]+u[t,0];v[t]=.42*v[t-1]+u[t,1]
  y=.65*x+.7*v
  check('C_baseline_hash',hashlib.sha256(np.column_stack((x,y)).astype('<f8').tobytes()).hexdigest()==g['baseline_sha256'])
  for a,o in opts.items():
   d=np.asarray(o['delta']);e=o['eps'];p=np.stack((np.zeros(64),rho*d[idx],rho*d[idx-1]));z=np.asarray(o['responses']);eps[a]=e
   random_d=np.repeat(gen.choice([-1.,1.],64),2) if a.endswith('PAIR') else gen.choice([-1.,1.],128)
   check('C_random_perturbation',np.array_equal(random_d,d))
   target=y if a.startswith('X') else x;source=x if a.startswith('X') else y
   nc=gen.uniform(-e/2,e/2,64);nt=gen.uniform(-e/2,e/2,64);ctrl=target[idx]+nc
   check('C_random_control',np.array_equal(ctrl,o['control']) and np.array_equal(target[idx],o['target_observed']) and np.array_equal(source[idx],o['source_observed']))
   check('C_ideal_reconstruction',np.array_equal(p,o['ideal']))
   if a.endswith('PAIR'):check('C_pair_exact_alias',np.array_equal(p[1],p[2]) and (cx=='outside_delay2' or np.array_equal(z[1],z[2])))
   actual=p.copy()
   if cx=='outside_delay2':actual[2]=rho*np.r_[np.zeros(2),d[:-2]][idx]
   check('C_measured_error',np.max(abs(z-actual))<=e+1e-12)
   check('C_random_treatment',np.array_equal(target[idx][None,:]+actual+nt[None,:]-ctrl[None,:],z))
   # Independent interval-intersection test directly using min/max, no graph or source.
   p9=np.array([p[s[0 if a.startswith('X') else 1]] for s in S]);pred[a]=p9;resp[a]=z
   good=[]
   for n in range(1,1<<9):
    ids=[i for i in range(9) if n>>i&1]
    if np.max(np.ptp(p9[ids],axis=0))<=2*e+1e-12:good.append(n)
   cliques[a]=[m for m in good if not any(m!=n and m&n==m for n in good)]
  for x in g['policies']:
   st=x['state'];policy=x['policy'];cands=list(range(9));hist=[];i_plan=0
   rng=np.random.default_rng(np.random.SeedSequence(seed+[st,P.index(policy)]))
   if policy=='INCOMPLETE':cands=[k for k,s in enumerate(S) if 2 not in s]
   if policy=='UNSAFE_MC_VERIFY':cands=sorted(set(rng.choice(9,4,replace=True).tolist()))
   if cx=='invalid_declared':
    check('C_refusal',x['status']=='REFUSED_C8' and x['remaining'] is None and not x['actions']);continue
   for it in range(2):
    remaining=[a for a in A if a not in hist]
    if policy in ('FIX_PAIR','FIX_VAR','INCOMPLETE','UNSAFE_MC_VERIFY'):a=('X_PAIR','Y_PAIR')[it] if policy=='FIX_PAIR' else ('X_VAR','Y_VAR')[it]
    elif policy=='RANDOM':a=str(rng.choice(remaining))
    elif not cands:a=remaining[0]
    else:
     ss=cands if policy=='EXACT' else rng.choice(cands,4 if policy=='MC4' else 16,replace=True).tolist()
     score={a:max(sum((m>>s)&1 for s in ss) for m in cliques[a]) for a in remaining}
     a=min(remaining,key=lambda a0:(score[a0],a0));check('C_plan_scores',x['planning'][i_plan]['scores']==score and x['planning'][i_plan]['sample_size']==len(ss));i_plan+=1
    check('C_plan_choice',x['actions'][it]==a);hist.append(a)
    d=0 if a.startswith('X') else 1;k=S[st][1-d if cx=='hidden_swap' else d];obs=resp[a][k]
    cands=[i for i in cands if np.max(abs(pred[a][i]-obs))<=eps[a]+1e-12]
   check('C_final_exact',x['remaining']==cands and x['retained']==(st in cands) and x['correct_unique']==(cands==[st]) and x['false_unique']==(len(cands)==1 and cands!=[st]))
   if sp!='STRESS' and policy not in ('INCOMPLETE','UNSAFE_MC_VERIFY'):check('C_nominal_retention',st in cands)
   stats[sp,cx,policy].append((cands==[st],len(cands)==1 and cands!=[st],st in cands,len(cands)))
  # Independently replay the separately labelled common-seed diagnostic.
  if post and sp!='DEV' and cx!='invalid_declared':
   for pol in ('MC4','MC16','RANDOM'):
    first=[]
    for st in range(9):
     rn=np.random.default_rng(np.random.SeedSequence([12663004,987,('DEV','HELD','STRESS').index(sp),rep,('MC4','MC16','RANDOM').index(pol)]))
     cs=list(range(9));hist=[]
     for step in range(2):
      remaining=[aa for aa in A if aa not in hist]
      if pol=='RANDOM':act=str(rn.choice(remaining))
      elif not cs:act=remaining[0]
      else:
       ss=rn.choice(cs,4 if pol=='MC4' else 16,replace=True).tolist()
       score={aa:max(sum((m>>s)&1 for s in ss) for m in cliques[aa]) for aa in remaining}
       act=min(remaining,key=lambda aa:(score[aa],aa))
      hist.append(act);d=0 if act.startswith('X') else 1;k=S[st][1-d if cx=='hidden_swap' else d];obs=resp[act][k]
      cs=[i for i in cs if np.max(abs(pred[act][i]-obs))<=eps[act]+1e-12]
     rr0=postmap[g['group'],pol,st];check('C_posthoc_common_seed',rr0['actions']==hist and rr0['remaining']==cs and rr0['correct_unique']==(cs==[st]) and rr0['false_unique']==(len(cs)==1 and cs!=[st]))
     first.append(hist[0]);postcount+=1
    check('C_posthoc_same_first_action',len(set(first))==1)
  # Unique actual input typed fields across group, verify label map, all 29 slots. 
  cache={}
  for row in g['rows']:
   a=row['action'];st=row['state'];d=0 if a.startswith('X') else 1;k=S[st][1-d if cx=='hidden_swap' else d]
   check('C_label_declared',row['label']==S[st][d])
   if sp=='HELD' and a.endswith('VAR'):held.append(row['label']);gg.append(g['group'])
   for n,v in row['views'].items():
    for role,vec in [('control',opts[a]['control']),('response',opts[a]['responses'][k])]:
     z=np.asarray(vec[:int(n)]);key=z.tobytes();fields=v[role]['fields']
     check('C_29_fields',len(fields)==29)
     for f,t in fields.items():check('C_typed',set(t)=={'value','status','unit'})
     if key in cache:check('C_identical_F3',cache[key]==v[role])
     else:cache[key]=v[role]
  check('C_count_dedup',len(cache)==g['unique_batteries'] and g['semantic_batteries']==216)
 check('C_all_groups',len(seen)==60 and set(seen.values())=={1})
 if post:check('C_posthoc_all_rows',postcount==len(postmap))
 for k,v in stats.items():
  o=rr['policies']['|'.join(k)];check('C_policy_aggregate',o['qualified']==len(v) and o['correct_unique']==sum(x[0] for x in v) and o['false_unique']==sum(x[1] for x in v) and o['retained']==sum(x[2] for x in v) and math.isclose(o['mean_residual_cardinality'],np.mean([x[3] for x in v])) and o['measure_pairs']==128)
 y=np.asarray(held);G=np.asarray(gg);prob={}
 for variant,o in rr['models'].items():
  for typ,v in o.items():
   pr=np.asarray(v['probabilities']);check('C_simplex',len(pr)==len(y) and robust_compare(pr.sum(axis=1),1));loss=np.sum((np.eye(3)[y]-pr)**2,axis=1);prob[variant,typ]=loss
   check('C_scores',math.isclose(loss.mean(),v['HELD']['brier']) and math.isclose(np.mean(pr.argmax(axis=1)==y),v['HELD']['accuracy']))
   if variant=='OBS29':
    # Labels balanced over worlds in action+group: raw target control cannot distinguish.
    check('C_observation_bound',v['HELD']['brier']>=2/3-1e-12)
 for x,g in rr['gates'].items():
  a,b=x.split('->')
  for m in ('LR','ET'):
   d=prob[a,m]-prob[b,m];per=np.array([d[G==k].mean() for k in sorted(set(G))]);rng=np.random.default_rng(12663008);boot=per[rng.integers(len(per),size=(2000,len(per)))].mean(axis=1);ci=np.quantile(boot,[.05/8,1-.05/8])
   check('C_gate_unchanged',math.isclose(per.mean(),g[m]['gain'],abs_tol=1e-12) and robust_compare(ci,g[m]['bounds']) and bool(ci[0]>0)==g[m]['passes'])
  check('C_joint_gate',g['joint']==(g['LR']['passes'] and g['ET']['passes']))
 return {'gates':rr['gates'],'held_policies':{k:v for k,v in rr['policies'].items() if k.startswith('HELD|')},'stress_policies':{k:v for k,v in rr['policies'].items() if k.startswith('STRESS|')},'posthoc_common_seed':post['summary'] if post else None,'comparator':{k:{m:v['HELD'] for m,v in rr['models'][k].items()} for k in ('DIRECT','OBS29','RESP29','DIRECT+29','DIRECT+SIGN')}}
if __name__=='__main__':
 out={'B':check_b(),'C':check_c()};out.update(assertions=dict(C),total=sum(C.values()),passed=True)
 Path(__file__).with_name('review_BC.json').write_text(json.dumps(out,indent=2,sort_keys=True,allow_nan=False)+'\n');print('PASS',out['total'])
