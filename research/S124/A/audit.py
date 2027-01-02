"""Independent audit and pre-specified entrypoint checks; stress outside original scope marked post-hoc."""
import argparse,json,sys,hashlib,itertools
from pathlib import Path
import numpy as np
import run
def geometry(d,family,split,i):
    seed=np.random.SeedSequence([12441017,d,['affine','graph'].index(family),int(split=='HELD'),i])
    rng=np.random.default_rng(seed)
    u=rng.uniform(-1,1,(256,d))*np.geomspace(1,1/8,d)
    x=np.zeros((256,20));x[:,:d]=u
    if family=='graph':x[:,d:2*d]=3*u*u
    q,r=np.linalg.qr(rng.normal(size=(20,20)));q*=np.sign(np.diag(r))
    return x,q,rng.normal(size=x.shape)
def distances(x,standard,n=32):
    if standard:
        y=x-x[0];sd=np.sqrt(np.mean((y-y.mean(0))**2,axis=0))
        x=y[:,sd>0]/sd[sd>0]
    x=x[:n]
    a,b=np.triu_indices(len(x),1)
    return np.sqrt(np.einsum('ij,ij->i',x[a]-x[b],x[a]-x[b]))
def diagnostic(x,y,metric,n=32):
    a=distances(x,metric=='standardized',n);b=distances(y,metric=='standardized',n)
    a/=np.linalg.norm(a);b/=np.linalg.norm(b)
    return float(np.max(np.abs(a-b))/max(a))
def main():
    p=argparse.ArgumentParser();p.add_argument('--core',required=True);p.add_argument('--results',required=True);p.add_argument('--output',required=True);args=p.parse_args()
    j=json.loads(Path(args.results).read_text());rows=j['rows'];m=run.load(args.core)
    checks=0
    def check(condition):
        nonlocal checks
        assert condition
        checks+=1
    check(len(rows)==1680)
    check(j['core_sha256']==run.CORE_SHA);check(j['protocol_sha256']==run.sha(Path(__file__).parent/'protocol.md'))
    check(len({(r['split'],r['d_latent'],r['family'],r['rep'],r['view']) for r in rows})==len(rows))
    by={(r['split'],r['d_latent'],r['family'],r['rep'],r['view']):r for r in rows}
    for split,reps in [('DEV',2),('HELD',4)]:
        for d,family,i in itertools.product(range(1,11),run.FAMILIES,range(reps)):
            base,q,noise=geometry(d,family,split,i)
            raw=by[split,d,family,i,'raw']
            check(raw['fields']['direct_rank']['value']==d*(2 if family=='graph' else 1))
            for mode in run.VIEWS:
                row=by[split,d,family,i,mode]
                x,ids,cap,obs,decl=run.view(base,q,noise,d,mode)
                ordered=sorted(range(len(x)),key=lambda idx:tuple(x[idx]))
                if len(x)>cap:
                    rng=np.random.Generator(np.random.PCG64(run.SEED))
                    ordered=np.array(ordered)[np.sort(rng.choice(len(x),cap,replace=False))]
                selected=x[ordered].copy();selected[selected==0]=0;idx=ids[ordered]
                check(row['retained_sha256']==hashlib.sha256(np.asarray(selected,dtype='<f8').tobytes()).hexdigest())
                check(row['ids_sha256']==hashlib.sha256(np.asarray(np.sort(idx),dtype='<i8').tobytes()).hexdigest())
                check(row['n_retained']==len(selected))
                check(row['d_observed_intrinsic']==obs)
                if mode=='projection':check(row['fields']['direct_rank']['value']==obs)
                if mode.startswith('noise'):check(row['noise_distribution_support_dimension']==20)
                for metric in ('euclidean','standardized'):
                    if decl!='SAME_ACQUISITION':
                        check(row['contract'][metric]==('DECLARATION_REQUIRED' if decl=='UNDECLARED' else decl))
                        check(row['metric_delta'][metric] is None)
                    else:
                        z=diagnostic(base,selected[np.argsort(idx)],metric)
                        check(abs(z-row['metric_delta'][metric])<1e-11)
                        check(row['contract'][metric]==('COMPARABLE_PROTOCOL_ONLY' if z<=1e-8 else 'METRIC_CHANGED_OR_UNRESOLVED'))
                        # Full verification of accepted observed profile, not just 32 landmarks, in this synthetic atlas.
                        if z<=1e-8:check(diagnostic(base,selected[np.argsort(idx)],metric,256)<=1e-8)
                if mode=='reverse':
                    check(row['fields']==raw['fields'])
                if mode in run.ISO:
                    check(row['contract']['euclidean']=='COMPARABLE_PROTOCOL_ONLY')
                # independently invoke actual core on one case per d, split, family and mode
                if i==0:
                    t=m.two_nn_points_detail(selected);l=m.levina_bickel_cloud_detail(selected,k=10)
                    f=m.s80_f3_cloud_detail(x,order='unordered',max_points=cap,seed=run.SEED,k=10,theiler=0)
                    for key,val in [('native_twonn',t),('native_lb',l),('f3_twonn',f['TwoNN']),('f3_lb',f['LevinaBickel'])]:
                        check(row['fields'][key]==run.result(val))
    # Entry contract of existing core: non-finite, wrong order, forbidden Theiler, short record, constant.
    x=np.arange(40,dtype=float).reshape(20,2)
    entry={}
    for key,a,kwargs in [('wrong_order',x,{'order':'temporal'}),('wrong_theiler',x,{'order':'unordered','theiler':1}),
                         ('nonfinite',np.where(x==3,np.nan,x),{'order':'unordered'}),('short',x[:5],{'order':'unordered'}),
                         ('constant',np.zeros((8,2)),{'order':'unordered'})]:
        try:entry[key]=m.s80_f3_cloud_detail(a,**kwargs)['status']
        except ValueError:entry[key]='ValueError'
    check(entry['wrong_order']==entry['wrong_theiler']=='ValueError')
    check(entry['nonfinite']=='NON_ESTIMABLE_NONFINITE_OR_GAP')
    check(entry['short']=='NON_ESTIMABLE_INSUFFICIENT_ROWS')
    check(entry['constant']=='NON_ESTIMABLE_CONSTANT_CLOUD')
    # Post-hoc adversarial witness: sample of 32 can miss change outside sample.
    # It is essential to recommend certificates of actual transforms, all matched pair distances where feasible,
    # or explicit probabilistic confidence; not call sample test a proof.
    base,_,_=geometry(2,'graph','DEV',0);y=base.copy();y[48,10]=1.0
    claim,delta=run.contract(base,np.arange(256),y,np.arange(256),'SAME_ACQUISITION','euclidean')
    full=diagnostic(base,y,'euclidean',256)
    check(claim=='COMPARABLE_PROTOCOL_ONLY');check(full>1e-8)
    post={'status_sample32':claim,'delta_sample32':delta,'delta_full256':full,'interpretation':'POST_HOC: false declaration/local change can evade sampled metric check; full comparison or transform certificate needed'}
    out={'checks':checks,'entrypoints':entry,'post_hoc_challenge':post,'input_sha256':run.sha(args.results)}
    Path(args.output).write_text(json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n')
    print(out)
if __name__=='__main__':main()
