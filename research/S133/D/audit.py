"""Independent group, support, score, alias and signed null audit."""
import argparse,collections,hashlib,json,math
from pathlib import Path
import numpy as np
from generate import SCALES,build
from measure import CORE_SHA,AVAILABLE

def main():
 p=argparse.ArgumentParser();p.add_argument('core',type=Path);p.add_argument('raw',type=Path);p.add_argument('measurements',type=Path);p.add_argument('models',type=Path);p.add_argument('mc',type=Path);p.add_argument('audit',type=Path);p.add_argument('aggregate',type=Path);a=p.parse_args()
 count=0
 def ck(v):
  nonlocal count
  assert v;count+=1
 ck(hashlib.sha256(a.core.read_bytes()).hexdigest()==CORE_SHA)
 z=np.load(a.raw,allow_pickle=False);fresh=build()
 for k in z.files:ck(np.array_equal(z[k],fresh[k],equal_nan=True) if np.issubdtype(z[k].dtype,np.number) else np.array_equal(z[k],fresh[k]))
 rows=json.loads(a.measurements.read_text());m=json.loads(a.models.read_text());mc=json.loads(a.mc.read_text())
 ck(len(rows)==192);ck(len(set(z['group']))==48)
 sets={s:set(z['group'][z['split']==s]) for s in ('DEV','CAL','HELD','TRANSFER')}
 for s,g in sets.items():ck(len(g)==12);ck(all(not(g&v) for k,v in sets.items() if k!=s))
 ck(set(z['q'][z['split']=='DEV']).isdisjoint(set(z['q'][z['split']=='TRANSFER'])))
 status=collections.Counter();calls=0;pair_idx={}
 for g in sorted(set(z['group'])):
  ii=np.where(z['group']==g)[0];ck(len(ii)==4);ck(len(set(z['split'][ii]))==1);ck(len(set(z['floor'][ii]))==1)
  ix={(int(z['T'][i]),int(z['S'][i])):int(i) for i in ii};ck(set(ix)=={(0,0),(0,1),(1,0),(1,1)});pair_idx[int(g)]=ix
  for O in (0,1):
   i,j=[i for i in ii if z['O'][i]==O];ck(np.array_equal(z['observed'][i,:2],z['observed'][j,:2]));ck(z['label'][i]!=z['label'][j])
  for T in (0,1):
   i,j=ix[T,0],ix[T,1];ck(z['label'][i]==z['label'][j]);ck(np.array_equal(z['observed'][i,2],z['observed'][j,2]))
  cache=set()
  for i in ii:
   r=rows[i];ck(r['record']==i and r['group']==g)
   ck(abs(z['r'][i]-(z['D'][i]+z['beta'][i])/z['a'][i])<1e-14)
   rel=z['r'][i]-(z['q'][i]+1);ck(r['label']==int(np.sign(rel))+1)
   for v,role in enumerate(('RAW','RED','PULSE')):
    for n in SCALES:
     b=r['views'][role][str(n)];x=z['observed'][i,v,:n];ck(len(x)==n);ck(len(b['fields'])==29)
     cache.add((x.tobytes(),float(z['resolution'][i]) or None,float(z['dt'][i]),role=='PULSE',float(z['q'][i])))
     ck(abs(b['direct']['sd']-np.std(x))<1e-14)
     if role=='PULSE':ck(abs(b['direct']['return_1']-x[1])<1e-14)
     else:ck(abs(b['direct']['return_1']-x[:-1]@x[1:]/(n-1)/(x@x/n))<1e-14)
     for f,vv in b['fields'].items():
      ck(set(vv)=={'status','value','unit','class'});status[vv['status']]+=1
      if vv['status'] in ('AVAILABLE_POINT','AVAILABLE_ZERO'):ck(type(vv['value']) in (float,int) and math.isfinite(vv['value']))
     f=b['fields']
     for x1,x2,fn in [('Hurst','DFA_Dim',lambda a:2-a),('SpectralDimensionBruteInfo','SpectralBeta',lambda a:(5-a)/2)]:
      if all(type(f[k]['value']) in (int,float) for k in (x1,x2)):ck(abs(f[x1]['value']-fn(f[x2]['value']))<1e-10)
  calls+=len(cache)
 ck(calls==864)
 y=np.array([r['label'] for r in rows]);s=np.array([r['split'] for r in rows]);g=np.array([r['group'] for r in rows]);Q={}
 packs={'RAW':('RAW',),'RED':('RAW','RED'),'PULSE':('RAW','PULSE')}
 for k,roles in packs.items():Q[k]=np.array([all(any(b['status']!='REFUSED_PREFLIGHT' for b in r['views'][ro].values()) for ro in roles) for r in rows])
 brief={}
 for mode,types in m['models'].items():
  pack=mode.split('_')[0];brief[mode]={}
  for typ,data in types.items():
   brief[mode][typ]={}
   for sp in ('CAL','HELD','TRANSFER'):
    ix=np.where(s==sp)[0];q=Q[pack][ix];p=np.array(data[sp]['probabilities']);ck(p.shape==(len(ix),3));ck(np.all(p>=0));ck(np.max(abs(p.sum(1)-1))<1e-12)
    yt=y[ix][q];pt=p[q];loss=np.mean((pt-np.eye(3)[yt])**2,axis=1);ck(abs(np.mean(loss)-data[sp]['Brier'])<1e-14)
    cm=np.zeros((3,3),int);np.add.at(cm,(yt,np.argmax(pt,axis=1)),1);ck(cm.tolist()==data[sp]['confusion'])
    ck(data[sp]['qualified']==q.sum())
    if pack in ('RAW','RED'):
     mp={i:j for j,i in enumerate(ix)}
     for gg in sets[sp]:
      a0=pair_idx[gg]
      for i,j in [(a0[0,0],a0[1,1]),(a0[0,1],a0[1,0])]:ck(np.array_equal(p[mp[i]],p[mp[j]]))
    brief[mode][typ][sp]={k:v for k,v in data[sp].items() if k!='probabilities'}
 # Frozen paired group bootstrap; same common qualified worlds.
 ix=np.where(s=='HELD')[0]
 for pair,ga in m['gates'].items():
  modes=pair.split('->');q=Q[modes[0].split('_')[0]][ix]&Q[modes[1].split('_')[0]][ix]
  for t in ('LR','ET'):
   losses=[np.mean((np.array(m['models'][m0][t]['HELD']['probabilities'])-np.eye(3)[y[ix]])**2,axis=1) for m0 in modes]
   d=losses[0]-losses[1];v=np.array([d[(g[ix]==gg)&q].mean() for gg in sorted(set(g[ix][q]))])
   rng=np.random.default_rng(1330208);boots=v[rng.integers(len(v),size=(4000,len(v)))].mean(1);ci=np.quantile(boots,[.05/16,1-.05/16])
   ck(np.array_equal(ci,ga[t]['bounds']));ck(abs(v.mean()-ga[t]['gain'])<1e-15);ck(ga[t]['passes']==(ci[0]>0))
  ck(ga['joint']==(ga['LR']['passes'] and ga['ET']['passes']))
 for t in ('LR','ET'):ck(m['chosen_CAL'][t]==min((k for k in brief if k.startswith(('PULSE_IND_','PULSE_FAM_'))),key=lambda k:(brief[k][t]['CAL']['Brier'],k)))
 # C7 matched independent RAW vs RED, one copy per observed bank. Threshold
 # max abs DEV differences per field/scale, no truth mechanism labels.
 fields=list(rows[0]['views']['RAW']['48']['fields'])
 def val(i,ro,n,f):
  q=rows[i]['views'][ro][str(n)]['fields'][f]
  return q['value'] if q['status'] in AVAILABLE else None
 def numeric(x):return type(x) in (int,float)
 def sign(a,b):
  if numeric(a) and numeric(b):
   floor=32*max(abs(np.spacing(a)),abs(np.spacing(b)));d=b-a
   return 'UP' if d>floor else 'DOWN' if d<-floor else 'UNRESOLVED'
  if type(a)==str and type(b)==str:return 'SAME_CATEGORY' if a==b else 'CATEGORY_CHANGED'
  return 'UNAVAILABLE'
 thresholds={};ncal=collections.Counter()
 for gg in sets['DEV']:
  for O in (0,1):
   i=pair_idx[gg][0,O]
   for n in SCALES:
    for f in fields:
     a0,b=val(i,'RAW',n,f),val(i,'RED',n,f)
     if numeric(a0) and numeric(b):
      k=n,f;thresholds[k]=max(thresholds.get(k,0),abs(b-a0));ncal[k]+=1
 null=collections.Counter();atlas=collections.Counter();opp=collections.Counter()
 for sp in sets:
  for gg in sorted(sets[sp]):
   ix=pair_idx[gg]
   for O in (0,1):
    i=ix[0,O]
    for n in SCALES:
     for f in fields:
      a0,b=val(i,'RAW',n,f),val(i,'RED',n,f);key=n,f;ss=sign(a0,b)
      if numeric(a0) and numeric(b) and key in thresholds:
       exceed=abs(b-a0)>thresholds[key];null[sp,str(n),f,'EXCEED' if exceed else 'WITHIN']+=1
       if sp=='DEV':ck(not exceed)
      else:null[sp,str(n),f,'UNQUALIFIED_OR_CATEGORY']+=1
      atlas[sp,'NULL_RED_RAW',str(n),f,ss]+=1
   # Actual signed comparisons do(T) and do(S) independently.
   for typ,b0,b1 in [('TARGET_AT_S0',ix[0,0],ix[1,0]),('SENSOR_AT_T0',ix[0,0],ix[0,1])]:
    for ro in ('RAW','RED','PULSE'):
     for n in SCALES:
      signs=[sign(val(b0,ro,n,f),val(b1,ro,n,f)) for f in fields]
      for f,ss in zip(fields,signs):atlas[sp,typ+'_'+ro,str(n),f,ss]+=1
      for j,f in enumerate(fields):
       for k,ff in enumerate(fields[j+1:],j+1):
        if {signs[j],signs[k]}=={'UP','DOWN'}:opp[sp,typ+'_'+ro,str(n),f,ff]+=1
 # MC token outcome must match declared simulator, never actual measured pulse.
 for item in mc['cases']:
  ck(len(item['raw_exact_ids'])==2 and len(item['joint_exact_ids'])==1)
  ck(item['truth_in_joint']==(item['context']!='hidden_pulse_swap'))
  for x in item['MC']:
   ck(sum(x['raw_member_counts'])<=x['draws']);ck(sum(x['joint_member_counts'])<=sum(x['raw_member_counts']))
 out={'all_passed':True,'assertions':count,'groups':48,'worlds':192,'actual_f3_calls':calls,'slots':sum(status.values()),'field_status':dict(status),'scope':'synthetic; no physical claim'}
 a.audit.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
 agg={'all_modes':brief,'gates':m['gates'],'chosen_CAL':m['chosen_CAL'],
      'null_DEV_thresholds':{'|'.join(map(str,k)):{'threshold':v,'n_available':ncal[k]} for k,v in thresholds.items()},
      'null_counts':{'|'.join(k):v for k,v in null.items()},'atlas':{'|'.join(k):v for k,v in atlas.items()},'opposite_pairs':{'|'.join(k):v for k,v in opp.items()},
      'scope':'signed descriptive separate fields and C7 matched condition; no multiplicity claims'}
 a.aggregate.write_text(json.dumps(agg,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
if __name__=='__main__':main()
