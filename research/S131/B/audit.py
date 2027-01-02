"""Independent checks and aggregate directional atlas (no HELD model tuning)."""
import argparse, collections, hashlib, json, math
from pathlib import Path
import numpy as np
from generate import TIMES,SCALES,build
from measure import CORE_SHA

def main():
 p=argparse.ArgumentParser();p.add_argument('core',type=Path);p.add_argument('raw',type=Path);p.add_argument('measurements',type=Path);p.add_argument('models',type=Path);p.add_argument('audit',type=Path);p.add_argument('aggregate',type=Path);a=p.parse_args()
 def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
 cnt=0
 def ck(v):
  nonlocal cnt
  assert v;cnt+=1
 ck(digest(a.core)==CORE_SHA)
 z=np.load(a.raw,allow_pickle=False);fresh=build()
 for k in z.files:ck(np.array_equal(z[k],fresh[k],equal_nan=True) if np.issubdtype(z[k].dtype,np.number) else np.array_equal(z[k],fresh[k]))
 rows=json.loads(a.measurements.read_text());models=json.loads(a.models.read_text())
 ck(len(rows)==432);ck(len(set(z['group']))==72)
 ids={s:set(z['group'][z['split']==s]) for s in ('DEV','CAL','HELD','TRANSFER')}
 for s,g in ids.items():ck(len(g)==18);ck(all(not(g&t) for x,t in ids.items() if x!=s))
 # Independent direct support / deterministic dedup accounting.
 counts=collections.Counter();expected_cache=0;records={};aliases=[]
 for g in sorted(set(z['group'])):
  ii=np.where(z['group']==g)[0];ck(len(ii)==2);ck(set(z['label'][ii])=={0,1});ck(len(set(z['split'][ii]))==1)
  cache=set()
  if z['context'][ii[0]]=='hidden_alias':
   ck(np.array_equal(z['observed'][ii[0]],z['observed'][ii[1]],equal_nan=True));aliases.append(int(g))
  for i in ii:
   rr=[r for r in rows if r['record']==i];ck([r['time'] for r in rr]==list(TIMES));records[int(i)]=rr
   for r in rr:
    t=r['time'];ck(t<224);ck(r['dt']==z['dt'][i]);ck(r['label']==z['label'][i])
    qualified=False
    for n in SCALES:
     b=r['views'][str(n)];x=z['observed'][i,t-n+1:t+1]
     ck(len(x)==n and t-n+1>=0)
     cache.add((x.tobytes(),float(z['resolution'][i]) or None,float(z['dt'][i])))
     ck(len(b['fields'])==29)
     if not np.isfinite(x).all():ck(b['status']=='REFUSED_PREFLIGHT')
     else:
      ck(abs(b['direct']['sd']-np.std(x))<1e-12)
      ck(abs(b['direct']['positive_occupancy']-np.mean(x>0))<1e-12)
     qualified |= b['status']!='REFUSED_PREFLIGHT'
     for name,f in b['fields'].items():
      ck(set(f)=={'value','status','unit','class'});counts[f['status']]+=1
      if f['status'] in ('AVAILABLE_POINT','AVAILABLE_ZERO'):ck(type(f['value']) in (int,float) and math.isfinite(f['value']))
     # Algebraic identities under historical F3; not independent response.
     f=b['fields']
     if all(type(f[k]['value']) in (int,float) for k in ('Hurst','DFA_Dim')):
      ck(abs(f['Hurst']['value']-(2-f['DFA_Dim']['value']))<1e-10)
     if all(type(f[k]['value']) in (int,float) for k in ('SpectralDimensionBruteInfo','SpectralBeta')):
      ck(abs(f['SpectralDimensionBruteInfo']['value']-(5-f['SpectralBeta']['value'])/2)<1e-10)
    ck(r['qualified']==qualified)
  expected_cache+=len(cache)
 ck(expected_cache==1044)
 # Independent recomputation of monitoring outputs from archived probabilities.
 qual=np.array([r['qualified'] for r in rows]);ys=np.array([r['label'] for r in rows]);gg=np.array([r['group'] for r in rows]);tt=np.array([r['time'] for r in rows]);sp=np.array([r['split'] for r in rows])
 primary=['CSD','BASE','BASE29','BASE29_SIGNED','CASCADE']; brief={}
 for mode,types in models['models'].items():
  brief[mode]={}
  for typ,d in types.items():
   th=d['threshold_CAL'];brief[mode][typ]={}
   for split in ('CAL','HELD','TRANSFER'):
    i=np.where(sp==split)[0];p=np.array(d['probabilities_'+split]);ck(len(p)==len(i));ck(np.all((p>=0)&(p<=1)))
    alarm=qual[i]&(p>th); ck(alarm.tolist()==d[split]['alarms']);sg=d[split]
    fa=alarm&(ys[i]==0);ck(fa.sum()==sg['false_alarms']);ck(sg['null_decisions']==54)
    ck(sg['qualified']==int(qual[i].sum()))
    if split=='CAL':
     ck(fa.sum()<=3 and len(set(gg[i][fa]))<=3)
     nullmask=(ys[i]==0)&qual[i]
     ps=p[nullmask];gs=gg[i][nullmask]
     expected_threshold=next((float(t) for t in sorted(set([-1.,*ps.tolist()])) if sum(ps>t)<=3 and len(set(gs[ps>t]))<=3),1.)
     ck(th==expected_threshold)
    expected=2*np.mean((p[qual[i]]-ys[i][qual[i]])**2);ck(abs(expected-sg['Brier_qualified'])<1e-15)
    for q in sg['groups_detail']:
     j=(gg[i]==q['group']);j0=j&(ys[i]==0);j1=j&(ys[i]==1);lead=tt[i][j1&alarm]
     ck(q['false_alarms']==sum(alarm&j0));ck(q['detected']==bool(len(lead)));ck(q['lead']==(224-min(lead) if len(lead) else 0))
     if q['group'] in aliases:
      ck(np.array_equal(p[j0],p[j1]));ck(np.array_equal(alarm[j0],alarm[j1]))
    brief[mode][typ][split]={k:sg[k] for k in ('detected_groups','missed_groups','false_alarms','null_decisions','qualified','decisions','lead_median_detected','lead_mean_with_miss_zero','Brier_qualified')}
 # Recompute frozen family-stratified bootstrap gates from group-level outcomes.
 for pair,gate in models['gates'].items():
  before,after=pair.split('->')
  for typ in ('LR','ET'):
   aa={r['group']:r for r in models['models'][before][typ]['HELD']['groups_detail']}
   bb={r['group']:r for r in models['models'][after][typ]['HELD']['groups_detail']}
   for metric,key,den in [('detection_gain','detected',1),('false_rate_difference','false_alarms',3)]:
    rng=np.random.default_rng(1310208);v=[];draws=[]
    for family in range(6):
     vals=np.array([(int(bb[g][key])-int(aa[g][key]))/den for g in sorted(aa) if aa[g]['family']==family])
     ck(len(vals)==3);v.extend(vals)
     draws.append(vals[rng.integers(0,len(vals),size=(2000,len(vals)))].mean(axis=1))
    boots=np.mean(np.array(draws),axis=0);bounds=np.quantile(boots,[.05/32,1-.05/32])
    actual=gate[typ][metric];ck(abs(np.mean(v)-actual['gain'])<1e-15);ck(np.array_equal(bounds,actual['bounds']))
   ck(gate[typ]['passes']==(gate[typ]['detection_gain']['bounds'][0]>0 and gate[typ]['false_rate_difference']['bounds'][1]<=.02))
  ck(gate['joint']==(gate['LR']['passes'] and gate['ET']['passes']))
 # Independently recomputed CAL-selected labels
 for typ in ('LR','ET'):
  eligible=[m for m in brief if m.startswith(('IND_','FAM_'))];pick=min(eligible,key=lambda m:(brief[m][typ]['CAL']['Brier_qualified'],m));ck(models['chosen_CAL'][typ]==pick)
 # Per-field, per-mechanism, per-view signed change. Compare matched event-null
 # at same observed time and within-world chronological changes separately.
 atlas=collections.Counter();ops=collections.Counter();motif_groups=collections.defaultdict(set)
 fields=list(rows[0]['views']['48']['fields'])
 def value(row,n,f):
  x=row['views'][str(n)]['fields'][f]
  return x['value'] if x['status'] in ('AVAILABLE_POINT','AVAILABLE_ZERO','AVAILABLE_CATEGORY') else None
 def sign(a,b):
  if type(a) in (float,int) and type(b) in (float,int):
   d=b-a;floor=32*max(abs(np.spacing(a)),abs(np.spacing(b)))
   return 'UP' if d>floor else 'DOWN' if d<-floor else 'UNRESOLVED'
  if type(a)==str and type(b)==str:return 'SAME_CATEGORY' if a==b else 'CATEGORY_CHANGED'
  return 'UNAVAILABLE'
 ths=models['cascade_thresholds_DEV']
 for g in sorted(set(z['group'])):
  i0,i1=np.where(z['group']==g)[0];null,event=records[int(i0)],records[int(i1)]
  for n in SCALES:
   for k,f in enumerate(fields):
    for step,j in [('early',1),('late',2)]:
     sn=sign(value(null[j-1],n,f),value(null[j],n,f));se=sign(value(event[j-1],n,f),value(event[j],n,f))
     sp0=z['split'][i0];fam=int(z['family'][i0]);cx=z['context'][i0]
     atlas[sp0,str(fam),cx,str(n),step,f,'null',sn]+=1
     atlas[sp0,str(fam),cx,str(n),step,f,'event',se]+=1
     atlas[sp0,str(fam),cx,str(n),step,f,'matched_at_endpoint',sign(value(null[j],n,f),value(event[j],n,f))]+=1
    for label,r in [('null',null),('event',event)]:
     vals=[value(t,n,f) for t in r]
     th=ths.get(str(n)+'|'+f)
     if th is not None and all(type(v) in (float,int) for v in vals) and abs(vals[1]-vals[0])>th and abs(vals[2]-vals[1])>th:
      motif_groups[z['split'][i0],label].add(int(g))
   for label,r in [('null',null),('event',event)]:
    for j in (1,2):
     signs=[sign(value(r[j-1],n,f),value(r[j],n,f)) for f in fields]
     for k,f in enumerate(fields):
      for l,ff in enumerate(fields[k+1:],k+1):
       x,y=signs[k],signs[l]
       if {x,y}=={'UP','DOWN'}:ops[z['split'][i0],str(z['family'][i0]),str(n),label,f,ff]+=1
 out={'scope':'descriptive synthetic groups; no individual multiple-comparison claims, no causal inference','groups':72,'actual_f3_calls':expected_cache,'slots':sum(counts.values()),'field_status':dict(counts),'hidden_aliases':aliases,'assertions':cnt}
 a.audit.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
 aggregate={'main':{m:brief[m] for m in primary},'all_modes':brief,'gates':models['gates'],'chosen_CAL':models['chosen_CAL'],'atlas_counts':{'|'.join(k):v for k,v in atlas.items()},'opposite_counts':{'|'.join(k):v for k,v in ops.items()},'motif_group_counts':{'|'.join(k):len(v) for k,v in motif_groups.items()},'scope':'descriptive signs, no causal or physical classification'}
 a.aggregate.write_text(json.dumps(aggregate,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
if __name__=='__main__':main()
