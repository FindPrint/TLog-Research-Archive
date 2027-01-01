"""Independent arithmetic / causality / source-support / partial replay checks."""
import collections, copy, json
import numpy as np
import study as s
from pathlib import Path
H=s.HERE;data=s.load();q=s.read(H/'qualification.json');keys=s.pairs(data)
assert len(keys)==q['qualified_pairs']==115
m={tuple(r['key']):r for r in s.read(H/'measurements.json.gz')}
res=s.read(H/'results.json');pred=s.read(H/'private_predictions.json.gz')
held=[k for k in keys if k[0]>8];dev=[k for k in keys if k[0]<=8]
assert pred['held']==[list(k) for k in held]
assert len(set(c for c,t in held)&set(c for c,t in dev))==0
out={'assertions':0,'battery_replays':0,'leakage_checks':0,'C8':{},'C7_descriptive':{},'increment':{},'matched_recipe_groups':[]}
def ck(v):
 assert bool(v);out['assertions']+=1
for k in keys:
 c,t=k;r=data[k];f=data[c,t+1]
 ck(r['VB'] is not None and f['VB'] is not None and f['time']>r['time'] and r['valid'])
 ck(k in m)
ck(len(m)*18==res['batteries']);ck(res['fields']==res['batteries']*29)
for k,row in m.items():
 ck(len(row['fields'])==18)
 for cell,fields in row['fields'].items():
  ck(set(fields)==set(s.FIELDS));ck(all(v['value'] is None or isinstance(v['value'],str) or s.num(v['value']) for v in fields.values()))
# independently recompute group error from source, no reuse of target vector
Y=np.array([data[c,t+1]['VB']-data[c,t]['VB'] for c,t in held]);ck(np.array_equal(Y,pred['delta']))
G=np.array([c for c,t in held]);grp=np.unique(G)
for name,p in pred['predictions'].items():
 e=np.abs(np.asarray(p)-Y);g=[float(e[G==i].mean()) for i in grp]
 ck(np.array_equal(g,res['models'][name]['group_mae']));ck(abs(np.mean(g)-res['models'][name]['mae'])<1e-14)
 ck(abs(e.mean()-res['models'][name]['sample_mae'])<1e-14)
# Actual recipe support of qualified DEV cases
def recipe(k):return tuple(data[k][n] for n in ('DOC','feed','material'))
dr={recipe(k) for k in dev};out['matched_recipe_groups']=[int(g) for g in grp if recipe(next(k for k in held if k[0]==g)) in dr]
out['unmatched_recipe_groups']=[int(g) for g in grp if int(g) not in out['matched_recipe_groups']]
# Partial battery replay in both partitions, and perturb future fields independently of model input
for k in (min(dev),max(dev),min(held),max(held)):
 c,t=k;re=s.work((k,data[k]));re['key']=list(re['key']);ck(re==m[k]);out['battery_replays']+=18
 a=copy.deepcopy(data[k]);future=copy.deepcopy(data[c,t+1]);f=s.feats(k,data,m);data[c,t+1]['VB']+=10;data[c,t+1]['time']+=500
 for ch in s.CH:data[c,t+1]['x'][ch]=np.full(9000,123.)
 g=s.feats(k,data,m)
 ck(all(f[z]==g[z] for z in ('ctx','base','full','sign')));ck(abs(g['y']-f['y']-10)<1e-12);out['leakage_checks']+=1
 data[c,t+1]=future;data[k]=a
# Feature support of raw 29 descriptive values learnt only in DEV
D=[s.feats(k,data,m) for k in dev];T=[s.feats(k,data,m) for k in held]
for mode,fkey in [('FULL','full'),('SIGN','sign')]:
 cnt=collections.Counter()
 for k in sorted(set().union(*(r[fkey].keys() for r in D))):
  a=[r[fkey].get(k) for r in D];b=[r[fkey].get(k) for r in T]
  if any(isinstance(v,str) for v in a):
   cats={v for v in a if isinstance(v,str)}
   cnt['category_unseen']+=sum(isinstance(v,str) and v not in cats for v in b);continue
  keep=[(v,r['key'][0]) for v,r in zip(a,D) if s.num(v)];valid=[v for v in b if s.num(v)]
  cnt['missing_held']+=len(b)-len(valid)
  if len(keep)<4 or len(set(g for _,g in keep))<2:
   cnt['unsupported_train_held_values']+=len(valid);continue
  ar=np.array([v for v,_ in keep]);med=float(np.median(ar));iqr=float(np.quantile(ar,.75)-np.quantile(ar,.25))
  cnt['outside_train_range']+=sum(v<ar.min() or v>ar.max() for v in valid)
  if iqr<=32*s.math.ulp(max(float(np.max(np.abs(ar))),1e-300)):cnt['low_train_resolution_held_values']+=len(valid)
  else:cnt['clipped_held_values']+=sum(abs((v-med)/iqr)>8 for v in valid)
 out['C8'][mode]={k:int(v) for k,v in cnt.items()}
k=min(dev);null=s.read(H/'permutation.json')
for row in null:
 ch=row['channel'];obs=m[k]['fields'][f'{ch}:256'];r=row['fields']
 out['C7_descriptive'][ch]={'same':sum(obs[f]['value']==r[f]['value'] for f in s.FIELDS),'changed':sum(obs[f]['value']!=r[f]['value'] for f in s.FIELDS),'status_changes':sum(obs[f]['status']!=r[f]['status'] for f in s.FIELDS)}
# target measurement may be nonmonotonic, no forced increasingly worn label
out['increment']={'DEV_negative':sum(data[c,t+1]['VB']<data[c,t]['VB'] for c,t in dev),'HELD_negative':int(sum(Y<0)),'held_zero':int(sum(Y==0))}
# leave unmatched condition visible, not choose model based on this
idx=[i for i,g in enumerate(grp) if int(g) in out['matched_recipe_groups']]
out['matched_group_mae']={n:float(np.mean(np.asarray(v['group_mae'])[idx])) for n,v in res['models'].items() if not n.split('_')[-1].startswith(('EST:','FLOW:','CLASS:'))}
s.dump(H/'audit.json',out);print(json.dumps(out,indent=2))
