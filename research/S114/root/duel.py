"""S114 retrospective matched-dimensionality duel. NASA reserve S113 already seen."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import argparse,collections,hashlib,json,gzip,math,sys,itertools
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from sklearn.linear_model import Ridge
from sklearn.ensemble import ExtraTreesRegressor
H=Path(__file__).resolve().parent
S113=Path(os.environ.get('S113_ROOT',H/'../../s113/root')).resolve()
sys.path.insert(0,str(S113));import study as s
import csd_supplement as cs
assert s.sha((S113/'measurements.json.gz').read_bytes())=='3291d97c2c67e094b3356d695bb915d90bb7aed53d7973a4fb9c8803c7efeefc'
assert s.sha((S113/'study.py').read_bytes())=='e5ba5f3bddfbe083faeb568f0061a515e91a7725ac2aca6f89f670028a3721d0'
FAM=('CLASSIC','EST29','CSD','SIGN','MIX');K=(4,8,16,32);SEEDS=(114,115,116)
def dump(p,obj):s.dump(H/p,obj)
def load_rows():
 a=s.load();m={tuple(x['key']):x for x in s.read(S113/'measurements.json.gz')}
 cf={k:cs.c_features(a[k]) for k in sorted(m)}
 out=[]
 for k in s.pairs(a):
  r=s.feats(k,a,m);c,t=k;row=a[k];r['recipe']=tuple(row[q] for q in ('DOC','feed','material'))
  cur=cf[k];bef=cf.get((c,t-1),{})
  r['csd']=cur|{k+':delta':s.diff(v,bef.get(k)) for k,v in cur.items()}
  r['classic']={k:v for k,v in r['base'].items() if k not in r['ctx']}
  out.append(r)
 return out
def weights(rows):
 ctr=collections.Counter(r['key'][0] for r in rows);w=np.array([1/ctr[r['key'][0]] for r in rows]);return w*len(w)/sum(w)
def encode(tr,te,key):
 # Deterministic, train-only, every output name identifies one actual column.
 left=[];right=[];names=[];drop=collections.Counter()
 for k in sorted(set().union(*(r[key].keys() for r in tr))):
  a=[r[key].get(k) for r in tr];b=[r[key].get(k) for r in te]
  def append(name,x,y):
   x=np.asarray(x,float);y=np.asarray(y,float)
   if np.ptp(x)==0:drop['train_constant']+=1;return
   assert np.isfinite(x).all() and np.isfinite(y).all()
   left.append(x);right.append(y);names.append(name)
  if any(isinstance(v,str) for v in a):
   cats=sorted(set(v for v in a if isinstance(v,str)))
   for z in cats:append(k+':CAT='+z,[v==z for v in a],[v==z for v in b])
   append(k+':UNKNOWN_CATEGORY',[v not in cats for v in a],[v not in cats for v in b]);continue
  keep=[(v,r['key'][0]) for v,r in zip(a,tr) if s.num(v)]
  if len(keep)<4 or len({g for _,g in keep})<2:drop['insufficient_train_support']+=1;continue
  ar=np.array([v for v,_ in keep]);med=float(np.median(ar));iqr=float(np.quantile(ar,.75)-np.quantile(ar,.25))
  if iqr>32*math.ulp(max(float(np.max(np.abs(ar))),1e-300)):
   def f(v):return float(np.clip((v-med)/iqr,-8,8)) if s.num(v) else 0.
   append(k,[f(v) for v in a],[f(v) for v in b])
  else:drop['unresolved_iqr']+=1
  append(k+':MISSING',[not s.num(v) for v in a],[not s.num(v) for v in b])
 assert len(names)==len(set(names))
 return np.column_stack(left) if left else np.empty((len(tr),0)),np.column_stack(right) if right else np.empty((len(te),0)),names,dict(drop)
def context_oof(tr):
 y=np.array([r['y'] for r in tr]);out=np.empty(len(tr));count=0
 for q in sorted({r['recipe'] for r in tr}):
  ix=np.array([r['recipe']==q for r in tr]);a=[r for r,k in zip(tr,ix) if not k];b=[r for r,k in zip(tr,ix) if k]
  x,z,_,_=encode(a,b,'ctx');assert x.shape[1]>0
  clf=Ridge(alpha=10).fit(x,np.array([r['y'] for r in a]),sample_weight=weights(a))
  out[ix]=clf.predict(z);count+=sum(ix)
 assert count==len(tr) and np.isfinite(out).all()
 return y-out
def rankmenu(names,seed,n,group):
 return sorted(range(len(names)),key=lambda i:(hashlib.sha256(f'{seed}:{group}:{names[i]}'.encode()).hexdigest(),names[i]))[:n]
def choose(X,names,menu,res,w,k):
 assert len(menu)>=k
 M=X[:,menu];mu=np.average(M,axis=0,weights=w);Z=M-mu
 denom=np.sqrt(np.sum(w[:,None]*Z*Z,axis=0))
 assert np.all(denom>0)
 y=np.asarray(res);rr=y-np.average(y,weights=w);chosen=[];available=np.ones(len(menu),bool)
 for j in range(k):
  score=np.abs(Z.T@(w*rr))/denom;score[~available]=-np.inf
  # deterministic tie-breaking by name, no target from test
  mx=score.max();idx=min(np.flatnonzero(score==mx),key=lambda i:names[menu[i]])
  chosen.append(int(menu[idx]));available[idx]=False
  fit=Ridge(alpha=10).fit(X[:,chosen],y,sample_weight=w);rr=y-fit.predict(X[:,chosen])
 assert len(set(chosen))==k
 return chosen
def model(name):
 return Ridge(alpha=10) if name=='Ridge' else ExtraTreesRegressor(n_estimators=100,min_samples_leaf=3,max_features=.5,random_state=114,n_jobs=1)
MODEL=('Ridge','ExtraTrees')
def fold(task):
 recipe,rows=task;tr=[r for r in rows if r['recipe']!=recipe];te=[r for r in rows if r['recipe']==recipe]
 assert {r['key'][0] for r in tr}.isdisjoint({r['key'][0] for r in te})
 C,D,cn,_=encode(tr,te,'ctx');w=weights(tr);y=np.array([r['y'] for r in tr]);res=context_oof(tr)
 blocks={f:encode(tr,te,k) for f,k in zip(FAM[:4],('classic','full','csd','sign'))}
 # Block prefixes preserve channel / family / scale identity.
 X=np.concatenate([blocks[f][0] for f in FAM[:4]],axis=1);Y=np.concatenate([blocks[f][1] for f in FAM[:4]],axis=1)
 names=[];parts={};start=0
 for f in FAM[:4]:
  n=blocks[f][2];parts[f]=list(range(start,start+len(n)));names.extend(f+'|'+v for v in n);start+=len(n)
 assert len(names)==len(set(names))
 result={'recipe':recipe,'held_keys':[r['key'] for r in te],'train_groups':sorted({r['key'][0] for r in tr}),'train_recipes':len({r['recipe'] for r in tr}),'y':[r['y'] for r in te],'columns_context':C.shape[1],'pool_columns':{f:len(parts[f]) for f in FAM[:4]},'refused':[],'pred':{},'selected':{},'adaptive':{},'checks':0}
 def check(x):
  assert bool(x);result['checks']+=1
 def fitpred(label,cols,ct=C,ce=D,xx=X,yy=Y,target=y,wt=w):
  train=np.column_stack((ct,xx[:,cols]));test=np.column_stack((ce,yy[:,cols]))
  check(train.shape[1]==test.shape[1]==ct.shape[1]+len(cols))
  chosen=[names[i] for i in cols];check(len(chosen)==len(set(chosen)))
  for name in MODEL:
   p=model(name).fit(train,target,sample_weight=wt).predict(test);check(np.isfinite(p).all())
   result['pred'][f'{label}/{name}']=p.tolist()
  result['selected'][label]=chosen
 fitpred('CONTEXT',[])
 result['pred']['PERSIST']=np.zeros(len(te)).tolist()
 for f in FAM[:4]:fitpred('ALL/'+f,parts[f])
 for seed in SEEDS:
  menus={f:rankmenu(names,seed,192,f) for f in []} # populated only from family-specific coordinates
  for f in FAM[:4]:
   if len(parts[f])<192:result['refused'].append(f'{f}/{seed}/INSUFFICIENT_MENU');continue
   local=[names[i] for i in parts[f]]
   menus[f]=[parts[f][i] for i in rankmenu(local,seed,192,f)]
  if len(menus)==4:
   menus['MIX']=sum((m[:48] for m in menus.values()),[])
  for f,menu in menus.items():
   check(len(menu)==len(set(menu))==192)
   ix=choose(X,names,menu,res,w,max(K))
   for k in K:fitpred(f'CAP192/{seed}/{f}/K{k}',ix[:k])
 # All candidate opportunities, same K=16, context-conditioned greedy selection.
 for f in FAM:
  menu=sum(parts.values(),[]) if f=='MIX' else parts[f]
  if len(menu)>=16:fitpred(f'UNCAPPED/{f}/K16',choose(X,names,menu,res,w,16))
 # Per-decision capacity matched adaptive comparison: same observed context partition.
 threshold=float(np.median([r['ctx']['VB'] for r in tr]));A=np.array([r['ctx']['VB']>threshold for r in tr]);B=np.array([r['ctx']['VB']>threshold for r in te])
 result['adaptive']['threshold']=threshold;result['adaptive']['test_high']=B.tolist()
 branch_ok=all(sum(A==g)>=12 and len({r['recipe'] for r,flag in zip(tr,A) if flag==g})>=4 for g in (False,True))
 result['adaptive']['eligible']=branch_ok
 for f in FAM:
  global_label=f'CAP192/114/{f}/K16'
  if global_label not in result['selected']:continue
  glob=[names.index(n) for n in result['selected'][global_label]]
  if f=='MIX':
   menu=sum(([parts[g][i] for i in rankmenu([names[j] for j in parts[g]],114,192,g)][:48] for g in FAM[:4]),[])
  else: menu=[parts[f][i] for i in rankmenu([names[j] for j in parts[f]],114,192,f)]
  for method in ('ADAPT-COMMON','ADAPT-LOCAL'):
   label=f'{method}/{f}/K16'
   if not branch_ok:
    for name in MODEL:result['pred'][f'{label}/{name}']=result['pred'][f'{global_label}/{name}']
    result['selected'][label]={'fallback':result['selected'][global_label]};continue
   ps={name:np.empty(len(te)) for name in MODEL};chosen={}
   for g in (False,True):
    a=A==g;b=B==g
    col=glob
    # A branch can have train-constant variables; only the local selector uses branch-varying columns.
    if method=='ADAPT-LOCAL':
     avail=[i for i in menu if np.ptp(X[a,i])>0]
     if len(avail)<16:col=glob
     else:col=choose(X[a],names,avail,res[a],weights([r for r,v in zip(tr,a) if v]),16)
    chosen[str(g)]=[names[i] for i in col];check(len(col)==16)
    if not b.any():continue
    xx=np.column_stack((C[a],X[a][:,col]));yy=np.column_stack((D[b],Y[b][:,col]));ww=weights([r for r,v in zip(tr,a) if v])
    for name in MODEL:ps[name][b]=model(name).fit(xx,y[a],sample_weight=ww).predict(yy)
   for name in MODEL:check(np.isfinite(ps[name]).all());result['pred'][f'{label}/{name}']=ps[name].tolist()
   result['selected'][label]=chosen
 # Direct leak witness: selectors never see held y (perturb target in detached copy).
 mutated=[dict(r,y=r['y']+12345.) for r in te]
 check(np.array_equal(encode(tr,mutated,'ctx')[1],D))
 for f,k in zip(FAM[:4],('classic','full','csd','sign')):check(np.array_equal(encode(tr,mutated,k)[1],blocks[f][1]))
 return result
def aggregate(folds):
 labels=sorted(set.intersection(*(set(f['pred']) for f in folds)))
 out={}
 for label in labels:
  bytool=collections.defaultdict(list);byrecipe=[]
  for f in folds:
   err=np.abs(np.array(f['pred'][label])-np.array(f['y']))
   for key,x in zip(f['held_keys'],err):bytool[key[0]].append(float(x))
   byrecipe.append(float(np.mean([np.mean([v for k,v in zip(f['held_keys'],err) if k[0]==tool]) for tool in sorted(set(k[0] for k in f['held_keys']))])))
  out[label]={'mae_tool':float(np.mean([np.mean(v) for v in bytool.values()])),'mae_recipe':float(np.mean(byrecipe)),'recipe_mae':byrecipe,'tools':len(bytool)}
 cap={}
 for f in FAM:
  for k in K:
   for name in MODEL:
    sel=[f'CAP192/{seed}/{f}/K{k}/{name}' for seed in SEEDS]
    if all(s in out for s in sel):cap[f'{f}/K{k}/{name}']={'mean_mae_tool':float(np.mean([out[s]['mae_tool'] for s in sel])),'seed_mae_tool':[out[s]['mae_tool'] for s in sel]}
 selections=collections.Counter()
 for f in folds:
  for lab,names in f['selected'].items():
   if lab.startswith('CAP192/') and lab.endswith('/K16'):
    family=lab.split('/')[2]
    for n in names:selections[(family,n)]+=1
 return {'status':'EXPLORATORY_REUSED_S113','folds':len(folds),'tool_groups':len(set(k[0] for f in folds for k in f['held_keys'])),'pairs':sum(len(f['y']) for f in folds),'checks':sum(f['checks'] for f in folds),'csd_recalculation_assertions':cs.CHECKS,'pool_counts':[f['pool_columns'] for f in folds],'adaptive_eligible_folds':sum(f['adaptive']['eligible'] for f in folds),'refusals':[x for f in folds for x in f['refused']],'scores':out,'matched_budget_summary':cap,'selection_frequencies':[{'family':k[0],'column':k[1],'count':v} for k,v in sorted(selections.items())],'external_validation':False,'software_changed':False}
def main():
 p=argparse.ArgumentParser();p.add_argument('--jobs',type=int,default=6);p.add_argument('--suffix',default='');o=p.parse_args()
 rows=load_rows();q=sorted({r['recipe'] for r in rows});assert len(rows)==115 and len(q)==8
 print('rows',len(rows),'recipes',len(q),'CSD checks',cs.CHECKS,flush=True)
 with ProcessPoolExecutor(max_workers=o.jobs) as ex:
  folds=[]
  for f in ex.map(fold,[(q0,rows) for q0 in q]):
   folds.append(f);print('fold',f['recipe'],'checks',f['checks'],'pools',f['pool_columns'],flush=True)
 r=aggregate(folds);dump('folds'+o.suffix+'.json.gz',folds);dump('results'+o.suffix+'.json',r)
 print(json.dumps({k:r[k] for k in ['folds','tool_groups','pairs','checks','adaptive_eligible_folds','refusals','matched_budget_summary']},indent=2),flush=True)
if __name__=='__main__':main()
