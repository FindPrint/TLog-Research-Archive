#!/usr/bin/env python3
"""Read-only independent checks and typed signed response summaries."""
import os
for env in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[env]='1'
import argparse,collections,hashlib,importlib.util,itertools,json,math,sys,warnings
from pathlib import Path
import numpy as np
CORE_SHA='b965636e249a198dde78e9c6182f468d920836d666207fdd7279ecf3dda13732'
VIEWS=('RAW','REL','RES');SCALES=(32,64,128);LABELS=('intrinsic','collective','instrumental')
CTX=('nominal','rotation_declared','hidden_bias','missing_marker','hidden_clock')
OK=('AVAILABLE_POINT','AVAILABLE_ZERO','AVAILABLE_CATEGORY')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def js(p,o):Path(p).write_text(json.dumps(o,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
def num(x):return type(x) in (float,int) and math.isfinite(x)
def sign(a,b):
    if num(a) and num(b):
        vv=max(abs(a),abs(b));delta=b-a
        if not delta:return 'exact_equal'
        if abs(delta)<=32*np.spacing(vv):return 'numerical_near_equal'
        return 'increase' if delta>0 else 'decrease'
    if isinstance(a,str) and isinstance(b,str):return 'same_category' if a==b else 'changed_category'
    return 'not_jointly_available'
def read_view(z,g,l,v):
    r=z['raw'][g,l]
    if v=='RAW':return r
    if v=='REL':return r-z['fixed'][g,l] if z['valid'][g,l,0] else None
    if v=='RES':return r-z['mobile'][g,l] if z['valid'][g,l,1] else None
    raise ValueError(v)
def st(rows,res,z,c):
    # Exact oracle, independently reconstruct acquisition.
    for g in range(54):
        cx='nominal' if g<24 else CTX[(g-24)%5];assert z['context'][g]==cx;c['context_assignment']+=1
        a=z['S0'][g]+z['C0'][g]+z['I0'][g]+z['Q'][g]
        m0=z['I0'][g]+z['NF'][g];m1=z['C0'][g]+z['I0'][g]+z['NM'][g]
        for l in range(3):
            q=(l+1)%3 if cx=='hidden_bias' else l
            f=m0+(z['Q'][g] if q==2 else 0);m=m1+(z['Q'][g] if q in (1,2) else 0)
            if cx=='hidden_clock':
                f=f[np.maximum(np.arange(128)-4,0)];m=m[np.maximum(np.arange(128)-4,0)]
            assert np.array_equal(z['raw'][g,l],a);assert np.array_equal(f,z['fixed'][g,l]);c['acquisition_oracle']+=2
            if cx=='missing_marker':
                assert not z['valid'][g,l,1] and not np.any(z['mobile'][g,l]);c['missing_support']+=1
            else:
                assert z['valid'][g,l,1] and np.array_equal(m,z['mobile'][g,l]);c['acquisition_oracle']+=1
            if cx=='rotation_declared':
                for name in ('raw','fixed','mobile'):
                    p=z['measured_'+name][g,l][:,[1,0]]*np.array([1,-1])
                    assert np.array_equal(p,z[name][g,l]);c['rotation_inverse']+=1
            if cx=='hidden_bias':
                # Exact observation (both refs and raw) of another nominal truth assignment, not new law.
                assert np.array_equal(z['fixed'][g,l],m0+(z['Q'][g] if q==2 else 0))
                assert np.array_equal(z['mobile'][g,l],m1+(z['Q'][g] if q!=0 else 0));c['hidden_false_allocation_exact']+=1
        r=rows[3*g:3*g+3]
        assert [x['label'] for x in r]==[0,1,2] and all(x['group']==g for x in r)
        assert r[0]['views']['RAW']==r[1]['views']['RAW']==r[2]['views']['RAW'];c['typed_raw_triplet_exact']+=1
    held=np.array([r['label'] for r in rows if r['group']>=24]);groups=np.array([r['group'] for r in rows if r['group']>=24]);cx=np.array([r['context'] for r in rows if r['group']>=24])
    def losses(p):return (p*p).sum(1)+1-2*p[np.arange(len(p)),held]
    for name,q in res['results'].items():
        for model,v in q['models'].items():
            p=np.array(v['held_probabilities']);assert p.shape==(90,3) and np.isfinite(p).all() and np.allclose(p.sum(1),1)
            raw=losses(p);pred=np.argmax(p,axis=1)
            assert abs(raw.mean()-v['HELD']['brier'])<2e-15
            assert (pred==held).mean()==v['HELD']['accuracy'];c['model_primary_metrics']+=2
            for t,s in v['contexts'].items():
                m=cx==t;assert abs(raw[m].mean()-s['brier'])<2e-15 and (pred[m]==held[m]).mean()==s['accuracy'];c['model_context_metrics']+=2
            if name.startswith('RAW'):
                assert np.array_equal(p[::3],p[1::3]) and np.array_equal(p[::3],p[2::3]) and v['HELD']['accuracy']==1/3 and v['HELD']['brier']>=2/3-1e-15;c['raw_classifier_alias']+=1
    for name,q in res['gates_nominal_and_declared_rotation'].items():
        a,b=name.split('->');mask=np.isin(cx,('nominal','rotation_declared'))
        for t in ('LR','ET'):
            p=np.array(res['results'][a]['models'][t]['held_probabilities']);p2=np.array(res['results'][b]['models'][t]['held_probabilities'])
            d=losses(p)-losses(p2);loss=np.array([d[groups==g].mean() for g in sorted(set(groups[mask]))]);rr=np.random.default_rng(1230218)
            draws=loss[rr.integers(0,len(loss),(2000,len(loss)))].sum(1)/len(loss)
            ci=np.percentile(draws,[.3125,99.6875])
            assert abs(loss.mean()-q[t]['gain'])<2e-15 and np.allclose(ci,q[t]['ci_simultaneous_per_contrast'],rtol=0,atol=2e-15);c['paired_bootstrap']+=1
def main():
    p=argparse.ArgumentParser();p.add_argument('core',type=Path);p.add_argument('raw',type=Path);p.add_argument('measures',type=Path);p.add_argument('summary',type=Path);p.add_argument('results',type=Path);p.add_argument('output',type=Path);p.add_argument('responses',type=Path);a=p.parse_args()
    assert sha(a.core)==CORE_SHA
    s=importlib.util.spec_from_file_location('s123_check_core',a.core);core=importlib.util.module_from_spec(s);sys.modules[s.name]=core;s.loader.exec_module(core)
    reg=core.h8_registry()['fields'];names=sorted(reg);assert len(names)==29
    z=np.load(a.raw,allow_pickle=False);rows=json.loads(a.measures.read_text());summary=json.loads(a.summary.read_text());res=json.loads(a.results.read_text())
    assert sha(a.measures)==summary['measurements_sha256']==res['input_sha256'];assert len(rows)==162
    c=collections.Counter();field_status=collections.Counter();unique=0;missing=0;st(rows,res,z,c)
    for g in range(54):
        keys=set()
        for l in range(3):
            r=rows[3*g+l]
            for v in VIEWS:
                x=read_view(z,g,l,v)
                for n in SCALES:
                    for d in range(2):
                        dd=r['views'][v][str(n)][str(d)];assert set(dd['fields'])==set(names)
                        if x is None:assert dd['status']=='REFUSED_MISSING_REFERENCE';missing+=1
                        else:
                            ar=x[:n,d];keys.add((n,ar.tobytes()));q=dd['direct']
                            assert abs(q['mean']-float(np.mean(ar)))<1e-15 and abs(q['signed_disp']-(ar[-1]-ar[0]))<1e-15;c['direct_recomputed']+=2
                        for f,cell in dd['fields'].items():
                            assert cell['class']==reg[f]['h8_class']
                            if cell['status'] in OK:assert cell['value'] is not None
                            else:assert cell['value'] is None
                            if x is None:assert cell['status']=='REFUSED_MISSING_REFERENCE'
                            field_status[cell['status']]+=1;c['typed_slots']+=1
        unique+=len(keys)
    assert unique==summary['actual_unique_f3_calls'] and missing==summary['missing_refused_batteries']
    # Representative one per context × 3 views × both axes × scales (missing skipped).
    for cx in CTX:
      g=next(g for g in range(24,54) if z['context'][g]==cx)
      for v in VIEWS:
       x=read_view(z,g,2,v)
       if x is None:continue
       for n in SCALES:
        for d in range(2):
         with warnings.catch_warnings():
            warnings.simplefilter('ignore');r=core.s57_qualified_battery(x[:n,d],backend='f3',order='ordered_time',dt=1.,clock_provenance='synthetic declared dt=1; not physical sensor clock')
         old=rows[3*g+2]['views'][v][str(n)][str(d)]
         assert r['status']==old['status'];c['actual_F3_batteries']+=1
         for k,t in old['fields'].items():
            q=r['fields'][k];assert q['value']==t['value'] and q['unit']==t['unit'] and q['status']==t['status'];c['actual_F3_fields']+=1
    # Attribution contrasts between exact paired worlds, all field-level and pair-level signs.
    response=collections.defaultdict(collections.Counter);pairs=collections.defaultdict(collections.Counter);sequence=collections.defaultdict(collections.Counter)
    for g in range(54):
      rr=rows[3*g:3*g+3];cx=rr[0]['context'];split=rr[0]['split']
      for a0,b0 in ((0,1),(1,2),(0,2)):
       for v in VIEWS:
        for d in range(2):
         sig={}
         for n in SCALES:
            va=rr[a0]['views'][v][str(n)][str(d)]['fields'];vb=rr[b0]['views'][v][str(n)][str(d)]['fields']
            sf={f:sign(va[f]['value'],vb[f]['value']) for f in names};sig[n]=sf
            for f,x in sf.items():response[(split,cx,v,n,d,a0,b0,f)][x]+=1
            # All 406 field pairs, not just favorable combinations. Excludes non-directional categories and unresolved.
            for f1,f2 in itertools.combinations(names,2):
                x,y=sf[f1],sf[f2]
                if x in ('increase','decrease') and y in ('increase','decrease'):typ='co_direction' if x==y else 'opposition'
                else:typ='unavailable_or_non_directional'
                pairs[(split,cx,v,n,d,a0,b0,f1,f2)][typ]+=1
         for f in names:
            # Ordered prefixes are not separate times of mechanism; sign path is descriptive.
            key=(split,cx,v,d,a0,b0,f)
            sequence[key]['->'.join(sig[n][f] for n in SCALES)]+=1
    def kdict(x):return {'|'.join(map(str,k)):dict(v) for k,v in x.items()}
    rst={'field_sign_counts':kdict(response),'pair_sign_counts':kdict(pairs),'prefix_sign_paths':kdict(sequence),
         'definition':'Exact numerical zero; near<=32ULP distinct from directional change; pair counts only if both increase/decrease. Prefix ordering descriptive not causal lead-lag; no physical resolution asserted.'}
    js(a.responses,rst)
    js(a.output,{'assertions':sum(c.values()),'checks':dict(c),'status_counts':dict(field_status),'unique_calls_recomputed':unique,'missing_refused':missing,'measurements_sha256':sha(a.measures),'source_sha256':sha(a.raw),'results_sha256':sha(a.results),'responses_sha256':sha(a.responses),'scope':'independent acquisition oracle, direct moments, model score/bootstrap recalculation, representative actual F3 remeasurement; no refit of models'})
    print('assertions',sum(c.values()),'unique',unique,'missing',missing)
if __name__=='__main__':main()
