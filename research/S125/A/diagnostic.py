"""Pre-registered descriptive direction and cascade atlas (no causal inference)."""
import argparse,itertools,collections,json
from pathlib import Path
import numpy as np
from measure import AVAILABLE,dump
from analyze import FAMILIES,NAMES
def delta(r,n,f):
    q=r['views']['PRE'][str(n)]['fields'][f];p=r['views']['POST'][str(n)]['fields'][f]
    if q['status'] not in AVAILABLE or p['status'] not in AVAILABLE:return None
    a,b=q['value'],p['value']
    if isinstance(a,(float,int)) and isinstance(b,(float,int)) and not isinstance(a,bool) and not isinstance(b,bool):return float(b-a)
    if isinstance(a,str) and isinstance(b,str):return a+'->'+b
    return None
def sign(v):return int(np.sign(v))
def main():
 p=argparse.ArgumentParser();p.add_argument('raw',type=Path);p.add_argument('meas',type=Path);p.add_argument('output',type=Path);a=p.parse_args();rows=json.loads(a.meas.read_text());z=np.load(a.raw,allow_pickle=False)
 D=[{(n,f):delta(r,n,f) for n in (48,80,128) for f in NAMES} for r in rows]
 maxima={}
 for r,d in zip(rows,D):
  if r['split']=='DEV' and r['label']==6 and r['kind']=='principal':
   for k,v in d.items():
    if isinstance(v,(int,float)):maxima.setdefault(k,[]).append(abs(v))
 thresholds={k:max(v) for k,v in maxima.items()}
 atlas={};cascades=[];summ={};pairs=collections.Counter()
 for r,d in zip(rows,D):
  if r['split']!='HELD' or r['kind']!='principal':continue
  kk=(r['label'],r['level'],r['context'])
  motif=[]
  for f in NAMES:
    sq=[d[(n,f)] for n in (48,80,128)]
    flags=[sign(v) if isinstance(v,(int,float)) and (n,f) in thresholds and abs(v)>thresholds[n,f] else 0 for n,v in zip((48,80,128),sq)]
    if any(flags[j] and flags[j+1] for j in (0,1)):motif.append({'field':f,'signs':flags})
  cascades.append({'group':r['group'],'label':r['label'],'context':r['context'],'level':r['level'],'motifs':motif})
  for n in (48,80,128):
   for f in NAMES:
    atlas.setdefault(kk+(n,f),[]).append(d[n,f])
   for f,g in itertools.combinations(NAMES,2):
    a0,b0=d[n,f],d[n,g]
    if isinstance(a0,(int,float)) and isinstance(b0,(int,float)) and a0 and b0:pairs[(r['label'],r['context'],n,f,g,'same' if np.sign(a0)==np.sign(b0) else 'opposite')]+=1
 # Report per-field direction (held nominal+declared, strong and weak separate).
 dirsum={}
 for lab in range(7):
  for level in (0,1):
   for n in (48,80,128):
    for f in NAMES:
     vs=[delta(r,n,f) for r in rows if r['split']=='HELD' and r['kind']=='principal' and r['label']==lab and r['level']==level and r['context'] in ('nominal','orientation_declared')]
     nums=[v for v in vs if isinstance(v,(float,int))]
     dirsum[f'{lab}|{level}|{n}|{f}']={'values':vs,'numeric':len(nums),'up':sum(v>0 for v in nums),'down':sum(v<0 for v in nums),'zero':sum(v==0 for v in nums),'median_delta':float(np.median(nums)) if nums else None}
 for lab in range(7):
  for c in ('nominal','orientation_declared','hidden_gain_drift','quantized'):
   rs=[r for r in cascades if r['label']==lab and r['context']==c];summ[f'{lab}|{c}']={'groups':len(rs),'any_cascade':sum(bool(r['motifs']) for r in rs),'n_cascades':sum(len(r['motifs']) for r in rs)}
 c5=[];c6=[]
 for i,r in enumerate(rows):
  if r['kind']!='principal':continue
  if r['label']==4:
   vals=[]
   for j in (0,1):
    y=z['observed'][i,j];c=z['control'][i,j]
    a0=y-y.mean();b0=c-c.mean();den=np.linalg.norm(a0)*np.linalg.norm(b0);vals.append(float(a0@b0/den) if den else None)
   c5.append({'group':r['group'],'split':r['split'],'level':r['level'],'context':r['context'],'corr_pre_post':vals,'delta':vals[1]-vals[0] if None not in vals else None})
  if r['label']==5:c6.append({'group':r['group'],'split':r['split'],'level':r['level'],'context':r['context'],'true_r':[3.2,(3.55,3.93)[r['level']]],'oracle_lyapunov_pre_post':z['oracle'][i].tolist()})
 dump(a.output,{'thresholds':{'|'.join(map(str,k)):{'maximum':v,'count':len(maxima[k])} for k,v in thresholds.items()},'cascades':cascades,'cascade_summary':summ,'directions':dirsum,'pairs':{'|'.join(map(str,k)):v for k,v in pairs.items()},'c5_external_control':c5,'c6_oracle':c6})
if __name__=='__main__':main()
