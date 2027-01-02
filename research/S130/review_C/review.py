import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import hashlib,json,sys,collections,itertools,math,copy,importlib.util,zipfile
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parents[2]/'C';U=P/'public';C=collections.Counter()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def ck(x,k):assert x,k;C[k]+=1
def eq(x,y,k):ck(x==y,k)
def close(x,y,k):ck(np.allclose(x,y,rtol=0,atol=1e-12),k)
states=list(itertools.product(('N','F','R','B'),(.25,.75),(-1,1)))
actions=('O','X','Y','AX','AY','T','XT','YT','G');cost=dict(zip(actions,(1,2,2,3,3,2,2,2,2)))
policies=('FIX_DIRECT','FIX_MAIN','OBS','RANDOM','EXACT','MC4','MC8','MC8_DUP','MC8_PRIOR')
contexts=('nominal','wide','outer','missing');stress=('hidden_frame','hidden_dependence','outside','incomplete')
def label(s):m,r,g=s;return [m,str(int(m=='B')),str(r),str(g),f'{m}|{r}|{g}']
labels=[label(s) for s in states]+[['UNKNOWN']*5]
def center(s,a):
 m,r,g=s;x=float(m in ('F','B'))/2;y=float(m in ('R','B'))/2
 return {'O':0,'X':g*x,'Y':g*y,'AX':x,'AY':y,'T':r,'XT':g*r*x,'YT':g*r*y,'G':g}[a]
def bounds(cx,i,a):
 if i==16 or (cx=='missing' and a in ('AX','AY')):return None
 ext=cx=='outer' and a in ('X','Y','XT','YT')
 z=center(states[i],a);r=.18 if ext else .06
 return (z-r,z+r,not ext)
def epsilon(cx,a):return .18 if cx=='wide' and a in ('AX','AY','T') else .025
def sets(cx,a,z):
 lo,hi=z-epsilon(cx,a),z+epsilon(cx,a);p=set();l=set();k=set()
 for i in range(17):
  b=bounds(cx,i,a)
  if b is None:p.add(i);continue
  if hi>=b[0] and lo<=b[1]:
   p.add(i)
   if b[2]:
    l.add(i)
    if lo>=b[0] and hi<=b[1]:k.add(i)
 return p,l,k
def initial(cx):return {i for i,s in enumerate(states) if cx!='incomplete' or s[-1]==1}|({16} if cx=='incomplete' else set())
def projection(s):return [sorted({labels[i][j] for i in s}) for j in range(5)]
def nlab(s):return sum(map(len,projection(s)))
def score(cx,a,ids,k):
 scope=set(ids);e=epsilon(cx,a);ends=[];terms=[];loss=[]
 for i in range(17):
  b=bounds(cx,i,a)
  if b is not None:ends.extend((b[0]-e,b[1]+e))
 worst=max(nlab(sets(cx,a,z)[0]&scope) for z in ends or [0])
 for i in ids:
  b=bounds(cx,i,a)
  sample=[0.]*3 if b is None else [(b[0]+b[1])/2 + j*(b[1]-b[0])/4 for j in (-1,0,1)]
  for z in sample:
   p,l,r=sets(cx,a,z);terms.append(nlab(p&scope));loss.append(int(b is None or not (r&k&scope)))
 mean=np.mean(terms);pen=np.mean(loss)
 return [(2*nlab(scope)-worst-mean-2*pen)/cost[a],worst,mean,pen]
e=json.loads((U/'evidence.json').read_text());s=json.loads((U/'summary.json').read_text());eq(s['source_sha'],sha(U/'evidence.json'),'source')
for fn in ('GEL_PROTOCOL.sha256','RUN.sha256','SHA256SUMS.txt'):
 for line in (U/fn).read_text().splitlines():
  h,p=line.split();eq(sha(U/p),h,'freeze_manifest')
G=e['groups'];eq(len(G),48,'groups');eq(len({(g['split'],g['rep']) for g in G}),48,'group_unique')
cal=[];calrows=[];checked=[]
for g in G:
 split,rep,cx=g['split'],g['rep'],g['context'];eq(cx,'nominal' if split==0 else contexts[rep%4] if split==1 else stress[rep//3],'contexts')
 eq(len(g['worlds']),16,'states')
 eq(len({json.dumps(w['observations']['O'],sort_keys=True) for w in g['worlds']}),1,'alias_O')
 cal_score=0.
 for w in g['worlds']:
  i=w['i'];truth=list(states[i]);truth[1]=.5 if cx=='outside' else truth[1];eq(w['truth'],truth,'truth')
  obs=w['observations'];rng=np.random.default_rng(np.random.SeedSequence([13093071,1,split,rep,i]))
  for a in actions:
   o=obs[a];r=np.random.default_rng(np.random.SeedSequence([13093071,3,split,rep])) if a=='O' else rng
   mu=center(truth,a)
   if cx=='hidden_frame' and a in ('X','Y','XT','YT'):mu=-mu
   if cx=='hidden_dependence' and a in ('X','Y','XT','YT'):mu+=.5
   eta=0 if a=='O' else r.uniform(-.06,.06);noise=r.uniform(-epsilon(cx,a),epsilon(cx,a),4);sg=r.permutation([-1,-1,1,1])
   eq(o['sign'],sg.tolist(),'rng_arm');close(o['reads'],sg*(mu+eta)+noise,'rng_reads')
   close(o['z'],sum(x*y for x,y in zip(o['sign'],o['reads']))/4,'contrast')
   cal_score=max(cal_score,abs(o['z']-center(states[i],a))/epsilon(cx,a))
  eq(len(w['policies']),0 if split==0 else 9,'policy_count')
  for p in w['policies']:
   P0=p['policy'];up=initial(cx);lp=up-{16};kp=lp.copy();path=[];budget=0;evals=0
   unif=np.random.default_rng(np.random.SeedSequence([13093071,2,split,rep])).random((3,8))
   for t,step in enumerate(p['trace']):
    a=step['a'];avail=[a0 for a0 in actions if a0 not in path and budget+cost[a0]<=7];ck(a in avail,'admissible')
    if P0 in ('FIX_DIRECT','FIX_MAIN','OBS'):
     eq(a,{'FIX_DIRECT':['AX','Y','T'],'FIX_MAIN':['X','Y','T'],'OBS':['O']}[P0][t],'fixed_policy')
    elif P0=='RANDOM':eq(a,avail[int(unif[t,0]*len(avail))],'random_policy')
    else:
     ids=sorted(up)
     if P0.startswith('MC'):
      n=4 if P0=='MC4' else 8;weights=[3 if P0=='MC8_DUP' and j<16 and states[j][-1]==1 else 4 if P0=='MC8_PRIOR' and j<16 and states[j][0]=='N' else 1 for j in ids]
      cdf=np.cumsum(weights)/sum(weights);cdf[-1]=1.
      ids=[ids[j] for j in np.searchsorted(cdf,unif[t,:n],side='right')]
     evals+=len(avail)*len(ids)
     # Targeted fresh spot state per group: complete candidate scores, including weighted sampling.
     if i==(rep*5+3)%16:
      scores={v:score(cx,v,ids,kp) for v in avail}
      for v in avail:close(scores[v],step['scores'][v],'score_spot')
      eq(a,min(avail,key=lambda v:(-scores[v][0],cost[v],v)),'choice_spot')
    path.append(a);budget+=cost[a];u,l,k=sets(cx,a,obs[a]['z']);up&=u;lp&=l;kp&=k
    ck(kp<=lp<=up,'K_L_U');eq((step['U'],step['L'],step['K']),(sorted(up),sorted(lp),sorted(kp)),'trace_sets')
   eq(path,p['path'],'path');eq(budget,p['cost'],'cost');eq(len(path)*4,p['readings'],'readings');eq(evals,p['evaluations'],'planning_evals')
   ck(len(set(path))<=3 and budget<=7,'budget')
   labs=projection(up);ans=[v[0] if len(v)==1 and lp and kp and cx!='incomplete' and v[0]!='UNKNOWN' else None for v in labs]
   eq(labs,p['labels'],'projection');eq(ans,p['answers'],'answers')
   eq([x==y for x,y in zip(ans,label(truth))],p['correct'],'correct')
   eq([x is not None and x!=y for x,y in zip(ans,label(truth))],p['false'],'false')
   eq(tuple(truth) in states and states.index(tuple(truth)) in up,p['truth_retained'],'retention')
   if cx=='incomplete':ck(16 in up and all(x is None for x in ans),'incomplete')
   if split==1:ck(not any(p['false']),'HELD_no_false')
   if i==(rep*5+3)%16 and P0=='MC8' and split:checked.append((cx,path,obs,up,lp,kp))
 close(cal_score,g['cal_score'],'cal_score')
 if split==0:cal.append(cal_score)
 calrows.append((split,cal_score))
eq(math.ceil(13*.9),e['calibration']['rank'],'cal_rank');close(cal,e['calibration']['scores'],'cal_scores');close(max(cal),e['calibration']['width'],'cal_width')
for sp in range(3):eq(sum(x<=max(cal) for t,x in calrows if t==sp),s['calibration'][str(sp)]['covered'],'cal_coverage')
# All question counts, costs and primary group bootstrap.
for name,tab in s['tables'].items():
 gg=[g for g in G if (g['split']==1 if name=='HELD' else g['split']>0 and g['context']==name)]
 for pol,out in tab.items():
  rows=[p for g in gg for w in g['worlds'] for p in w['policies'] if p['policy']==pol]
  eq(len(rows),out['n'],'summary_n')
  eq(np.sum([r['correct'] for r in rows],axis=0).tolist(),out['correct'],'summary_correct')
  eq(np.sum([r['false'] for r in rows],axis=0).tolist(),out['false'],'summary_false')
  eq(np.sum([[a is None for a in r['answers']] for r in rows],axis=0).tolist(),out['abstained'],'summary_abstain')
  for k in ('cost','readings','evaluations'):close(np.mean([r[k] for r in rows]),out['mean_'+k],'summary_cost')
  eq(sum(r['truth_retained'] for r in rows),out['truth_retained'],'summary_retention')
held=[g for g in G if g['split']==1];rng=np.random.default_rng(13093072)
ix=np.concatenate([rng.choice([i for i,g in enumerate(held) if g['context']==cx],size=(10000,6),replace=True) for cx in contexts],axis=1)
for x in s['contrasts']:
 per=np.array([np.mean([next(p for p in w['policies'] if p['policy']==x['P'])['correct'][-1]-next(p for p in w['policies'] if p['policy']==x['Q'])['correct'][-1] for w in g['worlds']]) for g in held])
 ci=np.quantile(per[ix].mean(1),[.05/6,1-.05/6]);close(ci,x['CI'],'bootstrap');close(per.mean(),x['delta'],'delta');eq(bool(ci[0]>0),x['gate'],'gate')
# Adversarial planner tests: latent truth changes only reporting, unseen future observations are not read.
sys.path.insert(0,str(U));import run as original
for cx in contexts+stress:
 g=next(g for g in G if g['split'] and g['context']==cx);w=g['worlds'][3]
 pre=original.prep(cx)
 for pol in policies:
  a=original.plan(pre,cx,g['split'],g['rep'],tuple(w['truth']),w['observations'],pol)
  b=original.plan(pre,cx,g['split'],g['rep'],states[15],w['observations'],pol)
  for k in ('path','cost','trace','answers','evaluations'):eq(a[k],b[k],'truth_poison')
  obs=copy.deepcopy(w['observations'])
  for unseen in set(actions)-set(a['path']):obs[unseen]['z']=999.
  c=original.plan(pre,cx,g['split'],g['rep'],tuple(w['truth']),obs,pol)
  for k in ('path','trace','answers'):eq(a[k],c[k],'unused_observation_poison')
# Actual API extra spots in each scenario, independently computed expected sets above.
sys.path.insert(0,str(U));import audit as source_audit
core=P/'private/TLog_V3_6_4_Universel_Candidate.py';eq(sha(core),e['core_sha'],'core')
spec=importlib.util.spec_from_file_location('review_c_core',core);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
for cx in contexts+stress:
 _,path,obs,up,lp,kp=next(r for r in checked if r[0]==cx)
 req=source_audit.request(m,cx,path,obs)
 for draws,seed in ((1,99),(8,123)):
  req['mc']={'draws':draws,'seed':seed};res=m.finite_inverse_catalog(req);fmt=lambda z:[f'H{i:02}' for i in sorted(z)]
  eq(res['views']['v']['not_excluded_ids'],fmt(up),'API_U');eq(res['views']['v']['fully_tested_compatible_ids'],fmt(lp),'API_L');eq(res['uncertainty']['views']['v']['robust_contained_ids'],[] if cx=='incomplete' else fmt(kp),'API_K')
  ck(not res['mc_diagnostic']['used_to_prune'],'API_MC');eq(res['causal_inference'],'NOT_ESTABLISHED','API_causal')
# Archive manifests (all content generated by author source; verify bytes).
archives=[]
for z in sorted(P.glob('*.zip')):
 with zipfile.ZipFile(z) as q:
  ck(q.testzip() is None,'CRC');names=q.namelist();eq(len(names),len(set(names)),'archive_unique')
  for n in names:
   ck(not n.startswith('/') and '..' not in Path(n).parts and '__pycache__' not in n,'scope_safe')
   if n.endswith(('SHA256SUMS.txt','GEL_PROTOCOL.sha256','RUN.sha256')):
    for line in q.read(n).decode().splitlines():
     h,b=line.split();target=str(Path(n).parent/b);eq(hashlib.sha256(q.read(target)).hexdigest(),h,'archive_manifest')
   if n.startswith('public/'):eq(q.read(n),(P/n).read_bytes(),'archive_public_match')
  archives.append({'name':z.name,'bytes':z.stat().st_size,'sha256':sha(z),'members':len(names)})
for f in ('audit','evidence','summary'):eq(sha(U/(f+'.json')),sha(P/'private'/(f+'_replay.json')),'author_replay')
out={'checks':dict(C),'total':sum(C.values()),'calibration':s['calibration'],'contrasts':s['contrasts'],'archives':archives,'scope':'independent set, RNG, summary and score spots; actual API 16 calls; no full simulation rerun'}
Path(__file__).with_name('review.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
print('PASS',out['total'],out['checks'])
