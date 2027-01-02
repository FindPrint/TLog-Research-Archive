#!/usr/bin/env python3
"""Independent direct order-index arithmetic against S126 root rank results."""
import argparse,json,math
from fractions import Fraction as F
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('root_results',type=Path);a=p.parse_args()
j=json.loads(a.root_results.read_text());checks=0
for row in j['group_rows']:
 n=row['groups'];alpha=F(row['alpha']);mul=row['low_group_multiplicity'];g=r=0
 for held in range(n):
  # Rank of HELD in the independent population, no reuse of root implementation.
  group_count_below=held
  group_k=math.ceil(n*(1-alpha))
  g+=int(group_count_below<group_k)
  weights=[mul if i<3*n//4 else 1 for i in range(n)]
  total=sum(w for i,w in enumerate(weights) if i!=held)
  row_k=math.ceil((total+1)*(1-alpha))
  below=sum(w for i,w in enumerate(weights) if i<held)
  # If rank exceeds calibration size, threshold is infinite.
  r+=int(row_k>total or below<row_k)
 assert g==row['group_covered'] and r==row['row_covered'];checks+=2
for row in j['multiscale']:
 n=row['groups'];alpha=F(row['alpha']);k=math.ceil(n*(1-alpha))
 vectors=[(i,(i+n//3)%n,(i+2*n//3)%n) for i in range(n)]
 marg=[sum(x[c]<k for x in vectors) for c in range(3)]
 inter=sum(max(x)<k for x in vectors)
 # Group-max rank includes ties conservatively: held score covered iff fewer
 # than k independent groups have strictly smaller max score.
 maxima=[max(x) for x in vectors];group=sum(sum(v<m for v in maxima)<k for m in maxima)
 assert marg==row['marginal_covered'] and inter==row['intersection_pointwise'] and group==row['simultaneous_group_max'];checks+=3
assert set(j['alias'])=={'A','B'} and all(x['exact_set']==['A','B'] for x in j['alias'].values())
checks+=3
print(json.dumps({'checks':checks,'group_rows':len(j['group_rows']),'multiscale':len(j['multiscale']),'scope':'independent rank arithmetic'},sort_keys=True,indent=2))
