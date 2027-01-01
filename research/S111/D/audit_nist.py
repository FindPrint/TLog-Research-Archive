#!/usr/bin/env python3
"""S111-D: replay exact interval arithmetic, no fitted model; stdlib only."""
import argparse, csv, hashlib, json, math
from pathlib import Path
from fractions import Fraction as F
from decimal import Decimal, localcontext
from collections import Counter

EXPECTED={
 'Readme.txt':(4054,'cc098b623ecb91bf813ceb52c74a1c43c06f704995425e7b29fadd9412760744'),
 'Fig1_data.csv':(71330,'73f588e6a5f1b5068b00e58d5b0e102268bb2d992f51d01ff51fd3e8e562eac5'),
 'Fig2_data.csv':(47412,'570a7a8aa7a868d047fb2e6400c3cedf3d9ff7c4429e0750ea459aeba8dc165a')}
LIMIT=F('2.37')
DIRECTIONS=('forward','backward')
checks=0
def check(x):
 global checks
 if not x: raise AssertionError('REPLAY_CONTROL_FAILED')
 checks+=1

def d(x):
 with localcontext() as ctx:
  ctx.prec=100
  return Decimal(x.numerator)/Decimal(x.denominator)

def s(x):
 return format(d(x),'f') if isinstance(x,F) else str(x)

def sign(l,u):
 check(l<=u)
 return 'positive' if l>0 else ('negative' if u<0 else 'zero_exact' if l==u==0 else 'unresolved')

def write_table(path, rows):
 with path.open('w',newline='',encoding='utf-8') as fh:
  w=csv.DictWriter(fh,fieldnames=list(rows[0]),lineterminator='\n')
  w.writeheader();w.writerows(rows)

def read_csv(path, expected_headers):
 with path.open(newline='',encoding='utf-8') as fh:
  rr=csv.reader(fh)
  description=next(rr);headers=next(rr)
  # Description may contain commas, but only second row is the contract.
  check(headers==expected_headers)
  result={}
  previous=F(0)
  for line in rr:
   check(len(line)==len(headers)); vals=tuple(F(Decimal(x.strip())) for x in line)
   check(vals[0]>previous)
   previous=vals[0]
   result[vals[0]]=vals[1:]
  check(bool(result));return result

def main(source,out):
 global checks
 checks=0
 out.mkdir(parents=True,exist_ok=True)
 source_info={}
 for name,(size,sha) in EXPECTED.items():
  blob=(source/name).read_bytes()
  check(len(blob)==size);check(hashlib.sha256(blob).hexdigest()==sha)
  source_info[name]={'size':size,'sha256':sha}
 headers1=['Frequency (GHz)']+[f'Average PSD at {x} mA DC Bias (dBc/Hz)' for x in ('-3','-2.5','-2','-1.5','-1','-0.5','0','0.5','1','1.5','2','2.5','3')]
 headers2=['Frequency (GHz)']
 for k in DIRECTIONS:
  for t in ('meas','calc'):
   h=f'|J_{t}_{k}(f)-J_calc_{k}(0)|';headers2.extend((h+' (dB)','Unc('+h+') (dB)'))
 fig1=read_csv(source/'Fig1_data.csv',headers1)
 fig2=read_csv(source/'Fig2_data.csv',headers2)
 check(list(fig1)==list(fig2))
 cutoff_pairs = [(f,g) for f,g in zip(fig1,list(fig1)[1:]) if f<=LIMIT<g]
 check(len(cutoff_pairs)==1)
 f0,f1=cutoff_pairs[0]
 boundary=[]
 for bias,a,b in zip(headers1[1:],fig1[f0],fig1[f1]):
  delta=b-a
  check(d(b)-d(a)==d(delta))
  boundary.append({'bias_label':bias,'f_low_GHz':s(f0),'f_high_GHz':s(f1),'delta_dB':s(delta),'sign':sign(delta,delta),'uncertainty_declared':False})
 write_table(out/'psd_boundary.csv',boundary)
 points=[]; pair_rows=[]; band_info={}
 intervals={}
 for i,k in enumerate(DIRECTIONS):
  tab={}
  for f,vals in fig2.items():
   m,um,c,uc=vals[4*i:4*i+4]
   check(um>=0 and uc>=0)
   r=m-c; e=um+uc; lo=r-e; hi=r+e
   # Independent expression via Decimal endpoints of both direct bands.
   check(d(lo)==(d(m)-d(um))-(d(c)+d(uc)))
   check(d(hi)==(d(m)+d(um))-(d(c)-d(uc)))
   check(d(lo)<=d(r)<=d(hi))
   tab[f]=(r,lo,hi)
   points.append({'direction':k,'f_GHz':s(f),'residual_dB':s(r),'interval_low_dB':s(lo),'interval_high_dB':s(hi),'conditional_sign':sign(lo,hi)})
  intervals[k]=tab
  for b in (2,4,8):
   for f,(r,lo,hi) in tab.items():
    g=f*b
    if g not in tab:continue
    r2,lo2,hi2=tab[g]
    change=r2-r;L=lo2-hi;U=hi2-lo
    check(d(change)==d(r2)-d(r))
    check(d(L)==d(lo2)-d(hi))
    check(d(U)==d(hi2)-d(lo))
    check(L<=change<=U)
    # Unit invariance of scale and common additive nuisance cancellation.
    check((1000*g)/(1000*f)==b)
    for nuisance in (F(-100),F(7,3),F(100)):
     check((r2+nuisance)-(r+nuisance)==change)
     check((lo2+nuisance)-(hi+nuisance)==L)
     check((hi2+nuisance)-(lo+nuisance)==U)
    category='cross_pattern' if f<=LIMIT<g else ('lower_pattern' if g<=LIMIT else 'upper_pattern')
    pair_rows.append({'direction':k,'scale_b':b,'f_GHz':s(f),'bf_GHz':s(g),'delta_residual_dB':s(change),'interval_low_dB':s(L),'interval_high_dB':s(U),'slope_dB_per_ln_scale':format(float(change)/math.log(b),'.12g'),'conditional_sign':sign(L,U),'pattern_segment':category})
 write_table(out/'residual_intervals.csv',points)
 write_table(out/'scale_contrasts.csv',pair_rows)
 def intersection(tab):
  low=max(x[1] for x in tab);up=min(x[2] for x in tab);overlap=low<=up
  # For 1D intervals, pairwise intersection equivalent to global.
  # Check by alternative extrema order (all values rational), without numerical epsilon.
  check(overlap==all(x[1]<=y[2] for x in tab for y in tab))
  return {'n':len(tab),'max_lower_dB':s(low),'min_upper_dB':s(up),'compatible_constant_offset':overlap}
 for k in (*DIRECTIONS,'both'):
  for segment in ('all','lower','upper'):
   tab=[t for kk in DIRECTIONS if k in ('both',kk) for f,t in intervals[kk].items() if segment=='all' or (f<=LIMIT if segment=='lower' else f>LIMIT)]
   band_info[k+':'+segment]=intersection(tab)
 by_dir={k:dict(Counter(x['conditional_sign'] for x in points if x['direction']==k)) for k in DIRECTIONS}
 by_b={f'{k}:{b}':dict(Counter(x['conditional_sign'] for x in pair_rows if x['direction']==k and x['scale_b']==b)) for k in DIRECTIONS for b in (2,4,8)}
 by_segment={f'{k}:{q}':dict(Counter(x['conditional_sign'] for x in pair_rows if x['direction']==k and x['pattern_segment']==q)) for k in DIRECTIONS for q in ('cross_pattern','lower_pattern','upper_pattern')}
 summary={'source_doi':'10.18434/mds2-4078','version':'1.0.0','source_files':source_info,'source_readme_doi_discrepancy':'README blank DOI header, citation points to distinct dataset mds2-3156, PDR/data.gov match 4078 and SHA','mode':'DESCRIPTIVE_CONDITIONAL_NOT_CONFIRMED','frequency_count':len(fig1),'exact_frequency_range_GHz':[s(min(fig1)),s(max(fig1))],'point_interval_rows':len(points),'paired_scale_rows':len(pair_rows),'point_sign_counts_by_direction':by_dir,'scale_sign_counts_by_direction_and_b':by_b,'scale_sign_counts_by_pattern':by_segment,'hypothetical_common_offset_intersections':band_info,'psd_boundary':{'f_low_GHz':s(f0),'f_high_GHz':s(f1),'bias_columns':len(boundary),'sign_counts':dict(Counter(x['sign'] for x in boundary)),'delta_dB_range':[s(min(F(x['delta_dB']) for x in boundary)),s(max(F(x['delta_dB']) for x in boundary))]},'checks':checks,'uncertainties':'Expanded k=2 bands, not simultaneous confidence or deterministic; no covariance/replicate IDs','physical_reference_R_scored':False,'prediction_scored':False,'independence_verified':False}
 (out/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2,sort_keys=True)+'\n',encoding='utf-8')
 print(json.dumps(summary,ensure_ascii=False,indent=2,sort_keys=True))
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('--source',type=Path,default=Path('source'))
 p.add_argument('--out',type=Path,default=Path('results'))
 a=p.parse_args();main(a.source,a.out)
