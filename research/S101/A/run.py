import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import sys,hashlib,importlib.util,math,json,argparse,itertools
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from sklearn.linear_model import Ridge
from sklearn.ensemble import ExtraTreesRegressor
P=Path(__file__).resolve().parent
MON=P.parents[1]/'s95/root/deliver/TLog_V3_4_2_Universel_Candidate.py'
assert hashlib.sha256(MON.read_bytes()).hexdigest()=='950df6e54188440b213aac04422df65b5bbff35cf59f1bbec550a01aa42e0b06'
sp=importlib.util.spec_from_file_location('tlog101',MON);m=importlib.util.module_from_spec(sp);sys.modules[sp.name]=m;sp.loader.exec_module(m)
F=list(m.h8_registry()['fields']); NUM=[k for k in F if k!='SpectralRegime'];CLS={a:[k for k,v in m.h8_registry()['fields'].items() if v['h8_class']==a] for a in ['C2','C3','C5','C6']};assert len(F)==29
W=(128,256,512)
def seed(s):return int.from_bytes(hashlib.sha256(s.encode()).digest()[:8],'little')
def dump(p,r):p.write_text(json.dumps(r,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
def load(p):return json.loads(p.read_text())
def series(part,i,j):
    rng=np.random.default_rng(seed(f'S101|{part}|{i}')); t=np.arange(512.);z=rng.normal(size=(2,512));phi=rng.uniform(0,6.28);freq=rng.uniform(.025,.045);noise=rng.uniform(.15,.35)
    fam=['AR','OSC'][i%2] if part!='HELD' else ['AR_IMP','CHIRP','GARCH','LOGISTIC'][i%4]
    if fam.startswith('AR'):
        x=np.zeros(512);a=.2+.55*j
        for k in range(1,512):x[k]=a*x[k-1]+z[0,k]
        if fam=='AR_IMP':x[::37]+=z[1,::37]*4
    elif fam in ('OSC','CHIRP'):
        x=np.sin(phi+2*np.pi*(freq*(1+j)*t+(t*t*.00004*j if fam=='CHIRP' else 0)))+noise*z[0]
    elif fam=='GARCH':
        x=np.zeros(512);h=1
        for k in range(1,512):h=.1+(.1+.5*j)*x[k-1]**2+.25*h;x[k]=math.sqrt(h)*z[0,k]
    else:
        x=np.zeros(512);x[0]=.41+.02*np.sin(phi)
        for k in range(1,512):x[k]=(3.55+.4*j)*x[k-1]*(1-x[k-1])
        x+=.03*z[0]
    y=.4*x+.6*z[1]+j*.25*np.sin(2*np.pi*.10*t+phi);return fam,[x,y]
def batt(x,res=None,backend='f3'):
    r=m.s57_qualified_battery(x,backend=backend,order='ordered_time',dt=1.,clock_provenance='synthetic index, not physical clock',resolution=res)
    return {k:{a:v[a] for a in ('value','status','kind','unit','quantity_type')} for k,v in r['fields'].items()}
def raw(x):
    return [float(v) for v in (np.mean(x),np.std(x),np.quantile(x,.1),np.median(x),np.quantile(x,.9),np.ptp(x),np.mean(np.diff(x)**2),np.corrcoef(x[:-1],x[1:])[0,1])]
def measure(a):
    part,i,j=a;fam,x=series(part,i,j)
    views=[{'w':w,'raw':[raw(v[:w]) for v in x],'fields':[batt(v[:w]) for v in x]} for w in W]
    meta={}
    if i<4 and j==0:
        rng=np.random.default_rng(seed(f'S101-META|{part}|{i}'));v=x[0][:256]
        meta={'affine':batt(v*2+3),'quant':batt(np.round(v/.125)*.125,.125),'perm':batt(rng.permutation(v)),'native':batt(v,backend='native')}
    return {'part':part,'world':i,'state':j,'fam':fam,'views':views,'meta':meta}
def generate(part,workers):
    n={'DEV':32,'CAL':16,'HELD':32}[part];args=list(itertools.product([part],range(n),[0,1]))
    with ProcessPoolExecutor(max_workers=workers) as ex:rows=list(ex.map(measure,args))
    dump(P/f'{part}.json',rows)
def val(a):
    v=a['value'];return float(v) if isinstance(v,(float,int)) and math.isfinite(v) and a['status'] in ('AVAILABLE_POINT','AVAILABLE_ZERO') else np.nan
def rad(x):return 32*math.ulp(float(x)) if np.isfinite(x) else np.nan
def vector(r,mode):
    v=[];u=[];names=[];stats=[]
    def put(n,x,q=0,s='RAW'):
        v.append(x);u.append(q);names.append(n);stats.append(s)
    for b in r['views']:
        for j,raws in enumerate(b['raw']):
            for k,x in enumerate(raws):put(f'{b["w"]}:{j}:raw{k}',x,rad(x))
    if mode=='BASE':return v,u,names,stats
    use=F if mode in ('29','SIGN') else CLS[mode]
    deltas={}
    for i,b in enumerate(r['views']):
        for j,a in enumerate(b['fields']):
            for k in use:
                kname=f'{b["w"]}:{j}:{k}'
                if k=='SpectralRegime':
                    for c in ('powerlaw_fbm','powerlaw_fgn','nonqualified_spectrum'):put(kname+':'+c,int(a[k]['value']==c))
                    put(kname+':missing',int(a[k]['value'] is None));continue
                z=val(a[k]);put(kname,z,rad(z),'ZERO_EXACT' if z==0 else 'POINT' if np.isfinite(z) else 'NON_ESTIMABLE')
                put(kname+':avail',int(np.isfinite(z)))
                if mode=='SIGN' and i:
                    p=val(r['views'][i-1]['fields'][j][k]);d=z-p;q=rad(z)+rad(p)+rad(d);s='NON_ESTIMABLE' if not np.isfinite(d) else 'ZERO_EXACT' if d==0 else 'BELOW_RESOLUTION' if abs(d)<=q else 'POINT'
                    put(kname+':delta',d,q,s);put(kname+':sign',np.sign(d),0,s);deltas[(i,j,k)]=(d,s)
    if mode=='SIGN':
        for i in (1,2):
            pairs=[((i,j,k),(i,j,l)) for j in range(2) for k,l in itertools.combinations(NUM,2)]+[((i,0,k),(i,1,k)) for k in NUM]
            for a,b in pairs:
                d,s=deltas[a];e,t=deltas[b];status='NON_ESTIMABLE' if not np.isfinite(d*e) else 'BELOW_RESOLUTION' if 'BELOW_RESOLUTION' in (s,t) else 'ZERO_EXACT' if d==0 or e==0 else 'POINT'
                put('pair:'+str(a)+str(b),float(np.sign(d)*np.sign(e)),0,status)
    return v,u,names,stats
def mat(rows,mode):
    a=[vector(r,mode) for r in rows];return np.array([x[0] for x in a]),np.array([x[1] for x in a]),a[0][2],np.array([x[3] for x in a])
def prepare(dev,others,mode,guard):
    A,R,names,S=mat(dev,mode);finite=np.isfinite(A);lo=np.min(np.where(finite,A,np.inf),axis=0);hi=np.max(np.where(finite,A,-np.inf),axis=0)
    q=np.max(np.where(np.isfinite(R),R,0),axis=0);unresolved=(hi-lo<=2*q)|~finite.any(axis=0)
    def fix(X,U,T):
        if guard.startswith('RES'):
            X=X.copy();X[T=='BELOW_RESOLUTION']=np.nan;X[:,unresolved]=np.nan
        ood=np.isfinite(X)&((X+np.nan_to_num(U)<lo-q)|(X-np.nan_to_num(U)>hi+q))
        if guard=='RES_OOD':X[ood]=np.nan
        return X,ood
    A,ood=fix(A,R,S)
    med=np.array([np.median(a[np.isfinite(a)]) if np.isfinite(a).any() else 0. for a in A.T]);A=np.where(np.isfinite(A),A,med)
    mu=A.mean(axis=0);sd=A.std(axis=0);sd=np.where(sd==0,1,sd)
    if guard=='FLOOR':sd=np.maximum(sd,1e-6)
    def transform(X,U,T):
        X,od=fix(X,U,T);missing=~np.isfinite(X);Z=(np.where(missing,med,X)-mu)/sd
        if guard.startswith('RES'):Z=np.concatenate((Z,missing.astype(float),od.astype(float),(T=='ZERO_EXACT').astype(float),(T=='BELOW_RESOLUTION').astype(float)),axis=1)
        return Z,{'ood':int(od.sum()),'missing':int(missing.sum()),'unresolved_columns':int(unresolved.sum()),'max_abs_z':float(np.max(abs(Z))),'below_resolution':int(np.sum(T=='BELOW_RESOLUTION'))}
    aa,_=transform(*mat(dev,mode)[:2],mat(dev,mode)[3]);return aa,[transform(*mat(rows,mode)[:2],mat(rows,mode)[3]) for rows in others]
def infer():
    dev,cal,held=[load(P/f'{a}.json') for a in ('DEV','CAL','HELD')];out={};pred={};y=np.array([r['state'] for r in dev])
    for mode in ['BASE','29','SIGN','C2','C3','C5','C6']:
        for guard in (['RAW','FLOOR','RES','RES_OOD'] if mode=='SIGN' else ['RAW','RES_OOD'] if mode=='29' else ['RES_OOD']):
            a,sets=prepare(dev,[cal,held],mode,guard);key=mode+'_'+guard;out[key]={};pred[key]={}
            for model in ['RIDGE','ET']:
                e=Ridge(alpha=10) if model=='RIDGE' else ExtraTreesRegressor(n_estimators=64,max_depth=6,min_samples_leaf=3,max_features='sqrt',random_state=101,n_jobs=1);e.fit(a,y);out[key][model]={};pred[key][model]={}
                for rows,(X,d),part in zip([cal,held],sets,['CAL','HELD']):
                    v=np.clip(e.predict(X),0,1);err=(v-np.array([r['state'] for r in rows]))**2;out[key][model][part]={'brier':float(err.mean()),'meta':d,'by_family':{f:float(np.mean(err[[r['fam']==f for r in rows]])) for f in sorted(set(r['fam'] for r in rows))}};pred[key][model][part]=v.tolist()
    # paired difference in squared errors, randomized sign on independent worlds
    rng=np.random.default_rng(10199);tests=[]
    for model,key in itertools.product(['RIDGE','ET'],['BASE_RES_OOD','29_RES_OOD']):
        a=np.array(pred[key][model]['HELD']);b=np.array(pred['SIGN_RES_OOD'][model]['HELD']);yy=np.array([r['state'] for r in held]);diff=(((a-yy)**2-(b-yy)**2).reshape(-1,2)).mean(axis=1);rev=1-yy;alt=(((a-rev)**2-(b-rev)**2).reshape(-1,2)).mean(axis=1);s=rng.integers(0,2,size=(4095,len(diff)));perm=np.where(s==0,diff,alt).mean(axis=1);p=(1+np.sum(perm>=diff.mean()-1e-15))/4096
        tests.append({'model':model,'comparator':key,'gain':float(diff.mean()),'p':float(p)})
    prev=0
    for i in sorted(range(len(tests)),key=lambda i:tests[i]['p']):
        prev=max(prev, min(1,tests[i]['p']*(len(tests)-sorted(range(len(tests)),key=lambda i:tests[i]['p']).index(i))));tests[i]['holm']=prev
    dump(P/'RESULTS.json',{'models':out,'tests':tests});dump(P/'PRED.json',pred)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('part',choices=['DEV','CAL','HELD','infer']);ap.add_argument('--workers',type=int,default=3);a=ap.parse_args();infer() if a.part=='infer' else generate(a.part,a.workers)
