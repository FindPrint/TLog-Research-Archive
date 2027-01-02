import argparse,collections,itertools
from pathlib import Path
import numpy as np,json
from catalogue import signature
from measure import dump
from analyze import NAMES
def main():
 p=argparse.ArgumentParser();p.add_argument('raw',type=Path);p.add_argument('input',type=Path);p.add_argument('out',type=Path);a=p.parse_args();z=np.load(a.raw,allow_pickle=False);rows=json.loads(a.input.read_text());sigs=[signature(r) for r in rows]
 th={}
 for r,sg in zip(rows,sigs):
  if r['split']=='DEV' and r['kind']=='principal' and r['label']==6:
   for k,s in sg.items():
    if s['status']=='NUMERIC':th.setdefault((r['family'],*k),[]).append(abs(s['delta']))
 maxima={k:max(v) for k,v in th.items()};diag=[];c5=[];c6=[]
 for r,sg in zip(rows,sigs):
  if r['kind']!='principal':continue
  i=r['record']
  motifs=[]
  for f in NAMES:
   flags=[]
   for n in (48,80,128):
    k=(r['family'],n,f);s=sg[n,f];v=s['delta']
    flags.append(int(np.sign(v)) if k in maxima and s['status']=='NUMERIC' and abs(v)>maxima[k] else 0)
   if any(flags[j] and flags[j+1] for j in (0,1)):motifs.append({'field':f,'signs':flags})
  diag.append({k:r[k] for k in ('record','group','split','label','family','level','context')}|{'motifs':motifs,'qualified_numeric':sum(s['status']=='NUMERIC' for s in sg.values())})
  if r['family']==4:
   vs=[]
   for j in (0,1):
    x=z['observed'][i,j];q=z['control'][i,j];d=(x-x.mean());b=q-q.mean();den=np.linalg.norm(d)*np.linalg.norm(b)
    vs.append(float(d@b/den) if np.isfinite(x).all() and den else None)
   c5.append({k:r[k] for k in ('group','split','label','level','context')}|{'correlations':vs,'delta':vs[1]-vs[0] if None not in vs else None})
  if r['family']==5:c6.append({k:r[k] for k in ('group','split','label','level','context')}|{'oracle_finite_lyapunov_PRE_POST':z['oracle'][i].tolist()})
 summary={};directions={}
 for split in ('DEV','CAL','HELD','TRANSFER'):
  for fam in range(6):
   for lab in (fam,6):
    rs=[r for r in diag if r['split']==split and r['family']==fam and r['label']==lab]
    summary[f'{split}|{fam}|{lab}']={'groups':len(rs),'motif_groups':sum(bool(r['motifs']) for r in rs),'motifs':sum(len(r['motifs']) for r in rs)}
    for n in (48,80,128):
     for f in NAMES:
      vv=[sigs[r['record']][n,f]['delta'] for r in rs];v=[a for a in vv if isinstance(a,(int,float))]
      directions[f'{split}|{fam}|{lab}|{n}|{f}']={'values':vv,'up':sum(a>0 for a in v),'down':sum(a<0 for a in v),'zero':sum(a==0 for a in v),'median_delta':float(np.median(v)) if v else None}
 dump(a.out,{'thresholds':{'|'.join(map(str,k)):{'max_abs':v,'count':len(th[k])} for k,v in maxima.items()},'records':diag,'summary':summary,'directions':directions,'c5_external':c5,'c6_oracle':c6})
if __name__=='__main__':main()
