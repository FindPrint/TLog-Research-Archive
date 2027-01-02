"""Independent arithmetic, grouping, likelihood and prediction audit."""
import argparse,collections,hashlib,json,math
from pathlib import Path
import numpy as np
from scipy.linalg import toeplitz
from scipy.special import logsumexp,gammainc,gammaln
from functools import lru_cache
from generate import SCALES,DIMS,TRAIN_A,build
from measure import CORE_SHA

def main():
 p=argparse.ArgumentParser();p.add_argument('core',type=Path);p.add_argument('raw',type=Path);p.add_argument('measurements',type=Path);p.add_argument('models',type=Path);p.add_argument('audit',type=Path);p.add_argument('aggregate',type=Path);a=p.parse_args()
 count=0
 def ck(v):
  nonlocal count
  assert v;count+=1
 ck(hashlib.sha256(a.core.read_bytes()).hexdigest()==CORE_SHA)
 z=np.load(a.raw,allow_pickle=False);fresh=build()
 for k in z.files:ck(np.array_equal(z[k],fresh[k],equal_nan=True) if np.issubdtype(z[k].dtype,np.number) else np.array_equal(z[k],fresh[k]))
 rows=json.loads(a.measurements.read_text());m=json.loads(a.models.read_text())
 ck(len(rows)==242);ck(len(set(z['group']))==226)
 ids={s:set(z['group'][z['split']==s]) for s in ('DEV','CAL','HELD','TRANSFER','ALIAS','NULL')}
 for s,g in ids.items():
  ck(len(g)==({'DEV':56,'CAL':56,'HELD':56,'TRANSFER':42,'ALIAS':8,'NULL':8}[s]))
  ck(all(not(g&t) for x,t in ids.items() if x!=s))
 ck(set(z['a'][z['split']=='DEV']).isdisjoint(set(z['a'][z['split']=='TRANSFER'])))
 status=collections.Counter();calls=0;aliasrows=[]
 per_group={}
 for g in sorted(set(z['group'])):
  ii=np.where(z['group']==g)[0];per_group[int(g)]=ii.tolist();ck(len(ii)==(2 if z['split'][ii[0]] in ('ALIAS','NULL') else 1))
  cache=set()
  if z['split'][ii[0]]=='ALIAS':
   ck(np.array_equal(z['observed'][ii[0]],z['observed'][ii[1]]));ck(z['D'][ii[0]]!=z['D'][ii[1]])
   if z['alias'][ii[0]]=='spectral_alias':
    ck(z['ratio'][ii[0]]==z['ratio'][ii[1]]);ck(z['label'][ii[0]]==z['label'][ii[1]]);ck(z['a'][ii[0]]!=z['a'][ii[1]])
   else:ck(z['label'][ii[0]]!=z['label'][ii[1]])
   aliasrows.append(ii.tolist())
  for i in ii:
   r=rows[i];ck(r['record']==i);ck(r['group']==g)
   ck(r['label']==int(np.sign(z['D'][i]-2*z['a'][i]))+1)
   for n in SCALES:
    b=r['views'][str(n)];x=z['observed'][i,:n];ck(len(x)==n);ck(len(b['fields'])==29)
    cache.add((x.tobytes(),float(z['resolution'][i]) or None,float(z['dt'][i])))
    ck(abs(b['direct']['sd']-np.std(x))<1e-14)
    den=x@x/len(x)
    ck(abs(b['direct']['acf_zero_mean_1']-(x[:-1]@x[1:]/(len(x)-1)/den))<1e-14)
    for f,v in b['fields'].items():
     ck(set(v)=={'status','value','unit','class'});status[v['status']]+=1
     if v['status'] in ('AVAILABLE_POINT','AVAILABLE_ZERO'):ck(type(v['value']) in (float,int) and math.isfinite(v['value']))
    f=b['fields']
    for x1,x2,fn in [('Hurst','DFA_Dim',lambda a:2-a),('SpectralDimensionBruteInfo','SpectralBeta',lambda a:(5-a)/2)]:
     if all(type(f[k]['value']) in (int,float) for k in (x1,x2)):ck(abs(f[x1]['value']-fn(f[x2]['value']))<1e-10)
  calls+=len(cache)
 ck(calls==702)
 # Learned predictions, group-separated Brier and gates.
 y=np.array([r['label'] for r in rows]);s=np.array([r['split'] for r in rows]);qual=np.array([r['qualified'] for r in rows]);brief={}
 for mode,types in {**m['models'],'PHYS':{'analytic':m['physics']}}.items():
  brief[mode]={}
  for typ,data in types.items():
   brief[mode][typ]={}
   for sp in ('CAL','HELD','TRANSFER','ALIAS','NULL'):
    idx=np.where(s==sp)[0];p=np.array(data[sp]['probabilities']);q=qual[idx]
    ck(p.shape==(len(idx),3));ck(np.all(p>=0));ck(np.max(abs(p.sum(axis=1)-1))<1e-12)
    yt=y[idx][q];pt=p[q];loss=np.mean((pt-np.eye(3)[yt])**2,axis=1)
    ck(abs(np.mean(loss)-data[sp]['Brier'])<1e-15)
    cm=np.zeros((3,3),int)
    np.add.at(cm,(yt,np.argmax(pt,axis=1)),1);ck(cm.tolist()==data[sp]['confusion'])
    for k in range(3):
     if (yt==k).any():ck(abs(data[sp]['class_Brier'][k]-np.mean(loss[yt==k]))<1e-15)
     else:ck(data[sp]['class_Brier'][k] is None)
    if sp=='ALIAS':
     d={i:j for j,i in enumerate(idx)}
     for i,j in aliasrows:ck(np.array_equal(p[d[i]],p[d[j]]))
    brief[mode][typ][sp]={k:v for k,v in data[sp].items() if k!='probabilities'}
 held=np.where(s=='HELD')[0];yh=y[held];qh=qual[held]
 for pair,gate in m['gates'].items():
  before,after=pair.split('->')
  for t in ('LR','ET'):
   b,a0=[np.mean((np.array(m['models'][mode][t]['HELD']['probabilities'])-np.eye(3)[yh])**2,axis=1) for mode in (before,after)]
   d=(b-a0)[qh];rng=np.random.default_rng(1320208);draw=d[rng.integers(len(d),size=(4000,len(d)))].mean(axis=1)
   ci=np.quantile(draw,[.05/12,1-.05/12]);ck(np.array_equal(ci,gate[t]['bounds']));ck(abs(d.mean()-gate[t]['gain'])<1e-15);ck(gate[t]['passes']==(ci[0]>0))
  ck(gate['joint']==(gate['LR']['passes'] and gate['ET']['passes']))
 for t in ('LR','ET'):
  ck(m['chosen_CAL'][t]==min((mode for mode in brief if mode.startswith(('IND_','FAM_'))),key=lambda mode:(brief[mode][t]['CAL']['Brier'],mode)))
 # Independent likelihood: precision matrices and log determinants, not triangular solve.
 ratios={c:sorted(set(D/a for D in DIMS for a in TRAIN_A if int(np.sign(D-2*a))+1==c)) for c in range(3)}
 @lru_cache(None)
 def inv(r,dt):
  t=np.arange(128)*dt;v=np.ones(128);v[1:]=np.exp(gammaln(r+1)-r*np.log(t[1:]))*gammainc(r,t[1:])
  A=toeplitz(v);sg,ld=np.linalg.slogdet(A);ck(sg>0)
  return np.linalg.inv(A),ld
 for sp in ('CAL','HELD','TRANSFER','ALIAS','NULL'):
  idx=np.where(s==sp)[0];probs=m['physics'][sp]['probabilities']
  for i,pp in zip(idx,probs):
   x=z['observed'][i];dt=float(z['dt'][i]);ll=[]
   for c in range(3):
    ls=[]
    for r in ratios[c]:
     C,ld=inv(r,dt);ls.append(-.5*(x@C@x+ld))
    ll.append(logsumexp(ls)-math.log(len(ls)))
   ck(np.max(abs(np.exp(ll-logsumexp(ll))-pp))<1e-9)
 # Separate per-field and cross-family signs, including independent marginal null pairs.
 def val(row,n,f):
  v=row['views'][str(n)]['fields'][f]
  return v['value'] if v['status'] in ('AVAILABLE_POINT','AVAILABLE_ZERO','AVAILABLE_CATEGORY') else None
 def sign(a,b):
  if type(a) in (float,int) and type(b) in (float,int):
   floor=32*max(abs(np.spacing(a)),abs(np.spacing(b)));d=b-a
   return 'UP' if d>floor else 'DOWN' if d<-floor else 'UNRESOLVED'
  if type(a)==str and type(b)==str:return 'SAME_CATEGORY' if a==b else 'CATEGORY_CHANGED'
  return 'UNAVAILABLE'
 names=list(rows[0]['views']['48']['fields']);atlas=collections.Counter();opp=collections.Counter()
 for i,row in enumerate(rows):
  for n1,n2 in zip(SCALES,SCALES[1:]):
   signs=[sign(val(row,n1,f),val(row,n2,f)) for f in names]
   for f,x in zip(names,signs):
    atlas[row['split'],str(row['label']),row['context'],str(n1)+'->'+str(n2),f,x]+=1
   for j,f in enumerate(names):
    for k,ff in enumerate(names[j+1:],j+1):
     if {signs[j],signs[k]}=={'UP','DOWN'}:opp[row['split'],str(row['label']),str(n1)+'->'+str(n2),f,ff]+=1
 for g in ids['NULL']:
  i,j=per_group[g]
  for n in SCALES:
   for f in names:atlas['NULL_PAIR','1','independent_same_r2',str(n),f,sign(val(rows[i],n,f),val(rows[j],n,f))]+=1
 out={'all_passed':True,'assertions':count,'groups':226,'records':242,'actual_f3_calls':calls,'slots':sum(status.values()),'field_status':dict(status),'aliases':8,'scope':'synthetic ideal continuum; no physical validation'}
 a.audit.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
 aggregate={'all_modes':brief,'gates':m['gates'],'chosen_CAL':m['chosen_CAL'],'atlas':{'|'.join(k):v for k,v in atlas.items()},'opposites':{'|'.join(k):v for k,v in opp.items()},'scope':'individual and pairwise signed profile diagnostics; no significance claims'}
 a.aggregate.write_text(json.dumps(aggregate,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
if __name__=='__main__':main()
