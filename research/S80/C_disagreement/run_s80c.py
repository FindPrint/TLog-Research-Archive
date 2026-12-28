from pathlib import Path
import argparse,json,math,hashlib,sys,importlib.util
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from sklearn.linear_model import LogisticRegression
from scipy.special import expit
P=Path(__file__).resolve().parent
S=json.loads((P/'protocol.json').read_text())
W=S['windows'];H=S['horizons']
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def plain(x):
    if isinstance(x,dict):return {str(k):plain(v) for k,v in x.items()}
    if isinstance(x,(list,tuple,np.ndarray)):return [plain(v) for v in x]
    if isinstance(x,(np.floating,float)):return float(x) if math.isfinite(x) else None
    if isinstance(x,(np.integer,)):return int(x)
    if isinstance(x,(np.bool_,)):return bool(x)
    return x
def save(p,x):Path(p).write_text(json.dumps(plain(x),sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
def read(p):return json.loads(Path(p).read_text())
def mono():
    if '_s80c' not in sys.modules:
        assert sha(P/'monolith.py')==S['monolith_sha256']
        sp=importlib.util.spec_from_file_location('_s80c',P/'monolith.py');m=importlib.util.module_from_spec(sp);sys.modules[sp.name]=m;sp.loader.exec_module(m)
    return sys.modules['_s80c']
def kernel(t,p,f,phase,amp):
    d,q,mix=p;t=np.asarray(t,float)
    if f=='damped':return amp*np.exp(-d*t)*np.cos(q*t+phase)
    if f=='stretched':return amp*np.exp(-(d*t)**.72)*np.cos(q*t+phase)
    if f=='doublet':return amp*np.exp(-d*t)*(.72*np.cos(q*t+phase)+.28*np.cos((q+.13)*t-phase))
    if f=='chirp':return amp*np.exp(-d*t)*np.cos(q*t+phase+mix*t*t/65000)
    if f=='twomode':return amp*(.65*np.exp(-d*t)*np.cos(q*t+phase)+.35*np.exp(-.45*d*t)*np.cos(q*1.72*t-phase))
    if f=='modulated':return amp*np.exp(-d*t)*np.cos(q*t+phase)*(1+.3*np.sin(mix*t/30))
    raise ValueError(f)
def rich(x):
    x=np.asarray(x);z=x-x.mean();n=len(x);v=float(z@z);d=np.diff(x)
    acf=[float(z[:-l]@z[l:]/v) if v>1e-15 else 0. for l in [1,4,8,16]]
    ar=np.linalg.lstsq(np.column_stack([np.ones(n-2),x[1:-1],x[:-2]]),x[2:],rcond=None)[0]
    ps=np.abs(np.fft.rfft(z))**2;den=ps[1:].sum()
    fft=[float(ps[a:b].sum()/den) if den>1e-15 else 0 for a,b in [(1,3),(3,7),(7,15),(15,len(ps))]]
    return np.r_[x.mean(),x.std(),np.quantile(x,[.05,.25,.5,.75,.95]),x[0],x[-1],np.mean(np.abs(d)),np.std(d),np.sqrt(np.mean(x*x)),np.mean(x[:8]**2),np.mean(x[-8:]**2),acf,ar,fft,[v.mean() for v in np.array_split(x,16)]]
def battery(x):
    r=mono().s57_qualified_battery(x,backend='f3',order='ordered_time',dt=1,clock_provenance='simulated integer timestep')
    ret={}
    for k,f in r['fields'].items():
        ret[k]={u:f.get(u) for u in ('value','status','kind','class','unit','quantity_type','support_qualification','known_support','physical_qualification')}
    return ret
def gen1(task):
    split,seed,f=task;rng=np.random.default_rng(seed)
    p=np.array([rng.uniform(.006,.036),rng.uniform(.07,.4),rng.uniform(.4,1.5)])
    dp=np.array([rng.choice([-1,1])*rng.uniform(.002,.014),rng.choice([-1,1])*rng.uniform(.012,.13),rng.uniform(-.25,.25)])
    q=p+dp;q[0]=max(.002,q[0]);q[1]=max(.02,q[1])
    phase=rng.uniform(-.6,.6);amp=rng.uniform(.8,1.2);t=np.arange(256)
    a=kernel(t,p,f,phase,amp);b1=kernel(t,q,f,phase,amp)
    gain=rng.uniform(.5,1.9);off=rng.uniform(-.24,.24);blur=rng.uniform(0,.62);delay=int(rng.integers(0,3))
    fir=np.zeros(4);fir[delay]=gain*(1-blur);fir[delay+1]=gain*blur
    clip=split=='HELD' and (seed-S['split']['HELD'][0])//6%6==0 # sixteen independent groups, family balanced
    limit=.45
    def instrument(v,noise):
        y=np.convolve(v,fir,'full')[:len(v)]+off
        if clip:y=np.clip(y,-limit,limit)
        return y+noise
    xa=a+rng.normal(0,.025,len(a));noise=rng.normal(0,.025,len(a));xb=[instrument(v,noise) for v in [a,b1]]
    probe=rng.choice([-1.,1.],64);pA=probe+rng.normal(0,.025,len(probe));pB=instrument(probe,rng.normal(0,.025,len(probe)))
    X=np.column_stack([np.ones(64)]+[np.r_[np.zeros(j),probe[:64-j]] for j in range(4)])
    cb=np.linalg.lstsq(X,pB,rcond=None)[0];ca=np.linalg.lstsq(X,pA,rcond=None)[0]
    rmsA=np.sqrt(np.mean((pA-X@ca)**2));rmsB=np.sqrt(np.mean((pB-X@cb)**2))
    ctx=np.r_[ca,cb,rmsA,rmsB]
    c8=bool(rmsA<=.06 and rmsB<=.06 and ca[1:].sum()>=.2 and cb[1:].sum()>=.2)
    # External response measured on independent pulse phase/amplitude/sensor. Independent noise shared for paired counterfactual labels.
    ph2=rng.uniform(-1,1);am2=rng.uniform(.85,1.3);u=np.arange(max(H)+1)
    ta=kernel(u,p,f,ph2,am2)+rng.normal(0,.015,len(u));noiseT=rng.normal(0,.015,len(u))
    tb=[kernel(u,v,f,ph2,am2)+noiseT for v in (p,q)]
    truth=[[float(np.log((.001+np.sum(v[:h]**2))/(.001+np.sum(ta[:h]**2)))) for h in H] for v in tb]
    av=[battery(xa[:w]) for w in W]
    cases=[]
    for y in [0,1]:
        views=[]
        for i,w in enumerate(W):
            aa=xa[:w];bb=xb[y][:w];cc=np.corrcoef(aa,bb)[0,1]
            base=np.r_[rich(aa),rich(bb),ctx,np.sqrt(np.mean((bb-aa)**2)),cc,np.mean(aa*bb)]
            views.append({'w':w,'base':base,'a':av[i],'b':battery(bb)})
        cases.append({'label':y,'xb':xb[y],'future_b':tb[y],'target':truth[y],'views':views})
    return plain({'seed':seed,'family':f,'split':split,'params':p,'changed':q,'phase':phase,'amplitude':amp,'secondary_phase':ph2,'secondary_amplitude':am2,'clip':clip,'fir':fir,'offset':off,'xa':xa,'future_a':ta,'probe':probe,'probe_a':pA,'probe_b':pB,'ctx':ctx,'c8':c8,'cases':cases})
def tasks(split):
    a,b=S['split'][split];fs=S['families'][split];return [(split,k,fs[(k-a)%len(fs)]) for k in range(a,b+1)]
def generate(split,workers):
    with ProcessPoolExecutor(max_workers=workers) as ex:
        rows=[]
        for r in ex.map(gen1,tasks(split)):
            rows.append(r)
            if len(rows)%12==0:print(split,len(rows),flush=True)
        return rows
def getkeys():return list(mono().V25_BATTERY_NAMES)
def value(k,f,qualified=False):
    v=f['value']
    if k=='SpectralRegime':return 1. if v=='powerlaw_fbm' else 0. if v=='nonqualified_spectrum' else np.nan
    if not isinstance(v,(int,float)) or not np.isfinite(v):return np.nan
    if qualified:
        if k=='LevinaBickel' and ((f.get('known_support') or {}).get('qualification') or {}).get('status')!='AVAILABLE_DESCRIPTIVE':return np.nan
        if k=='MaxLyapunov' and f.get('support_qualification')!='AVAILABLE_LOCAL_DESCRIPTIVE':return np.nan
    return float(v)
def matrices(rows,w,keys):
    base=[];raw=[];qua=[];ctx=[];y=[];t=[];g=[];fam=[];q8=[]
    for r in rows:
        for c in r['cases']:
            v=c['views'][W.index(w)];base.append(v['base']);ctx.append(r['ctx']);y.append(c['label']);t.append(c['target']);g.append(r['seed']);fam.append(r['family']);q8.append(r['c8'])
            for dest,qual in [(raw,False),(qua,True)]:
                dest.append([[value(k,v[ch][k],qual) for k in keys] for ch in ['a','b']])
    return {k:np.asarray(x) for k,x in [('base',base),('raw',raw),('qua',qua),('ctx',ctx),('y',y),('t',t),('g',g),('family',fam),('c8',q8)]}
def scaler(x):
    x=np.asarray(x,float);m=np.array([np.mean(v[np.isfinite(v)]) if np.isfinite(v).any() else 0 for v in x.T]);z=np.where(np.isfinite(x),x,m);s=z.std(0);active=s>np.maximum(1e-12,np.abs(m)*1e-12)
    return {'m':m,'s':np.where(active,s,1.),'a':active}
def trans(x,s):
    m=np.array(s['m']);return np.where(np.array(s['a']),(np.where(np.isfinite(x),x,m)-m)/np.array(s['s']),0.)
def ridge(X,y,a=10):
    X=np.asarray(X,float);y=np.asarray(y);m=X.mean(0);ym=y.mean(0);z=X-m
    coef=z.T@np.linalg.solve(z@z.T+a*np.eye(len(z)),y-ym)
    return {'coef':coef,'intercept':ym-m@coef}
def rpred(X,r):return np.asarray(X)@np.array(r['coef'])+np.array(r['intercept'])
def logfit(X,y):
    X=np.asarray(X);f=LogisticRegression(C=.05,max_iter=500,solver='lbfgs',tol=1e-9).fit(X,y);return {'coef':f.coef_[0],'intercept':float(f.intercept_[0])}
def lpred(X,r):return expit(rpred(X,r))
def contrast_fit(m,perm,cross=False):
    # Train ONLY same-mechanism DEV null participants; prediction targets one field in its own standardized units.
    n=m['qua'].shape[-1];a,b=m['qua'].transpose(1,0,2);ix=m['y']==0
    sc=scaler(np.r_[a[ix],b[ix]]);a0=trans(a,sc);b0=trans(b,sc);cs=scaler(m['ctx'][ix]);c=trans(m['ctx'],cs)
    fits=[]
    for j in range(n):
        k=perm[j];ok=ix & np.isfinite(a[:,k]) & np.isfinite(b[:,j]);X=np.c_[a0[:,k],c]
        if cross:X=np.c_[a0,c,np.isfinite(a).astype(float)]
        r=ridge(X[ok],b0[ok,j]) if ok.sum()>=8 else None
        resid=b0[ok,j]-rpred(X[ok],r) if r is not None else []
        sd=float(np.std(resid)) if len(resid) else 0
        fits.append({'fit':r,'sd':sd if sd>1e-8 else None,'available_n':int(ok.sum())})
    return {'perm':perm,'scale':sc,'ctxscale':cs,'fits':fits,'cross':cross}
def contrast_eval(m,f):
    a,b=m['qua'].transpose(1,0,2);az=trans(a,f['scale']);bz=trans(b,f['scale']);ctx=trans(m['ctx'],f['ctxscale']);n=a.shape[1];D=np.full_like(a,np.nan);R=D.copy()
    for j,q in enumerate(f['fits']):
        k=f['perm'][j];ok=np.isfinite(a[:,k])&np.isfinite(b[:,j]);D[ok,j]=bz[ok,j]-az[ok,k]
        if q['fit'] is not None and q['sd'] is not None:
            X=np.c_[az[:,k],ctx]
            if f['cross']:X=np.c_[az,ctx,np.isfinite(a).astype(float)]
            R[ok,j]=(bz[ok,j]-rpred(X[ok],q['fit']))/q['sd']
    return D,R
def withmask(x):return np.c_[np.where(np.isfinite(x),x,0),np.isfinite(x).astype(float)]
def make(m,meta,subgroups=None):
    base=trans(m['base'],meta['base']);raw=m['raw'].reshape(len(base),-1)
    raw=withmask(np.where(np.isfinite(raw),trans(raw,meta['raw']),np.nan));cond,rr=contrast_eval(m,meta['cond']);_,cross=contrast_eval(m,meta['cross'])
    condn=withmask(cond);rn=withmask(np.where(np.isfinite(rr),trans(rr,meta['condsc']),np.nan));cn=withmask(np.where(np.isfinite(cross),trans(cross,meta['crosssc']),np.nan))
    out={'BASE':base,'RAW':np.c_[base,raw],'SIGN':np.c_[base,raw,condn],'COND':np.c_[base,raw,rn],'CROSS':np.c_[base,raw,cn]}
    for i,f in enumerate(meta['random']):
        _,r=contrast_eval(m,f);out[f'P{i}']=np.c_[base,raw,withmask(np.where(np.isfinite(r),trans(r,meta['randomsc'][i]),np.nan))]
    for k,ix in (subgroups or {}).items():
        out[k]=np.c_[base,raw,rn[:,np.r_[ix,np.asarray(ix)+cond.shape[1]]]]
    return out,cond,rr
def subgroup_fields(rows,keys):
    v=rows[0]['cases'][0]['views'][0]['a'];ix={}
    for i,k in enumerate(keys):
        ix.setdefault('H4_'+v[k]['class'],[]).append(i);ix.setdefault('typed_'+v[k]['quantity_type'],[]).append(i)
        ix['ONE_'+k]=[i];ix['DROP_'+k]=[j for j in range(len(keys)) if j!=i]
    return ix
def rowscores(R):
    # finite score only with sufficient matched support at every predeclared scale.
    z=[]
    for a in R:
        ok=np.isfinite(a);v=np.max(np.where(ok,np.abs(a),0),axis=1);v[np.sum(ok,axis=1)<10]=np.nan;z.append(v)
    z=np.stack(z,1);return np.where(np.isfinite(z).all(1),np.max(np.where(np.isfinite(z),z,0),1),np.nan)
def errfeatures(p,r,c8,c7):
    k=np.isfinite(r);n=np.sum(k,1);rmax=np.max(np.where(k,np.abs(r),0),1)
    return np.c_[np.abs(p-.5),rmax,n,c8,np.where(np.isfinite(c7),c7,0),np.isfinite(c7)]
def c7rank(z,null):
    return np.array([(1+sum(v>=a for v in null))/(1+len(null)) if np.isfinite(a) else np.nan for a in z])
def fit(dev,cal):
    keys=getkeys();meta={};models={};cal_p={};scores=[];cal_R=[];dev_rng=np.random.default_rng(80039999)
    perms=[list(dev_rng.permutation(len(keys))) for _ in range(16)]
    for w in W:
        m=matrices(dev,w,keys);mc=matrices(cal,w,keys);n=len(keys)
        d={'base':scaler(m['base']),'raw':scaler(m['raw'].reshape(len(m['base']),-1)),'cond':contrast_fit(m,list(range(n))),'cross':contrast_fit(m,list(range(n)),True),'random':[contrast_fit(m,p) for p in perms]}
        _,r=contrast_eval(m,d['cond']);_,cr=contrast_eval(m,d['cross'])
        d['condsc']=scaler(r);d['crosssc']=scaler(cr);d['randomsc']=[scaler(contrast_eval(m,f)[1]) for f in d['random']]
        sub=subgroup_fields(dev,keys) if w==S['primary_window'] else None
        x,_,_=make(m,d,sub);xc,_,rc=make(mc,d,sub);meta[str(w)]=d;cal_R.append(rc)
        models[str(w)]={k:{'class':logfit(v,m['y']),'reg':ridge(v,m['t'])} for k,v in x.items()}
        cal_p[str(w)]={k:lpred(xc[k],fit['class']) for k,fit in models[str(w)].items()}
        if w==S['primary_window']:selected=min((f'P{i}' for i in range(16)),key=lambda k:float(np.mean((cal_p[str(w)][k]-mc['y'])**2)))
    mc=matrices(cal,S['primary_window'],keys);z=rowscores(cal_R);null=z[(mc['y']==0)&np.isfinite(z)];c7=c7rank(z,null);r=cal_R[W.index(S['primary_window'])]
    q=cal_p[str(S['primary_window'])]['RAW'];e=((q>=.5)!=mc['y']).astype(int);ef=errfeatures(q,r,mc['c8'],c7);esc=scaler(ef);en=trans(ef,esc)
    # If all correct or all wrong, use constant fitted error probability.
    em=logfit(en,e) if len(np.unique(e))>1 else {'coef':np.zeros(en.shape[1]),'intercept':float(np.log((e.mean()+.001)/(1-e.mean()+.001)))}
    return plain({'keys':keys,'meta':meta,'models':models,'selected':selected,'cal_scores':{k:float(np.mean((v-mc['y'])**2)) for k,v in cal_p[str(S['primary_window'])].items()},'null':null,'errorfit':em,'errorscale':esc,'cal_null_eligible':len(null),'cal_error_n':int(e.sum()),'sub':subgroup_fields(dev,keys)})
def stat(v,seed):
    v=np.asarray(v);rng=np.random.default_rng(seed);n=len(v)
    b=np.mean(v[rng.integers(n,size=(5000,n))],1);perm=(rng.choice([-1,1],size=(9999,n))*v).mean(1)
    return {'gain':float(v.mean()),'ci':np.quantile(b,[.025,.975]),'p':float((1+np.sum(perm>=v.mean()))/10000),'n':n}
def holm(ps):
    order=np.argsort(ps);out=np.zeros(len(ps));h=0.
    for j,i in enumerate(order):h=max(h,(len(ps)-j)*ps[i]);out[i]=min(1,h)
    return out
def wilson(k,n):
    z=1.95996398454;p=k/n;return (p+z*z/(2*n)+z*np.sqrt((p*(1-p)+z*z/(4*n))/n))/(1+z*z/n)
def held(rows,f):
    keys=f['keys'];preds={};R=[];D=[];out={}
    for w in W:
        m=matrices(rows,w,keys);x,d,r=make(m,f['meta'][str(w)],f['sub'] if w==S['primary_window'] else None)
        R.append(r);D.append(d);p={k:lpred(x[k],v['class']) for k,v in f['models'][str(w)].items()};t={k:rpred(x[k],v['reg']) for k,v in f['models'][str(w)].items()}
        preds[str(w)]={'prob':p,'reg':t};out[str(w)]={k:{'brier':float(np.mean((v-m['y'])**2)),'errors':int(np.sum((v>=.5)!=m['y'])),'mse_by_horizon':np.mean((t[k]-m['t'])**2,axis=0)} for k,v in p.items()}
    w=str(S['primary_window']);m=matrices(rows,int(w),keys);p=preds[w]['prob'];r=R[W.index(int(w))];z=rowscores(R);p7=c7rank(z,f['null']);cf=m['c8'];ef=errfeatures(p['RAW'],r,cf,p7);error_score=lpred(trans(ef,f['errorscale']),f['errorfit']);err=(p['RAW']>=.5)!=m['y']
    n=len(err);k=n//2
    baseline=np.zeros(n,bool);candidate=baseline.copy();baseline[np.argsort(-np.abs(p['RAW']-.5),kind='stable')[:k]]=True;candidate[np.argsort(error_score,kind='stable')[:k]]=True
    pair=lambda v:np.asarray(v).reshape(-1,2).mean(1)
    losses={i:pair((v-m['y'])**2) for i,v in p.items()};unseen=np.array([r['family'] not in S['families']['DEV'] for r in rows])
    tests=[losses['RAW']-losses['COND'],losses['RAW']-losses['CROSS'],losses[f['selected']]-losses['COND'],(losses['RAW']-losses['COND'])[unseen],2*pair((baseline.astype(float)-candidate.astype(float))*err)]
    gates=[stat(v,80038100+i) for i,v in enumerate(tests)];adj=holm([g['p'] for g in gates])
    for i,g in enumerate(gates):g.update(gate=f'G{i+1}',holm=float(adj[i]),passed=bool(g['gain']>=(.05 if i==4 else .01) and g['ci'][0]>0 and adj[i]<=.05))
    null=m['y']==0;chg=~null;eligible=np.isfinite(p7);rej=eligible&(p7<=.05);N=int(null.sum());fp=int(np.sum(null&rej));cov=float(np.mean(eligible[null]));gates.append({'gate':'G6','passed':fp/N<=.05 and wilson(fp,N)<=.12 and cov>=.90,'null_n':N,'false_reject':fp,'wilson_upper':wilson(fp,N),'coverage':cov,'changed_reject':int(np.sum(chg&rej)),'changed_eligible':int(np.sum(chg&eligible))})
    clip=np.repeat([r['clip'] for r in rows],2);sens=float(np.mean(~cf[clip]));spec=float(np.mean(cf[~clip]));gates.append({'gate':'G7','passed':sens>=.9 and spec>=.9,'sensitivity':sens,'specificity':spec,'clip_groups':int(np.sum(clip)//2)})
    aud={'gates':gates,'scores':out,'group_n':len(rows),'selected_placebo':f['selected'],'CAL_null_eligible':f['cal_null_eligible'],'CAL_errors':f['cal_error_n'],'abstention':{'n':n,'selected':k,'risk_confidence':float(np.mean(err[baseline])),'risk_diagnostic':float(np.mean(err[candidate]))},'contrast_rank':{str(w):int(np.linalg.matrix_rank(np.where(np.isfinite(d),d,0))) for w,d in zip(W,D)},'antisymmetric_identity':True,'raw_label_truth':m['y'],'C7_eligible':eligible,'C7_reject':rej,'C7_p':p7,'C8_accept':cf,'selection_confidence':baseline,'selection_diagnostics':candidate,'error_score':error_score}
    return plain(preds),plain(aud)
def main():
    p=argparse.ArgumentParser();p.add_argument('phase',choices=['dev','held','replay']);p.add_argument('--workers',type=int,default=2);a=p.parse_args()
    if a.phase=='dev':
        dev=generate('DEV',a.workers);cal=generate('CAL',a.workers);save(P/'DEV.json',dev);save(P/'CAL.json',cal);f=fit(dev,cal);save(P/'fit.json',f)
        print('FROZEN',sha(P/'fit.json'),f['selected'],f['cal_null_eligible'],f['cal_error_n'])
    elif a.phase=='held':
        # Root confirms independent private checkpoint before invocation. Verify exact hashes.
        for line in (P/'FROZEN.sha256').read_text().splitlines():
            h,n=line.split(maxsplit=1);assert sha(P/n)==h
        f=read(P/'fit.json');rows=generate('HELD',a.workers);save(P/'HELD.json',rows);pr,s=held(rows,f);save(P/'predictions.json',pr);save(P/'summary.json',s);print('HELD',len(rows),sum(g['passed'] for g in s['gates']),'/',len(s['gates']))
    else:
        f=read(P/'fit.json');stored=read(P/'HELD.json');ids=[0,19,45,95];fresh=[gen1(tasks('HELD')[i]) for i in ids];assert all(x==stored[i] for x,i in zip(fresh,ids))
        pr,s=held(stored,f);assert pr==read(P/'predictions.json') and s==read(P/'summary.json')
        save(P/'replay.json',{'witness_groups':len(ids),'summary_exact':True,'predictions_exact':True})
if __name__=='__main__':main()
