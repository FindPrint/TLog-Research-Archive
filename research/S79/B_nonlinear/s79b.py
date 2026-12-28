#!/usr/bin/env python3
import argparse, hashlib, importlib.util, json, math, os, pathlib, sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.spatial.distance import cdist, pdist
from scipy.special import ndtr
P=pathlib.Path(__file__).resolve().parent
SPEC=json.loads((P/'protocol.json').read_text()); MONO=P/'monolith.py'
W=SPEC['windows']; H=SPEC['horizons']; PR=tuple(SPEC['primary']); SIG=.025
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
assert sha(MONO)==SPEC['monolith_sha256']
def save(p,x):
    p=pathlib.Path(p);p.write_text(json.dumps(x,allow_nan=False,separators=(',',':'),sort_keys=True)+'\n')
def read(p): return json.loads(pathlib.Path(p).read_text())
def plain(x):
    if isinstance(x,dict):return {str(k):plain(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)):return [plain(v) for v in x]
    if isinstance(x,np.ndarray):return plain(x.tolist())
    if isinstance(x,(np.floating,float)):return float(x) if np.isfinite(x) else None
    if isinstance(x,(np.integer,)):return int(x)
    if isinstance(x,(np.bool_,)):return bool(x)
    return x
def getmono():
    if '_s79mono' not in sys.modules:
        spec=importlib.util.spec_from_file_location('_s79mono',MONO);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
    return sys.modules['_s79mono']
def family_and_seed(split):
    cfg=SPEC['split'][split]; a,b=cfg['seeds'];fs=cfg['families']
    return [(split,i,fs[(i-a)%len(fs)]) for i in range(a,b+1)]
def params(seed,split):
    rng=np.random.default_rng(seed);theta=rng.uniform(-np.pi,np.pi); c,s=np.cos(theta),np.sin(theta)
    rot=np.array([[c,-s],[s,c]])
    r=rng.uniform(.75,1.65) if split!='HELD' else rng.uniform(.55,1.85)
    mat=r*rot @ (np.eye(2)+np.array([[0,rng.uniform(-.7,.7)],[0,0]]))
    bias=rng.uniform(-.15,.15,2); gain=rng.uniform(.7,1.5)
    xbase=rng.uniform(-.8,.8,(2,2)); angle=rng.uniform(0,2*np.pi)
    v=np.array([np.cos(angle),np.sin(angle)])
    return rng,mat,bias,gain,xbase,v
def step(x,A,b,g,f):
    v=x@A.T+b
    if f=='tanh': return np.tanh(v)
    if f=='sine': return np.sin(v)
    if f=='soft':return v/np.sqrt(1+v*v)
    if f=='quadratic':return np.tanh(v + g*np.stack((x[:,0]**2-x[:,1]**2,2*x[:,0]*x[:,1]),1))
    if f=='twist':
        rr=np.sum(x*x,axis=1); th=g*rr; c=np.cos(th);s=np.sin(th)
        z=np.stack((c*v[:,0]-s*v[:,1],s*v[:,0]+c*v[:,1]),1)
        return z/np.sqrt(1+np.sum(z*z,axis=1,keepdims=True))
    if f=='mixed': return np.tanh(v + g*np.stack((x[:,0]*x[:,1],x[:,0]**3-.5*x[:,1]**3),1))
    raise ValueError(f)
def run_diff(A,b,g,f,x,v,n):
    st=np.stack((x+.05*v,x-.05*v)); out=[]
    for _ in range(n):
        out.append(st[0]-st[1]);st=step(st,A,b,g,f)
    return np.asarray(out)
def base(x):
    n=len(x);z=x-x.mean(); d=np.diff(x); v=np.dot(z,z)
    acf=[float(np.dot(z[:-l],z[l:])/v) if v>1e-20 else 0. for l in (1,4,8,16)]
    ar=np.linalg.lstsq(np.column_stack((np.ones(n-2),x[1:-1],x[:-2])),x[2:],rcond=None)[0]
    p=np.abs(np.fft.rfft(z))**2; ps=p[1:].sum()
    ff=[float(p[a:b].sum()/ps) if ps>1e-20 else 0. for a,b in [(1,3),(3,7),(7,15),(15,len(p))]]
    return np.r_[x.mean(),x.std(),np.min(x),np.max(x),np.median(x),np.quantile(x,[.05,.25,.75,.95]),np.sqrt(np.mean(x*x)), np.mean(np.abs(d)),np.std(d),x[0],x[-1],np.linalg.norm(x[-8:]),np.linalg.norm(x[:8]),acf,ar,ff,[v.mean() for v in np.array_split(x,16)]]
def c7(ob):
    w=len(ob);q=np.array_split(ob,8,axis=0); z=max(np.max(np.abs(x.mean(0))/(np.sqrt(2)*SIG/np.sqrt(len(x)))) for x in q)
    return float(min(1.,16*2*ndtr(-z)))
def battery(x):
    m=getmono();r=m.s57_qualified_battery(x,backend='f3',order='ordered_time',dt=1,clock_provenance='simulated discrete step')
    return {'status':r['status'],'n_raw':r['n_raw'],'physical_qualification':r['physical_qualification'],'time_contract':r['time_contract'],'fields':{k:{u:v.get(u) for u in ('value','status','kind','unit','quantity_type','class','support_qualification','physical_qualification','known_support')} for k,v in r['fields'].items()}}
def obsfeat(ob):
    v=[] 
    for w in W:
        x=ob[:w]; a,b=x.T
        z=np.corrcoef(a,b)[0,1] if np.std(a)>0 and np.std(b)>0 else 0.
        bvec=np.r_[base(a),base(b),np.mean(a*b),z]
        bats=[battery(a),battery(b)]
        v.append({'w':w,'base':plain(bvec),'battery':plain(bats),'C7_p':c7(x)})
    return v
def generate(task):
    split,seed,f=task;rng,A,b,g,x,v=params(seed,split)
    true=run_diff(A,b,g,f,x[0],np.array([1.,0.]),max(W))
    target=run_diff(A,b,g,f,x[1],v,max(H)+1)
    truth=[float(np.log1p(np.linalg.norm(target[h])/.1)) for h in H]
    # independent plus/minus noise => variance 2*SIG^2. Same noise draws for alias, paired.
    noise=rng.normal(0,SIG,(2,max(W),2)); e=noise[0]-noise[1]
    clean=true+e;alias=true[:,[0,0]]+e
    d={'seed':seed,'split':split,'family':f,'parameters':{'A':plain(A),'b':plain(b),'g':g,'base':plain(x),'target_direction':plain(v)},'target':truth,'clean':{'ob':plain(clean),'views':obsfeat(clean),'actual_rank':2,'declared_rank':2},'truth_observed':plain(true)}
    if split=='HELD':
        d['alias']={'ob':plain(alias),'views':obsfeat(alias),'actual_rank':1,'declared_rank':2}
    return plain(d)
def gen(split,workers):
    tasks=family_and_seed(split)
    with ProcessPoolExecutor(max_workers=workers) as e:
        out=[]
        for i,x in enumerate(e.map(generate,tasks)):
            out.append(x)
            if (i+1)%12==0:print(split,i+1,flush=True)
    return out
def nulls():
    a,b=SPEC['split']['NULL_HELD']['seeds'];rows=[]
    for seed in range(a,b+1):
        rng=np.random.default_rng(seed);ob=rng.normal(0,SIG,(2,max(W),2));x=ob[0]-ob[1]
        rows.append({'seed':seed,'p':{str(w):c7(x[:w]) for w in W},'ob':plain(x)})
    return rows
def view(r,w,mode='clean'):
    return r[mode]['views'][W.index(w)]
def schema(rows):
    b=view(rows[0],W[0])['battery'][0]['fields']
    keys=list(getmono().V25_BATTERY_NAMES);assert set(keys)==set(b)
    return {'keys':keys,'classes':{k:b[k]['class'] for k in keys},'typed':{k:str(b[k]['quantity_type']) for k in keys},'base_dim':len(view(rows[0],W[0])['base'])}
def rawvec(views,ss,qual=False):
    # three scalars per field per channel: value, missing-state, category flag. Category uses fixed two states, missing encoded by None.
    vec=[]
    for b in views['battery']:
        for k in ss['keys']:
            f=b['fields'][k];v=f['value'];s=f.get('support_qualification')
            if k=='SpectralRegime':
                val=1. if v=='powerlaw_fbm' else 0. if v=='nonqualified_spectrum' else np.nan
                vec.extend([val,float(not np.isfinite(val))]);continue
            ok=isinstance(v,(int,float)) and np.isfinite(v)
            if qual and k=='LevinaBickel':
                nested=(f.get('known_support') or {}).get('qualification') or {}
                s=s or nested.get('status')
                if s!='AVAILABLE_DESCRIPTIVE':ok=False
            if qual and k=='MaxLyapunov' and s is not None and s!='AVAILABLE_LOCAL_DESCRIPTIVE':ok=False
            vec.extend([float(v) if ok else np.nan,float(not ok)])
    return vec
def matrices(rows,w,ss,mode):
    return {'base':np.array([view(x,w,mode)['base'] for x in rows]), 'raw':np.array([rawvec(view(x,w,mode),ss,False) for x in rows]),'qual':np.array([rawvec(view(x,w,mode),ss,True) for x in rows])}
def scaler(x):
    m=np.array([np.mean(c[np.isfinite(c)]) if np.isfinite(c).any() else 0. for c in x.T]); z=np.where(np.isfinite(x),x,m);s=z.std(0);valid=s>np.maximum(1e-12,np.abs(m)*1e-12)
    return {'mean':plain(m),'scale':plain(np.where(valid,s,1.)),'active':plain(valid)}
def trans(x,sc):
    m=np.array(sc['mean']);s=np.array(sc['scale']);a=np.array(sc['active']); return np.where(a,(np.where(np.isfinite(x),x,m)-m)/s,0.)
def groups(ss,kind):
    k=ss['keys'];c=ss['classes'] if kind=='H4' else ss['typed'];g={}
    for x in k:g.setdefault(c[x],[]).append(x)
    return list(g.values())
def ids(keys,ss):
    n=len(ss['keys']);ix=[]
    for i,k in enumerate(ss['keys']):
        if k in keys:ix.extend([2*i,2*i+1,2*(n+i),2*(n+i)+1])
    return ix
def distband(x):
    vals=pdist(x,'sqeuclidean');u=vals[vals>1e-15];return float(np.median(u)) if len(u) else 1.
def rbf(x,y,band):
    return np.exp(-cdist(x,y,'sqeuclidean')/band)
def features(z,typ,indices):
    if typ=='base':return z['base']
    return np.column_stack([z['base'],z[typ][:,indices]])
def kernel(z,train,meta,ss):
    if meta['type']=='rbf':
        x=features(z,meta['block'],meta['ix']);y=features(train,meta['block'],meta['ix']);return rbf(x,y,meta['band'])
    k0=rbf(z['base'],train['base'],meta['baseband'])
    terms=[rbf(z['qual'][:,ids(g,ss)],train['qual'][:,ids(g,ss)],b) for g,b in zip(meta['groups'],meta['bands'])]
    # class additive and pair products; base weight .5, separate non-negative normalized similarity. No averages of raw anchors.
    k1=np.mean(terms,axis=0);pairs=[a*b for i,a in enumerate(terms) for b in terms[i+1:]]
    k2=np.mean(pairs,axis=0) if pairs else k1
    return .5*k0+.25*k1+.25*k2
def fit_model(z,y,name,block='base',ix=None,gs=None,kind='ridge',ss=None):
    ix=[] if ix is None else ix; ym=np.mean(y,axis=0);yc=y-ym
    m={'name':name,'type':kind,'block':block,'ix':ix,'ymean':plain(ym)}
    if kind=='ridge':
        X=features(z,block,ix)
        coef=X.T@np.linalg.solve(X@X.T+10*np.eye(len(X)),yc)
        m['coef']=plain(coef);return m
    if kind=='rbf':m['band']=distband(features(z,block,ix))
    else:
        m.update(groups=gs,baseband=distband(z['base']),bands=[distband(z['qual'][:,ids(g,ss)]) for g in gs])
    K=kernel(z,z,m,ss);m['dual']=plain(np.linalg.solve(K+.08*np.eye(len(K)),yc));return m
def predict(z,train,m,ss):
    if m['type']=='ridge':pred=features(z,m['block'],m['ix'])@np.array(m['coef'])
    else:pred=kernel(z,train,m,ss)@np.array(m['dual'])
    # bounded log response: clip zero only, max potential derived from simulated [-1,1] state per coordinate, not observed truth.
    return np.clip(pred+np.array(m['ymean']),0,np.log1p(np.sqrt(8)/.1))
def fit(dev,cal):
    ss=schema(dev);allix=list(range(4*len(ss['keys'])));gs=groups(ss,'H4');ty=groups(ss,'typed')
    rng=np.random.default_rng(7905099);randoms=[]
    for i in range(16):
        a=list(rng.permutation(ss['keys']));p=0;g=[]
        for group in gs:g.append(a[p:p+len(group)]);p+=len(group)
        randoms.append(g)
    y=np.array([r['target'] for r in dev]);cy=np.array([r['target'] for r in cal]);out={'schema':ss,'windows':{},'random_groups':randoms}
    for w in W:
        m=matrices(dev,w,ss,'clean');sc={k:scaler(v) for k,v in m.items()};z={k:trans(v,sc[k]) for k,v in m.items()}
        c=matrices(cal,w,ss,'clean');cz={k:trans(v,sc[k]) for k,v in c.items()}
        models=[]
        def add(name,block='base',ix=None,gg=None,kind='ridge'):models.append(fit_model(z,y,name,block,ix,gg,kind,ss))
        add('base_ridge');add('raw29_ridge','raw',allix);add('qual29_ridge','qual',allix)
        add('base_rbf',kind='rbf');add('qual29_rbf','qual',allix,kind='rbf')
        add('H4_kernel',kind='group',gg=gs);add('typed_kernel',kind='group',gg=ty)
        if w==PR[0]:
            for k in ss['keys']:
                ix=ids([k],ss);add('add_'+k,'qual',ix);add('drop_'+k,'qual',[i for i in allix if i not in ix])
            for i,g in enumerate(gs):add('H4_'+str(i),'qual',ids(g,ss));add('H4_drop_'+str(i),'qual',[j for j in allix if j not in ids(g,ss)])
            for i,g in enumerate(ty):add('typed_'+str(i),'qual',ids(g,ss))
            for i,g in enumerate(randoms):add('random_'+str(i),kind='group',gg=g)
        cscore={x['name']:plain(np.mean((predict(cz,z,x,ss)-cy)**2,axis=0)) for x in models}
        if w==PR[0]:
            out['selected_random']=min((k for k in cscore if k.startswith('random_')),key=lambda k:(cscore[k][H.index(PR[1])],k))
        out['windows'][str(w)]={'scalers':sc,'train':{k:plain(v) for k,v in z.items()},'models':models,'CAL_scores':cscore}
    return out
def eval_groups(groups_,fit_,mode):
    ss=fit_['schema'];output={}
    for w in W:
        fw=fit_['windows'][str(w)];tr={k:np.array(v) for k,v in fw['train'].items()};raw=matrices(groups_,w,ss,mode);z={k:trans(v,fw['scalers'][k]) for k,v in raw.items()}
        output[str(w)]={m['name']:plain(predict(z,tr,m,ss)) for m in fw['models']}
    return output
def stats(dif,seed):
    rng=np.random.default_rng(seed);d=np.array(dif);n=len(d)
    boot=d[rng.integers(0,n,(10000,n))].mean(1);ci=np.quantile(boot,[.025,.975])
    perm=np.mean(d*(2*rng.integers(0,2,(19999,n))-1),axis=1);p=(1+np.sum(perm>=d.mean()))/20000
    return {'n':n,'gain':float(d.mean()),'ci':plain(ci),'p':float(p)}
def summary(rows,preds,null,fit_):
    yy=np.array([x['target'] for x in rows]);ood=np.array([x['family'] in ('quadratic','twist','mixed') for x in rows]);hi=H.index(PR[1]);ww=str(PR[0]);scores={}
    for mode,pr in preds.items():
        scores[mode]={}
        for w,models in pr.items():
            scores[mode][w]={k:{'mse':plain(np.mean((np.array(v)-yy)**2,0)),'ood_mse':plain(np.mean((np.array(v)[ood]-yy[ood])**2,0))} for k,v in models.items()}
    def loss(k):return (np.array(preds['clean'][ww][k])[:,hi]-yy[:,hi])**2
    duels=[('G1','base_ridge','raw29_ridge',np.ones(len(rows),bool)),('G2','base_rbf','qual29_rbf',np.ones(len(rows),bool)),('G3','qual29_rbf','H4_kernel',np.ones(len(rows),bool)),('G4',fit_['selected_random'],'H4_kernel',np.ones(len(rows),bool)),('G5','base_ridge','raw29_ridge',ood)]
    gates=[]
    for j,(g,a,b,mask) in enumerate(duels):
        q=stats((loss(a)-loss(b))[mask],7906000+j);q.update(gate=g,baseline=a,candidate=b);gates.append(q)
    order=sorted(range(len(gates)),key=lambda i:gates[i]['p']);adj=0
    for rank,i in enumerate(order):adj=max(adj,min(1,(len(gates)-rank)*gates[i]['p']));gates[i]['holm']=adj;gates[i]['pass']=bool(adj<=.05 and gates[i]['gain']>=.005 and gates[i]['ci'][0]>0)
    n=len(null);k=sum(x['p'][ww]<=.05 for x in null);p=k/n;z=1.95996398454;upper=(p+z*z/2/n+z*np.sqrt(p*(1-p)/n+z*z/(4*n*n)))/(1+z*z/n)
    gates.append({'gate':'G6','n':n,'false':k,'rate':p,'wilson_upper':float(upper),'pass':bool(p<=.05 and upper<=.15)})
    availability={}
    for mode in preds:
        availability[mode]={}
        for w in W:
            counts={k:0 for k in fit_['schema']['keys']}
            for r in rows:
                for b in view(r,w,mode)['battery']:
                    for k in counts:
                        if b['fields'][k]['value'] is not None: counts[k]+=1
            availability[mode][str(w)]=counts
    return plain({'gates':gates,'adoption':all(x['pass'] for x in gates),'scores':scores,'selected_random':fit_['selected_random'],'independent_groups':len(rows),'unseen_groups':int(ood.sum()),'availability':availability,'C7_control_reject':{mode:{str(w):sum(view(r,w,mode)['C7_p']<=.05 for r in rows) for w in W} for mode in preds},'C8_declared_actual_rank':{'clean':[2,2],'alias':[2,1]},'target_means':plain(yy.mean(0)),'prediction_count':sum(np.array(v).size for mode in preds.values() for w in mode.values() for v in w.values()),'H4_H8_identity':'H4 C1,C2,C3,C4 are H8 C2,C3,C5,C6 by relabeling; C1/C4 baseline physical observables; no fabricated distinct class score'})
def main():
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['dev','held','replay']);p.add_argument('--workers',type=int,default=2);q=p.parse_args()
    if q.stage=='dev':
        assert not (P/'HELD.json').exists()
        dev=gen('DEV',q.workers);cal=gen('CAL',q.workers);f=fit(dev,cal)
        save(P/'DEV.json',dev);save(P/'CAL.json',cal);save(P/'fit.json',f)
    elif q.stage=='held':
        assert (P/'PRIVATE_GO.txt').exists()
        for l in (P/'FROZEN.sha256').read_text().splitlines():
            h,n=l.split(maxsplit=1);assert sha(P/n)==h,(n,sha(P/n),h)
        assert not (P/'HELD.json').exists()
        rows=gen('HELD',q.workers);f=read(P/'fit.json')
        preds={mode:eval_groups(rows,f,mode) for mode in ('clean','alias')}
        null=nulls();s=summary(rows,preds,null,f)
        save(P/'HELD.json',rows);save(P/'NULL_HELD.json',null);save(P/'predictions.json',preds);save(P/'summary.json',s)
        print(json.dumps({'gates':s['gates'],'adoption':s['adoption']}),flush=True)
    else:
        f=read(P/'fit.json');rows=read(P/'HELD.json');null=read(P/'NULL_HELD.json')
        preds={mode:eval_groups(rows,f,mode) for mode in ('clean','alias')}; assert preds==read(P/'predictions.json')
        assert summary(rows,preds,null,f)==read(P/'summary.json')
        for r in rows[::12]:
            re=generate(('HELD',r['seed'],r['family']));assert r==re,r['seed']
        print('all predictions/summary and six full batteries/replay groups exact')
if __name__=='__main__':main()
