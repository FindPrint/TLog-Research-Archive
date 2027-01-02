"""Independent timing, scores, F3 field ledger and synthetic pairing review."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import product
from fractions import Fraction
import numpy as np,json,math,argparse,hashlib
def main(raw,src,out):
 z=np.load(raw,allow_pickle=False);rows=json.loads((src/'measurements.json').read_text());d=json.loads((src/'results.json').read_text());s=json.loads((src/'measurement_summary.json').read_text())
 checks=0
 def ck(v):
  nonlocal checks
  assert bool(v);checks+=1
 def near(a,b):return math.isclose(a,b,abs_tol=2e-13,rel_tol=2e-13)
 group=defaultdict(list);split=defaultdict(set);status=Counter();nfields=0
 for r in rows:
  i=r['record'];group[r['group']].append(r);split[r['split']].add(r['group'])
  for k in ['group','split','kind','label','family','level','context']:ck(r[k]==z[k][i])
  ck(len(r['passive'])==12);ck(len(r['probe'])==3)
  for k,v in r['passive'].items():
   c,n=map(int,k.split('/'));x=z['passive'][i,c-n:c];ck(len(x)==n and c<=192)
   if np.isfinite(x).all():
    ck(near(v['direct']['variance'],np.var(x)));ck(near(v['direct']['mean'],np.mean(x)))
   else:ck(all(t is None for t in v['direct'].values()))
   ck(len(v['fields'])==29);nfields+=29
   for f in v['fields'].values():status[f['status']]+=1
  for j,p in enumerate((32,64,96)):
   x=z['response'][i,j];u=z['probe'][i,j];base=z['passive'][i,p-16:p+32]
   ck(np.array_equal(u-base,x,equal_nan=True))
   v=r['probe'][str(p+32)];ck(len(v['fields'])==29);nfields+=29
   for f in v['fields'].values():status[f['status']]+=1
   rec=v['recovery']
   if not np.isfinite(x).all():ck(rec['time'] is None);continue
   a=abs(x[16]);ck(near(a,rec['initial']));ck(near(np.std(x[:16]),rec['pre_noise']))
   if a<=r['resolution'] or a<=32*np.spacing(max(abs(x))):ck(rec['time'] is None);continue
   q=next((j for j,val in enumerate(x[17:],1) if abs(val)<=a/math.e),None)
   ck(rec['time']==q);ck(rec['censored']==int(q is None))
   ck(near(rec['integral'],sum(abs(x[16:])/a)))
 ck(nfields==49590);ck(dict(status)==s['field_status'])
 for a,b in product(split,repeat=2):
  if a!=b:ck(not split[a]&split[b])
 for k,v in group.items():
  ck(len(v)==2);ck({x['label'] for x in v}=={0,1});i,j=[x['record'] for x in v]
  for key in ['innovation','probe_innov','pulse_signs']:ck(np.array_equal(z[key][i],z[key][j]))
  if v[0]['kind']=='alias' or v[0]['context']=='hidden_frame':
   ck(np.array_equal(z['passive'][i,:128],z['passive'][j,:128],equal_nan=True));ck(np.array_equal(z['response'][i],z['response'][j],equal_nan=True))
 ck(len(group)==57)
 principal={k:[r for r in rows if r['kind']=='principal' and r['split']==k] for k in ['DEV','CAL','HELD','TRANSFER']}
 ck([len(v)//2 for v in principal.values()]==[15,9,18,12])
 y={k:[r['label'] for r in v] for k,v in principal.items()};y['ALIAS']=[r['label'] for r in rows if r['kind']=='alias']
 def loss(a,p):return sum((v-(i==a))**2 for i,v in enumerate(p))
 for mode,vals in d['results'].items():
  c=int(mode.split(':')[0])
  for m,v in vals.items():
   P=d['probabilities'][mode][m];p=P['CAL'];tlist=[]
   for t in [0,.5,.6,.7,.8,.9]:
    ac=[a==max(range(2),key=b.__getitem__) for a,b in zip(y['CAL'],p) if max(b)>=t]
    if ac and Fraction(sum(not x for x in ac),len(ac))<=Fraction(1,5):tlist.append((-len(ac),t))
   t=min(tlist)[1] if tlist else None;ck(t==v['threshold_CAL'])
   for sp in ['CAL','HELD','TRANSFER','ALIAS']:
    p=P[sp];q=v[sp];ck(len(p)==len(y[sp]));ck(near(q['brier'],sum(loss(a,b) for a,b in zip(y[sp],p))/len(p)))
    ac=[(a,max(range(2),key=b.__getitem__)) for a,b in zip(y[sp],p) if t is not None and max(b)>=t]
    ck(q['accepted']==len(ac));ck(q['errors_accepted']==sum(a!=b for a,b in ac));ck(q['false_null']==sum(a==0 and b==1 for a,b in ac))
   if c<=128:
    for i in range(0,6,2):ck(P['ALIAS'][i]==P['ALIAS'][i+1])
 # Paired bootstrap from archived predictions, separate implementation.
 for name,ma,mb in [('G1','CSD','BASE'),('G2','BASE','F3'),('G3','BASE','PROBE'),('G4','PROBE','PROBE29')]:
  for m in ['LR','ET']:
   p=d['probabilities']['128:'+ma][m]['HELD'];q=d['probabilities']['128:'+mb][m]['HELD'];gp=defaultdict(list);delta=[]
   for r,a,b in zip(principal['HELD'],p,q):
    x=loss(r['label'],a)-loss(r['label'],b);gp[r['family'],r['group']].append(x);delta.append(x)
   rng=np.random.default_rng(1280208);bb=[]
   for f in range(3):
    x=np.array([sum(gp[k])/2 for k in sorted(gp) if k[0]==f]);bb.append(x[rng.integers(0,6,(2000,6))].mean(1))
   ci=np.quantile(np.mean(bb,axis=0),[.05/16,1-.05/16]);v=d['gates'][name][m]
   ck(near(sum(delta)/len(delta),v['gain']));ck(all(near(a,b) for a,b in zip(ci,v['ci'])));ck(v['pass_gate']==(ci[0]>0))
  ck(d['gates'][name]['joint']==all(d['gates'][name][m]['pass_gate'] for m in ['LR','ET']))
 for m in ['LR','ET']:ck(near(1-d['results']['128:PROBE_EQ'][m]['HELD']['brier']/d['results']['64:PROBE_EQ'][m]['HELD']['brier'],d['gates']['G5'][m]))
 # Independent first-excursion reconstruction; no missing field transformed to zero.
 avail={'AVAILABLE_POINT','AVAILABLE_ZERO','AVAILABLE_CATEGORY'}
 def changes(r):
   m={}
   for n in [48,80,128]:
    cc=[c for c in [64,96,128,144,192] if c>=n]
    for a,b in zip(cc,cc[1:]):
      p=r['passive'][f'{a}/{n}']['fields'];q=r['passive'][f'{b}/{n}']['fields']
      for f in p:
       x,t=p[f],q[f]
       if all(v['status'] in avail and type(v['value']) in (int,float) for v in [x,t]):m[n,a,b,f]=t['value']-x['value']
   return m
 th=defaultdict(list)
 for r in principal['DEV']:
  if r['label']==0:
   for k,v in changes(r).items():th[r['family'],*k].append(abs(v))
 ck(len(th)==len(d['thresholds']))
 for k,v in th.items():ck(max(v)==d['thresholds']['/'.join(map(str,k))])
 first={r['record']:r for r in d['signed']}
 for sp in ['CAL','HELD','TRANSFER']:
  for r in principal[sp]:
   ch=changes(r)
   for key,v in first[r['record']]['first'].items():
    n,f=key.split('/');n=int(n);cross=[(b,z) for (nn,a,b,ff),z in ch.items() if nn==n and ff==f and (r['family'],nn,a,b,ff) in th and abs(z)>max(th[r['family'],nn,a,b,ff])]
    if cross:
      c,z0=min(cross);ck(v['cut']==c);ck(v['sign']==(1 if z0>0 else -1));ck(v['delta']==z0)
    else:ck(v is None)
 out.write_text(json.dumps(dict(assertions=checks,worlds=len(rows),fields=nfields,groups=57,scope='independent synthetic arithmetic, timing, group fit isolation evidence; no model or F3 refit'),sort_keys=True,indent=2)+'\n')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('raw',type=Path);p.add_argument('src',type=Path);p.add_argument('out',type=Path);a=p.parse_args();main(a.raw,a.src,a.out)
