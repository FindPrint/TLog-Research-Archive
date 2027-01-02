"""Frozen gate and 29 directional comparison, no averaging of anchors."""
import argparse,collections,json,math
from pathlib import Path
import numpy as np
from measure import dump
AVAILABLE={'AVAILABLE_POINT','AVAILABLE_ZERO','AVAILABLE_CATEGORY'}
def numeric(x):return type(x) in (int,float) and math.isfinite(x)
def sign(a,b):
 if a['status'] not in AVAILABLE or b['status'] not in AVAILABLE:return 'UNAVAILABLE'
 x,y=a['value'],b['value']
 if numeric(x) and numeric(y):
  floor=32*max(abs(np.spacing(x)),abs(np.spacing(y)));d=y-x
  return 'UP' if d>floor else 'DOWN' if d<-floor else 'UNRESOLVED'
 if type(x)==str and type(y)==str:return 'SAME_CATEGORY' if x==y else 'CATEGORY_CHANGED'
 return 'INCOMPARABLE'
def val(record,path,field):
 f=record[path][field]
 return f.get('dimension_95') if field=='PCA95' and path.startswith('F3') else f.get('value')
def stats(rows,kind,path,field,n):
 vals=[val(r['clouds'][str(n)][kind],path,field) for r in rows]
 err=[abs(v-r['D']) for r,v in zip(rows,vals) if numeric(v)]
 return {'available':len(err),'total':len(rows),'MAE_to_declared_latent_D':float(np.mean(err)) if err else None,'values_above_ambient10':sum(v>10 for v in vals if numeric(v))}
def gate(rows,kind,before,after,field):
 rows=[r for r in rows if kind!='noise' or r['D']<10]
 x=[val(r['clouds']['192'][kind],before,field) for r in rows];y=[val(r['clouds']['192'][kind],after,field) for r in rows]
 d=np.array([abs(a-r['D'])-abs(b-r['D']) for r,a,b in zip(rows,x,y) if numeric(a) and numeric(b)])
 coverage0=sum(numeric(a) for a in x);coverage1=sum(numeric(b) for b in y)
 if not len(d):return {'status':'NO_COMMON_SUPPORT','passes':False}
 rng=np.random.default_rng(1350208);draw=d[rng.integers(len(d),size=(4000,len(d)))].mean(1)
 ci=np.quantile(draw,[.05/8,1-.05/8])
 return {'gain':float(d.mean()),'bounds':ci.tolist(),'paired_groups':len(d),'available_before':coverage0,'available_after':coverage1,'passes':bool(ci[0]>0 and coverage1>=coverage0)}
def main():
 p=argparse.ArgumentParser();p.add_argument('measurements',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
 rows=json.loads(a.measurements.read_text());allstats={};counts=collections.Counter();signed=collections.Counter();match=collections.Counter();metrics=collections.Counter()
 gates={}
 for sp in ('DEV','CAL','HELD','TRANSFER'):
  rr=[r for r in rows if r['split']==sp];allstats[sp]={}
  for n in (96,192):
   allstats[sp][str(n)]={}
   for kind,paths in [('clean',('native_raw','native_std','F3_raw','F3_Theiler2','F3_Theiler6')),('gain',('native_raw','native_std','F3_raw','native_inverse','F3_inverse')),('quant',('native_raw','native_std','F3_raw','native_inverse','F3_inverse')),('noise',('native_raw','native_std','F3_raw','native_filtered','F3_filtered','F3_hidden'))]:
    allstats[sp][str(n)][kind]={path:{f:stats(rr,kind,path,f,n) for f in ('TwoNN','LevinaBickel','PCA95')} for path in paths}
    for r in rr:
     c=r['clouds'][str(n)][kind];m=c['geometry'];metrics[sp,str(n),kind,'rank_numeric_matches']+=int(m['rank_numeric']==r['D'])
     metrics[sp,str(n),kind,'rank_lower_matches']+=int(m['rank_lower']==r['D'])
     metrics[sp,str(n),kind,'rank_lower_false_excludes']+=int(m['rank_lower']>r['D'])
     if kind=='noise':metrics[sp,str(n),kind,'hidden_rank_false_excludes']+=int(c['hidden_geometry']['rank_lower']>r['D'])
    # Explicit comparison same metric, but native and F3 formulas differ.
    for f in ('TwoNN','LevinaBickel'):
     pairs=[(val(r['clouds'][str(n)][kind],'native_std',f),val(r['clouds'][str(n)][kind],'F3_raw',f)) for r in rr]
     finite=[abs(a-b) for a,b in pairs if numeric(a) and numeric(b)]
     allstats[sp][str(n)][kind]['same_metric_difference_'+f]={'comparable':len(finite),'mean_abs_difference':float(np.mean(finite)) if finite else None}
  for r in rr:
   for n,views in r['series'].items():
    for view,b in views.items():
     for f,x in b['native']['fields'].items():
      y=b['f3']['fields'][f];sx=x['status'] in AVAILABLE;sy=y['status'] in AVAILABLE
      cls=x['h8_class'];key=(sp,n,view,cls,f)
      counts[key+('BOTH_AVAILABLE' if sx and sy else 'NATIVE_ONLY' if sx else 'F3_ONLY' if sy else 'NEITHER',)]+=1
      if sx and sy and numeric(x['value']) and numeric(y['value']):
       counts[key+('NUMERIC_EQUAL_32ULP' if sign(x,y)=='UNRESOLVED' else 'NUMERIC_DIFFERENT',)]+=1
      elif sx and sy and type(x['value'])==str and type(y['value'])==str:
       counts[key+('CATEGORY_EQUAL' if x['value']==y['value'] else 'CATEGORY_DIFFERENT',)]+=1
     for f,c in b['native']['alignment'].items():
      d=b['f3']['alignment'][f]
      tup=lambda v:(v['constructed_m'],v['tau_effective'],v['theiler_effective_original_slots'])
      a0,b0=tup(c),tup(d)
      st='MATCH_ALL_KNOWN' if all(type(x) is int for x in a0+b0) and a0==b0 else 'DIFFERENT' if all(type(x) is int for x in a0+b0) else 'INCOMPLETE_OR_DIFFERENT_ESTIMAND'
      match[sp,n,view,f,st]+=1
      if all(type(x) is int for x in a0[:2]+b0[:2]) and a0[:2]==b0[:2]:match[sp,n,view,f,'M_TAU_MATCH']+=1
      for backend,field in [('native',c),('f3',d)]:
       e=field.get('embedding_dimension_check') or {}
       if e.get('numerical_bound_conflict') is True:match[sp,n,view,f,backend+'_OVERSHOOT']+=1
    for view in ('QUANT','PERM'):
     for f,x in views['RAW']['native']['fields'].items():
      cls=x['h8_class'];l=sign(x,views[view]['native']['fields'][f]);r0=sign(views['RAW']['f3']['fields'][f],views[view]['f3']['fields'][f])
      signed[sp,n,view,cls,f,l,r0]+=1
 held=[r for r in rows if r['split']=='HELD']
 for kind,b,a0 in [('gain','native_raw','native_inverse'),('noise','F3_raw','F3_filtered')]:
  for field in ('TwoNN','LevinaBickel'):gates[kind+'_'+field]=gate(held,kind,b,a0,field)
 out={'all_stats':allstats,'gates':gates,'field_comparison':{'|'.join(k):v for k,v in counts.items()},'signed':{'|'.join(k):v for k,v in signed.items()},'alignment':{'|'.join(k):v for k,v in match.items()},'rank_qualification':{'|'.join(k):v for k,v in metrics.items()},'scope':'synthetic geometry target D only for explicit cloud; series profiles descriptive; no physical equality'}
 dump(a.output,out)
if __name__=='__main__':main()
