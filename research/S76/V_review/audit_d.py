"""S76-D independent geometric/tangent/summary audit; no monolith import."""
import argparse,collections,hashlib,itertools,json,math,zipfile
from pathlib import Path
import numpy as np
CHECKS=0
def test(ok,why):
    global CHECKS;CHECKS+=1
    if not ok:raise AssertionError(why)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_text())
def eq(a,b,why):
    if isinstance(a,list):
        test(len(a)==len(b),why)
        for x,y in zip(a,b):eq(x,y,why)
    elif a is None or b is None:test(a is b,why)
    else:test(math.isclose(a,b,abs_tol=1e-12,rel_tol=1e-12),why)
def truth(k,p):
    log3=math.log(3)
    H=math.fsum(-v*math.log(v) for v in (p,1-p))
    return [k*math.log(2)/log3,k*H/log3,-k*math.log(math.fsum(v*v for v in (p,1-p)))/log3]
def cat(x,r):
    return None if x is None else int(x>r+.25)-int(x<r-.25)
def audit(folder):
    chk=folder/'S76_D_PREHELD.zip'
    test(sha(chk)=='ed86bfd720e316918bd93f1e358a787be935569a9380c163a77615adca4810fc','preheld ZIP hash')
    with zipfile.ZipFile(chk) as z:
        test(z.testzip() is None,'CRC preheld')
        for n in z.namelist():test(z.read(n)==(folder/n).read_bytes(),'preheld '+n)
    for name in ('FROZEN.sha256','SOURCE.sha256'):
        for l in (folder/name).read_text().splitlines():
            h,n=l.split(maxsplit=1);test(h==sha(folder/n),'freeze '+n)
    p=load(folder/'protocol.json');s=load(folder/'held/summary.json')
    rows=load(folder/'held/estimates.json');parts=load(folder/'held/partitions.json');tw=load(folder/'held/tangent_witnesses.json');bat=load(folder/'held/batteries.json')
    depth=p['symbolic_depth'];weights=[2*(3**i) for i in range(depth-1,-1,-1)];den=3**depth;G=6
    cases=set(tuple(x) for x in p['strata']);groups={k+(g,) for k in cases for g in range(G)}
    ix={(x['k'],x['p'],x['g'],x['source'],x['view']):x for x in rows}
    pix={(x['k'],x['p'],x['g'],x['view']):x for x in parts}
    wix={(x['k'],x['p'],x['g'],x['q']):x for x in tw}
    bix={(x['k'],x['p'],x['g'],x['view']):x for x in bat}
    test(len(groups)==72==s['groups'],'group count')
    test(len(ix)==len(rows)==72*19==s['rows'],'view completeness')
    test(len(pix)==len(parts)==72*3,'partition group/view completeness')
    test(len(wix)==len(tw)==72*4==s['tangent_witnesses'],'tangent count')
    test(len(bix)==len(bat)==36==s['batteries'],'battery count')
    test(sum(len(r['qualified']['fields']) for r in bat)==s['battery_fields']==1044,'battery fields')
    for k,prob,g in groups:
        key=(k,prob,g);dqs=truth(k,prob)
        # Recompute all finite partition counts from independent seeded bits.
        rng=np.random.default_rng(np.random.SeedSequence([p['seed_namespace'],k,int(round(prob*100)),g,2]))
        bits=(rng.random((512,k,depth))<prob).astype(np.int64)
        for name,n in [('base',256),('n_half',128),('n_double',512)]:
            r=pix[key+(name,)];test(r['n']==n,'partition support')
            for ell,z in zip(p['partition_depths'],r['rows']):
                counts=collections.Counter(tuple(a[:,:ell].flat) for a in bits[:n])
                ordered=sum(c*(c-1) for c in counts.values())
                d=ell*math.log(3)
                expected=[math.log(len(counts))/d,math.fsum(-(c/n)*math.log(c/n) for c in counts.values())/d,-math.log(ordered/(n*(n-1)))/d if ordered else None]
                test(z['ell']==ell and z['occ']==len(counts) and z['ordered_collision_pairs']==ordered,'partition counts')
                eq(expected,z['estimated'],'partition estimates');eq(dqs,z['exact'],'true infinite dimensions');eq(math.log(n)/d,z['occupancy_entropy_bound'],'finite sample cap')
        rng=np.random.default_rng(np.random.SeedSequence([p['seed_namespace'],k,int(round(prob*100)),g,1]))
        sym=(rng.random((1024+depth+1,k))<prob).astype(np.int64)
        def num(q,i=0):return sum(int(bit)*w for bit,w in zip(sym[q:q+depth,i],weights))
        for q in (0,1,2,4):
            r=wix[key+(q,)];diff=abs((1-2*int(sym[15,0]))*weights[15-q])
            test(r['initial_difference_numerator']==weights[15] and r['final_difference_numerator']==diff==weights[15]*3**q,'integer tangent witness')
            test(r['denominator']==den,'integer denominator')
            eq(math.log(diff/weights[15]),r['measured_log_multiplier'],'measured tangent')
            eq(q*math.log(3),r['true_log_multiplier'],'exact tangent')
            test(r['alias_identity'],'symbolic alias flag')
        for name,(n,unit) in p['iid_views'].items():
            r=ix[key+('iid_direct',name)];test((r['n'],r['w'],r['q'],r['unit'])==(n,None,None,unit),'IID support');eq(r['truth'],dqs,'geometry reference')
        for name,(n,w,unit) in p['path_views'].items():
            r=ix[key+('ordered_path',name)];test((r['n'],r['w'],r['q'],r['unit'])==(n,w,w//n,unit),'path support');eq(r['truth'],dqs,'geometry reference')
        for m,tau in p['delay_m_tau']:
            r=ix[key+('scalar_delay',f'm{m}_tau{tau}')]
            test((r['n'],r['w'],r['q'],r['m'],r['tau'],r['vectors'])==(256,512,2,m,tau,256-(m-1)*tau),'delay support distinct')
            eq(r['truth'],dqs,'original latent geometry, not projected truth')
        if g==0 and k in p['battery_strata_k']:
            for v in p['battery_views']:
                r=bix[key+(v,)]
                if v=='identity':raw=[num(0)/den]*256;dt=1;order='ordered_time'
                elif v=='iid_unordered':raw=[sum(int(x)*w for x,w in zip(a[0],weights))/den for a in bits[:256]];dt=None;order='unordered'
                else:
                    n,w,_=p['path_views'][v];q=w//n;raw=[num(t*q)/den for t in range(n)];dt=q;order='ordered_time'
                test(r['raw']==raw and r['dt']==dt and r['order']==order,'actual battery raw and cadence')
    def get(key,source,view,e):return ix[key+(source,view)]['estimate'][e]['value']
    for row in s['sign_accuracy']:
        k,prob=row['k'],row['p'];key=(k,prob);rr=row['reference'];e=row['estimator']
        vals=[get(key+(g,),row['source'],row['view'],e) for g in range(G)]
        ok=[v for v in vals if v is not None]
        test(row['n_groups']==G and row['available']==len(ok),'sign accuracy availability')
        dqs=truth(k,prob)
        for j,d in enumerate(dqs):
            eq(row['category_accuracy_by_Dq'][j],sum(cat(v,rr)==cat(d,rr) for v in vals)/G,'dimension category accuracy')
            eq(row['median_abs_deviation_by_Dq'][j],float(np.median([abs(v-d) for v in ok])) if ok else None,'median error')
        eq(row['median'],float(np.median(ok)) if ok else None,'median')
    for row in s['stability']:
        key=(row['k'],row['p']);source=row['source'];base='m8_tau2' if source=='scalar_delay' else 'base'
        pairs=[(get(key+(g,),source,base,row['estimator']),get(key+(g,),source,row['view'],row['estimator'])) for g in range(G)]
        valid=[(v,w) for v,w in pairs if v is not None and w is not None]
        test((row['groups'],row['comparable'],row['flips'])==(G,len(valid),sum(cat(v,row['reference'])!=cat(w,row['reference']) for v,w in valid)),'category stability')
    for row in s['unit_invariance']:
        key=(row['k'],row['p']);source=row['source'];e=row['estimator']
        pairs=[(get(key+(g,),source,'base',e),get(key+(g,),source,row['view'],e)) for g in range(G)]
        ds=[abs(v-w) for v,w in pairs if v is not None and w is not None]
        test((row['comparable'],row['availability_mismatch'])==(len(ds),sum((v is None)!=(w is None) for v,w in pairs)),'unit availability')
        eq(row['max_abs_difference'],max(ds) if ds else None,'unit difference')
    identity_checks=[]
    for row in s['rate_ordering']:
        pairs=[(get(key,'ordered_path','q1_same_n',row['estimator']),get(key,'ordered_path','q4_same_n',row['estimator'])) for key in groups]
        outcomes=[1. if b>a else .5 if b==a else 0. for a,b in pairs if a is not None and b is not None]
        test(row['groups']==len(groups) and row['comparable']==len(outcomes),'same count ranking')
        eq(row['paired_order_accuracy'],sum(outcomes)/len(outcomes) if outcomes else None,'positive common multiplier rank')
        identity_checks.append(row['paired_order_accuracy'])
    for row in s['partition_summary']:
        key=(row['k'],row['p']);ell=row['ell'];vals=[pix[key+(g,row['view'])]['rows'][ell-1]['estimated'] for g in range(G)]
        each=[[v[i] for v in vals if v[i] is not None] for i in range(3)]
        test(row['availability']==[len(v) for v in each],'partition summary availability')
        eq(row['medians'],[float(np.median(v)) if v else None for v in each],'partition medians')
    for row in s['analytic_exact']:
        dqs=truth(row['k'],row['p'])
        eq(row['Dq'],dqs,'true Dq')
        eq(row['true_lambda_per_map_step'],row['q']*math.log(3),'power map multiplier')
        test(row['categories']==[cat(d,row['r']) for d in dqs],'exact categories')
        eq(row['Tlog'],[(d-row['r'])*math.log(row['n']) for d in dqs],'historical formula')
    gates=[]
    for e in ('TwoNN','LevinaBickel'):
        acc=[r for r in s['sign_accuracy'] if (r['estimator'],r['p'],r['source'],r['reference'])==(e,.5,'iid_direct',4)]
        st=[r for r in s['stability'] if (r['estimator'],r['reference'])==(e,4)]
        rank=next(r for r in s['rate_ordering'] if (r['estimator'],r['reference'],r['function'])==(e,4,'d_minus_r'))
        def stable(src):return all(r['comparable']/r['groups']>=.9 and r['comparable']>0 and r['flips']/r['comparable']<=.1 for r in st if r['source']==src)
        gate={'estimator':e,'monofractal_iid_base_ref4':all(r['available']/G>=.9 and r['category_accuracy_by_Dq'][0]>=.8 for r in acc),
              'iid_n_stability_ref4':stable('iid_direct'),'direct_path_rate_ordering_ref4':rank['comparable']/len(groups)>=.9 and rank['paired_order_accuracy']>=.8,
              'delay_stability_ref4':stable('scalar_delay')}
        test(gate==next(r for r in s['gates'] if r['estimator']==e),'gate '+e);gates.append(gate)
    replay={}
    for n in ['estimates','partitions','tangent_witnesses','batteries','summary']:
        a=folder/'held'/f'{n}.json';b=folder/'replay'/f'{n}.json'
        if b.exists():test(a.read_bytes()==b.read_bytes(),'replay '+n);replay[n]=sha(a)
    return dict(status='PASS',checks=CHECKS,groups=len(groups),views=len(ix),raw_batteries=len(bat),partitions=len(parts)*5,tangent_rows=len(wix),analytic_rows=len(s['analytic_exact']),same_count_rank_cells=len(s['rate_ordering']),gates=gates,replay_files=replay,scope='Infinite product Cantor D0/D1/D2 are not finite 24-digit sample support dimensions nor truth for scalar delay projection. q spans both physical sampling stride (duration changes) and map power; same observations cannot distinguish these meanings without clock declaration. Identity ensemble support not single-trajectory geometry. Grouped views and q1/q4 duplicates not independent. The rate ordering test is a declared engineering falsification, not a consistency requirement on valid dimension estimators. No HELD fit.')
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('folder',type=Path);a.add_argument('out',type=Path);p=a.parse_args()
    result=audit(p.folder);p.out.write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n');print('PASS',result['checks'],'checks',result['gates'])
