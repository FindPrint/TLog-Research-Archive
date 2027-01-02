#!/usr/bin/env python3
"""Frozen budgeted inverse screening; external catalogues only."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
import argparse,collections,hashlib,itertools,json,time,platform
import numpy as np
from generators import GENERATORS
H=Path(__file__).resolve().parent
EPS=.03;TOL=1e-10
POL=('ROBUST_STRATIFIED','ROBUST_CHEAP_FIRST','MC_UNIFORM','FAST_ROBUST','EXACT')
class Clock:
    def __init__(self,active=False):self.active=active;self.wall=collections.Counter();self.cpu=collections.Counter()
    def call(self,stage,f,*a):
        if not self.active:return f(*a)
        w=time.perf_counter_ns();c=time.process_time_ns();r=f(*a)
        self.cpu[stage]+=time.process_time_ns()-c;self.wall[stage]+=time.perf_counter_ns()-w
        return r
class Lab:
    def __init__(self,g):
        self.g=g;self.N=g.N;self.hi={};self.lo={}
        ix=np.arange(g.N)
        lo,hi=g.model(ix);assert np.array_equal(lo,hi);self.lo[None]=lo;self.hi[None]=hi
        self.full=lo
        self.enclosures={}
        lab=[g.labels(t,row[31]-row[0]) for t,row in zip(g.params,lo)]
        self.maps=[{v:1<<i for i,v in enumerate(dict.fromkeys(col))} for col in zip(*lab)]
        self.bits=np.asarray([[m[v] for m,v in zip(self.maps,r)] for r in lab],dtype=np.uint32)
        self.popcache={}
        for K in g.Ks:
            l,h=g.model(ix,K);self.lo[K]=l;self.hi[K]=h
            aa=float(np.max(l-lo));bb=float(np.max(lo-h));assert aa<=TOL and bb<=TOL,(g.name,K,aa,bb)
            self.enclosures[str(K)]={'coordinates':int(l.size),'max_lower_minus_exact':aa,'max_exact_minus_upper':bb,'mean_width':float(np.mean(h-l))}
        st=collections.defaultdict(list);rng=np.random.default_rng(g.seed+31)
        for i,t in enumerate(g.strata):st[t].append(i)
        groups=[rng.permutation(st[k]) for k in sorted(st)]
        self.strat=np.asarray([int(gr[i]) for i in range(max(map(len,groups))) for gr in groups if i<len(gr)])
        self.cheap=self.strat[np.argsort(g.fullcost[self.strat],kind='stable')]
        self.fastorder={K:{'strat':self.strat,'cost':self.strat[np.argsort(g.fc[K][self.strat],kind='stable')]} for K in g.Ks}
    def query(self,ix,K,live=False):
        if live:return self.g.model(ix,K)
        return self.lo[K][ix],self.hi[K][ix]
    def projection(self,mask):
        if not np.any(mask):return np.zeros(len(self.maps),dtype=np.uint32)
        return np.bitwise_or.reduce(self.bits[mask],axis=0)
    def card(self,mask):return cardinal(self.projection(mask))
    def truthbits(self,t):
        # use an independent direct predictor, noise-free, for descriptive delta label
        y=self.g.direct(t);lab=self.g.labels(t,y[31]-y[0]);return np.asarray([m.get(v,0) for m,v in zip(self.maps,lab)],dtype=np.uint32)
def cardinal(bits):return np.array([int(x).bit_count() for x in bits],dtype=int)
def prefix(order,cost,budget):
    cs=np.cumsum(cost[order]);n=int(np.searchsorted(cs,budget,side='right'));return order[:n],int(cs[n-1]) if n else 0
def filter_local(g,y,lo,hi):
    ok=(lo<=y+EPS+TOL)&(hi>=y-EPS-TOL)
    return {v:np.all(ok[:,ind],axis=1) for v,ind in g.views.items()}
def global_masks(g,local,ix):
    safe={v:np.ones(g.N,bool) for v in g.views}
    for v,m in safe.items():m[ix]=local[v]
    return safe
def plansort(lab,ix,lo,hi,mask,method,y,clock):
    ei=ix[~lab.g.is_exact[method][ix]&mask]
    if not len(ei):return ei
    local=np.flatnonzero(~lab.g.is_exact[method][ix]&mask)
    z=np.max(np.abs(.5*(lo[local]+hi[local])-y)/EPS,axis=1)
    return ei[np.argsort(-z/lab.g.fullcost[ei],kind='stable')]
def run_policy(lab,method,y,budget,MCorder,conf,live=False,clock=None):
    g=lab.g;C=clock or Clock();complete=np.zeros(g.N,bool)
    if method=='FAST_ROBUST':
        K=conf['K']
        ix,spent=C.call('planning',prefix,lab.fastorder[K][conf['order']],g.fc[K],budget)
        lo,hi=C.call('evaluate',lab.query,ix,K,live);local=C.call('filter',filter_local,g,y,lo,hi)
        safe=C.call('filter',global_masks,g,local,ix)
        complete[ix]=g.is_exact[K][ix]
        ordered=C.call('planning',plansort,lab,ix,lo,hi,local['all'],K,y,C)
        ri,extra=C.call('planning',prefix,ordered,g.fullcost,budget-spent);spent+=extra
        if len(ri):
            rr,hh=C.call('evaluate',lab.query,ri,None,live)
            loc=C.call('filter',filter_local,g,y,rr,hh)
            for v in safe:safe[v][ri]=loc[v]
            complete[ri]=True
        return {'safe':safe,'complete':complete,'spent':spent,'fast_calls':int(np.sum(~g.is_exact[K][ix])),'robust_calls':int(np.sum(g.is_exact[K][ix]))+len(ri)}
    order={'EXACT':np.arange(g.N),'ROBUST_STRATIFIED':lab.strat,'ROBUST_CHEAP_FIRST':lab.cheap,'MC_UNIFORM':MCorder}[method]
    ix,spent=C.call('planning',prefix,order,g.fullcost,budget if method!='EXACT' else int(g.fullcost.sum()))
    lo,hi=C.call('evaluate',lab.query,ix,None,live);local=C.call('filter',filter_local,g,y,lo,hi)
    safe=C.call('filter',global_masks,g,local,ix);complete[ix]=True
    naive={v:complete&z for v,z in safe.items()}
    return {'safe':safe,'complete':complete,'spent':spent,'fast_calls':0,'robust_calls':len(ix),'naive':naive}

def devworlds(g):
    rng=np.random.default_rng(g.seed);dev=rng.choice(g.N,32,replace=False)
    world=[]
    for i in dev:
        t=g.params[i];y=g.direct(t)+rng.uniform(-EPS,EPS,64);world.append(('DEV',int(i),t,y))
    return dev,world,rng
def heldworlds(g):
    dev,_,rng=devworlds(g);ix=rng.choice(np.setdiff1d(np.arange(g.N),dev),96,replace=False);world=[]
    for i,k in zip(ix,['nominal']*64+['off']*16+['hidden']*16):
        t=g.params[i];idx=int(i)
        if k=='off':t=g.off(t);idx=None
        y=g.direct(t)+rng.uniform(-EPS,EPS,64)
        if k=='hidden':y=g.hide(y)
        world.append((k,idx,t,y))
    return world
def configs(lab,dev):
    g=lab.g;full=int(g.fullcost.sum());bud={str(b):int(b*full) for b in (.25,.5,.75)};choice={}
    for b,B in bud.items():
        rec=[]
        for K,order in itertools.product(g.Ks,('strat','cost')):
            score=np.zeros(3,dtype=np.int64)
            for _,_,t,y in dev:
                oracle=filter_local(g,y,lab.full,lab.full)['all']
                vv=run_policy(lab,'FAST_ROBUST',y,B,lab.strat,{'K':K,'order':order})
                z=vv['safe']['all'];assert np.all(~oracle|z)
                score += (int(np.sum(lab.card(z)-lab.card(oracle))),int(z.sum()-oracle.sum()),vv['spent'])
            rec.append({'K':K,'order':order,'score':[int(v) for v in score]})
        choice[b]={'selected':min(rec,key=lambda q:tuple(q['score'])),'grid':rec}
    return bud,choice
def make_rec(g):
    return {v:{'worlds':0,'spent':0,'fast_calls':0,'robust_calls':0,'sum_safe':0,'extra_states':0,'oracle_empty':0,'safe_empty':0,'incomplete':0,'truth_retained':0,'truth_tested':0,'naive_empty_false':0,'question':{q:{'upper_labels':0,'lower_labels':0,'excess_labels':0,'complete_decided':0,'logical_singleton_with_witness':0,'wrong_complete':0,'naive_false_singleton':0,'naive_wrong_singleton':0} for q in g.names}} for v in g.views}
def update(lab,rec,out,oracle,truth,tb,checks,kind):
    for v in lab.g.views:
        r=rec[v];s=out['safe'][v];e=oracle['safe'][v];tested=out['complete'];witness=s&tested
        assert np.all(~e|s);checks['safe_subset']+=1
        assert np.all(~witness|e);checks['exact_witness']+=1
        if kind=='nominal':assert s[truth];checks['nominal_retained']+=1
        complete=not np.any(s&~tested);r['worlds']+=1;r['spent']+=out['spent'];r['fast_calls']+=out['fast_calls'];r['robust_calls']+=out['robust_calls'];r['sum_safe']+=int(s.sum());r['extra_states']+=int(s.sum()-e.sum());r['oracle_empty']+=int(not e.any());r['safe_empty']+=int(not s.any());r['incomplete']+=int(s.any() and not complete)
        if truth is not None:r['truth_retained']+=int(s[truth]);r['truth_tested']+=int(witness[truth])
        upper=lab.projection(s);lower=lab.projection(witness);true=lab.projection(e);uc=cardinal(upper);lc=cardinal(lower);ec=cardinal(true)
        nv=lab.projection(out['naive'][v]) if 'naive' in out else np.zeros_like(upper);nc=cardinal(nv)
        if 'naive' in out:r['naive_empty_false']+=int(not nv.any() and e.any())
        for j,q in enumerate(lab.g.names):
            qr=r['question'][q];qr['upper_labels']+=int(uc[j]);qr['lower_labels']+=int(lc[j]);qr['excess_labels']+=int(uc[j]-ec[j]);qr['complete_decided']+=int(complete and uc[j]==1);qr['logical_singleton_with_witness']+=int(uc[j]==1 and lc[j]==1 and not complete)
            if complete and uc[j]==1:qr['wrong_complete']+=int(not(upper[j]&tb[j]))
            if nc[j]==1:qr['naive_false_singleton']+=int(ec[j]>1);qr['naive_wrong_singleton']+=int(not(nv[j]&tb[j]))
            assert int(upper[j])&int(true[j])==int(true[j]);checks['projection_upper']+=1
            assert int(lower[j])&int(true[j])==int(lower[j]);checks['projection_lower']+=1
    assert np.all(~out['safe']['micro_meso']|(out['safe']['micro']&out['safe']['meso']));checks['cumulative']+=1
    assert np.all(~out['safe']['all']|(out['safe']['micro_meso']&out['safe']['macro']));checks['cumulative']+=1

def one(name,mode,dir):
    g=GENERATORS[name]();lab=Lab(g);dev,world,_=devworlds(g);bud,choices=configs(lab,world)
    rec={'catalogue':g.N,'generator':name,'dev_n':32,'dev_indices_sha256':hashlib.sha256(np.asarray(dev,dtype='<i8').tobytes()).hexdigest(),'budgets':bud,'full_cost':int(g.fullcost.sum()),'choices':choices,'full_fast_costs':{str(k):int(v.sum()) for k,v in g.fc.items()},'envelope_audit':lab.enclosures,'questions':list(g.names)}
    raw=json.dumps(rec,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n';f=dir/(name+'_DEV.json')
    if mode=='dev':f.write_text(raw);return {k:v['selected'] for k,v in choices.items()}
    else:assert f.read_text()==raw
    held=heldworlds(g);checks=collections.Counter();a,b=g.alias();diff=float(np.max(np.abs(g.direct(a)-g.direct(b))));assert diff<=TOL;checks['alias_exact']+=1
    agg={k:{B:{m:make_rec(g) for m in POL} for B in bud} for k in ('nominal','off','hidden')}
    signed={B:{m:{v:{q:[0,0,0] for q in g.names} for v in g.views} for m in POL if m not in ('FAST_ROBUST','EXACT')} for B in bud}
    mcrng=np.random.default_rng(g.seed+43)
    for kind,truth,t,y in held:
        mcorder=mcrng.permutation(g.N);oracle=run_policy(lab,'EXACT',y,0,mcorder,None);tb=lab.truthbits(t)
        if kind=='nominal':assert all(v[truth] for v in oracle['safe'].values());checks['oracle_truth']+=1
        for B,budget in bud.items():
            result={}
            for m in POL:
                out=oracle if m=='EXACT' else run_policy(lab,m,y,budget,mcorder,choices[B]['selected'])
                if m!='EXACT':assert out['spent']<=budget;checks['budget']+=1
                update(lab,agg[kind][B][m],out,oracle,truth,tb,checks,kind)
                result[m]=out
            if kind=='nominal':
                for m in signed[B]:
                    for v in g.views:
                        z=lab.card(result['FAST_ROBUST']['safe'][v])-lab.card(result[m]['safe'][v])
                        for j,q in enumerate(g.names):signed[B][m][v][q][int(np.sign(z[j]))+1]+=1
    ans={'generator':name,'N':g.N,'held_worlds':len(held),'nominal':64,'off':16,'hidden':16,'dev_frozen_sha256':hashlib.sha256(raw.encode()).hexdigest(),'budgets':bud,'full_cost':int(g.fullcost.sum()),'choices':{B:v['selected'] for B,v in choices.items()},'enclosures':lab.enclosures,'alias_pair':[a,b],'max_alias_error':diff,'checks':dict(checks),'checks_total':sum(checks.values()),'aggregate':agg,'signed_fast_vs_fixed_minus_tie_plus':signed,'physical_qualification':False,'software_changed':False,'versions':{'python':platform.python_version(),'numpy':np.__version__}}
    (dir/(name+'_results.json')).write_text(json.dumps(ans,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n');return {'checks':ans['checks_total'],'choices':ans['choices'],'cost_full':ans['full_cost']}
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--mode',choices=['dev','held'],required=True);ap.add_argument('--output-dir',type=Path,default=H);ap.add_argument('--generator',choices=['G1','G2','both'],default='both');args=ap.parse_args();args.output_dir.mkdir(parents=True,exist_ok=True)
    ns=('G1','G2') if args.generator=='both' else (args.generator,)
    print(json.dumps({n:one(n,args.mode,args.output_dir) for n in ns},indent=2))
if __name__=='__main__':main()
