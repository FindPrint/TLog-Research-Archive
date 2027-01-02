"""Independent chronological support, threshold/monitor, matched null and AR checks."""
import argparse,collections,json
from pathlib import Path
import numpy as np,measure
def main():
 p=argparse.ArgumentParser()
 for k in ('core','raw','measurements','results','diagnostic','ar','out'):p.add_argument(k,type=Path)
 a=p.parse_args();z=np.load(a.raw,allow_pickle=False);rows=json.loads(a.measurements.read_text());res=json.loads(a.results.read_text());di=json.loads(a.diagnostic.read_text());ar=json.loads(a.ar.read_text());c=collections.Counter()
 def ck(k,ok):assert bool(ok),k;c[k]+=1
 ck('core_hash',measure.sha(a.core)==measure.CORE_SHA);ck('shape',len(rows)==768 and len(set(z['group']))==96 and len(z['group'])==192);measure.init(str(a.core),str(a.raw))
 actual_sum=0
 for i,row in enumerate(rows):
  rec=row['record'];t=row['time'];ck('metadata',i==rec*4+(t-127)//32 and all(row[k]==z[k][rec] for k in ('group','split','label','family','rep','level','context','resolution')))
  ck('nonfuture_time',t in (127,159,191,223) and t<224)
  ck('qualification',row['qualified']==any(v['status']!='REFUSED_PREFLIGHT' for v in row['views'].values()))
  for n,view in row['views'].items():
   m=int(n);x=z['observed'][rec,t-m+1:t+1];ck('right_aligned',len(x)==m and t-m+1>=0 and t<=223)
   ck('29_fields',len(view['fields'])==29)
   for f,q in view['fields'].items():ck('typed_slot',set(q)=={'value','status','unit','class'})
   if not np.isfinite(x).all():
    ck('no_compaction',view['status']=='REFUSED_PREFLIGHT' and all(q['value'] is None and q['status']=='REFUSED_PREFLIGHT' for q in view['fields'].values()))
    ck('direct_missing',all(q is None for q in view['direct'].values()))
   else:ck('direct_sd',np.isclose(view['direct']['sd']**2,np.var(x)))
   if i%48==0:
    b=measure.CORE.s57_qualified_battery(x,backend='f3',order='ordered_time',dt=1.,resolution=row['resolution'] or None,clock_provenance='synthetic declared dt=1; not physical sensor clock')
    for f,q in b['fields'].items():ck('actual_F3_fields',measure.clean(q['value'])==view['fields'][f]['value'] and q['status']==view['fields'][f]['status'])
 # Independently reconstruct exact cache keys and all paired worlds.
 for g in range(96):
  a0,b0=np.where(z['group']==g)[0]
  ck('group_pair',z['label'][a0]==0 and z['label'][b0]==1 and np.array_equal(z['innovation'][a0],z['innovation'][b0]) and np.array_equal(z['driver'][a0],z['driver'][b0]) and np.array_equal(z['true'][a0,:96],z['true'][b0,:96]))
  cache={}
  for rec in (a0,b0):
   for row in rows[rec*4:rec*4+4]:
    t=row['time']
    for n,v in row['views'].items():
     xx=z['observed'][rec,t-int(n)+1:t+1];key=(xx.tobytes(),row['resolution'])
     if key in cache:ck('exact_duplicates',cache[key]==v)
     else:cache[key]=v
  actual_sum+=len(cache)
  if z['context'][a0]=='hidden_frame':
   ck('hidden_frame_alias',np.array_equal(z['observed'][a0],z['observed'][b0]) and all(x['views']==y['views'] for x,y in zip(rows[a0*4:a0*4+4],rows[b0*4:b0*4+4])))
 ck('cache_count',actual_sum==2217)
 # Derive null maxima directly, different implementation from feature builder.
 maxima={}
 for row,prev in zip(rows[1:],rows[:-1]):
  if row['record']!=prev['record'] or row['split']!='DEV' or row['label']!=0:continue
  for n,v in row['views'].items():
   for f,q in v['fields'].items():
    p=prev['views'][n]['fields'][f];x,y=p['value'],q['value']
    if p['status'] not in measure.AVAILABLE or q['status'] not in measure.AVAILABLE:continue
    if not all(isinstance(k,(int,float)) and not isinstance(k,bool) for k in (x,y)):continue
    key=n+'|'+f;maxima[key]=max(maxima.get(key,0),abs(y-x))
 ck('DEV_only_null_thresholds',maxima==res['cascade_thresholds_DEV']==di['thresholds_DEV'])
 for s in ('CAL','HELD','TRANSFER'):
  rr=[r for r in rows if r['split']==s];ck('group_balance',len(rr)==192 and len(set(r['group'] for r in rr))==24)
 rs={s:[r for r in rows if r['split']==s] for s in ('CAL','HELD','TRANSFER')}
 for mode,r in res['models'].items():
  for typ,v in r.items():
   cal=np.array(v['probabilities_CAL']);yn=np.array([q['label']==0 and q['qualified'] for q in rs['CAL']]);ids=np.array([q['group'] for q in rs['CAL']]);q=cal[yn];g=ids[yn]
   candidates=np.r_[-1.,np.unique(q)];th=next(float(t) for t in candidates if np.sum(q>t)<=4 and len(set(g[q>t]))<=4)
   ck('CAL_threshold',th==v['threshold_CAL'])
   for s,rr in rs.items():
    p0=np.array(v['probabilities_'+s]);g=np.array([q['group'] for q in rr]);y=np.array([q['label'] for q in rr]);t=np.array([q['time'] for q in rr]);qual=np.array([q['qualified'] for q in rr]);al=qual&(p0>th);fa=al&(y==0);ok=v[s]
    ck('alarms',al.tolist()==ok['alarms'] and int(fa.sum())==ok['false_alarms'] and ok['null_decisions']==96 and ok['qualified']==sum(qual))
    ck('Brier',np.isclose(np.mean(2*(p0[qual]-y[qual])**2),ok['Brier_qualified']))
    for gd in ok['groups_detail']:
     k=gd['group'];m=(g==k)&al&(y==1);lead=224-min(t[m]) if np.any(m) else 0
     ck('lead',int(lead)==gd['lead'] and bool(lead)==gd['detected'] and gd['false_alarms']==sum(fa[g==k]))
     if rr[np.flatnonzero(g==k)[0]]['context']=='hidden_frame':
      ix=np.where(g==k)[0];ck('alias_predictions',np.array_equal(p0[ix[:4]],p0[ix[4:]]) and np.array_equal(al[ix[:4]],al[ix[4:]]))
    ck('counts',sum(q['detected'] for q in ok['groups_detail'])==ok['detected_groups'] and ok['missed_groups']+ok['detected_groups']==24)
 for nm,o in res['gates'].items():
  aa,bb=nm.split('->')
  for m in ('LR','ET'):
   before=res['models'][aa][m]['HELD']['groups_detail'];after=res['models'][bb][m]['HELD']['groups_detail']
   for metric,name,scale in (('detected','detection_gain',1),('false_alarms','false_rate_difference',4)):
    pp=[np.array([(int(y[metric])-int(x[metric]))/scale for x,y in zip(before,after) if x['family']==f]) for f in range(6)];rng=np.random.default_rng(1280208);draw=np.mean([v[rng.integers(len(v),size=(2000,len(v)))].mean(axis=1) for v in pp],axis=0);ci=np.quantile(draw,[.05/32,1-.05/32]);v=o[m][name]
    ck('group_bootstrap',np.isclose(np.mean(np.concatenate(pp)),v['gain']) and np.allclose(ci,v['bounds']))
   ck('gate_condition',o[m]['passes']==(o[m]['detection_gain']['bounds'][0]>0 and o[m]['false_rate_difference']['bounds'][1]<=.02))
  ck('joint_gate',o['joint']==(o['LR']['passes'] and o['ET']['passes']))
 # Independent stationary AR re-evaluation of exact formula and empirical draws.
 rng=np.random.default_rng(1280278)
 for r in ar['rows']:
  q=r['q'];f=r['phi'];n=r['n'];x=np.empty(n);x[0]=rng.normal(0,np.sqrt(q/(1-f*f)));e=rng.normal(0,np.sqrt(q),n)
  for j in range(1,n):x[j]=f*x[j-1]+e[j]
  vk=np.var(x);vd=np.var(np.diff(x))
  ck('AR_empirical',np.isclose(vk,r['empirical_variance']) and np.isclose(vd,r['empirical_increment_variance']))
  ck('AR_formula',np.isclose(r['theory_variance'],q/(1-f*f)) and np.isclose(r['theory_increment_variance'],2*q/(1+f)) and np.isclose(r['theory_ratio'],2*(1-f)))
  ck('AR_F3_fields',len(r['F3_last128'])==29)
 measure.dump(a.out,{'all_passed':True,'total':sum(c.values()),'checks':dict(c),'scope':'independent right-aligned support, selected F3, whole-world alarm calculations, CAL thresholds, group gates, AR formula/data'})
if __name__=='__main__':main()
