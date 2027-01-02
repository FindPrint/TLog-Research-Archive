"""Signed temporal-prefix atlas and pulse CSD diagnostics; descriptive only."""
import argparse,collections,itertools
from pathlib import Path
import numpy as np,json
from measure import dump,AVAILABLE
from analyze import NAMES
def get_delta(r,role,a,b,f):
 q=r['views'][role][str(a)]['fields'][f];p=r['views'][role][str(b)]['fields'][f]
 x,y=q['value'],p['value']
 if q['status'] not in AVAILABLE or p['status'] not in AVAILABLE:return None
 if isinstance(x,(int,float)) and isinstance(y,(int,float)) and not isinstance(x,bool) and not isinstance(y,bool):return float(y-x)
 if isinstance(x,str) and isinstance(y,str):return x+'->'+y
 return None
def main():
 p=argparse.ArgumentParser();p.add_argument('raw',type=Path);p.add_argument('input',type=Path);p.add_argument('out',type=Path);a=p.parse_args();z=np.load(a.raw,allow_pickle=False);rows=json.loads(a.input.read_text())
 dd=[{(role,n,m,f):get_delta(r,role,n,m,f) for role in ('PASSIVE','RESPONSE') for n,m in ((48,80),(80,128)) for f in NAMES} for r in rows]
 th={}
 for r,d in zip(rows,dd):
  if r['split']=='DEV' and r['kind']=='principal' and r['label']==0:
   for k,v in d.items():
    if isinstance(v,(int,float)):th.setdefault((r['family'],*k),[]).append(abs(v))
 maxima={k:max(v) for k,v in th.items()};diag=[];pairs=collections.Counter();groupdiag=[]
 for r,d in zip(rows,dd):
  if r['kind']!='principal':continue
  flags={k:int(np.sign(v)) if isinstance(v,(int,float)) and abs(v)>maxima[(r['family'],*k)] else 0 for k,v in d.items() if (r['family'],*k) in maxima and isinstance(v,(int,float))}
  motifs=[]
  for role in ('PASSIVE','RESPONSE'):
   for f in NAMES:
    a0=flags.get((role,48,80,f),0);b0=flags.get((role,80,128,f),0)
    if a0 and b0:motifs.append({'role':role,'field':f,'signs':[a0,b0]})
   for n,m in ((48,80),(80,128)):
    for f,h in itertools.combinations(NAMES,2):
     a0=d[role,n,m,f];b0=d[role,n,m,h]
     if isinstance(a0,(int,float)) and isinstance(b0,(int,float)) and a0 and b0:pairs[(r['split'],r['family'],r['label'],role,n,m,f,h,'same' if np.sign(a0)==np.sign(b0) else 'opposite')]+=1
  diag.append({k:r[k] for k in ('record','group','split','label','family','level','context')}|{'motifs':motifs,'qualified_numeric':sum(isinstance(v,(int,float)) for v in d.values())})
 for g in range(84):
  a0,b0=[r for r in rows if r['group']==g]
  i0,i1=a0['record'],b0['record']
  d={}
  for n in (48,80,128):
   v0=a0['views']['PASSIVE'][str(n)]['direct'];v1=b0['views']['PASSIVE'][str(n)]['direct']
   d[str(n)]={'lag1_diff':v1['lag1']-v0['lag1'] if v0['lag1'] is not None and v1['lag1'] is not None else None,'variance_diff':v1['sd']**2-v0['sd']**2 if v0['sd'] is not None and v1['sd'] is not None else None,'recovery_NULL':a0['recovery'][str(n)],'recovery_EVENT':b0['recovery'][str(n)]}
  groupdiag.append({k:a0[k] for k in ('group','split','family','level','context')}|{'scales':d,'parameter_at_pulse':[z['parameter'][i,32].item() for i in (i0,i1)],'parameter_before_cutoff':[z['parameter'][i,127].item() for i in (i0,i1)],'parameter_event':[z['parameter'][i,144].item() for i in (i0,i1)]})
 summary={};directions={}
 for sp in ('DEV','CAL','HELD','TRANSFER'):
  for fam in range(6):
   for label in (0,1):
    rr=[r for r in diag if r['split']==sp and r['family']==fam and r['label']==label]
    summary[f'{sp}|{fam}|{label}']={'n':len(rr),'any_motif':sum(bool(r['motifs']) for r in rr),'passive_motif':sum(any(v['role']=='PASSIVE' for v in r['motifs']) for r in rr),'response_motif':sum(any(v['role']=='RESPONSE' for v in r['motifs']) for r in rr),'total_motifs':sum(len(r['motifs']) for r in rr)}
    for role in ('PASSIVE','RESPONSE'):
     for n,m in ((48,80),(80,128)):
      for f in NAMES:
       v=[dd[r['record']][role,n,m,f] for r in rr];num=[x for x in v if isinstance(x,(int,float))]
       directions[f'{sp}|{fam}|{label}|{role}|{n}|{m}|{f}']={'values':v,'up':sum(x>0 for x in num),'down':sum(x<0 for x in num),'zero':sum(x==0 for x in num),'median_delta':float(np.median(num)) if num else None}
 dump(a.out,{'thresholds':{'|'.join(map(str,k)):{'max_abs':v,'count':len(th[k])} for k,v in maxima.items()},'records':diag,'summary':summary,'directions':directions,'pair_group_CSD':groupdiag,'pairs':{'|'.join(map(str,k)):v for k,v in pairs.items()}})
if __name__=='__main__':main()
