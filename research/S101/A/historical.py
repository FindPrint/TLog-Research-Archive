"""Historical S100 development only; no changes or new physical claims."""
from run import *
p=P.parents[1]/'s100/C'
spec=importlib.util.spec_from_file_location('s100run',p/'run.py');r=importlib.util.module_from_spec(spec);sys.modules[spec.name]=r;spec.loader.exec_module(r)
dev=r.load(p/'DEV.json');held=r.load(p/'HELD.json');hist=r.load(p/'POSTHOC_NUMERICAL.json')
def delta(e):
    a=val(e['windows'][1]['fields'][2]['MaxLyapunov']);b=val(e['windows'][2]['fields'][2]['MaxLyapunov']);d=b-a
    return a,b,d,rad(a)+rad(b)+rad(d)
out={}
for t in r.TARGETS:
    a=np.array([delta(e) for e in dev if r.target(e,t) is not None]);b=np.array([delta(e) for e in held if r.target(e,t) is not None])
    x=a[:,2];z=(b[:,2]-x.mean())/x.std();q=float(np.max(a[:,3]));lo=float(np.min(x));hi=float(np.max(x))
    h=[e for e in hist if e['target']==t and e['mode']=='BASE_SIGN'][0]['top_contributors'][0];assert np.isclose(np.max(abs(z)),h['max_abs_z'],rtol=1e-12)
    out[t]={'min':lo,'max':hi,'sd':float(x.std()),'range':hi-lo,'max_radius':q,'unresolved':bool(hi-lo<=2*q),'max_abs_z':float(np.max(abs(z))),'n_train':len(x),'n_previous_held':len(b),'n_previous_held_outside':int(np.sum((b[:,2]+b[:,3]<lo-q)|(b[:,2]-b[:,3]>hi+q))),'previous_held_now_dev_only':True}
dump(P/'HISTORICAL.json',out)
