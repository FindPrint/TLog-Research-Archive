"""Independent exact interval arithmetic, calibration rank, and aggregate replay review."""
import argparse,json,math
from collections import defaultdict,Counter
from pathlib import Path
from fractions import Fraction as F
from itertools import product
import numpy as np
def main(src,out):
    d=json.loads((src/'results.json').read_text());inp=json.loads((src/'inputs.json').read_text());ledger=json.loads((src/'ledger.json').read_text())
    checks=0
    def ck(v):
      nonlocal checks
      assert bool(v);checks+=1
    def near(a,b):return math.isclose(a,b,abs_tol=2e-13,rel_tol=2e-13)
    ids={k:set(r['g'] for r in v) for k,v in inp.items()}
    for a,b in product(ids,repeat=2):
      if a!=b:ck(not ids[a]&ids[b])
    ck([len(ids[k]) for k in ('dev','cal','held')]==[120,80,1200])
    for k,v in inp.items():
      g=defaultdict(list)
      for r in v:g[r['g']].append(r)
      for rr in g.values():ck(len(rr)==2 and rr[0]['label']==0 and rr[1]['label']>0 and rr[0]['condition']==rr[1]['condition'])
    center=np.array(d['center']);den=np.array(d['den'])
    ref=np.array([r['ref'] for r in inp['dev']]);labels=np.array([r['label'] for r in inp['dev']])
    ck(np.array_equal(np.ptp(ref,axis=0),den))
    for l in range(5):
      ck(np.array_equal(center[l],np.median(ref[labels==l],axis=0)))
    group=defaultdict(lambda:defaultdict(list))
    for r in inp['cal']:
      m=r['label'];x=np.asarray(r['ref']);u=np.asarray(r['ref_u'])
      # worst distance to either boundary (independent explicit calculation)
      hi=np.maximum(np.abs(x-u-center[m]),np.abs(x+u-center[m]))/den
      xx=np.asarray(r['x']);uu=np.asarray(r['u'])
      hx=np.maximum(np.abs(xx-uu-center[m]),np.abs(xx+uu-center[m]))/den
      group['P'][r['g']].append(float(np.max(np.abs(x-center[m])/den)))
      group['R'][r['g']].append(float(hi.max()));group['X'][r['g']].append(float(hx.max()));group['LINE'][r['g']].extend(map(float,hx.max(axis=1)))
    for key,v in d['thresholds'].items():
      method,a=key.split(':');ss=sorted(z for vv in group[method].values() for z in (vv if method=='LINE' else [max(vv)]))
      rank=math.ceil(F(len(ss)+1)*(1-F(a)))
      ck(v['rank']==rank);ck(v['n']==len(ss));ck(near(ss[rank-1],v['value']));ck(all(near(x,y) for x,y in zip(ss,v['score_sorted'])))
    by={(r['g'],r['label']):r for r in inp['held']};seen=set();ag=defaultdict(list)
    for item in ledger:
      key=(item['g'],item['label'],item['key'],item['views']);ck(key not in seen);seen.add(key)
      r=by[key[:2]];n=item['views'];lab=r['label'];t=d['thresholds'][item['key']]['value'];av=np.asarray(r['available'])[:n];x=np.asarray(r['x'])[:n];u=np.asarray(r['u'])[:n]
      pl=[];ro=[];po=[]
      for l,c in enumerate(center[:,:n]):
        lo=c-t*den[:n];hi=c+t*den[:n]
        if np.all((x+u>=lo)&(x-u<=hi)|~av):pl.append(l)
        if av.all() and np.all((x-u>=lo)&(x+u<=hi)):ro.append(l)
        if np.all((x>=lo)&(x<=hi)|~av):po.append(l)
      ck(pl==item['possible']);ck(ro==item['robust']);ck(po==item['point']);ck(set(ro)<=set(po)<=set(pl))
      ck(item['possible_true']==(lab in pl));ck(item['robust_true']==(lab in ro));ck(item['point_true']==(lab in po));ck(item['support_complete']==av.all());ck(item['any_observed']==av.any())
      fullav=np.asarray(r['available']);physical=np.asarray(r['z']);fullx=np.asarray(r['x']);fullu=np.asarray(r['u'])
      ck(item['bound_contains_z']==np.all(((fullx-fullu<=physical)&(physical<=fullx+fullu))|~fullav))
      # independently reconstruct nearest using max of scalar deviations on available coordinates
      for col,first in [('nearest',False),('classic',True)]:
        indices=[(i,j) for i,j in zip(*np.nonzero(av)) if not first or j==0]
        if not indices:expect=[]
        else:
          vv=[max(abs(x[i,j]-center[l,i,j])/den[i,j] for i,j in indices) for l in range(5)]
          expect=[i for i,v in enumerate(vv) if v==min(vv)]
        ck(expect==item[col])
      ag[f"{r['condition']}:{item['key']}:{n}"].append(item)
    ck(len(seen)==38400)
    for k,rr in ag.items():
      z=d['summary'][k];g=defaultdict(list)
      for r in rr:g[r['g']].append(r)
      ck(z['rows']==len(rr));ck(z['groups']==len(g))
      for mode in ('possible','robust','point'):
        ck(z[mode+'_group']==sum(all(r['label'] in r[mode] for r in v) for v in g.values()))
      ck(z['mean_possible']==sum(len(r['possible']) for r in rr)/len(rr));ck(z['mean_robust']==sum(len(r['robust']) for r in rr)/len(rr))
      ck(z['empty']==sum(not r['possible'] for r in rr));ck(z['possible_single']==sum(len(r['possible'])==1 for r in rr))
      ck(z['false_possible_single']==sum(len(r['possible'])==1 and r['label'] not in r['possible'] for r in rr))
      ck(z['false_robust_single']==sum(len(r['possible'])==1 and r['possible']==r['robust'] and r['label'] not in r['robust'] for r in rr))
      ck(z['ood_perturb_empty']==sum(r['label']==5 and not r['possible'] for r in rr))
    # Exact rational 2D geometry, anisotropic widths and missing coordinates.
    cases=0
    for x0,x1,u0,u1,t in product([None,F(-1),F(0),F(1),F(2)],[None,F(-1),F(0),F(1),F(2)],[F(0),F(1,2),F(1)],[F(0),F(1,2),F(1)],[F(0),F(1,2),F(1)]):
      x=(x0,x1);u=(u0,u1);c=(F(0),F(1,2))
      p=all(v is None or max(abs(v-w)-r,0)<=t for v,w,r in zip(x,c,u))
      robust=all(v is not None and abs(v-w)+r<=t for v,w,r in zip(x,c,u))
      # Intersection endpoint witness and each extreme corner.
      overlap=all(v is None or max(v-r,w-t)<=min(v+r,w+t) for v,w,r in zip(x,c,u))
      ck(p==overlap)
      valid=False
      if None not in x:valid=all(all(abs(v-w)<=t for v,w in zip(corner,c)) for corner in product(*[(v-r,v+r) for v,r in zip(x,u)]))
      ck(robust==valid);ck(not robust or p);cases+=1
    out.write_text(json.dumps(dict(checks=checks,rational_cases=cases,held_groups=1200,rows=len(ledger),scope='derived synthetic data, independent interval and rank arithmetic'),sort_keys=True,indent=2)+'\n')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('src',type=Path);p.add_argument('out',type=Path);a=p.parse_args();main(a.src,a.out)
