"""Independent arithmetic and budget audit, without refitting or choosing winner."""
import duel as d
import numpy as np,collections,json
H=d.H;F=d.s.read(H/'folds.json.gz');R=d.s.read(H/'results.json')
n=0
def ck(x):
 global n
 assert bool(x);n+=1
def keylist(f):return [tuple(k) for k in f['held_keys']]
allkeys=set()
counts=collections.Counter();families=collections.Counter();perfield=collections.Counter();byclass=collections.Counter()
for f in F:
 ks=keylist(f);ck(not allkeys.intersection(ks));allkeys.update(ks);ck(not {k[0] for k in ks}.intersection(f['train_groups']));ck(f['train_recipes']==7)
 for label,selected in f['selected'].items():
  if label.startswith('CAP192/') or label.startswith('UNCAPPED/'):
   k=int(label.rsplit('K',1)[1]);ck(len(selected)==len(set(selected))==k)
   if label.startswith('CAP192/'):
    fam=label.split('/')[2]
    if fam!='MIX':ck(all(x.startswith(fam+'|') for x in selected))
    if label.endswith('K16'):
     for col in selected:
      type_=col.split('|')[0];families[(fam,type_)]+=1
      if type_ in ('EST29','SIGN') and ':field:' in col:
       field=col.split(':field:')[1].split(':')[0]
       ck(field in d.s.FIELDS);perfield[(fam,field)]+=1;byclass[(fam,d.s.REG[field]['h8_class'])]+=1
     counts[fam]+=len(selected)
  if label.startswith('ADAPT-'):
   for x in selected.values():ck(len(x)==len(set(x))==16)
 for p in f['pred'].values():ck(len(p)==len(f['y']) and np.isfinite(p).all())
ck(len(allkeys)==115)
for name,v in R['scores'].items():
 group=collections.defaultdict(list)
 for f in F:
  p=f['pred'][name]
  for (c,t),y,z in zip(f['held_keys'],f['y'],p):group[c].append(abs(y-z))
 v2=np.mean([np.mean(a) for a in group.values()]);ck(abs(v2-v['mae_tool'])<1e-14)
for name,v in R['matched_budget_summary'].items():
 fam,k,mod=name.split('/');x=[R['scores'][f'CAP192/{seed}/{fam}/{k}/{mod}']['mae_tool'] for seed in d.SEEDS];ck(np.array_equal(x,v['seed_mae_tool']));ck(abs(np.mean(x)-v['mean_mae_tool'])<1e-14)
out={'assertions':n,'allkeys':len(allkeys),'selection_K16_counts':dict(counts),'selection_family_composition':[{"menu":a,"family":b,"count":v} for (a,b),v in sorted(families.items())],'selection_by_estimator':[{"menu":a,"estimator":b,"count":v} for (a,b),v in sorted(perfield.items())],'selection_by_class':[{"menu":a,"class":b,"count":v} for (a,b),v in sorted(byclass.items())]}
d.dump('audit.json',out);print(json.dumps(out,indent=2))
