"""Audit pré-HELD uniquement : archives DEV R0/R1, pas d'import du banc, pas de fit."""
import pathlib,hashlib,json,collections,statistics,difflib
B=pathlib.Path(__file__).resolve().parent.parent/'B'
V=pathlib.Path(__file__).resolve().parent
def h(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def check(v): 
 global count
 assert v;count+=1
count=0
seals={}
for name,aliases in [('FREEZE.sha256',{}),('FREEZE_R0.sha256',{'run.py':'run_R0.py','PROTOCOL.md':'PROTOCOL_R0.md'})]:
 rec={}
 for row in (B/name).read_text().splitlines():
  x,n=row.split(maxsplit=1);p=B/aliases.get(n,n);check(h(p)==x);rec[n]=x
 seals[name]=rec
s0=(B/'run_R0.py').read_text();s1=(B/'run.py').read_text()
check(s0.replace("battery(z[rng.permutation(n)],'unordered')","battery(z[rng.permutation(n)],'ordered_time')",1)==s1)
p0=(B/'PROTOCOL_R0.md').read_bytes();p1=(B/'PROTOCOL.md').read_bytes();check(p1.startswith(p0));check(b'R1 pr' in p1[len(p0):])
a0=sorted((B/'DEV_R0').glob('*.json'));a1=sorted((B/'DEV').glob('*.json'))
check([p.name for p in a0]==[p.name for p in a1]==[f'{j}_{i:02}.json' for j in range(4) for i in range(6)])
changes=collections.Counter();qual_nonnull=collections.Counter();positive=collections.Counter();bank_counts=collections.Counter();compared=collections.Counter()
for a,b in zip(a0,a1):
 x=json.loads(a.read_text()); y=json.loads(b.read_text())
 check(set(x)==set(y));check(x['split']==y['split']=='DEV')
 for k in x:
  if k!='nulls':check(x[k]==y[k])
 j=x['j']; i=x['i'];check(a.name==f'{j}_{i:02}.json')
 check(len(x['y'])==512);check(all(len(x['obs'][c])==512 for c in ('x1','x2','y2')))
 check(x['lab']['chaos']==j//2);check(x['lab']['complexity']==j%2)
 for hh in [16,64,256]:check(x['lab'][str(hh)]==int(statistics.mean(x['y'][256:256+hh])>0))
 for k,v in x['lab'].items():positive[k]+=v
 for bank in ['batteries','nulls']:
  check(set(x[bank])==set(y[bank])=={f'{n}/{c}' for n in (64,128,256) for c in ('x1','x2','y2')})
  for key in x[bank]:
   f,g=x[bank][key],y[bank][key]
   check(set(f)==set(g)=={'raw','qual','st','warn','status'})
   for k in ('raw','qual','st'):check(set(f[k])==set(g[k])==set(f['raw']) and len(f[k])==29)
   check(f['status']==g['status']);check(f['warn']==g['warn'])
   bank_counts[bank]+=1
   for k in f['raw']:
    check(f['raw'][k]==g['raw'][k]);check(f['qual'][k]==g['qual'][k])
    compared[bank]+=2
    if f['qual'][k] is not None:qual_nonnull[(bank,k)]+=1
    if f['st'][k]!=g['st'][k]:
     check(bank=='nulls' and k=='MaxLyapunov')
     changes[(k,f['st'][k],g['st'][k])]+=1
check(bank_counts=={'batteries':216,'nulls':216});check(sum(changes.values())<=216)
check(all(0<v<24 for v in positive.values()));check(set(positive)=={'16','64','256','chaos','complexity'})
out={'scope':'DEV_ONLY_NO_IMPORT_NO_HELD_NO_FIT','assertions':count,'seals':seals,'groups':len(a0),'batteries':dict(bank_counts),'raw_and_qual_cell_equalities':dict(compared),'status_transitions':[dict(field=k,old=old,new=new,count=n) for (k,old,new),n in sorted(changes.items())],'maxlyap_qual_nonmissing':{b:qual_nonnull[(b,'MaxLyapunov')] for b in ('batteries','nulls')},'labels_positive':dict(positive),'labels_negative':{k:24-v for k,v in positive.items()},'source_diff_single_replacement':True,'original_protocol_prefix_exact':True,'support_limit':'Stored outputs include 29 raw/qualified/status objects, warning and overall status, but do not retain full support or permuted samples. Equality of input supports and permutation seed comes from exact unchanged generation code and separate repair_R1 regeneration assertions, not independent raw permutation replay by this script. No scientific adoption.','important_qualification':'R0 numeric qualified MaxLyapunov values remain present despite REFUSED_UNORDERED status because battery adapter does not enforce this status for numeric qual. R1 metadata fix changes status but leaves both raw and qualified values identical.'}
(V/'B_R1_AUDIT.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out,indent=2))
