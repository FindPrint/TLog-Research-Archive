#!/usr/bin/env python3
"""Independent recomputation from serialized objects; no monolith import or refit."""
import argparse
import hashlib
import itertools
import json
import math
import pathlib
import statistics
import numpy as np

BASE=pathlib.Path(__file__).resolve().parent
P=json.loads((BASE/'protocol.json').read_text())
checks=0

def test(cond, msg):
    global checks
    if not cond:raise AssertionError(msg)
    checks+=1

def approx(a,b,tol=5e-13):
    return a is None and b is None or a is not None and b is not None and math.isclose(a,b,rel_tol=tol,abs_tol=tol)

def true_d(k,p):
    # Renyi generalized dimensions via entropy of exact two-cell probabilities.
    L=math.log(3); probs=[p,1-p]
    return [k*math.log(len(probs))/L,k*math.fsum(-x*math.log(x) for x in probs)/L,-k*math.log(math.fsum(x*x for x in probs))/L]

def c(x,r):
    return None if x is None else int(x>r+.25)-int(x<r-.25)

def audit(path):
    arr={n:json.loads((path/(n+'.json')).read_text()) for n in ('estimates','partitions','tangent_witnesses','batteries','summary')}
    rows=arr['estimates'];parts=arr['partitions'];wit=arr['tangent_witnesses'];bat=arr['batteries'];s=arr['summary']
    test(len(rows)==1368,'views');test(len(parts)==216,'partition groups');test(len(wit)==288,'tangent witnesses');test(len(bat)==36,'batteries');test(s['groups']==72 and s['rows']==len(rows) and s['batteries']==len(bat) and s['battery_fields']==36*29,'counts')
    test(s['partition_rows']==216*5 and s['tangent_witnesses']==288,'extra counts')
    group_ids=set()
    ix={}
    E=('TwoNN','LevinaBickel')
    for row in rows:
        k,p,g,src,v=(row[n] for n in ('k','p','g','source','view'))
        key=k,p,g,src,v
        test(key not in ix,'unique');ix[key]=row;group_ids.add((k,p,g))
        test(all(approx(a,b) for a,b in zip(row['truth'],true_d(k,p))),'Dq')
        for e in E:test(e in row['estimate'] and 'value' in row['estimate'][e],'support')
        if row['source']=='ordered_path':test(row['n']*row['q']==row['w'],'grid')
    test(group_ids=={(k,p,g) for k,p in P['strata'] for g in range(6)},'independent IDs')
    for k,p,g in group_ids:
        test(ix[(k,p,g,'ordered_path','q1_same_n')]['estimate']==ix[(k,p,g,'ordered_path','w_half')]['estimate'],'explicit same-grid alias')
        test(ix[(k,p,g,'ordered_path','q4_same_n')]['estimate']==ix[(k,p,g,'ordered_path','w_double')]['estimate'],'explicit same-grid alias')
    def results(k,p,g,src,v,e):return ix[(k,p,g,src,v)]['estimate'][e]['value']
    for u in s['sign_accuracy']:
        k,p,e,r,src,v=(u[n] for n in ('k','p','estimator','reference','source','view'))
        a=[results(k,p,g,src,v,e) for g in range(6)];valid=[x for x in a if x is not None]
        test(u['available']==len(valid) and u['n_groups']==6,'availability')
        for j,d in enumerate(true_d(k,p)):
            test(approx(u['category_accuracy_by_Dq'][j],sum(c(x,r)==c(d,r) for x in a)/6),'category')
            md=statistics.median(abs(x-d) for x in valid) if valid else None
            test(approx(u['median_abs_deviation_by_Dq'][j],md),'deviation')
        test(approx(u['median'],statistics.median(valid) if valid else None),'median')
    for u in s['stability']:
        k,p,e,r,src,v=(u[n] for n in ('k','p','estimator','reference','source','view'))
        base='m8_tau2' if src=='scalar_delay' else 'base'
        a=[(results(k,p,g,src,base,e),results(k,p,g,src,v,e)) for g in range(6)]
        avail=[(x,y) for x,y in a if x is not None and y is not None]
        test(u['groups']==6 and u['comparable']==len(avail) and u['flips']==sum(c(x,r)!=c(y,r) for x,y in avail),'stability')
    for u in s['unit_invariance']:
        k,p,e,src,v=(u[n] for n in ('k','p','estimator','source','view'))
        a=[(results(k,p,g,src,'base',e),results(k,p,g,src,v,e)) for g in range(6)]
        avail=[abs(x-y) for x,y in a if x is not None and y is not None]
        test(u['comparable']==len(avail) and u['availability_mismatch']==sum((x is None)!=(y is None) for x,y in a) and approx(u['max_abs_difference'],max(avail) if avail else None),'unit')
    for u in s['rate_ordering']:
        e,r,f=(u[n] for n in ('estimator','reference','function'));out=[]
        for k,p,g in group_ids:
            a,b=[results(k,p,g,'ordered_path',v,e) for v in ['q1_same_n','q4_same_n']]
            if a is not None and b is not None:
                scale={'d_minus_r':1.,'tlog_n':math.log(256),'tsqrt_n':16.,'tlinear_n':256.}[f]
                x,y=(a-r)*scale,(b-r)*scale
                out.append((1 if x<y else 0 if x>y else .5))
        test(u['comparable']==len(out) and u['groups']==72,'ordering availability')
        test(approx(u['paired_order_accuracy'],statistics.mean(out) if out else None),'ranking')
    for e,r in itertools.product(E,[2,4,8]):
        test(len({u['paired_order_accuracy'] for u in s['rate_ordering'] if u['estimator']==e and u['reference']==r})==1,'positive common factor order')
    for u in s['analytic_exact']:
        k,p,r,n,q=(u[x] for x in ('k','p','r','n','q'));d=true_d(k,p)
        test(all(approx(a,b) for a,b in zip(u['Dq'],d)),'exact dimension')
        test(u['categories']==[c(x,r) for x in d],'exact category')
        test(all(approx(a,(b-r)*math.log(n)) for a,b in zip(u['Tlog'],d)) and approx(u['true_lambda_per_map_step'],q*math.log(3)),'Tlog')
    # independent partition counts and analytic tangent integers.
    for z in parts:
        k,p,g,n=(z[x] for x in ('k','p','g','n'))
        gen=np.random.default_rng(np.random.SeedSequence([P['seed_namespace'],k,round(p*100),g,2]))
        bits=gen.random((512,k,24))<p
        for u in z['rows']:
            ell=u['ell'];counts={}
            for b in bits[:n,:,:ell]:
                key=np.packbits(b).tobytes();counts[key]=counts.get(key,0)+1
            vs=list(counts.values());coll=sum(a*(a-1) for a in vs)
            d0=math.log(len(vs))/(ell*math.log(3));d1=-math.fsum((a/n)*math.log(a/n) for a in vs)/(ell*math.log(3));d2=-math.log(coll/(n*(n-1)))/(ell*math.log(3)) if coll else None
            test(u['occ']==len(vs) and u['ordered_collision_pairs']==coll,'partition counts')
            test(all(approx(a,b) for a,b in zip(u['estimated'],[d0,d1,d2])),'partition estimates')
            test(d0<=u['occupancy_entropy_bound']+1e-12 and d1<=u['occupancy_entropy_bound']+1e-12,'finite support bound')
    for u in wit:
        q=u['q'];test(u['initial_difference_numerator']==2*3**8 and u['denominator']==3**24 and u['final_difference_numerator']==u['initial_difference_numerator']*3**q,'tangent ratio')
        test(approx(u['measured_log_multiplier'],math.log(3**q)),'tangent log')
    for u in bat:
        test(len(u['qualified']['fields'])==29,'native field count')
        k,p,g,v=(u[x] for x in ('k','p','g','view'))
        gen=np.random.default_rng(np.random.SeedSequence([P['seed_namespace'],k,round(p*100),g,2 if v=='iid_unordered' else 1]))
        # independent integer encoding with Horner's rule.
        if v=='iid_unordered':
            bits=gen.random((512,k,24))<p
            rows0=bits[:256,0,:]
        else:
            sy=gen.random((1049,k))<p
            if v=='identity':slots=[0]*256
            elif v=='q1_same_n':slots=range(256)
            else:slots=range(0,1024,4)
            rows0=[sy[t:t+24,0] for t in slots]
        raw=[]
        for b in rows0:
            num=0
            for bit in b:num=3*num+2*int(bit)
            raw.append(num/(3**24))
        test(raw==u['raw'],'native input independently regenerated')
    for g in s['gates']:
        e=g['estimator']
        aa=[u for u in s['sign_accuracy'] if u['estimator']==e and u['source']=='iid_direct' and u['p']==.5 and u['reference']==4]
        st=[u for u in s['stability'] if u['estimator']==e and u['reference']==4]
        rr=next(u for u in s['rate_ordering'] if u['estimator']==e and u['reference']==4 and u['function']=='tlog_n')
        test(g['monofractal_iid_base_ref4']==all(u['available']/6>=.9 and u['category_accuracy_by_Dq'][0]>=.8 for u in aa),'gate1')
        for src,gate in [('iid_direct','iid_n_stability_ref4'),('scalar_delay','delay_stability_ref4')]:
            expected=all(u['comparable']/6>=.9 and u['flips']/u['comparable']<=.1 for u in st if u['source']==src)
            test(g[gate]==expected,'gate stability')
        test(g['direct_path_rate_ordering_ref4']==(rr['comparable']/72>=.9 and rr['paired_order_accuracy']>=.8),'gate rank')
    return {'checks':checks,'groups':72,'views':1368,'partitions':1080,'tangent_witnesses':288,'batteries':36,'gates':s['gates'],'no_monolith_import':True,'no_held_fit':True}

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('path',type=pathlib.Path);args=ap.parse_args()
    print(json.dumps(audit(args.path),sort_keys=True))
