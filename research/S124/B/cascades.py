"""Descriptive max-null signed change and overlapping-prefix cascades."""
import argparse,json,collections
import numpy as np
from measure import dump,AVAILABLE
from pathlib import Path
def features(x):
    out={}
    for view,v in x['views'].items():
      for axis in ('0','1'):
       for a,b in ((48,80),(80,128)):
        fa=v[str(a)][axis]['fields'];fb=v[str(b)][axis]['fields']
        for k in fa:
          q,r=fa[k],fb[k];o=q['value'];p=r['value']
          if q['status'] in AVAILABLE and r['status'] in AVAILABLE and isinstance(o,(float,int)) and isinstance(p,(float,int)) and not isinstance(o,bool) and not isinstance(p,bool):out[(view,axis,k,a)]=float(p-o)
    return out
def main():
 p=argparse.ArgumentParser();p.add_argument('input',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
 rows=json.loads(a.input.read_text());x=[features(r) for r in rows];maxima={};cnt=collections.Counter()
 for r,ds in zip(rows,x):
  if r['group']<32 and r['ratio']==0:
   for k,v in ds.items():maxima[k]=max(maxima.get(k,0),abs(v));cnt[k]+=1
 result=[]
 for r,ds in zip(rows,x):
  flags={k:int(np.sign(v)) if abs(v)>maxima[k] else 0 for k,v in ds.items() if k in maxima}
  casc=[]
  for k,v in flags.items():
   if k[-1]==48 and v and flags.get(k[:3]+(80,),0):casc.append({'field':k[2],'view':k[0],'axis':k[1],'directions':[v,flags[k[:3]+(80,)]]})
  result.append({'group':r['group'],'label':r['label'],'ratio':r['ratio'],'context':r['context'],'qualified':len(flags),'excursions':sum(v!=0 for v in flags.values()),'cascades':casc})
 summary={}
 for ratio in (0,.5,2,8):
  for cx in ('nominal','rotation_declared','missing_marker','hidden_bias'):
   rs=[r for r in result if r['group']>=32 and r['ratio']==ratio and r['context']==cx]
   summary[f'{ratio}|{cx}']={'worlds':len(rs),'any_cascade':sum(bool(r['cascades']) for r in rs),'cascade_count':sum(len(r['cascades']) for r in rs),'qualified_signs':sum(r['qualified'] for r in rs)}
 dump(a.out,{'thresholds':{'|'.join(map(str,k)):{'maximum':v,'n_DEV_null':cnt[k]} for k,v in maxima.items()},'summary':summary,'rows':result})
if __name__=='__main__':main()
