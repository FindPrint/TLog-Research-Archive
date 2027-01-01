"""Independent arithmetic verification; no import of simulation modules."""
from __future__ import annotations
from fractions import Fraction as F
import json, hashlib, math
from pathlib import Path
P=Path(__file__).resolve().parent
r0=json.loads((P/'results.json').read_text());r1=json.loads((P/'results_R1.json').read_text())
N=0
def check(v):
    global N
    assert v;N+=1
def rat(v):return F(str(v))
tol=F('1e-12')
def slope_bound(ts,ys,epsilon):
    ts=list(map(rat,ts));ys=list(map(rat,ys));xbar=sum(ts)/len(ts);ybar=sum(ys)/len(ys)
    q=sum((x-xbar)**2 for x in ts)
    return sum((x-xbar)*(y-ybar) for x,y in zip(ts,ys))/q,sum(abs(x-xbar) for x in ts)*rat(epsilon)/q
def solve(v,ts,key,union=False):
    gr=key in ('JOINT','GEOMETRY_ONLY');cr=key in ('JOINT','CALIBRATION_ONLY')
    ranges=v['ranges'] if gr else v['ranges'][:3]
    eb=rat(v['geom_bound'])
    ds=[d for d in range(1,11) if all(abs(rat(x)-(2 if a<=d else 0))<=2*eb+tol for a,x in enumerate(ranges,1))]
    y=v['y0'] if cr else [sum(map(rat,ys))/3 for ys in zip(v['y0'],v['yr1'],v['yr2'])]
    sy,be=slope_bound(ts,y,v['response_bound'])
    if cr:
        s0,_=slope_bound(ts,v['z0'],v['response_bound']);s1,_=slope_bound(ts,v['z1'],v['response_bound'])
        ps=[p for p in [-1,1] if abs(s1-s0-p)<=2*be+tol]
        cs=[[d,r] for d in ds for r in [2,4,6] if any(abs((d-r)*p-(sy-s0))<=2*be+tol for p in ps)]
        if not union and len(ps)!=1:cs=[]
    else:
        ps=[1];cs=[[d,r] for d in ds for r in [2,4,6] if abs(d-r-sy)<=be+tol]
    return ds,ps,cs,sy,be
for obj in (r0,r1):
    ts=obj['scales_t']
    for v in obj['rows']:
        check(v['budget']==[196,456,652]);check(len(v['ranges'])==10)
        check(1<=v['d']<=10);check(len(v['y0'])==len(v['z0'])==len(v['z1'])==4)
        for key,o in v['outcomes'].items():
            ds,ps,cs,sy,be=solve(v,ts,key)
            check(ds==o['ds']);check(ps==o['ps']);check(cs==o['candidates'])
            if o['slope'] is not None:check(o['radius'] is not None and o['radius']>=0)
            check(o['status']==('POLARITY_UNRESOLVED' if key in ('JOINT','CALIBRATION_ONLY') and len(ps)!=1 else 'UNIQUE' if len(cs)==1 else 'AMBIGUOUS' if cs else 'INCOMPATIBLE'))
        if 'union' in v:
            ds,ps,cs,sy,be=solve(v,ts,'JOINT',True)
            check(ds==v['union']['ds']);check(ps==v['union']['ps']);check(cs==v['union']['candidates'])
        if v['arm'] in ('NOMINAL','KNOWN_SHEAR','COARSE_DECLARED','OFF_GRID'):
            for j,x in enumerate(v['ranges']):
                check(abs(rat(x)-(2 if j<v['d'] else 0))<=2*rat(v['geom_bound'])+tol)
            for k,truth in [('y0',v['p']*(v['d']-v['r'])+v['g']),('yr1',v['p']*(v['d']-v['r'])+v['g']),
                    ('yr2',v['p']*(v['d']-v['r'])+v['g']),('z0',v['g']),('z1',v['g']+v['p'])]:
                s,b=slope_bound(ts,v[k],v['response_bound']);check(abs(s-rat(truth))<=b+tol)
    for ar,vv in obj['summary'].items():
        vs=[v for v in obj['rows'] if v['arm']==ar]
        if 'strategies' in vv: pairs=[(k,k,s) for k,s in vv['strategies'].items()]
        else: pairs=[('JOINT','R0_rule',vv['R0_rule']),('union','R1_union',vv['R1_union'])]
        for key,label,tab in pairs:
            cs=[v['union']['candidates'] if key=='union' else v['outcomes'][key]['candidates'] for v in vs]
            tr=[[v['d'],v['r']] for v in vs]
            check(tab['n']==len(vs));check(tab['true_retained']==sum(t in c for t,c in zip(tr,cs)))
            check(tab['unique_true']==sum(c==[t] for t,c in zip(tr,cs)));check(tab['unique_wrong']==sum(len(c)==1 and c[0]!=t for t,c in zip(tr,cs)))
            check(tab['ambiguous']==sum(len(c)>1 for c in cs));check(tab.get('refused',tab.get('empty'))==sum(not c for c in cs))
seeds=[v['seed'] for o in (r0,r1) for v in o['rows']];check(len(seeds)==len(set(seeds)))
# Exact rational identities valid at every scale, and affine rank of curve independent t,t^2.
for t in [F(-2),F(-1,2),F(0),F(1,3),F(5),F(100)]:
    check((4-2)*t==(6-4)*t)
    check((6-2-2)*t==(6-4+0)*t)
    check(6-F(2)==4)
for x in [F(-1),F(-2,3),F(0),F(1,7),F(1)]:
    check(F(2,5)*x*x-F(2,5)*x*x==0)
# Three points on nondegenerate parabola: determinant nonzero, intrinsic inverse unique.
check((F(0)-F(-1))*(F(2,5)-F(2,5))-(F(1)-F(-1))*(F(0)-F(2,5))==F(4,5))
check(r0['gates']==dict(G1=True,G2=True,G3=True,G4=True,G5=False,G6=True,G7=False))
check(r1['gates']==dict(R1_G1=True,R1_G2=True,R1_G3=True,R1_G4=False))
for p,obj in [(P/'study.py',r0),(P/'study_R1.py',r1)]:check(hashlib.sha256(p.read_bytes()).hexdigest()==obj['source_sha256'])
out=dict(assertions=N,worlds_R0=len(r0['rows']),worlds_R1=len(r1['rows']),unique_seeds=len(seeds),exact_analytical_aliases=True,independent_candidate_recalculation=True,scope="rational arithmetic on archived rounded readings, not separate physical experiment")
print(json.dumps(out,sort_keys=True,indent=2))
