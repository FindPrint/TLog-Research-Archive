"""Independent synthetic geometry/metrology/score audit; no physical truth inference."""
import argparse,collections,hashlib,json,math
from pathlib import Path
import numpy as np
from generate import SCALES,build
from measure import CORE_SHA,AVAILABLE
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
 ck(len(rows)==160);ck(len(set(z['group']))==40)
 sets={s:set(z['group'][z['split']==s]) for s in ('DEV','CAL','HELD','TRANSFER')}
 for s,g in sets.items():ck(len(g)==10);ck(all(not(g&t) for k,t in sets.items() if k!=s))
 status=collections.Counter();calls=0;pair_idx={};rank_stats=collections.Counter();typed=collections.Counter();spectrum=[];conditional_reference=collections.Counter()
 for gg in sorted(set(z['group'])):
  ii=np.where(z['group']==gg)[0];ck(len(ii)==4);ck(len(set(z['split'][ii]))==1)
  ix={(int(z['high'][i]),int(z['order'][i])):int(i) for i in ii};ck(set(ix)=={(0,0),(0,1),(1,0),(1,1)});pair_idx[int(gg)]=ix
  cache=set()
  for n in SCALES:
   for h in (0,1):
    i,j=ix[h,0],ix[h,1]
    canonical=lambda x:x[np.lexsort(x[:,::-1].T)]
    ck(np.array_equal(canonical(z['observed'][i,:n]),canonical(z['observed'][j,:n])))
    c0=rows[i]['cloud'][str(n)];c1=rows[j]['cloud'][str(n)]
    ck(c0['unordered']==c1['unordered']);ck(c0['covariance']==c1['covariance'])
   # All four observations have same per-column marginals when instrument
   # noise absent. Hidden alignment preserves those marginals too.
   if z['context'][ii[0]] in ('nominal','quantized','hidden_alignment'):
    v=np.sort(z['observed'][ii[0],:n,0])
    for i in ii:
     for k in range(10):ck(np.array_equal(np.sort(z['observed'][i,:n,k]),v))
  for i in ii:
   r=rows[i];ck(r['record']==i and r['group']==gg)
   D=int(z['D'][i]);ck(len(set(z['allocation'][i]))==D)
   for n in SCALES:
    x=z['true'][i,:n];ck(np.linalg.matrix_rank(x-x.mean(0))==D)
    obs=z['observed'][i,:n];c=r['cloud'][str(n)]['unordered'];h=obs-obs.mean(0);sv=np.linalg.svd(h,compute_uv=False)
    ck(np.max(abs(sv-np.array(c['singular_values'])))<1e-11)
    bound=np.sqrt(obs.size)*float(z['eps'][i]);ck(bound==c['resolution_error_bound'])
    lower=int(np.sum(sv>bound+c['numeric_guard']));ck(lower==c['rank_lower_declared'])
    ctx=r['context'];sp=r['split']
    if ctx in ('nominal','quantized','noise_declared'):ck(lower<=D)
    if ctx in ('nominal','quantized','noise_declared'):ck(np.linalg.norm(obs-x,ord=2)<=bound+1e-12)
    rank_stats[sp,ctx,str(n),'lower_equals_D']+=int(lower==D)
    rank_stats[sp,ctx,str(n),'lower_exceeds_D']+=int(lower>D)
    rank_stats[sp,ctx,str(n),'numeric_equals_D']+=int(c['rank_numeric']==D)
    rank_stats[sp,ctx,str(n),'total']+=1
    rank_stats[sp,ctx,str(n),'binary_lower_correct']+=int((lower>=6)==(D>=6))
    for R in range(1,11):
     ck(c['R_status'][str(R)]==('EXCLUDED_BELOW_LOWER_BOUND' if R<lower else 'NOT_EXCLUDED'))
     if R==D:rank_stats[sp,ctx,str(n),'true_R_excluded']+=int(R<lower)
     # Conditional geometry-only sign if an independently declared rank D
     # is supplied. A lower rank bound alone can certify positive excess;
     # it cannot certify zero or negative without an upper bound.
     geom_sign='POSITIVE' if D>R else 'NEGATIVE' if D<R else 'EXACT_ZERO'
     lower_sign='POSITIVE_CONDITIONAL' if lower>R else 'INDETERMINATE_NO_UPPER_BOUND'
     conditional_reference[sp,ctx,str(n),str(R),'oracle_declared_rank_sign',geom_sign]+=1
     conditional_reference[sp,ctx,str(n),str(R),'lower_bound_sign',lower_sign]+=1
     if lower>R:
      conditional_reference[sp,ctx,str(n),str(R),'lower_certificate_true_sign',str(D>R)]+=1
    for f in ('TwoNN','LevinaBickel'):
     x1=c[f].get('value')
     if type(x1) in (int,float) and math.isfinite(x1):spectrum.append({'split':sp,'context':ctx,'n':n,'field':f,'D':D,'value':x1})
    for role,v in r['views'].items():
     b=v[str(n)];x=obs[:,int(role[1:])];cache.add((x.tobytes(),float(z['quant'][i]) or None))
     ck(len(b['fields'])==29)
     ck(abs(b['direct']['sd']-np.std(x))<1e-14)
     for f,q in b['fields'].items():
      status[q['status']]+=1;ck(set(q)=={'value','status','unit','class','quantity_type','m','tau','theiler','embedding_check'})
      if q['status'] in ('AVAILABLE_POINT','AVAILABLE_ZERO'):ck(type(q['value']) in (int,float) and math.isfinite(q['value']))
      if f in ('TwoNN','LevinaBickel'):
       ec=q['embedding_check']
       if q['status'] in ('AVAILABLE_POINT','AVAILABLE_ZERO') and ec is not None and type(q['m']) is int:
        ck(ec['ambient_dimension']==q['m'])
        ck(ec['historical_status_changed']==False);ck(ec['value_clipped']==False)
        typed[sp,f,'m='+str(q['m']),'observed']+=1
        typed[sp,f,'m='+str(q['m']),'overshoot']+=int(q['value']>q['m'])
        for R in range(1,11):typed[sp,f,'R='+str(R),'OUTSIDE_EMBEDDING' if R>q['m'] else 'NOT_EXCLUDED_AMBIENT_ONLY']+=1
       else:
        for R in range(1,11):typed[sp,f,'R='+str(R),'UNQUALIFIED']+=1
      else:
       for R in range(1,11):typed[sp,f,'R='+str(R),'ESTIMAND_NOT_CERTIFIED_COMPARABLE']+=1
     q=b['fields']
     for x1,x2,fn in [('Hurst','DFA_Dim',lambda a:2-a),('SpectralDimensionBruteInfo','SpectralBeta',lambda a:(5-a)/2)]:
      if all(type(q[k]['value']) in (int,float) for k in (x1,x2)):ck(abs(q[x1]['value']-fn(q[x2]['value']))<1e-10)
  calls+=len(cache)
 # Independent predictions, matched group bootstrap and CAL selection.
 yy={'D':z['high'],'ORDER':z['order']};s=z['split'];g=z['group'];Q=np.array([all(any(b['status']!='REFUSED_PREFLIGHT' for b in v.values()) for v in r['views'].values()) for r in rows]);brief={}
 for mode,tasks in m['models'].items():
  brief[mode]={}
  for task,types in tasks.items():
   brief[mode][task]={}
   for typ,data in types.items():
    brief[mode][task][typ]={}
    for sp in ('CAL','HELD','TRANSFER'):
     ix=np.where(s==sp)[0];q=Q[ix];p=np.array(data[sp]['probabilities']);ck(len(p)==len(ix));ck(np.all((p>=0)&(p<=1)))
     yt=yy[task][ix][q];pt=p[q];loss=(pt-yt)**2;ck(abs(np.mean(loss)-data[sp]['Brier'])<1e-14)
     ck(data[sp]['qualified']==q.sum());ck(data[sp]['accuracy']==np.mean((pt>.5)==yt))
     if mode=='MARG':
      local={i:j for j,i in enumerate(ix)}
      for gg in sets[sp]:
       pidx=pair_idx[gg]
       for h in (0,1):ck(p[local[pidx[h,0]]]==p[local[pidx[h,1]]])
       if z['context'][pidx[0,0]] in ('nominal','quantized','hidden_alignment'):
        ck(len(set(p[local[i]] for i in pidx.values()))==1)
     brief[mode][task][typ][sp]={k:v for k,v in data[sp].items() if k!='probabilities'}
 ix=np.where(s=='HELD')[0];q=Q[ix]
 for key,ga in m['gates'].items():
  task,pair=key.split('_',1);modes=pair.split('->')
  for t in ('LR','ET'):
   d=[(np.array(m['models'][mode][task][t]['HELD']['probabilities'])-yy[task][ix])**2 for mode in modes];d=d[0]-d[1]
   v=np.array([d[(g[ix]==gg)&q].mean() for gg in sorted(set(g[ix][q]))]);rng=np.random.default_rng(1340208);boot=v[rng.integers(len(v),size=(4000,len(v)))].mean(1);ci=np.quantile(boot,[.05/24,1-.05/24])
   ck(np.array_equal(ci,ga[t]['bounds']));ck(abs(v.mean()-ga[t]['gain'])<1e-15);ck(ga[t]['passes']==(ci[0]>0))
  ck(ga['joint']==(ga['LR']['passes'] and ga['ET']['passes']))
 for task in yy:
  for t in ('LR','ET'):ck(m['chosen_CAL'][task][t]==min((k for k in brief if k.startswith(('IND_','FAM_'))),key=lambda k:(brief[k][task][t]['CAL']['Brier'],k)))
 # Matched chronological changes of each 29 field with unchanged joint cloud.
 fields=list(rows[0]['views']['x0']['48']['fields']);atlas=collections.Counter()
 def sign(a,b):
  if a['status'] not in AVAILABLE or b['status'] not in AVAILABLE:return 'UNAVAILABLE'
  x,y=a['value'],b['value']
  if type(x) in (int,float) and type(y) in (int,float):
   floor=32*max(abs(np.spacing(x)),abs(np.spacing(y)));return 'UP' if y-x>floor else 'DOWN' if y-x<-floor else 'UNRESOLVED'
  if type(x)==str and type(y)==str:return 'SAME_CATEGORY' if x==y else 'CATEGORY_CHANGED'
  return 'UNAVAILABLE'
 for sp,groups in sets.items():
  for gg in groups:
   pidx=pair_idx[gg]
   for h in (0,1):
    i,j=pidx[h,0],pidx[h,1]
    for ro in rows[i]['views']:
     for n in SCALES:
      a0,b=rows[i]['views'][ro][str(n)]['fields'],rows[j]['views'][ro][str(n)]['fields']
      for f in fields:atlas[sp,rows[i]['context'],str(n),f,sign(a0[f],b[f])]+=1
 out={'all_passed':True,'assertions':count,'groups':40,'worlds':160,'actual_f3_calls':calls,'slots':sum(status.values()),'field_status':dict(status),'scope':'synthetic structural rank and imposed order, not physical dimension'}
 a.audit.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
 agg={'all_modes':brief,'gates':m['gates'],'chosen_CAL':m['chosen_CAL'],'rank_summary':{'|'.join(k):v for k,v in rank_stats.items()},'conditional_rank_reference_sign_counts':{'|'.join(k):v for k,v in conditional_reference.items()},'typed_reference_counts':{'|'.join(k):v for k,v in typed.items()},'cloud_dimension_diagnostic':spectrum,'chronological_atlas':{'|'.join(k):v for k,v in atlas.items()},'scope':'rank bound conditional on declared error and alignment; typed R comparisons not physical'}
 a.aggregate.write_text(json.dumps(agg,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
if __name__=='__main__':main()
