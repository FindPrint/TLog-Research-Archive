import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
import argparse, hashlib, json, csv, math, sys, importlib.util, warnings
from pathlib import Path
import numpy as np
from scipy.integrate import cumulative_trapezoid
ROOT=Path(__file__).resolve().parent
SOURCE_SHA='e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc'
VIEWS=[(64,8),(128,8),(256,8),(128,4),(128,16)]
METHODS=['TwoNN','LevinaBickel']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,o):p.write_text(json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+'\n')
def source():
    candidates = [Path(os.environ['TLOG_SOURCE'])] if 'TLOG_SOURCE' in os.environ else list(ROOT.parent.glob('root/input/*/*Candidate.py'))
    f=next(f for f in candidates if sha(f)==SOURCE_SHA)
    spec=importlib.util.spec_from_file_location('tlog',f); m=importlib.util.module_from_spec(spec);sys.modules['tlog']=m;spec.loader.exec_module(m);return m
def clean(v):
    if isinstance(v,(float,np.floating)):return float(v) if np.isfinite(v) else None
    if isinstance(v,np.integer):return int(v)
    return v
def logx(t,a,b,p,x0):
    e=np.exp(-2*p*a*t)
    z=x0**(-2*p)*e+(b/a)*(-np.expm1(-2*p*a*t)) if a else x0**(-2*p)+2*p*b*t
    return -np.log(z)/(2*p)
def fit(u,t,p):
    it=cumulative_trapezoid(np.exp(2*p*u),t,initial=0)
    return float(np.linalg.lstsq(np.c_[t,-it],u-u[0],rcond=None)[0][0])
def group(seed,p):
    rng=np.random.default_rng(seed)
    a=float(rng.uniform(.30,.65));b=float(rng.uniform(.7,1.3));x0=float(rng.uniform(.35,.65))
    return a,b,x0
def acquire(seed,p,a,b,x0,n,h):
    t=np.linspace(0,h,n)
    rng=np.random.default_rng(np.random.SeedSequence([seed,n,h]))
    e1,e2,e3=rng.normal(0,.025,(3,n))
    crit=logx(t,0,b,p,x0)
    y=crit+e1; red=crit+e2
    out={}
    for sign in [-1,0,1]:
        u=logx(t,sign*a,b,p,x0)
        gain=crit-u
        assert np.allclose(np.exp(gain)*np.exp(u),np.exp(crit),rtol=1e-14,atol=0)
        c=gain+e2; direct=u+e3
        out[sign]=(y,red,c,direct)
    return t,out
def bank(split,mod,path):
    count,base=(24,731000) if split=='DEV' else (48,732000)
    battery=[];fits=[];arithmetic=[]
    for i in range(count):
        p=i//(count//3)+1;seed=base+i;a,b,x0=group(seed,p)
        for n,h in VIEWS:
            t,pos=acquire(seed,p,a,b,x0,n,h)
            # y is exactly one identical observation across all three latent conditions; don't recalculate redundant battery.
            sy=pos[0][0]
            for source_name,sign,obs in [('ambiguous',0,sy)]+[('calibrated',s,pos[s][3]) for s in [-1,0,1]]:
                # analyze raw physical amplitude, not log; positive finite
                x=np.exp(obs)
                for route in (['F3','native'] if n==128 and h==8 else ['F3']):
                    vals=mod.f3_compute_29_estimators(x) if route=='F3' else mod.estimator_battery(x)
                    assert len(vals)==29,(route,len(vals))
                    vals={k:clean(v) for k,v in vals.items()}
                    row=dict(seed=seed,p=p,a=a,b=b,x0=x0,condition=sign if source_name=='calibrated' else 'alias_all',n=n,duration=h,route=route,observation=source_name,fields=vals)
                    battery.append(row)
                    for field in METHODS:
                        d=vals.get(field)
                        if d is None or not isinstance(d,(float,int)):continue
                        for r in (2,4,8):
                            ref=(d-r)*math.log(n)
                            for fieldscale,nscale,rscale in [(1,1,1),(2,1,1),(.5,1,1),(1,2,1),(1,.5,1),(1,1,2),(1,1,.5)]:
                                v=(d*fieldscale-r*rscale)*math.log(n*nscale)
                                arithmetic.append([seed,p,row['condition'],n,h,route,source_name,field,d,r,fieldscale,nscale,rscale,ref,v])
            if n==128 and h==8:
                for s,(y,red,c,direct) in pos.items():
                    fits.append(dict(seed=seed,p=p,condition=s,a=s*a,b=b,x0=x0,red=fit((y+red)/2,t,p),complementary=fit(y-c,t,p),direct=fit(direct,t,p),alias_sha=hashlib.sha256(y.tobytes()+red.tobytes()).hexdigest()))
        print(split,seed,p,flush=True)
    dump(path/'BATTERIES.json',battery); dump(path/'FITS.json',fits)
    with (path/'SCALE.csv').open('w') as f:
        w=csv.writer(f);w.writerow('seed p condition n duration route observation field d r d_factor n_factor r_factor T_base T_scaled'.split());w.writerows(arithmetic)
def predict(d,t,o):return None if d is None else int(d>t)*o if d!=t else 0
def error(d,t,o,s):return predict(d,t,o)!=s
def rows(b,route,field):return [(z['seed'],z['p'],z['condition'],z['fields'].get(field)) for z in b if z['route']==route and z['observation']=='calibrated' and z['n']==128 and z['duration']==8]
def score(rows,t,o):
    rr=[r for r in rows if r[2]!=0]
    ne=sum(r[3] is None for r in rr);err=sum(error(r[3],t,o,r[2]) for r in rr)
    return dict(errors=err,N=len(rr),coverage=1-ne/len(rr),BER=err/len(rr),critical_near4=sum(r[3] is not None and abs(r[3]-4)<=.25 for r in rows if r[2]==0),critical_N=sum(r[2]==0 for r in rows))
def classify(d,t,o):return None if d is None else (1 if d>t else -1 if d<t else 0)*o
# symmetric strict sign; equal threshold means ambiguous; absence error.
predict=classify
def train(b):
    out={}
    for route in ('native','F3'):
        for f in METHODS:
            rr=rows(b,route,f);d=sorted(set(r[3] for r in rr if r[3] is not None))
            free=[d[0]-1]+[(x+y)/2 for x,y in zip(d[:-1],d[1:])]+[d[-1]+1] if d else [4.]
            out[route+'_'+f]={}
            for name,ts in {'r2':[2.],'r4':[4.],'r8':[8.],'free':free}.items():
                o,t=min(((o,t) for o in [-1,1] for t in ts),key=lambda ot:(score(rr,ot[1],ot[0])['BER'],ot[1],ot[0]))
                out[route+'_'+f][name]={'threshold':t,'orientation':o,'DEV':score(rr,t,o)}
    return out
def evaluate(b,fits,model):
    ref={}
    for key,mm in model.items():
        route,f=key.split('_',1);rr=rows(b,route,f);ref[key]={k:score(rr,z['threshold'],z['orientation']) for k,z in mm.items()}
        r=ref[key];r['PASS']=r['r4']['BER']<=.25 and r['r2']['BER']-r['r4']['BER']>=.05 and r['r8']['BER']-r['r4']['BER']>=.05 and r['r4']['BER']-r['free']['BER']<=.025
    ids=sorted(set(z['seed'] for z in fits)); by=[];critical={}
    for key in ('red','complementary','direct'):
        crit=[abs(z[key]) for z in fits if z['condition']==0];critical[key]={'mean_abs_error':float(np.mean(crit)),'N':len(crit)}
    for i in ids:
        r=[z for z in fits if z['seed']==i];assert len(set(z['alias_sha'] for z in r))==1
        by.append([sum(np.sign(z[k])!=z['condition'] for z in r if z['condition'])/2 for k in ('red','complementary','direct')])
    by=np.array(by);g=by[:,0]-by[:,1];rng=np.random.default_rng(733001);ci=np.quantile(g[rng.integers(0,len(g),(4000,len(g)))].mean(axis=1),[.025,.975])
    primary=dict(BER=dict(zip(('red','complementary','direct'),by.mean(axis=0).tolist())),group_N=len(g),gain=float(g.mean()),gain_CI=ci.tolist(),critical=critical,alias_groups=len(ids))
    primary['PASS']=primary['gain']>=.2 and ci[0]>0 and primary['BER']['direct']<=.15 and primary['BER']['complementary']<=.15
    return {'acquisition':primary,'reference':ref,'reference_all_PASS':all(r['PASS'] for r in ref.values()),'batteries':len(b)}
def main():
    ap=argparse.ArgumentParser();ap.add_argument('split',choices=['DEV','HELD']);ap.add_argument('--out',default=str(ROOT));args=ap.parse_args();path=Path(args.out)/args.split;path.mkdir(parents=True,exist_ok=True)
    mod=source();bank(args.split,mod,path)
    b=json.loads((path/'BATTERIES.json').read_text());f=json.loads((path/'FITS.json').read_text())
    if args.split=='DEV':
        model=train(b);dump(path/'MODEL.json',model)
    else:model=json.loads((Path(args.out)/'DEV'/'MODEL.json').read_text())
    dump(path/'RESULTS.json',evaluate(b,f,model))
if __name__=='__main__':main()
