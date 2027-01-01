#!/usr/bin/env python3
"""Recalcul indépendant de toutes les tables S111-D, exclusivement Decimal."""
import argparse
import csv
import hashlib
import json
from collections import Counter
from decimal import Decimal as D, getcontext
from itertools import combinations
from pathlib import Path
getcontext().prec=100

ncheck=0
def ok(condition):
 global ncheck
 if not condition:raise AssertionError('Échec du contre-audit')
 ncheck+=1

def read_raw(p):
 with p.open(newline='',encoding='utf-8') as h:
  rd=csv.reader(h);next(rd);hdr=next(rd)
  rows=[[D(v) for v in row] for row in rd]
 return hdr,rows

def load_out(p):
 with p.open(newline='',encoding='utf-8') as h:return list(csv.DictReader(h))

def code(a,b):
 return 'negative' if b<0 else 'positive' if a>0 else 'zero_exact' if a==b==0 else 'unresolved'

def main(source,results,out):
 global ncheck
 ncheck=0
 summary=json.loads((results/'summary.json').read_text())
 for name,rec in summary['source_files'].items():
  data=(source/name).read_bytes()
  ok(len(data)==rec['size']);ok(hashlib.sha256(data).hexdigest()==rec['sha256'])
 headers1,raw1=read_raw(source/'Fig1_data.csv')
 _,raw2=read_raw(source/'Fig2_data.csv')
 psd=load_out(results/'psd_boundary.csv')
 ri=load_out(results/'residual_intervals.csv')
 pair=load_out(results/'scale_contrasts.csv')
 ok(len(raw1)==len(raw2)==summary['frequency_count'])
 g1={row[0]:row[1:] for row in raw1};g2={row[0]:row[1:] for row in raw2}
 ok(len(g1)==len(g2)==len(raw1)==len(raw2));ok(set(g1)==set(g2))
 dirs=('forward','backward')
 rawres={}
 ri_keys={(x['direction'],D(x['f_GHz'])):x for x in ri}
 ok(len(ri_keys)==len(ri)==2*len(g2))
 for f,row in g2.items():
  for off,k in zip((0,4),dirs):
   m,um,c,uc=row[off:off+4]
   z=m-c;u=um+uc;l=z-u;h=z+u
   x=ri_keys[k,f]
   ok(D(x['residual_dB'])==z);ok(D(x['interval_low_dB'])==l);ok(D(x['interval_high_dB'])==h)
   ok(x['conditional_sign']==code(l,h))
   rawres[k,f]=(m,um,c,uc)
 # Enumerate via a DIFFERENT pair traversal from the principal implementation.
 pair_keys={(x['direction'],D(x['f_GHz']),D(x['bf_GHz'])):x for x in pair}
 ok(len(pair_keys)==len(pair))
 seen=set()
 for f,g in combinations(sorted(g2),2):
  scale=g/f
  if scale not in (D(2),D(4),D(8)):continue
  for k in dirs:
   key=k,f,g
   seen.add(key);x=pair_keys[key]
   ma,uma,ca,uca=rawres[k,f];mb,umb,cb,ucb=rawres[k,g]
   delta=(mb-ma)-(cb-ca)
   w=uma+uca+umb+ucb
   ok(int(x['scale_b'])==int(scale))
   ok(D(x['delta_residual_dB'])==delta)
   ok(D(x['interval_low_dB'])==delta-w)
   ok(D(x['interval_high_dB'])==delta+w)
   ok(x['conditional_sign']==code(delta-w,delta+w))
   # Slope printed as display-only decimal rounding, precision tolerance.
   slope=delta/scale.ln()
   ok(abs(D(x['slope_dB_per_ln_scale'])-slope)<=max(D('1e-14'),abs(slope)*D('6e-12')))
 ok(set(pair_keys)==seen)
 q=D('2.37');fl=max(f for f in g1 if f<=q);fr=min(f for f in g1 if f>q)
 ok(len(psd)==13)
 vals=[]
 for i,x in enumerate(psd):
  delta=g1[fr][i]-g1[fl][i];vals.append(delta)
  ok(D(x['f_low_GHz'])==fl);ok(D(x['f_high_GHz'])==fr)
  ok(x['bias_label']==headers1[i+1]);ok(D(x['delta_dB'])==delta)
  ok(x['sign']==code(delta,delta))
 for k in (*dirs,'both'):
  for sub in ('all','lower','upper'):
   tab=[x for x in ri if k in ('both',x['direction']) and (sub=='all' or (D(x['f_GHz'])<=q if sub=='lower' else D(x['f_GHz'])>q))]
   i=summary['hypothetical_common_offset_intersections'][k+':'+sub]
   L=max(D(x['interval_low_dB']) for x in tab);U=min(D(x['interval_high_dB']) for x in tab)
   ok(L==D(i['max_lower_dB']));ok(U==D(i['min_upper_dB']))
   ok(len(tab)==i['n']);ok((L<=U)==i['compatible_constant_offset'])
   if L<=U:
    mid=(L+U)/2
    for x in tab:ok(D(x['interval_low_dB'])<=mid<=D(x['interval_high_dB']))
   else:
    # Construct two incompatible frequency-direction marginal intervals.
    a=max(tab,key=lambda x:D(x['interval_low_dB']));b=min(tab,key=lambda x:D(x['interval_high_dB']))
    ok(D(a['interval_low_dB'])>D(b['interval_high_dB']))
 for k in dirs:
  ok(dict(Counter(x['conditional_sign'] for x in ri if x['direction']==k))==summary['point_sign_counts_by_direction'][k])
  for b in (2,4,8):
   ok(dict(Counter(x['conditional_sign'] for x in pair if x['direction']==k and int(x['scale_b'])==b))==summary['scale_sign_counts_by_direction_and_b'][k+':'+str(b)])
 output={'status':'PASS','independent_assertions':ncheck,'tables':3,'direction_rows':len(ri),'scale_rows':len(pair),'psd_rows':len(psd),'source_files_verified':len(summary['source_files'])}
 out.write_text(json.dumps(output,indent=2,sort_keys=True)+'\n',encoding='utf-8')
 print(json.dumps(output,indent=2,sort_keys=True))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--source',type=Path,default=Path('source'));p.add_argument('--results',type=Path,default=Path('results'));p.add_argument('--out',type=Path,default=Path('results/audit_independant.json'));a=p.parse_args();main(a.source,a.results,a.out)
