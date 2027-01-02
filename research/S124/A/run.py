"""S124-A paired synthetic affine/curved geometry and contract. No core changes."""
import argparse, hashlib, importlib.util, itertools, json, sys
from pathlib import Path
import numpy as np
from scipy.spatial.distance import pdist
CORE_SHA='b965636e249a198dde78e9c6182f468d920836d666207fdd7279ecf3dda13732'
SEED=12441017
N=256
P=20
METHODS=['native_twonn','native_lb','f3_twonn','f3_lb','pca95','direct_rank']
VIEWS=['raw','reverse','translate','rotate','common_scale','standardize','units','projection','noise_low','noise_high','noise_unknown','cap128','paired128','stride2']
ISO={'reverse','translate','rotate','common_scale'}
FAMILIES=['affine','graph']
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(path):
    if sha(path)!=CORE_SHA: raise ValueError('core hash mismatch')
    spec=importlib.util.spec_from_file_location('tlog_s124a',str(path)); m=importlib.util.module_from_spec(spec)
    sys.modules[spec.name]=m;spec.loader.exec_module(m);return m
def world(d,family,split,i):
    rng=np.random.default_rng(np.random.SeedSequence([SEED,d,FAMILIES.index(family),0 if split=='DEV' else 1,i]))
    x=rng.uniform(-1,1,(N,d))*np.geomspace(1,1/8,d)
    base=np.zeros((N,P));base[:,:d]=x
    if family=='graph':base[:,d:2*d]=3*x*x
    q,r=np.linalg.qr(rng.normal(size=(P,P)));q=q*np.sign(np.diag(r))
    assert np.max(np.abs(q.T@q-np.eye(P)))<1e-12
    noise=rng.normal(size=base.shape)
    return base,q,noise
def zscore(a):
    x=a-a[:1]; s=x.std(0);active=np.any(x!=0,axis=0)
    return x[:,active]/s[active] if np.any(active) else None
def view(base,q,noise,d,mode):
    a=base.copy();ids=np.arange(N);cap=N;decl='SAME_ACQUISITION';obs=d
    if mode=='reverse':a=a[::-1];ids=ids[::-1]
    elif mode=='translate':a=a+17.75
    elif mode=='rotate':a=a@q
    elif mode=='common_scale':a=a*64
    elif mode=='standardize':
        x=a-a[:1];s=x.std(0);active=s>0;a[:,active]=x[:,active]/s[active]
    elif mode=='units':a=a*np.geomspace(.125,8,P)
    elif mode=='projection':obs=max(1,d//2);a[:,obs:]=0;decl='PROJECTED_SUPPORT'
    elif mode in ('noise_low','noise_high','noise_unknown'):
        a=a+(.002 if mode!='noise_high' else .05)*noise
        obs=None;decl='UNDECLARED' if mode=='noise_unknown' else 'NOISY_ACQUISITION'
    elif mode=='cap128':cap=128;decl='SAMPLE_POLICY_CHANGED'
    elif mode in ('paired128','stride2'):
        ids=np.arange(0,N,2) if mode=='stride2' else np.random.default_rng(SEED).choice(N,128,replace=False)
        a=a[ids];decl='SAMPLE_POLICY_CHANGED'
    return a,ids,cap,obs,decl
def canonical(a,ids,cap):
    x=a.copy();x[x==0]=0
    order=np.lexsort(x[:,::-1].T)
    if len(order)>cap: order=order[np.sort(np.random.Generator(np.random.PCG64(SEED)).choice(len(order),cap,replace=False))]
    return x[order],ids[order]
def result(d):
    return {'value':None if d['value'] is None else float(d['value']),'status':str(d['status'])}
def measure(m,a,ids,cap):
    r,chosen=canonical(a,ids,cap)
    f=m.s80_f3_cloud_detail(a,order='unordered',max_points=cap,seed=SEED,k=10,theiler=0)
    t=m.two_nn_points_detail(r);l=m.levina_bickel_cloud_detail(r,k=10);p=m.s46_pca95_cloud_detail(r)
    h=hashlib.sha256(np.ascontiguousarray(r,dtype='<f8').tobytes()).hexdigest()
    assert h==f['selected_multiset_sha256']
    out={'native_twonn':result(t),'native_lb':result(l),'f3_twonn':result(f['TwoNN']),'f3_lb':result(f['LevinaBickel']),'pca95':result(p),'direct_rank':{'value':p['rank_numerical'],'status':'DESCRIPTIVE_NUMERICAL_RANK'}}
    return out,h,r,chosen
def metric_delta(a,b,metric):
    if metric=='standardized':a=zscore(a);b=zscore(b)
    if a is None or b is None:return None
    x=pdist(a[:32]);y=pdist(b[:32])
    sx=np.linalg.norm(x);sy=np.linalg.norm(y)
    if sx==0 or sy==0:return None
    return float(np.max(np.abs(x/sx-y/sy))/np.max(x/sx))
def contract(base,base_ids,r,ids,decl,metric):
    if decl=='UNDECLARED':return 'DECLARATION_REQUIRED',None
    if decl!='SAME_ACQUISITION':return decl,None
    if not np.array_equal(np.sort(ids),np.sort(base_ids)):
        return 'MATCHED_IDS_REQUIRED',None
    x=base[np.argsort(base_ids)];y=r[np.argsort(ids)]
    delta=metric_delta(x,y,metric)
    if delta is None or delta>1e-8:return 'METRIC_CHANGED_OR_UNRESOLVED',delta
    return 'COMPARABLE_PROTOCOL_ONLY',delta
def run(m):
    rows=[];checks=0
    for split,reps in [('DEV',2),('HELD',4)]:
        for d,family,i in itertools.product(range(1,11),FAMILIES,range(reps)):
            base,q,noise=world(d,family,split,i)
            expected_rank=d if family=='affine' else 2*d
            assert np.linalg.matrix_rank(base-base[:1])==expected_rank
            checks+=1
            for mode in VIEWS:
                a,ids,cap,obs,decl=view(base,q,noise,d,mode)
                fields,h,r,chosen=measure(m,a,ids,cap)
                if mode=='raw':br=r;bi=chosen
                ct={};delta={}
                for metric in ('euclidean','standardized'):
                    ct[metric],delta[metric]=contract(br,bi,r,chosen,decl,metric)
                # Hidden instrument perturbation falsely declared identical: metric alone can detect this example.
                hidden=None
                if mode=='noise_unknown':hidden=contract(br,bi,r,chosen,'SAME_ACQUISITION','euclidean')[0]
                rows.append({'split':split,'d_latent':d,'d_observed_intrinsic':obs,
                             'noise_distribution_support_dimension':P if mode.startswith('noise') else None,
                             'family':family,'rep':i,'view':mode,'n_input':len(a),'n_retained':len(r),
                             'retained_sha256':h,'ids_sha256':hashlib.sha256(np.asarray(np.sort(chosen),dtype='<i8').tobytes()).hexdigest(),
                             'fields':fields,'declaration':decl,'contract':ct,'metric_delta':delta,'hidden_noise_contract_if_false_declaration':hidden})
                if mode in ISO:
                    assert metric_delta(br[np.argsort(bi)],r[np.argsort(chosen)],'euclidean')<=1e-8
                    checks+=1
    return rows,checks
def avg(x):return float(np.mean(x)) if len(x) else None
def summary(rows):
    out={};held=[r for r in rows if r['split']=='HELD'];raw={(r['d_latent'],r['family'],r['rep']):r for r in held if r['view']=='raw'}
    for family in FAMILIES+['both']:
        out[family]={}
        for mode in VIEWS:
            selected=[r for r in held if r['view']==mode and (family=='both' or family==r['family'])]
            results={}
            for meth in METHODS:
                metric='standardized' if meth.startswith('f3') else 'euclidean'
                vals=[];mae=[];fixed=[];accepted=[];flips=0
                for r in selected:
                    v=r['fields'][meth]['value'];r0=raw[(r['d_latent'],r['family'],r['rep'])]['fields'][meth]['value']
                    if v is not None:
                        fixed.append(abs(v-r['d_latent']))
                        if r['d_observed_intrinsic'] is not None:mae.append(abs(v-r['d_observed_intrinsic']))
                    if v is not None and r0 is not None:
                        delta=abs(v-r0);vals.append(delta)
                        if meth in METHODS[:4]:flips+=int(np.sign(v-4)!=np.sign(r0-4))
                        if r['contract'][metric]=='COMPARABLE_PROTOCOL_ONLY':accepted.append(delta)
                results[meth]={'n':len(selected),'available':len(fixed),'joint_available':len(vals),
                               'latent_abs_difference':avg(fixed),'observed_abs_difference':avg(mae),
                               'median_abs_delta':float(np.median(vals)) if vals else None,
                               'naive_stability_fraction':avg([v<=.15 for v in vals]),'qualified_joint_n':len(accepted),
                               'qualified_stability_fraction':avg([v<=.15 for v in accepted]),
                               'sign4_flips':flips if meth in METHODS[:4] else None}
            out[family][mode]=results
    return out
def main():
    p=argparse.ArgumentParser();p.add_argument('--core',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    rows,checks=run(load(a.core));out={'core_sha256':CORE_SHA,'protocol_sha256':sha(Path(__file__).parent/'protocol.md'),
    'rows':rows,'assertions_primary':checks,'summary_held':summary(rows)}
    Path(a.output).write_text(json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n')
    print('rows',len(rows),'checks',checks)
if __name__=='__main__':main()
