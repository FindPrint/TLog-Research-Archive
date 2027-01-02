#!/usr/bin/env python3
import argparse,json,math,hashlib
from pathlib import Path
from collections import defaultdict
import numpy as np
def dump(p,o):Path(p).write_text(json.dumps(o,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
def score(rows,apparent=False):
    valid=[r for r in rows if r['probability'] is not None];n=len(rows);k=len(valid)
    if not k:return {'n':n,'covered':0}
    p=np.array([r['probability'] for r in valid]);y=np.array([(r['label']+1)%3 if apparent and r['context']=='hidden_bias' else r['label'] for r in valid])
    o=np.eye(3)[y]
    return {'n':n,'covered':k,'accuracy':float((p.argmax(1)==y).mean()),'brier':float(((p-o)**2).sum(1).mean())}
def main():
    p=argparse.ArgumentParser();p.add_argument('raw',type=Path);p.add_argument('output',type=Path);a=p.parse_args();z=np.load(a.raw,allow_pickle=False)
    out=[];checks=0
    for g in range(54):
      for lab in range(3):
        cx=str(z['context'][g]);raw=z['raw'][g,lab];mf=z['fixed'][g,lab];mc=z['mobile'][g,lab];vv=z['valid'][g,lab]
        for n in (32,64,128):
          for typ in ('displacement','slope'):
            q={'group':g,'split':'DEV' if g<24 else 'HELD','label':lab,'context':cx,'n':n,'type':typ,'probability':None,'vectors':None}
            if vv.all():
                r=raw[:n];rel=r-mf[:n];res=r-mc[:n];arr=np.stack([res,rel-res,r-rel],axis=0)
                assert np.max(abs(arr.sum(axis=0)-r))<1e-12;checks+=1
                if typ=='displacement':v=arr[:,-1]-arr[:,0]
                else:
                    t=np.arange(n)-((n-1)/2);v=(arr*t[None,:,None]).sum(axis=1)/(t@t)
                e=(v*v).sum(1)
                # Exact unit-axis quarter-turn (up to signed zero), no change in energy.
                assert np.array_equal((v[:,[1,0]]**2).sum(1),e);checks+=1
                q['vectors']=v.tolist();q['energies']=e.tolist();q['probability']=(e/e.sum()).tolist() if e.sum()>0 else None
            out.append(q)
    agg={}
    for split in ('DEV','HELD'):
      for n in (32,64,128):
       for typ in ('displacement','slope'):
        rows=[r for r in out if r['split']==split and r['n']==n and r['type']==typ]
        for cx in sorted(set(r['context'] for r in rows)) + ['all']:
            keep=[r for r in rows if cx=='all' or r['context']==cx]
            v=score(keep)
            if cx=='hidden_bias':v['apparent_allocation']=score(keep,True)
            agg[f'{split}|{n}|{typ}|{cx}']=v
    dump(a.output,{'scope':'post-HELD exploratory, declared reference decomposition only; not independent confirmation','checks':checks,'metrics':agg,'predictions':out})
if __name__=='__main__':main()
