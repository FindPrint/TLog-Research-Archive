"""Directional atlas: nonfuture signed changes, opposite signs, global null motifs."""
import argparse,collections,itertools,json
from pathlib import Path
import numpy as np,analyze
from measure import dump
def main():
 p=argparse.ArgumentParser();p.add_argument('measurements',type=Path);p.add_argument('out',type=Path);a=p.parse_args();rows=json.loads(a.measurements.read_text());X,th=analyze.features(rows);s=collections.defaultdict(list);pair=collections.Counter();counts=collections.defaultdict(list)
 for r,x in zip(rows,X):
  t=r['time'];key=(r['split'],r['family'],r['label'],r['context'],t)
  counts[key].append((x['cascade_count','all','motif_count'],x['cascade_count','all','qualified_count']))
  for n in ('48','80','128'):
   for f in analyze.NAMES:
    v=x['signed_time',n,f];s[(r['split'],r['family'],r['label'],t,n,f)].append(v)
   for a0,b0 in itertools.combinations(analyze.NAMES,2):
    u,v=x['signed_time',n,a0],x['signed_time',n,b0]
    if analyze.numeric(u) and analyze.numeric(v) and u and v:pair[(r['split'],r['family'],r['label'],t,n,a0,b0,'same' if np.sign(u)==np.sign(v) else 'opposed')]+=1
 summary={}
 for key,v in s.items():
  num=[x for x in v if analyze.numeric(x)]
  summary['|'.join(map(str,key))]={'values':v,'up':sum(x>0 for x in num),'down':sum(x<0 for x in num),'zero':sum(x==0 for x in num),'median':float(np.median(num)) if num else None}
 # Count worlds where at least one two-step motif occurred across past-only decision times.
 byworld=collections.defaultdict(list)
 for r,x in zip(rows,X):byworld[r['record']].append(x['cascade_count','all','motif_count'])
 agg={}
 for sp in ('DEV','CAL','HELD','TRANSFER'):
  for label in (0,1):
   rec=[r for r in rows if r['split']==sp and r['label']==label and r['time']==127]
   agg[f'{sp}|{label}']={'worlds':len(rec),'any_motif':sum(any(byworld[r['record']]) for r in rec),'motifs_total':sum(sum(byworld[r['record']]) for r in rec)}
 dump(a.out,{'thresholds_DEV':{'|'.join(k):v for k,v in th.items()},'direction_atlas':summary,'pairs':{'|'.join(map(str,k)):v for k,v in pair.items()},'motif_counts_by_context':{'|'.join(map(str,k)):{'rows':len(v),'motif_any':sum(a>0 for a,b in v),'motifs':sum(a for a,b in v),'qualified':sum(b for a,b in v)} for k,v in counts.items()},'motif_worlds':agg,'scope':'descriptive and past-only; no causal cascade'})
if __name__=='__main__':main()
