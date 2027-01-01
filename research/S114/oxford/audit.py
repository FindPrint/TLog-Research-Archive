"""Independent Oxford arithmetic, grouping, causal-input and replay checks."""
import replicate as r
import numpy as np,collections,copy,json
s=r.s;H=r.H;a,q,t=r.load();m={tuple(x['key']):x for x in r.read('measurements.json.gz')};res=r.read('results.json');pred=r.read('private_predictions.json.gz')
n=0
def ck(x):
 global n
 assert bool(x);n+=1
keys=r.pairs(a);dev=[k for k in keys if k[0]<=4];held=[k for k in keys if k[0]>4];ck(len(dev)==56 and len(held)==54)
ck(not set(c for c,k in dev)&set(c for c,k in held));ck(len(m)*6==res['batteries'] and res['fields']==len(m)*6*29)
g=np.array([c for c,k in held]);z=np.array([a[c,k+100]['cap']-a[c,k]['cap'] for c,k in held]);gs=np.unique(g)
for key,row in m.items():
 ck(len(row['fields'])==6)
 for cell,fields in row['fields'].items():
  ck(set(fields)==set(s.FIELDS));ck(all(v['value'] is None or isinstance(v['value'],str) or s.num(v['value']) for v in fields.values()))
for name,p in pred.items():
 err=np.abs(np.array(p)-z);v=[float(err[g==c].mean()) for c in gs];ck(np.array_equal(v,res['scores'][name]['by_cell']));ck(res['scores'][name]['mae_cell']==float(np.mean(v)))
for name,v in res['selected'].items():
 if name.startswith('CAP64/'):
  ck(len(v)==len(set(v))==int(name.rsplit('K',1)[1]))
for k,v in res['summary'].items():
 fam,budget,model=k.split('/');x=np.array([res['scores'][f'CAP64/{seed}/{fam}/{budget}/{model}']['by_cell'] for seed in r.d.SEEDS]);ck(np.array_equal(x.mean(axis=0),v['by_cell']));ck(x.mean()==v['mae'])
for key in [min(dev),max(dev),min(held),max(held)]:
 p=r.work((key,a[key]));p['key']=list(p['key']);ck(p==m[key]);c,k=key
 f=r.features(key,a,m);save=copy.deepcopy(a[c,k+100]);a[c,k+100]['cap']+=100.;a[c,k+100]['x']={'V':np.ones(1024),'T':np.zeros(1024)}
 h=r.features(key,a,m);ck(all(f[x]==h[x] for x in ('ctx','classic','full','csd','sign')));ck(abs(h['y']-f['y']-100)<1e-10);a[c,k+100]=save
status=collections.Counter(v['status'] for x in m.values() for f in x['fields'].values() for v in f.values())
mix=collections.Counter(col.split('|')[0] for k,v in res['selected'].items() if k.startswith('CAP64/') and '/MIX/K8' in k for col in v)
est=collections.Counter(col.split(':field:')[1].split(':')[0] for k,v in res['selected'].items() if k.startswith('CAP64/') and '/EST29/K8' in k for col in v)
o={'assertions':n,'partial_battery_replays':24,'future_perturbations':4,'status_counts':dict(status),'MIX_K8_composition':dict(mix),'EST29_K8_anchors':dict(est),'positive_capacity_changes_HELD':int(sum(z>0)),'negative_capacity_changes_HELD':int(sum(z<0)),'source_sha256':s.sha(r.SRC.read_bytes())}
r.dump('audit.json',o);print(json.dumps(o,indent=2))
