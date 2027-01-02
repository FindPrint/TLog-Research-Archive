#!/usr/bin/env python3
"""External compiler of calibrated independent-group signatures for V3.6.3."""
import argparse,copy,hashlib,importlib.util,json,math,sys
from fractions import Fraction as F
from pathlib import Path
import numpy as np
FAMILIES={'periodic':('bounded_periodic',['C1']), 'rapid_ar':('rapid_ar_model',['C2']),
          'slow_ar':('slow_ar_model',['C4']), 'logistic':('logistic_model',['C6'])}
METHODS=('DIRECT','FIELDS29','UNION')
ROLES=('flux','control')
SCALES={'micro':64,'macro':128}
DIRECT=('Range','Lag1','MedianAbsDiff')
def load(path):
    s=importlib.util.spec_from_file_location('tlog_v363',path);m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m);return m
def jwrite(path,x):
    path.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def coordinate(role,scale,field,backend,quantity,unit,kind):
    return dict(id=f'{role}:{scale}:{field}',level=scale,scale=scale,role=role,field=field if backend=='f3' else None,
                backend=backend,quantity_type=quantity,unit=unit,kind=kind,support=f'prefix_{SCALES[scale]}_synthetic_samples')
def coords(m):
    out={}
    for role in ROLES:
        for scale in SCALES:
            for k in m.V25_BATTERY_NAMES:
                t=m.s57_typed_field_contract(k,'f3')
                c=coordinate(role,scale,k,'f3',t['quantity_type'],t['unit'],'categorical' if k=='SpectralRegime' else 'numeric');out[c['id']]=c
            for k,quantity,unit in (('Range','finite_observed_range','signal_unit'),('Lag1','adjacent_sample_correlation','dimensionless'),
                                     ('MedianAbsDiff','median_absolute_adjacent_difference','signal_unit')):
                c=coordinate(role,scale,k,'external',quantity,unit,'numeric');out[c['id']]=c
    return out
def raw(family, group_seed, role):
    rng=np.random.default_rng(np.random.SeedSequence([126,group_seed,ROLES.index(role)]))
    n=128
    if family=='periodic':
        return np.sin(np.arange(n)*.35+rng.uniform(0,2*np.pi))+.04*rng.normal(size=n)
    if family=='logistic':
        x=rng.uniform(.1,.9);out=[]
        for i in range(n+128):
            x=3.9*x*(1-x)
            if i>=128:out.append(x)
        return np.asarray(out)+.0005*rng.normal(size=n)
    rho=.2 if family=='rapid_ar' else .9
    z=rng.normal(size=n+128);x=np.zeros(n+128)
    for i in range(1,len(x)):x[i]=rho*x[i-1]+math.sqrt(1-rho*rho)*z[i]
    return x[-n:]
def signature(m, vectors, coord_def):
    result={};calls=0
    for role in ROLES:
        for scale,n in SCALES.items():
            x=np.asarray(vectors[role][:n],float)
            r=m.s57_qualified_battery(x,backend='f3',order='ordered_time',dt=1,clock_provenance='synthetic known slot clock')
            calls+=1
            for k,f in r['fields'].items():
                cid=f'{role}:{scale}:{k}'; c=coord_def[cid]
                assert (f['kind'],f['quantity_type'],f['unit'])==(c['kind'],c['quantity_type'],c['unit'])
                ready=f['status'].startswith('AVAILABLE')
                val=m.clean_json(f['value']) if ready else None
                assert val is not None if ready else val is None
                result[cid]={'status':f['status'],'value':val,'kind':f['kind'],'unit':f['unit'],'quantity_type':f['quantity_type']}
            if len(x)>=2 and np.isfinite(x).all():
                lag=float(np.corrcoef(x[:-1],x[1:])[0,1]) if np.std(x[:-1])>0 and np.std(x[1:])>0 else None
                vals=[float(np.ptp(x)),lag,float(np.median(np.abs(np.diff(x))))]
            else: vals=[None]*3
            for k,val in zip(DIRECT,vals):
                cid=f'{role}:{scale}:{k}';c=coord_def[cid]
                result[cid]={'status':'AVAILABLE_POINT' if val is not None else 'REFUSED_PREFLIGHT','value':val,'kind':c['kind'],'unit':c['unit'],'quantity_type':c['quantity_type']}
    return result,calls
def get(r,k):return r[k]['value'] if r[k]['status'].startswith('AVAILABLE') else None
def frac(x):return F.from_float(float(x))
def outward(x,left):
    v=float(x)
    if not math.isfinite(v):raise ValueError('overflow')
    if (F.from_float(v)>x if left else F.from_float(v)<x):v=math.nextafter(v,-math.inf if left else math.inf)
    assert F.from_float(v)<=x if left else F.from_float(v)>=x
    return v
def train(dev,keys,coord_def):
    sup={};omitted=[]
    for k in keys:
        values=[get(g,k) for g in dev]
        if any(v is None for v in values):omitted.append(k);continue
        if coord_def[k]['kind']=='categorical':sup[k]=('categorical',set(values))
        else:
            vals=[frac(v) for v in values];sup[k]=('numeric',(min(vals),max(vals)))
    return sup,omitted
def score(sup,group):
    worst=F(0)
    for k,(kind,bound) in sup.items():
        x=get(group,k)
        if x is None:return None
        if kind=='categorical':
            if x not in bound:return None
        else:
            a,b=bound;v=frac(x);dist=max(a-v,v-b,0)
            if a==b:
                if dist:return None
            else:worst=max(worst,dist/(b-a))
    return worst
def ppacket(status,provenance,kind=None,bound=None,obs=False,at=128):
    q={'status':status,'provenance':provenance}
    if obs:q.update(available_at_exclusive=at,resolution_declared=True,independence_declared=False)
    if status=='declared_bound':q['categories' if kind=='categorical' else 'bounds']=bound
    return q
def calibrate(dev,cal,keys,cd):
    sup,omitted=train(dev,keys,cd)
    scores=[score(sup,g) for g in cal]
    rank=math.ceil((len(cal)+1)*F(4,5))
    q=sorted(scores,key=lambda x:(x is None,x if x is not None else 0))[rank-1]
    preds={}
    for k in keys:
        if k not in sup or q is None:
            preds[k]=ppacket('not_established','DEV support missing or CAL group rank unbounded');continue
        kind,b=sup[k]
        if kind=='categorical':bound=sorted(b)
        else:
            a,c=b;d=q*(c-a);bound=[outward(a-d,True),outward(c+d,False)]
        preds[k]=ppacket('declared_bound','DEV range plus independent CAL group max rank; statistical envelope not exact physics',kind,bound)
    info={'support_count':len(sup),'omitted_DEV':omitted,'CAL_scores':[str(s) if s is not None else None for s in scores],
          'rank':rank,'q':str(q) if q is not None else None,'CAL_groups':len(cal),'envelope_finite':q is not None and bool(sup),
          'prediction_count':sum(x['status']=='declared_bound' for x in preds.values())}
    return preds,info,sup,q
def compile_query(sig, catalog, keys, coord_def, *, complete=False):
    # Signature only: no HELD truth, family or latent index enters this function.
    observations={}
    for k in keys:
        v=get(sig,k);c=coord_def[k]
        if v is None:observations[k]=ppacket('not_established','qualified battery status '+sig[k]['status'],obs=True)
        else:
            b=[v] if c['kind']=='categorical' else [v,v]
            observations[k]=ppacket('declared_bound','synthetic represented estimate; no physical uncertainty',c['kind'],b,True)
    views=[]
    for role in ROLES:
        for scale in SCALES:
            ids=[k for k in keys if coord_def[k]['role']==role and coord_def[k]['scale']==scale]
            views.append(dict(id=f'{role}_{scale}',coordinates=ids,extends=[]))
    views.append(dict(id='joint',coordinates=[],extends=[v['id'] for v in views]))
    queries=[]
    for v in views[:-1]:
        role,scale=v['id'].split('_')
        queries.append(dict(id=v['id'],view=v['id'],level=scale,scale=scale,role=role,question='mechanism',
            mode='noncausal_resampling',classes_by_hypothesis={h['id']:FAMILIES[h['id'].split('_alias')[0]][1] for h in catalog['hypotheses']}))
    queries.append(dict(id='joint_flux_macro',view='joint',level='macro',scale='macro',role='flux',question='mechanism',
            mode='noncausal_resampling',classes_by_hypothesis=queries[0]['classes_by_hypothesis']))
    return dict(schema='tlog-finite-inverse-v1',cutoff_exclusive=128,catalog=catalog,questions=['mechanism'],coordinates=[coord_def[k] for k in keys],
        observations=observations,views=views,class_mc=dict(schema='tlog-class-mc-v1',available_at_exclusive=0,draws=3,seed=126,
        sampling='uniform_catalog_rows_with_replacement',catalog_scope_complete_declared=complete,provenance='externally declared generator labels, not predicted classes',queries=queries))
def summary(o):
    return {k:{'not_excluded':v['not_excluded_ids'],'fully_tested':v['fully_tested_compatible_ids'],'status':v['status']} for k,v in o['views'].items()}
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--parent',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
    dest=a.output;dest.mkdir(parents=True,exist_ok=True)
    assert sha(a.parent)=='cdad29e3536431c08cfa080cf4b96793baf575ba41c575f4fe096720e7acc5d4'
    m=load(a.parent);cd=coords(m);assert len(cd)==128
    keys={method:[k for k,c in cd.items() if method=='UNION' or (c['backend']=='f3')==(method=='FIELDS29')] for method in METHODS}
    assert list(map(len,keys.values()))==[12,116,128]
    sigs={};calls=0;seed_lists={}
    for i,family in enumerate(FAMILIES):
        for split,size,base in [('DEV',6,1000),('CAL',9,2000)]:
            seed_lists[f'{family}:{split}']=[]
            for j in range(size):
                seed=base+i*100+j;seed_lists[f'{family}:{split}'].append(seed)
                s,b=signature(m,{r:raw(family,seed,r) for r in ROLES},cd);calls+=b
                sigs[str(seed)]=s
    catalogs={};qual={};trained={}
    for method in METHODS:
        hypotheses=[];qual[method]={};trained[method]={}
        for family,(label,_) in FAMILIES.items():
            dev=[sigs[str(i)] for i in seed_lists[family+':DEV']];cal=[sigs[str(i)] for i in seed_lists[family+':CAL']]
            preds,info,sup,q=calibrate(dev,cal,keys[method],cd)
            hypotheses.append(dict(id=family,labels={'mechanism':label},predictions=preds))
            qual[method][family]=info;trained[method][family]=(sup,q)
        catalogs[method]=dict(id='S126-E-'+method,provenance='synthetic DEV/CAL independent groups, frozen before reserve',
              available_at_exclusive=0,frozen_before_observation_declared=True,hypotheses=hypotheses)
    jwrite(dest/'calibration.json',{'catalogs':catalogs,'qualification':qual,'seed_lists':seed_lists})
    frozen=sha(dest/'calibration.json')
    records={method:[] for method in METHODS};blind=[]
    for i,family in enumerate(FAMILIES):
        for j in range(6):
            seed=3000+i*100+j
            s,b=signature(m,{r:raw(family,seed,r) for r in ROLES},cd);calls+=b
            sigs[str(seed)]=s;blind.append((str(seed),s,family))
    first_request=None;first_output=None
    for group,s,family in blind:
        for method in METHODS:
            req=compile_query(s,catalogs[method],keys[method],cd)
            o=m.finite_inverse_catalog(req)
            true_score=score(trained[method][family][0],s);q=trained[method][family][1]
            rec={'group':group,'truth_family':family,'views':summary(o),'true_score':str(true_score) if true_score is not None else None,
                 'true_envelope_q':str(q) if q is not None else None,'true_rank_covered':q is None or (true_score is not None and true_score<=q),
                 'MC_sample_ids':o['class_mc']['sampled_catalog_ids'],'MC_joint':o['class_mc']['queries']['joint_flux_macro']}
            records[method].append(rec)
            if first_request is None and method=='UNION':first_request=req;first_output=o
    assert sha(dest/'calibration.json')==frozen
    jwrite(dest/'example_query.json',first_request);jwrite(dest/'example_output.json',first_output)
    group,s,_=blind[0];method='UNION';cat=catalogs[method];stress={}
    g={r:raw('periodic',3000,r) for r in ROLES};g['flux'][35]=np.nan
    gap,b=signature(m,g,cd);calls+=b
    r=compile_query(gap,cat,keys[method],cd);o=m.finite_inverse_catalog(r)
    stress['gap']={'views':summary(o),'refused_flux_fields':sum(get(gap,k) is None for k in keys[method] if cd[k]['role']=='flux')}
    r=compile_query(s,cat,keys[method],cd);r['observations'][keys[method][0]].update(available_at_exclusive=129,bounds='FUTURE_PRIVATE')
    o=m.finite_inverse_catalog(r);assert 'FUTURE_PRIVATE' not in json.dumps(o);stress['future']={'views':summary(o),'future_hidden':True}
    method='DIRECT';cat=catalogs[method];r=compile_query(s,cat,keys[method],cd)
    for k in keys[method]:
        if k.endswith(':Range'):r['observations'][k]['bounds']=[10**20,10**20]
    o=m.finite_inverse_catalog(r);stress['outside']={'views':summary(o),'not_all_envelopes_finite':any(not i['envelope_finite'] for i in qual[method].values())}
    cat2=copy.deepcopy(cat);cat2['hypotheses']=[h for h in cat2['hypotheses'] if h['id']!='periodic']
    r=compile_query(s,cat2,keys[method],cd);o=m.finite_inverse_catalog(r)
    stress['amputated']={'views':summary(o),'MC_status':o['class_mc']['queries']['joint_flux_macro']['status']}
    cat3=copy.deepcopy(cat);du=copy.deepcopy(cat3['hypotheses'][0]);du['id']+='_alias';cat3['hypotheses'].append(du)
    r=compile_query(s,cat3,keys[method],cd);o=m.finite_inverse_catalog(r);orig=m.finite_inverse_catalog(compile_query(s,cat,keys[method],cd))
    stress['duplicate']={'original':orig['class_mc']['queries']['joint_flux_macro'],'duplicated':o['class_mc']['queries']['joint_flux_macro'],'view':summary(o)}
    r=compile_query(s,cat,keys[method],cd);r['class_mc']['queries'][0]['classes_by_hypothesis']['periodic']=None
    o=m.finite_inverse_catalog(r);stress['unknown']={'MC':o['class_mc']['queries'][r['class_mc']['queries'][0]['id']]}
    r=compile_query(s,catalogs['FIELDS29'],keys['FIELDS29'],cd);r['coordinates'][0]=dict(r['coordinates'][0],unit='WRONG_UNIT')
    try:m.finite_inverse_catalog(r)
    except ValueError:stress['wrong_unit_refused']=True
    else:raise AssertionError('wrong unit accepted')
    agg={}
    for method,rr in records.items():
        agg[method]={}
        for view in rr[0]['views']:
            v=[x['views'][view]['not_excluded'] for x in rr]
            agg[method][view]={'n':len(rr),'true_not_excluded':sum(x['truth_family'] in ids for x,ids in zip(rr,v)),
                'singleton_correct':sum(ids==[x['truth_family']] for x,ids in zip(rr,v)),
                'singleton_wrong':sum(len(ids)==1 and ids!=[x['truth_family']] for x,ids in zip(rr,v)),
                'empty':sum(not ids for ids in v),'ambiguous':sum(len(ids)>1 for ids in v),
                'unresolved':sum(x['views'][view]['status']=='ABSTAIN_INCOMPLETE_SUPPORT' for x in rr)}
        agg[method]['joint']['rank_covered']=sum(x['true_rank_covered'] for x in rr)
    jwrite(dest/'signatures.json',sigs)
    jwrite(dest/'results.json',{'calibration_sha256':frozen,'batteries':calls,'historical_fields_slots':calls*29,
                               'records':records,'aggregate':agg,'stress':stress,'scope':'SYNTHETIC_EXTERNAL_COMPILER_NOT_PHYSICAL_VALIDATION'})
if __name__=='__main__':main()
