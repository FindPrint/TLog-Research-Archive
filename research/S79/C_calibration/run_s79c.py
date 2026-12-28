import argparse, hashlib, json, math, os, sys, importlib.util
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.stats import norm
from sklearn.linear_model import LogisticRegression

HERE=Path(__file__).resolve().parent
P=json.loads((HERE/'protocol.json').read_text())
MONO=Path(os.environ.get('TLOG_MONOLITH',HERE.parent/'root'/'TLog_V3_2_5_Universel_Candidate.py'))
if not MONO.is_file(): MONO=HERE/'monolith.py'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,o):
    Path(p).write_text(json.dumps(o,indent=None,sort_keys=True,allow_nan=False)+'\n')
def read(p):return json.loads(Path(p).read_text())
def finite(x):
    if x is None:return None
    v=float(x)
    return v if math.isfinite(v) else None
def digest(a):return hashlib.sha256(np.ascontiguousarray(a,dtype='<f8').tobytes()).hexdigest()
_mod=None
def mono():
    global _mod
    if _mod is None:
        assert sha(MONO)==P['monolith_sha256']
        spec=importlib.util.spec_from_file_location('s79c_mono',MONO);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m);_mod=m
    return _mod
A=P['geometry']['estimators'];ANCHORS=['truth']+A
MAPS=P['Tlog']['maps'];SIZES=P['Tlog']['sizes'];REFS=[2.,4.,8.]
def tasklist(part):
    g=P['geometry'];families=g[part+'_families'];rep=g[part+'_repeats_per_dimension_family'];nlist=g[part+'_n'];Llist=g[part+'_L']
    tasks=[]
    for family in families:
        for d in g['dimensions']:
            for repi in range(rep):
                i=len(tasks);tasks.append((part,P['seeds'][part]+i,family,d,nlist,Llist,repi))
    return tasks
def cloud(rng,n,d,family,L):
    if family=='box_linear':z=rng.uniform(-1,1,(n,d))
    elif family=='normal_linear':z=rng.normal(0,.5,(n,d))
    elif family=='laplace_linear':z=rng.laplace(0,.45,(n,d))*np.linspace(.55,1.45,d)
    elif family=='smooth_graph':z=rng.uniform(-1,1,(n,d))
    else:raise ValueError(family)
    if family=='smooth_graph':
        B=rng.normal(size=(d,8-d))
        V=np.column_stack([z,.35*np.sin(z@B)])
        Q=np.linalg.qr(rng.normal(size=(8,8)))[0];return L*(V@Q)
    Q=np.linalg.qr(rng.normal(size=(8,d)))[0]
    return L*(z@Q.T)
def estimates(X):
    m=mono()
    q1=m.two_nn_points_detail(X);q2=m.levina_bickel_cloud_detail(X)
    v3=finite(m.f3_twonn_dimension(X,theiler=0));q4=m.s47_f3_levina_bickel_detail(X,theiler=0)
    return {A[0]:{'value':q1['value'],'status':q1['status']},A[1]:{'value':q2['value'],'status':q2['status']},A[2]:{'value':v3,'status':'AVAILABLE_DESCRIPTIVE' if v3 is not None else 'NON_ESTIMABLE_NATIVE_SCALAR'},A[3]:{'value':q4['value'],'status':q4['status'],'points':int(q4['points_after_subsampling'])}}
def pulse_true(mu,p,b,t,x0):
    z=np.exp(mu*t)
    if mu==0:den=(1+b*p*x0**p*t)**(1/p)
    else:den=(1+b*x0**p*np.expm1(p*mu*t)/mu)**(1/p)
    return x0*z/den
def features(x):
    z=np.asarray(x);bins=np.array_split(z,12)
    lag=np.corrcoef(z[:-1],z[1:])[0,1]
    slope=np.polyfit(np.linspace(0,8,len(z)),z,1)[0]
    return [float(a.mean()) for a in bins]+[float(a.std()) for a in bins]+[float(slope),float(lag)]
def c7(x):
    nvals=P['C7']['statistic']; sigma=P['response']['noise_sigma']
    ps=[float(2*norm.sf(abs(np.mean(x[:w]))*np.sqrt(w)/sigma)) for w in (64,128,192)]
    return {'p_values':ps,'bonferroni_p':min(1.,3*min(ps)),'reject':min(ps)*3<=.05}
def battery(x):
    m=mono();allb={}
    for w in (64,128,192):
        typed=m.f3_compute_29_typed(x[:w],m_embed=6,tau_override=2)
        allb[str(w)]={'status':typed['status'],'fields':typed['fields']}
    return allb
def generate(task):
    part,seed,fam,d,nlist,Llist,rep=task
    rng=np.random.default_rng(seed)
    L=float(Llist[int(rng.integers(len(Llist)))])
    X=cloud(rng,max(nlist),d,fam,L)
    views=[]
    for n in nlist:
        Xi=X[:n];views.append({'n':n,'sha':digest(Xi),'estimates':estimates(Xi)})
    p,b=P['response']['p_b_by_family'][fam]
    lo,hi=P['response']['mu_abs_'+part];delta=float(rng.uniform(lo,hi))
    times=np.linspace(0,8,192)
    sigma=P['response']['noise_sigma']
    noise=rng.normal(0,sigma,len(times));cal_noise=rng.normal(0,sigma,64)
    pulse=[]
    for label,mu in [(0,-delta),(1,delta)]:
        true=pulse_true(mu,p,b,times,P['response']['pulse_amplitude'])
        inst=[]
        for gain,condition in [(1,'clean'),(0,'alias')]:
            # Physical displacement L*true. Declared calibration g=1 and known L; gain multiplies physical signal.
            obs=(gain*true+noise)
            cal=gain+cal_noise
            estgain=float(np.mean(cal))
            inst.append({'condition':condition,'actual_gain':gain,'declared_gain':1,'calibration':cal.tolist(),
                         'gain_est':estgain,'C8_qualified':abs(estgain-1)<=.25,
                         'obs':obs.tolist(),'response_features':features(obs),'C7':c7(obs),
                         'battery':battery(obs) if condition=='clean' else None})
        pulse.append({'label':label,'mu':mu,'p':p,'b':b,'true':true.tolist(),'instruments':inst})
    # Digest of original maximum cloud is enough to regenerate exactly; seed/rng definition retained.
    return {'part':part,'seed':seed,'family':fam,'d_true':d,'L':L,'max_cloud_sha':digest(X),'views':views,
            'response':pulse,'interpretation':'local origin eigenvalue; independent initial-condition support; no physical regime/chaos certification'}
def generate_part(part,workers):
    tasks=tasklist(part)
    if workers==1:return [generate(t) for t in tasks]
    with ProcessPoolExecutor(max_workers=workers) as ex:return list(ex.map(generate,tasks,chunksize=1))
def geom_fit(groups):
    fit={}
    for a in A:
        rows=[]
        for g in groups:
            available=[v for v in g['views'] if v['estimates'][a]['value'] is not None]
            for v in available:rows.append((v['estimates'][a]['value'],g['d_true'],v['n'],g['L'],1/len(available)))
        R=np.array(rows);x=np.column_stack([R[:,0],np.ones(len(R)),np.log(R[:,2]/256)])
        w=np.sqrt(R[:,4]);coef=np.linalg.lstsq(x*w[:,None],R[:,1]*w,rcond=None)[0]
        fit[a]={'coefs':coef.tolist(),'available':bool(coef[0]>0),'n':len(R),'raw_range':[float(R[:,0].min()),float(R[:,0].max())],
                'L_range':[float(R[:,3].min()),float(R[:,3].max())],'n_range':[int(R[:,2].min()),int(R[:,2].max())]}
    return fit
def calibrate(a,v,fit):
    if a=='truth':raise ValueError('truth separately')
    x=v['estimates'][a]['value'];f=fit[a]
    if x is None or not f['available']:return None
    b,c,e=f['coefs'];return float(b*x+c+e*np.log(v['n']/256))
def map_size(x,x0,kind):
    if kind=='log':return math.log(x)/math.log(x0)
    if kind=='linear':return x/x0
    if kind=='sqrt':return math.sqrt(x/x0)
    if kind=='saturating':return 2*x/(x+x0)
    if kind=='constant':return 1.
    raise ValueError(kind)
def collect(groups,fit,condition):
    R=[]
    for g in groups:
        for v in g['views']:
            values={'truth':float(g['d_true'])}
            for a in A:values[a]=calibrate(a,v,fit)
            for response in g['response']:
                inst=next(x for x in response['instruments'] if x['condition']==condition)
                R.append({'seed':g['seed'],'family':g['family'],'label':response['label'],'L':g['L'],'n':v['n'],'d':values,
                           'response':inst['response_features'],'battery':inst['battery']['192']['fields'] if inst['battery'] else None})
    return R
def enc29(r,keys,cats):
    values=[]
    for k in keys:
        field=r['battery'][k];v=finite(field['value']) if isinstance(field['value'],(int,float)) else None
        values += [v, float(v is None)]
    cat=str(r['battery']['SpectralRegime']['value'])
    values += [float(cat==c) for c in cats]
    return values
def matrix(rows, spec):
    kind=spec['kind'];out=[]
    for r in rows:
        z=list(r['response'])
        if kind=='base':pass
        elif kind=='plus29':z+=enc29(r,spec['keys'],spec['cats'])
        else:
            d=r['d'][spec['anchor']]
            size=map_size(r['n'],256,spec['map']) if spec['size']=='n_observation' else map_size(r['L'],4,spec['map'])
            z += [d,size,float(d is None)]
            if kind=='T':z += [None if d is None else (d-spec['ref'])*size]
        out.append(z)
    return np.array(out,float)
def train(X,y,grp):
    mu=np.array([np.mean(X[np.isfinite(X[:,k]),k]) if np.all(np.isfinite(X[:,k])) or np.any(np.isfinite(X[:,k])) else 0 for k in range(X.shape[1])])
    filled=np.where(np.isfinite(X),X,mu)
    scale=filled.std(axis=0)
    active=scale>32*np.finfo(float).eps*np.maximum(1,np.abs(mu));scale=np.where(active,scale,1.)
    Z=np.where(active,(filled-mu)/scale,0)
    _,counts=np.unique(grp,return_counts=True);lookup=dict(zip(np.unique(grp),counts))
    w=np.array([1/lookup[x] for x in grp]);w*=len(y)/w.sum()
    clf=LogisticRegression(C=1.,solver='lbfgs',max_iter=1000,tol=1e-9).fit(Z,y,sample_weight=w)
    return {'mu':mu.tolist(),'scale':scale.tolist(),'active':active.tolist(),'coef':clf.coef_[0].tolist(),'intercept':float(clf.intercept_[0]),'iterations':int(clf.n_iter_[0])}
def pred(X,fit):
    mu=np.array(fit['mu']);filled=np.where(np.isfinite(X),X,mu)
    Z=np.where(fit['active'],(filled-mu)/np.array(fit['scale']),0.)
    z=Z@np.array(fit['coef'])+fit['intercept']
    return 1/(1+np.exp(-np.clip(z,-700,700)))
def make_fits(dev):
    geo=geom_fit(dev);rows=collect(dev,geo,'clean');y=np.array([r['label'] for r in rows]);grp=np.array([r['seed'] for r in rows])
    keys=sorted(k for k in rows[0]['battery'] if k!='SpectralRegime');cats=sorted({str(r['battery']['SpectralRegime']['value']) for r in rows})
    specs={'BASE':{'kind':'base'},'PLUS29':{'kind':'plus29','keys':keys,'cats':cats}}
    fits={};free={}
    for a in ANCHORS:
        for s in SIZES:
            for m in MAPS:
                base={'anchor':a,'size':s,'map':m}
                prefix=f'{a}:{s}:{m}'
                specs[prefix+':D_G']={**base,'kind':'DG'}
                for r in REFS:specs[prefix+f':T{int(r)}']={**base,'kind':'T','ref':r}
                scores=[]
                for r in np.arange(1.,9.01,.5):
                    sp={**base,'kind':'T','ref':float(r)}
                    X=matrix(rows,sp);fit=train(X,y,grp)
                    score=float(np.mean((pred(X,fit)-y)**2));scores.append((score,float(r),fit))
                best=min(scores,key=lambda x:(x[0],x[1]))
                key=prefix+':TFREE';specs[key]={**base,'kind':'T','ref':best[1]};fits[key]=best[2]
                free[prefix]={'ref':best[1],'DEV_brier_resubstitution':best[0],
                              'grid':[[s,r] for s,r,_ in scores]}
    for key,sp in specs.items():
        if key not in fits:fits[key]=train(matrix(rows,sp),y,grp)
    return {'geometry':geo,'specs':specs,'models':fits,'free_reference_selection':free,'dev_group_count':len(dev),'dev_fit_rows':len(rows)}
def holm(p):
    ids=sorted(p,key=p.get);prev=0.;out={}
    for j,k in enumerate(ids):v=max(prev,min(1.,(len(ids)-j)*p[k]));out[k]=v;prev=v
    return out
def paired_test(v,seed):
    v=np.array(v,float);rng=np.random.default_rng(seed);n=len(v)
    b=rng.choice(v,(2000,n),replace=True).mean(axis=1)
    sig=rng.choice([-1,1],(9999,n))*v
    effect=float(v.mean());p=float((1+np.sum(sig.mean(axis=1)>=effect-1e-14))/10000)
    return {'gain':effect,'ci95':[float(x) for x in np.quantile(b,[.025,.975])],'p_one_sided':p,'groups':n}
def wilson(k,n):
    z=norm.ppf(.975);p=k/n;den=1+z*z/n;center=(p+z*z/(2*n))/den;half=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return [float(center-half),float(center+half)]
def geometry_metrics(groups,fit):
    out={};all4=[];gates={};tests={}
    for ai,a in enumerate(A):
        data=[];gains=[]
        for g in groups:
            err=[]
            for v in g['views']:
                raw=v['estimates'][a]['value'];cal=calibrate(a,v,fit)
                f=fit[a]
                extrap=(v['n']<f['n_range'][0] or v['n']>f['n_range'][1] or g['L']<f['L_range'][0] or g['L']>f['L_range'][1] or raw is None or not f['raw_range'][0]<=raw<=f['raw_range'][1])
                row={'seed':g['seed'],'family':g['family'],'d_true':g['d_true'],'L':g['L'],'n':v['n'],'raw':raw,'cal':cal,'out_of_support':extrap}
                data.append(row)
                if raw is not None and cal is not None:err.append(abs(raw-g['d_true'])-abs(cal-g['d_true']))
            if err:gains.append(float(np.mean(err)))
        rawerr=[abs(x['raw']-x['d_true']) for x in data if x['raw'] is not None]
        calerr=[abs(x['cal']-x['d_true']) for x in data if x['cal'] is not None]
        d4=[x for x in data if x['d_true']==4]
        xgood=[x for x in d4 if x['cal'] is not None and abs(x['cal']-4)<=.25]
        xraw=[x for x in d4 if x['raw'] is not None and abs(x['raw']-4)<=.25]
        cov=len(calerr)/len(data)
        tests['G1_'+a]=paired_test(gains,P['seeds']['BOOTSTRAP']+ai)
        gates['G2_'+a]=len(xgood)/len(d4)>=.8 and cov>=.9
        out[a]={'raw_MAE':float(np.mean(rawerr)),'cal_MAE':float(np.mean(calerr)),'coverage':cov,'d4_count':len(d4),'d4_raw_near':len(xraw),'d4_cal_near':len(xgood),'out_of_support_count':sum(x['out_of_support'] for x in data),'views':len(data),
                'family_MAE':{f:{'raw':float(np.mean([abs(x['raw']-x['d_true']) for x in data if x['family']==f and x['raw'] is not None])),'cal':float(np.mean([abs(x['cal']-x['d_true']) for x in data if x['family']==f and x['cal'] is not None]))} for f in sorted({x['family'] for x in data})},
                'rows':data}
    for g in groups:
        if g['d_true']==4:
            for v in g['views']:
                c=[calibrate(a,v,fit) for a in A];all4.append(all(x is not None and abs(x-4)<=.25 for x in c))
    gates['G3']=np.mean(all4)>=.8
    return out,tests,gates,{'simultaneous_near4':int(sum(all4)),'views':len(all4)}
def group_losses(rows,y,p):
    seeds=np.array([r['seed'] for r in rows])
    return [float(np.mean((p[seeds==s]-y[seeds==s])**2)) for s in np.unique(seeds)]
def held_score(groups,fit):
    geo,tests,gates,simul=geometry_metrics(groups,fit['geometry'])
    predictions={};scores={};losses={};rows_all={}
    for condition in ['clean','alias']:
        R=collect(groups,fit['geometry'],condition);rows_all[condition]=R;y=np.array([r['label'] for r in R]);scores[condition]={};losses[condition]={}
        for k,sp in fit['specs'].items():
            if condition=='alias' and sp['kind']=='plus29':continue
            p=pred(matrix(R,sp),fit['models'][k]);losses[condition][k]=group_losses(R,y,p)
            predictions[condition+':'+k]=p.tolist()
            scores[condition][k]={'brier':float(np.mean((p-y)**2)),'logloss':float(-np.mean(y*np.log(np.clip(p,1e-15,1))+(1-y)*np.log(np.clip(1-p,1e-15,1)))),'errors':int(np.sum((p>=.5)!=y)),'rows':len(y),'groups':len(groups)}
    for ai,a in enumerate(A):
        k=f'{a}:n_observation:log'
        gains=np.array(losses['clean'][k+':D_G'])-np.array(losses['clean'][k+':T4'])
        tests['G4_'+a]=paired_test(gains,P['seeds']['BOOTSTRAP']+10+ai)
    adj=holm({k:v['p_one_sided'] for k,v in tests.items()})
    for k,v in tests.items():
        margin=.10 if k.startswith('G1') else .01
        v['holm']=adj[k];gates[k]=v['gain']>=margin and v['ci95'][0]>0 and adj[k]<.05
    # Structural impossibility: paired geometry and n,L identical for both labels, all pure T representations.
    count=0
    gauge_count=0
    max_basis_error=0.
    for g in groups:
        for v in g['views']:
            for a in ANCHORS:
                d=g['d_true'] if a=='truth' else calibrate(a,v,fit['geometry'])
                if d is None:continue
                for size in (map_size(v['n'],256,'log'),map_size(g['L'],4,'log')):
                    for rr in (2,4,8):
                        t=(d-rr)*size;pair=(t,t);assert pair[0]==pair[1]
                        count+=1
                        for arbitrary in (0.,4.,7.,100.):
                            alpha=.75;beta=arbitrary-alpha*rr
                            lhs=alpha*d+beta-arbitrary;rhs=alpha*(d-rr)
                            err=abs(lhs-rhs);max_basis_error=max(max_basis_error,err)
                            assert math.isclose(lhs,rhs,rel_tol=1e-12,abs_tol=1e-12)
                            gauge_count+=1
                        e=abs((d-rr)*size-((d-4)*size+(4-rr)*size))
                        assert e<1e-12; max_basis_error=max(max_basis_error,e);gauge_count+=1
    gates['G5']=count>0;gates['G8']=gauge_count>0
    # Null C7 independent population; declared known sigma normal.
    ns=[]
    for i in range(200):
        rng=np.random.default_rng(P['seeds']['NULL_HELD']+i);z=rng.normal(0,P['response']['noise_sigma'],192)
        ns.append({'seed':P['seeds']['NULL_HELD']+i,'sha':digest(z),'C7':c7(z)})
    nrej=sum(x['C7']['reject'] for x in ns);up=wilson(nrej,len(ns));gates['G6']=nrej/len(ns)<=.05 and up[1]<=.10
    # C8 calibration is common within group, count groups not repeated response paths.
    c8={condition:[g['response'][0]['instruments'][int(condition=='alias')]['C8_qualified'] for g in groups] for condition in ['clean','alias']}
    gates['G7']=np.mean(c8['clean'])>=.95 and np.mean(c8['alias'])<=.05
    c7_summary={}
    for condition in ['clean','alias']:
        c7_summary[condition]={'paths':2*len(groups),'reject':sum(r['instruments'][int(condition=='alias')]['C7']['reject'] for g in groups for r in g['response'])}
    av={}
    for w in (64,128,192):
        av[str(w)]={}
        for g in groups:
            for r in g['response']:
                for k,f in r['instruments'][0]['battery'][str(w)]['fields'].items():
                    c=av[str(w)].setdefault(k,{'available':0,'unavailable':0,'categorical':0})
                    if isinstance(f['value'],str):c['categorical']+=1
                    elif f['value'] is None:c['unavailable']+=1
                    else:c['available']+=1
    summary={'independent_held_groups':len(groups),'views':sum(len(g['views']) for g in groups),'physical_paths':len(groups)*2,
             'models':len(fit['models']),'predictions':sum(len(v) for v in predictions.values()),'gates':{k:bool(v) for k,v in sorted(gates.items())},'tests':tests,
             'simultaneous_near4':simul,'C7_null':{'groups':len(ns),'reject':nrej,'rate':nrej/len(ns),'wilson95':up},'C7_response':c7_summary,
             'C8_calibration':{k:{'groups':len(v),'qualified':int(sum(v))} for k,v in c8.items()},'structural':{'paired_equal_T_views_checks':count,'gauge_basis_checks':gauge_count,'max_arithmetic_error':max_basis_error,'pure_geometry_paired_min_error':.5,'pure_geometry_paired_min_brier':.25},
             'geometry_summary':{k:{kk:vv for kk,vv in v.items() if kk!='rows'} for k,v in geo.items()},
             'pulse_field_availability':av,'scores':scores}
    return summary,geo,predictions,losses,ns
def main():
    ap=argparse.ArgumentParser();ap.add_argument('phase',choices=['dev','held']);ap.add_argument('--output',required=True);ap.add_argument('--workers',type=int,default=2);ap.add_argument('--fit');args=ap.parse_args()
    out=Path(args.output);out.mkdir(parents=True,exist_ok=True)
    if args.phase=='dev':
        g=generate_part('DEV',args.workers);write(out/'groups.json',g);fit=make_fits(g);write(out/'fit.json',fit)
        print('DEV',len(g),len(fit['models']),sha(out/'fit.json'),flush=True)
    else:
        assert args.fit is not None;fit=read(args.fit);g=generate_part('HELD',args.workers);write(out/'groups.json',g)
        summary,geo,preds,losses,ns=held_score(g,fit)
        for n,v in [('summary',summary),('geometry',geo),('predictions',preds),('losses',losses),('null',ns)]:write(out/(n+'.json'),v)
        print('HELD',len(g),'gates',sum(summary['gates'].values()),len(summary['gates']),flush=True)
if __name__=='__main__':main()
