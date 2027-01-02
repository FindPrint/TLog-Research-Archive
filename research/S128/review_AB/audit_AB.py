#!/usr/bin/env python3
"""Independent chronology/threshold/ledger and archive arithmetic; no model refit."""
import json,math,hashlib,zipfile,io
from pathlib import Path,PurePosixPath
from collections import Counter,defaultdict
import numpy as np
R=Path(__file__).resolve().parents[2];checks=Counter()
NAMES=set("Higuchi Katz Petrosian Sevcik BoxCounting DFA_Dim PermutationEntropy CorrelationD2 InformationD1 TwoNN VisibilityGraph FisherInfo LevinaBickel PCAIntrinsic95 LocalPCA GraphDimension MFA_Dim LZ76_Witness SpectralBeta SpectralR2 SpectralDimension SpectralDimensionBruteInfo SpectralRegime Hurst HurstRS_Raw SampleEn MaxLyapunov MultifractalDeltaAlpha SingularityFmax".split())
def ck(k,x):assert x,k;checks[k]+=1
def near(x,y):return x is None and y is None if x is None or y is None else math.isclose(x,y,rel_tol=2e-12,abs_tol=2e-13)
def load(p):return json.loads(p.read_text())
def hash(b):return hashlib.sha256(b).hexdigest()
def fields(v,status):
 ck('registry29',set(v['fields'])==NAMES)
 for f in v['fields'].values():
  status[f['status']]+=1
  ck('typed_mask',f['value'] is not None if f['status'].startswith('AVAILABLE') else f['value'] is None)
def archive(part):
 out={}
 for p in (R/part).glob('*.zip'):
  with zipfile.ZipFile(p) as z:
   names=z.namelist();ck('ZIP_CRC',z.testzip() is None and len(names)==len(set(names)))
   ck('ZIP_safe_paths',all(not PurePosixPath(n).is_absolute() and '..' not in PurePosixPath(n).parts for n in names))
   mf=next(n for n in names if '/' not in n and n in ('SHA256SUMS','SHA256SUMS.txt','ARCHIVE_SHA256SUMS','ARCHIVE_SHA256SUMS.txt'))
   entries=[l.split(maxsplit=1) for l in z.read(mf).decode().splitlines() if l.strip()]
   d={n.lstrip('*').removeprefix('./'):h for h,n in entries}
   ck('ZIP_complete_manifest',len(d)==len(entries) and set(d)==set(names)-{mf})
   for n,h in d.items():
    b=z.read(n);ck('ZIP_entry_immutable',hash(b)==h)
    src=R/part/n if n.startswith(('public/','private/')) else R/part/'public'/n
    ck('ZIP_entry_exact_source',src.is_file() and src.read_bytes()==b)
    if n.endswith('.npz'):
     ck('synthetic_raw_allowlist',n in ('private/raw.npz','private/raw_replay.npz'))
     with np.load(io.BytesIO(b),allow_pickle=False) as raw:
      ck('synthetic_NPZ_records',len(raw['group'])==(114 if part=='A' else 192) and set(raw['label'])=={0,1} and len(set(raw['group']))==(57 if part=='A' else 96))
    else:ck('ZIP_no_external_raw',not n.lower().endswith(('.csv','.mat','.h5','.atr','.hea','.aux','.zip')))
   out[p.name]={'members':len(names),'entries':len(d),'sha256':hash(p.read_bytes())}
 return out
A=R/'A';m=load(A/'private/first/measurements.json');res=load(A/'public/results.json');raw=np.load(A/'private/raw.npz',allow_pickle=False)
splits={k:[v for v in m if v['split']==k and v['kind']=='principal'] for k in ('DEV','CAL','HELD','TRANSFER')}
splits['ALIAS']=[v for v in m if v['kind']=='alias']
st=Counter();cache=defaultdict(set)
for row in m:
 i=row['record'];ck('A_raw_label_group',row['group']==raw['group'][i] and row['label']==raw['label'][i] and row['split']==raw['split'][i])
 for k,v in row['passive'].items():
  c,n=map(int,k.split('/'));ck('A_chronology',c in (64,96,128,144,192) and n in (48,80,128) and n<=c and c-1<192)
  x=raw['passive'][i,c-n:c];cache[row['group']].add((x.tobytes(),row['resolution']));fields(v,st)
  if np.isfinite(x).all():ck('A_right_window_mean',near(float(x.mean()),v['direct']['mean']))
  else:ck('A_gap_visible',v['direct']['mean'] is None)
 for k,v in row['probe'].items():
  c=int(k);idx=[64,96,128].index(c);p=c-32;ck('A_probe_chronology',p-16>=0 and p+32==c<=128)
  x=raw['response'][i,idx];cache[row['group']].add((x.tobytes(),row['resolution']));fields(v,st)
  if np.isfinite(x).all():
   ck('A_probe_mean',near(x.mean(),v['direct']['mean']))
   ck('A_pre_response_reference',near(float(np.std(x[:16])),v['recovery']['pre_noise']))
   ck('A_initial_not_future_peak',near(abs(x[16]),v['recovery']['initial']))
summary=load(A/'public/measurement_summary.json')
ck('A_slot_counts',dict(st)==summary['field_status'] and sum(st.values())==49590)
ck('A_exact_calls',sum(map(len,cache.values()))==summary['actual_calls']==1638)
for k,ss in splits.items():
 ids={v['group'] for v in ss};ck('A_group_pairing',len(ids)*2==len(ss))
for k,a in splits.items():
 for k2,b in splits.items():
  if k!=k2:ck('A_disjoint_groups',not ({r['group'] for r in a}&{r['group'] for r in b}))
def A_loss(ps,ss):return np.array([sum((p-int(i==r['label']))**2 for i,p in enumerate(q)) for q,r in zip(ps,ss)])
for mode,models in res['probabilities'].items():
 c=int(mode.split(':')[0])
 for t,sp in models.items():
  rr=res['results'][mode][t]
  cal=sp['CAL'];ys=np.array([r['label'] for r in splits['CAL']]);p=np.asarray(cal);pred=p.argmax(1);eligible=[]
  for th in [0,.5,.6,.7,.8,.9]:
   accepted=p.max(1)>=th;k=int(accepted.sum());e=int((accepted&(pred!=ys)).sum())
   if k and e/k<=.2:eligible.append((-k,th))
  chosen=min(eligible)[1] if eligible else None
  ck('A_CAL_only_threshold',rr['threshold_CAL']==chosen)
  for split,ps in sp.items():
   p=np.asarray(ps);ss=splits[split];y=np.array([r['label'] for r in ss]);pred=p.argmax(1)
   ac=p.max(1)>=chosen if chosen is not None else np.zeros(len(p),bool)
   q=rr[split];ck('A_probability_metrics',near(float(A_loss(ps,ss).mean()),q['brier']) and near(float((pred==y).mean()),q['accuracy']))
   ck('A_acceptance_metrics',q['accepted']==int(ac.sum()) and q['errors_accepted']==int((ac&(pred!=y)).sum()) and q['false_null']==int((ac&(y==0)&(pred==1)).sum()))
   if c<=128 and split=='ALIAS':ck('A_pre_alias_probability_identical',np.array_equal(p[::2],p[1::2]))
for g,a,b in [('G1','CSD','BASE'),('G2','BASE','F3'),('G3','BASE','PROBE'),('G4','PROBE','PROBE29')]:
 passes=[]
 for t in ('LR','ET'):
  ps=res['probabilities'];ss=splits['HELD'];delta=A_loss(ps['128:'+a][t]['HELD'],ss)-A_loss(ps['128:'+b][t]['HELD'],ss)
  fams=[];rng=np.random.default_rng(1280208)
  for f in range(3):
   ids=sorted({r['group'] for r in ss if r['family']==f});q=np.array([float(np.mean([d for d,r in zip(delta,ss) if r['group']==i])) for i in ids]);fams.append(q[rng.integers(0,len(q),(2000,len(q)))].mean(1))
  ci=np.quantile(np.mean(fams,axis=0),[.05/16,1-.05/16]);rr=res['gates'][g][t];passed=bool(ci[0]>0);passes.append(passed)
  ck('A_group_bootstrap',near(float(delta.mean()),rr['gain']) and all(near(x,y) for x,y in zip(ci,rr['ci'])) and rr['pass_gate']==passed)
 ck('A_joint_gate',res['gates'][g]['joint']==all(passes))
g5={t:1-res['results']['128:PROBE_EQ'][t]['HELD']['brier']/res['results']['64:PROBE_EQ'][t]['HELD']['brier'] for t in ('LR','ET')}
ck('A_equal_budget_gate',all(near(v,res['gates']['G5'][t]) for t,v in g5.items()) and res['gates']['G5']['joint']==all(v>=.05 for v in g5.values()))
# B: independent chronology, planned null denominator, lead and CAL selection.
B=R/'B';m=load(B/'private/measurements.json');res=load(B/'public/results.json');raw=np.load(B/'private/raw.npz',allow_pickle=False);st=Counter();detail_status=Counter();cache=defaultdict(set)
sp={k:[r for r in m if r['split']==k] for k in ('DEV','CAL','HELD','TRANSFER')}
for row in m:
 i=row['record'];t=row['time'];ck('B_chronology',t in (127,159,191,223) and t<224)
 ck('B_raw_label_group',row['group']==raw['group'][i] and row['label']==raw['label'][i] and row['split']==raw['split'][i])
 for n,v in row['views'].items():
  n=int(n);x=raw['observed'][i,t+1-n:t+1];ck('B_window_length',len(x)==n and n in (48,80,128))
  cache[row['group']].add((x.tobytes(),row['resolution']));fields(v,st)
  for field,z in v['fields'].items(): detail_status['|'.join((row['split'],row['context'],str(n),field,z['status']))]+=1
  if np.isfinite(x).all() and v['direct']['mean'] is not None:ck('B_right_window_mean',near(x.mean(),v['direct']['mean']))
 ck('B_qualification_any',row['qualified']==any(v['status']!='REFUSED_PREFLIGHT' for v in row['views'].values()))
summary=load(B/'public/measurement_summary.json')
ck('B_slot_counts',dict(detail_status)==summary['field_status'] and sum(st.values())==66816)
ck('B_exact_calls',sum(map(len,cache.values()))==summary['actual_f3_calls']==2217)
for s,rr in sp.items():
 groups={r['group'] for r in rr};ck('B_group_count',len(groups)==24 and len(rr)==192)
 for s2,rr2 in sp.items():
  if s!=s2:ck('B_groups_disjoint',not (groups&{r['group'] for r in rr2}))
for mode,models in res['models'].items():
 for t,v in models.items():
  pr=v['probabilities_CAL'];rr=sp['CAL']
  null=sorted(set(p for p,r in zip(pr,rr) if r['label']==0 and r['qualified']))
  def eligible(th):
   selected=[r for p,r in zip(pr,rr) if p>th and r['label']==0 and r['qualified']]
   return len(selected)<=4 and len({r['group'] for r in selected})<=4
  th=next((x for x in [-1.,*null] if eligible(x)),1.)
  ck('B_CAL_threshold',th==v['threshold_CAL'])
  for split,ss in sp.items():
   if split=='DEV':continue
   p=v['probabilities_'+split];z=v[split];alarm=[r['qualified'] and q>th for q,r in zip(p,ss)]
   ck('B_alarms',alarm==z['alarms'])
   null_count=sum(r['label']==0 for r in ss);fa=sum(x and r['label']==0 for x,r in zip(alarm,ss))
   ck('B_planned_null_denominator',null_count==96==z['null_decisions'] and z['false_alarms']==fa and near(z['false_rate'],fa/96))
   ck('B_qualified_count',z['qualified']==sum(r['qualified'] for r in ss))
   chk=[2*(q-r['label'])**2 for q,r in zip(p,ss) if r['qualified']]
   ck('B_Brier',near(float(np.mean(chk)),z['Brier_qualified']))
   leads=[];g_null=0;details=[]
   for g in sorted({r['group'] for r in ss}):
    pairs=[(r,al) for r,al in zip(ss,alarm) if r['group']==g]
    lead=[224-r['time'] for r,al in pairs if al and r['label']==1];lead=max(lead) if lead else 0;leads.append(lead)
    nfa=sum(al for r,al in pairs if r['label']==0);g_null+=nfa>0
    detail={'group':g,'family':pairs[0][0]['family'],'false_alarms':nfa,'null_alarm_group':nfa>0,'detected':lead>0,'lead':lead,
            'qualified_null':sum(r['qualified'] for r,al in pairs if r['label']==0),'qualified_event':sum(r['qualified'] for r,al in pairs if r['label']==1)}
    details.append(detail);ck('B_lead_allowed',lead in (0,1,33,65,97))
   ck('B_group_details',details==z['groups_detail'])
   ck('B_group_metrics',z['detected_groups']==sum(x>0 for x in leads) and z['missed_groups']==sum(x==0 for x in leads) and z['null_alarm_groups']==g_null)
   ck('B_lead_metrics',near(z['lead_mean_with_miss_zero'],np.mean(leads)) and near(z['lead_median_detected'],np.median([x for x in leads if x]) if any(leads) else None))
for t in ('LR','ET'):
 best=min((mode for mode in res['models'] if mode.startswith(('FAM_','IND_'))),
          key=lambda mode:(res['models'][mode][t]['CAL']['Brier_qualified'],mode))
 ck('B_family_selection_CAL_only',best==res['chosen_CAL'][t])
for key,result in res['gates'].items():
 old,new=key.split('->');passes=[]
 for t in ('LR','ET'):
  a={x['group']:x for x in res['models'][old][t]['HELD']['groups_detail']};b={x['group']:x for x in res['models'][new][t]['HELD']['groups_detail']}
  pair=[]
  for field,metric in [('detected','detection_gain'),('false_alarms','false_rate_difference')]:
   rng=np.random.default_rng(1280208);allv=[];fams=[]
   for fam in range(6):
    ids=sorted(g for g in a if a[g]['family']==fam)
    v=np.array([(int(b[g][field])-int(a[g][field]))/(4 if field=='false_alarms' else 1) for g in ids]);allv.extend(v)
    fams.append(v[rng.integers(len(v),size=(2000,len(v)))].mean(1))
   ci=np.quantile(np.mean(fams,axis=0),[.05/32,1-.05/32]);rr=result[t][metric]
   ck('B_group_bootstrap',near(float(np.mean(allv)),rr['gain']) and all(near(x,y) for x,y in zip(ci,rr['bounds'])))
   pair.append(ci)
  passed=bool(pair[0][0]>0 and pair[1][1]<=.02);passes.append(passed);ck('B_model_gate',result[t]['passes']==passed)
 ck('B_joint_gate',result['joint']==all(passes))
arcA=archive('A');arcB=archive('B')
print(json.dumps({'checks':dict(checks),'total':sum(checks.values()),'archives_A':arcA,'archives_B':arcB,'scope':'independent metrics/group/bootstrap/window/field/archive audit, no refit'},sort_keys=True,indent=2))
