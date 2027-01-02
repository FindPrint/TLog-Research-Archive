"""Archived S99-A magnetization: fixed critical chains, shape/cadence controls."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import argparse,hashlib,json,zipfile,csv,io,re,sys,warnings
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from collections import defaultdict
import numpy as np
import run
SHA='a5f66765fb595170b9f2c233917981ec16767a9fbfeda39ffcf36b0ee8f8d195'
def one(args):
 i,name,m=args;rng=np.random.default_rng(12809900+i)
 pat=re.search(r'/D(\d+)_L(\d+)_critical_C(\d+)\.csv',name)
 D,L,chain=map(int,pat.groups())
 rows=[]
 def get(P,backend):
    return run.f3(P,1,10) if backend=='f3' else run.native(P,10)
 for typ,x in [('M',m),('perm',rng.permutation(m)),('white',rng.normal(size=len(m)))]:
    lag1=float(np.corrcoef(x[1:],x[:-1])[0,1])
    for target in (4,8):
       P,mm,tt=run.CORE.f3_takens_embed(x,m=target,tau=1)
       for backend in ('native','f3'):
          res=get(P,backend)
          row=dict(file=name,D=D,L=L,chain=chain,split=name.split('/')[1],type=typ,n=len(x),m=mm,tau=tt,target=target,backend=backend,lag1=lag1,mean=float(np.mean(x)),marginal_exact=bool(np.array_equal(np.sort(m),np.sort(x))),**res)
          rows.append(row)
       if target==8 and typ=='M':
          Q,_,_=run.CORE.f3_takens_embed(-x,m=target,tau=1)
          for backend in ['native','f3']:
            x0=next(r for r in rows if r['type']=='M' and r['target']==8 and r['backend']==backend)
            y=get(Q,backend)
            for f in ('TwoNN','LevinaBickel'):
               a,b=x0[f],y[f]
               x0['negation_'+f]=b
               x0['negation_agreement_'+f]=(a is None and b is None) or (a is not None and b is not None and abs(a-b)<=1e-10*max(1,abs(a),abs(b)))
 z=run.CORE._zscore(m);mm,tt=run.CORE._choose_embed_params(z,m_target=8);P,_=run.CORE.takens_embedding(z,mm,tt)
 val=run.native(P,10)
 auto=dict(file=name,D=D,L=L,chain=chain,m=mm,tau=tt,LevinaBickel=val['LevinaBickel'],status=val['LBstatus'])
 return rows,auto
def main(core,archive,out):
 assert hashlib.sha256(core.read_bytes()).hexdigest()==run.SHA
 assert hashlib.sha256(archive.read_bytes()).hexdigest()==SHA
 with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    mf={line.split()[1]:line.split()[0] for line in z.read('MANIFEST.sha256').decode().splitlines()}
    files=sorted(n for n in z.namelist() if n.startswith('raw/') and '_critical_' in n and n.endswith('.csv'))
    assert len(files)==64
    source=[]
    for i,name in enumerate(files):
       raw=z.read(name);assert hashlib.sha256(raw).hexdigest()==mf[name]
       x=list(csv.DictReader(io.StringIO(raw.decode())));assert len(x)==1024 and all(int(r['t'])==j for j,r in enumerate(x))
       source.append((i,name,np.array([float(r['M']) for r in x])))
 with ProcessPoolExecutor(max_workers=2,initializer=run.init,initargs=(core,)) as e:
    rows=[];auto=[]
    for rr,a in e.map(one,source):rows+=rr;auto.append(a)
 g=defaultdict(list)
 for r in rows:g[f'{r["D"]}:{r["L"]}:{r["type"]}:{r["target"]}:{r["backend"]}'].append(r);g[f'{r["D"]}:all:{r["type"]}:{r["target"]}:{r["backend"]}'].append(r)
 summ={}
 for k,rs in g.items():
    o={}
    for f in ('TwoNN','LevinaBickel'):
      x=[r[f] for r in rs if r[f] is not None]
      o[f]=dict(n=len(rs),available=len(x),median=float(np.median(x)) if x else None,above4=sum(v>4 for v in x),near6_7=sum(6.2<=v<=7.2 for v in x),above_m=sum(v>rs[0]['m'] for v in x))
    summ[k]=o
 out.mkdir(parents=True,exist_ok=True);run.dump(out/'s99_results.json',dict(archive_sha256=SHA,chains=64,rows=len(rows),summaries=summ,auto=auto,negation_all_agree=all(v for r in rows for k,v in r.items() if k.startswith('negation_agreement_')),scope='exploratory archived algorithmic M observations, not physical time or d_c'))
 run.dump(out/'s99_rows.json',rows)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--core',type=Path,required=True);p.add_argument('--archive',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();main(a.core,a.archive,a.out)
