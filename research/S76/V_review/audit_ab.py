"""Independent S76-A,B frozen serialized model/score/gate audit. No bank or monolith import; no HELD refit."""
import argparse, ast, bisect, hashlib, itertools, json, math, os, zipfile
from pathlib import Path
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
import numpy as np
SIMPLE=('mean','std','median','mad','range','q10','q90','diff_std','lag1','diff_abs','net_change','half_level_shift','positive_fraction','finite_fraction')
STATUSES=('AVAILABLE_POINT','AVAILABLE_ZERO','AVAILABLE_CATEGORY','NON_ESTIMABLE','REFUSED_PREFLIGHT')
TOTAL=0
def test(ok,msg):
    global TOTAL; TOTAL+=1
    if not ok:raise AssertionError(msg)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_text())
def eq(a,b,msg):test(np.allclose(np.asarray(a,dtype=float),np.asarray(b,dtype=float),rtol=1e-11,atol=1e-12,equal_nan=True),msg)
def registry(p):
    for n in ast.parse(p.read_text()).body:
        if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='V25_BATTERY_CLASSES' for t in n.targets):
            return [list(x) for x in ast.literal_eval(n.value).values()]
    raise AssertionError('registry')
def simplecalc(x):
    a=np.asarray(x,dtype=float);f=a[np.isfinite(a)]
    if len(f)<4:return [None]*13+[len(f)/len(a)]
    ok=np.isfinite(a[:-1])&np.isfinite(a[1:]);left=a[:-1][ok];right=a[1:][ok];d=right-left
    means=[float(z[np.isfinite(z)].mean()) if np.isfinite(z).any() else None for z in np.array_split(a,2)]
    return [f.mean(),f.std(),np.median(f),np.median(abs(f-np.median(f))),np.ptp(f),np.quantile(f,.1),np.quantile(f,.9),d.std() if d.size else None,np.corrcoef(left,right)[0,1] if len(left)>2 else None,np.mean(abs(d)) if d.size else None,f[-1]-f[0],means[1]-means[0] if all(z is not None for z in means) else None,np.mean(f>0),len(f)/len(a)]
def schema(names,categories,refnames):
    s=['S:'+n for n in SIMPLE];raw={n:[f'RAW:{n}:{j}' for j in range(len(categories)+1 if n=='SpectralRegime' else 2)] for n in names}
    rank={n:[] if n=='SpectralRegime' else [f'C7:{n}:{f}' for f in refnames] for n in names}
    qual=[f'C8:{n}:{i}' for n in names for i in range(10)]+['C8:input_pass']
    return s,raw,rank,qual,s+sum(raw.values(),[])+sum(rank.values(),[])+qual
def columns(view,keys,spec,refnames,bank):
    x=dict(zip(('S:'+n for n in SIMPLE),view['simple']))
    for name,f in view['qualified']['fields'].items():
        v=f['value'];raw=[v,v is None] if f['kind']=='numeric' else [v==c for c in spec['categories']]+[v is None]
        for j,c in enumerate(raw):x[f'RAW:{name}:{j}']=c
        if f['kind']=='numeric':
            for ref in refnames:
                pool=spec['refs'][view['sensor']][ref][name] if bank=='a' else spec['refs'][ref][name] if view['quality_name']=='clean' else []
                x[f'C7:{name}:{ref}']=(.5*(bisect.bisect_left(pool,v)+bisect.bisect_right(pool,v))+.5)/(len(pool)+1) if pool and v is not None else None
        sup=f['known_support'] if isinstance(f['known_support'],dict) else {}
        def first(ks):
            return next((sup[k] for k in ks if isinstance(sup.get(k),(float,int)) and math.isfinite(sup[k])),None)
        support=[f['status']==s for s in STATUSES]+[first(k) for k in [('n_used','n_observations','n_raw'),('vectors','n_vectors','n_embedded'),('m','m_embed'),('tau',)]]+[f.get('support_qualification') in ('AVAILABLE_LOCAL_DESCRIPTIVE','AVAILABLE_POINT')]
        for j,c in enumerate(support):x[f'C8:{name}:{j}']=c
    x['C8:input_pass']=view['quality_pass']
    test(set(x)==set(keys),'feature set')
    return [float(x[k]) if x[k] is not None else np.nan for k in keys]
def models(bank,groups,names,s,raw,ranks,qual,keys,w):
    rawall=sum(raw.values(),[]);rall=sum(ranks.values(),[])
    modes={}
    def add(name,ks,ws=None):modes[name]=([keys.index(k) for k in ks],ws if ws is not None else [1.]*len(ks))
    for n,ks in {'SIMPLE':s,'RAW29':s+rawall,'C7':s+rawall+rall,'C8':s+rawall+qual,'H8':keys}.items():add(n,ks)
    for n in names:add('FIELD_'+n,s+raw[n])
    for label,grp in zip((2,3,5,6),groups):
        sub=sum([raw[n] for n in grp],[])
        pref='H7_' if bank=='b' else ''
        add(f'{pref}CLASS_{label}',s+sub);add(f'{pref}DROP_{label}',s+[k for k in rawall if k not in sub])
    if bank=='a':
        sub=sum([raw[n] for n in groups[3]],[]);rk=sum([ranks[n] for n in groups[3]],[])
        add('C6',s+sub);add('DROP_C6',s+[k for k in rawall if k not in sub]);add('C6_RANK',s+sub+rk)
        rng=np.random.default_rng([7610117,45,w])
        for i in range(16):add(f'PSEUDO_{i:02d}',s+sum([raw[n] for n in rng.choice(names,size=len(groups[3]),replace=False)],[]))
    else:
        def weighted(name,grps):
            ks=list(s);weights=[1.]*len(s)
            for g in grps:
                cols=sum([raw[n] for n in g],[])
                ks+=cols;weights += [math.sqrt(len(rawall)/(len(groups)*len(cols)))]*len(cols)
            add(name,ks,weights)
        weighted('H7_GROUP',groups)
        rng=np.random.default_rng([7610211,121,w]);sizes=np.cumsum([len(g) for g in groups])[:-1]
        for i in range(16):weighted(f'PSEUDO_{i:02d}',np.split(rng.permutation(names),sizes))
    return modes
def normparams(a):
    center=[];scale=[];active=[]
    for col in a.T:
        finite=col[np.isfinite(col)];m=float(np.median(finite)) if len(finite) else 0.;sd=float(finite.std()) if len(finite) else 0.;mx=max(1.,float(np.max(abs(finite)))) if len(finite) else 1.;on=sd>max(64*np.spacing(mx),mx*1e-10)
        center.append(m);scale.append(sd if on else 1.);active.append(bool(on))
    return center,scale,active
def gates_score(bank,rows,pred,report):
    truth=np.array([r['truth'] for r in rows]) if bank=='a' else np.array([r['targets'] for r in rows])
    if bank=='a':
        losses={k:((np.array(v['chaos'])-truth[:,None])**2).mean(1) for k,v in pred['128'].items()}
        for k,v in losses.items():eq(v.mean(),report['primary_means'][k],k)
        pairs=[('SIMPLE','RAW29',.01),('DROP_C6','RAW29',.005),('C6','C6_RANK',.01)]
        diff=[losses[a]-losses[b] for a,b,_ in pairs]
        prob=np.array(pred['128']['H8']['chaos']);quality=np.array([[r['views'][1]['quality_pass'],r['views'][4]['quality_pass']] for r in rows],bool)
        targets=np.broadcast_to(truth[:,None],prob.shape);seed=7610130
        n=int(quality.sum());select=np.zeros(prob.size,bool);select[sorted(range(prob.size),key=lambda i:(-abs(prob.ravel()[i]-.5),i))[:n]]=True;select=select.reshape(prob.shape)
        loss=(prob-targets)**2;err=(prob>=.5)!=targets
        diff.append((np.where(select,loss,0).sum(1)-np.where(quality,loss,0).sum(1))*len(rows)/max(1,n))
        denom=prob.size
        test(report['pseudo_equal_or_better']==sum(v.mean()<=losses['C6'].mean() for k,v in losses.items() if k.startswith('PSEUDO_')),'pseudo ranking')
    else:
        y=truth[:,1,:];losses={k:((np.array(v)[:,1,:]-y)**2).mean(1) for k,v in pred['128'].items()}
        c6={k:(np.array(v)[:,1,5]-y[:,5])**2 for k,v in pred['128'].items()}
        for k,v in losses.items():eq(v.mean(),report['primary_means'][k],k)
        for k,v in c6.items():eq(v.mean(),report['primary_C6_means'][k],k)
        requirements=[('SIMPLE','H7_CLASS_6',.01,c6),('H7_DROP_6','RAW29',.01,c6),('SIMPLE','RAW29',.01,losses),('RAW29','H7_GROUP',.005,losses),('RAW29','H8',.01,c6)]
        diff=[L[a]-L[b] for a,b,_,L in requirements];pairs=[(a,b,m) for a,b,m,_ in requirements]
        prob=np.array(pred['128']['H8'])[:,1,5];quality=np.array([r['views'][1]['quality_pass'] for r in rows],bool);targets=y[:,5];seed=7610250
        n=int(quality.sum());select=np.zeros(len(rows),bool);select[sorted(range(len(rows)),key=lambda i:(-abs(prob[i]-.5),i))[:n]]=True
        loss=(prob-targets)**2;err=(prob>=.5)!=targets
        diff.append((np.where(select,loss,0)-np.where(quality,loss,0))*len(rows)/max(1,n));denom=len(rows)
        test(report['pseudo_equal_or_better']==sum(v.mean()<=losses['H7_GROUP'].mean() for k,v in losses.items() if k.startswith('PSEUDO_')),'pseudo ranking')
    test(int(select.sum())==n,'equal realized coverage')
    errors=[int(err[a].sum()) for a in (select,quality)]
    risks=[v/n if n else None for v in errors]
    G=[]
    for i,d in enumerate(diff):
        rng=np.random.default_rng(seed+i);boots=d[rng.integers(0,len(d),(4000,len(d)))].mean(1);g=float(d.mean());perm=(rng.choice([-1,1],(19999,len(d)))*d).mean(1)
        p=(1+int(np.count_nonzero(perm>=g)))/20000;ci=np.quantile(boots,[.025,.975]);r=report['gates'][i]
        eq(g,r['gain'],'gate score');eq(ci,r['ci95'],'gate CI');test(p==r['p'],'gate randomization')
        if i<len(pairs):test((r['left'],r['right'],r['min_gain'])==pairs[i],'gate orientation and margin')
        G.append(dict(gain=g,ci95=ci.tolist(),p=p,min_gain=r['min_gain']))
    prev=0
    for rank,i in enumerate(sorted(range(len(G)),key=lambda j:G[j]['p'])):
        prev=max(prev,min(1,(len(G)-rank)*G[i]['p']));G[i]['holm_p']=prev
    for i,(g,r) in enumerate(zip(G,report['gates'])):
        test(g['holm_p']==r['holm_p'],'Holm p')
        g['pass']=bool(g['gain']>=g['min_gain'] and g['ci95'][0]>0 and g['holm_p']<=.05 and (i!=len(G)-1 or (n/denom>=.5 and risks[1]<=risks[0])))
        test(g['pass']==r['pass'],'gate pass')
    if n:
        eq(float(loss[select].mean()-loss[quality].mean()),G[-1]['gain'],'paired equal coverage')
        eq(risks[0],report['gates'][-1]['risk_confidence'],'confidence risk')
        eq(risks[1],report['gates'][-1]['risk_metrology'],'metrology risk')
    eq(n/denom,report['gates'][-1]['coverage'],'coverage')
    return G,dict(coverage=n/denom,errors_confidence=errors[0],errors_metrology=errors[1],accepted=n,risks=risks)
def interactions(p,rows,pred):
    f=p/'factorial_interactions.json'
    if not f.exists():return None
    atlas=load(f); bits=np.array([r['bits'] for r in rows]);truth=np.array([r['targets'] for r in rows])[:,1,:]
    expected=set()
    count=0
    def check_contrast(a,ix,signs,rec):
        vals=[float(np.mean(a[q])) if np.any(q) else None for q in ix]
        counts=[int(q.sum()) for q in ix]
        test(counts==rec['cell_counts'],'interaction cell counts')
        test((rec['interaction'] is None)==any(v is None for v in vals),'interaction availability')
        for v,u in zip(vals,rec['cell_values']):
            if v is None:test(u is None,'empty factorial cell')
            else:eq(v,u,'factorial cell mean')
        if not any(v is None for v in vals):eq(math.fsum(s*v for s,v in zip(signs,vals)),rec['interaction'],'factorial contrast')
    for order in (2,3):
        for combo in itertools.combinations(range(6),order):
            name='x'.join(str(i+1) for i in combo);expected.add(name);r=atlas[name]
            cells=list(itertools.product((0,1),repeat=order));signs=[(-1)**sum(c) for c in cells]
            test([list(v) for v in cells]==r['cells'] and signs==r['signs'],'factor orientation')
            ix=[np.all(bits[:,combo]==np.array(c),axis=1) for c in cells]
            for wi,w in enumerate((64,128,256)):
                views=[q['views'][wi]['qualified']['fields'] for q in rows]
                for n,fld in r['fields'][str(w)].items():
                    vals=[q[n]['value'] for q in views];ok=np.array([v is not None for v in vals])
                    check_contrast(ok.astype(float),ix,signs,fld['availability'])
                    if views[0][n]['kind']=='numeric':
                        nums=np.array([float(v) if v is not None else np.nan for v in vals])
                        check_contrast(nums,[q&ok for q in ix],signs,fld['numeric_conditional_on_available'])
                    else:
                        test(set(fld['categories'])==set(v for v in vals if v is not None),'category atlas coverage')
                        for category,z in fld['categories'].items():check_contrast(np.array([v==category for v in vals],float),[q&ok for q in ix],signs,z)
                    count+=1
            for model,axes in r['models'].items():
                loss=(np.array(pred['128'][model])[:,1,:]-truth)**2
                for axis,z in axes.items():check_contrast(loss[:,int(axis)],ix,signs,z)
    test(set(atlas)==expected and len(atlas)==35,'full 35 pair/triple atlas')
    return {'pairs_triples':35,'fields_by_window':count,'interpretation':'Descriptive contrasts, conditional values selection-biased if unavailable; no causal graph or multiplicity-adjusted confirmatory claims.'}

def audit(bank,p):
    prot=load(p/'protocol.json');fit=load(p/'fit.json');dev,ref,held=[load(p/f'{n}.json') for n in ('DEV','REF','HELD')];pred=load(p/'predictions.json');report=load(p/'results.json')
    checkpoints={}
    for f in sorted(p.glob('*PREHELD*.zip')):
        checkpoints[f.name]=sha(f)
        with zipfile.ZipFile(f) as z:
            test(z.testzip() is None,'preheld CRC')
            for n in z.namelist():
                if n=='MANIFEST.sha256':
                    entries={}
                    for line in z.read(n).decode().splitlines():
                        h,name=line.split(maxsplit=1);name=name.removeprefix('./');entries[name]=h
                        test(hashlib.sha256(z.read(name)).hexdigest()==h,'checkpoint manifest '+name)
                    test(set(entries)==set(z.namelist())-{'MANIFEST.sha256'},'checkpoint manifest coverage')
                else:test(z.read(n)==(p/n).read_bytes(),'checkpoint bytes '+n)
    for f in ('PRE_DEV.sha256','FIT_FROZEN.sha256','AUX_PRE_HELD.sha256'):
        if (p/f).exists():
            for line in (p/f).read_text().splitlines():
                h,n=line.split(maxsplit=1);test(sha(p/n)==h,'freeze '+n)
    test(fit['source_sha']==sha(p/'monolith.py')==prot['source_sha256'],'source immutable')
    test(fit['script_sha']==sha(p/f's76{bank}.py') and fit['protocol_sha']==sha(p/'protocol.json'),'protocol/script immutable')
    groups=registry(p/'monolith.py'); names=sum(groups,[]);test(len(names)==29,'29 register')
    test([len(x) for x in (dev,ref,held)]==[prot['groups'][s] for s in ('DEV','REF','HELD')],'split counts')
    for split,rows in zip(('DEV','REF','HELD'),(dev,ref,held)):
        for gid,r in enumerate(rows):
            test(r['gid']==gid and r['split']==split,'group provenance')
            if bank=='b' and split=='REF' and r['phi']==0.:
                x=np.array(r['observed']);rng=np.random.default_rng([7610212,991,gid]);center=x.mean()
                stat=abs(float(np.dot(x[:-1]-center,x[1:]-center)))
                vals=[]
                for j in range(199):
                    xx=rng.permutation(x)
                    avg=xx.mean();vals.append(abs(float(np.dot(xx[:-1]-avg,xx[1:]-avg))))
                diag=r['iid_permutation_diagnostic'];eq(stat,diag['observed'],'IID reference permutation stat');eq(vals,diag['null'],'IID reference permutation scores')
                eq((1+sum(q>=stat for q in vals))/200,diag['p'],'IID reference exact rank with +1')
            if bank=='b' and split!='REF':
                bits=list(itertools.product([0,1],repeat=6))[gid];test(tuple(r['bits'])==bits,'factorial bits')
                for hi,h in enumerate(prot['horizons']):
                    event=bool(bits[2] and r['event']<256+h);tar=list(bits);tar[2]=int(event);tar[5]=int(bool(bits[5])^event)
                    test(r['targets'][hi]==tar,'true horizon phase and event')
                for prefix,rho in [('C1',1. if bits[0] else .84),('C4',.965 if bits[3] else .53)]:
                    eq(r['truth']['return_ratio_'+prefix+'_12'],rho**12,'perturbed exact return')
                test(r['truth']['latent_phase_at_cutoff']==bits[5],'phase at cutoff')
                # Independently consume the documented RNG namespace for the latent
                # event and the switched map. No observation feature extraction.
                rr=np.random.default_rng([prot['namespaces'][split],gid]);T=480;t=np.arange(T)
                rr.uniform(-.1,.1,T);rr.normal();rr.normal(size=T-1)
                rr.uniform(-.4,.4,T);kk=3 if bits[4] else 1
                rr.uniform(0,2*np.pi,kk)
                event_slot=int(rr.choice([272,322,414]));rr.integers(90,141)
                q=float(rr.uniform(.34,.46));phase=float(rr.uniform(0,2*np.pi))
                drives=.5+.32*np.sin(.18*t+phase)
                x=float(rr.uniform(.1,.9))
                def step(x,phase_expanded,drive):
                    if not phase_expanded:return .62*x+.38*drive,math.log(.62)
                    return (x/q,math.log(1/q)) if x<q else ((1-x)/(1-q),math.log(1/(1-q)))
                for j in range(80):x,_=step(x,bool(bits[5]),float(drives[0]))
                rates=[];phases=[]
                for j in range(T):
                    ph=bool(bits[5]) ^ bool(bits[2] and j>=event_slot)
                    x,ll=step(x,ph,float(drives[j]));rates.append(ll);phases.append(int(ph))
                test(event_slot==r['event'],'latent event seed')
                eq(q,r['truth']['skew_tent_p'],'latent map parameter seed')
                eq([math.fsum(rates[256:256+h])/h for h in prot['horizons']],r['truth']['future_mean_log_tangent'],'future cumulative tangent independently regenerated')
                eq([sum(phases[256:256+h])/h for h in prot['horizons']],r['truth']['future_expanding_fraction'],'future phase fraction')

            elif bank=='a' and split!='REF':
                fam=prot['mechanisms_'+split][gid//8];test(r['family']==fam and r['truth']==int(gid//8<2),'generator class')
                ex=r['exact_lyap'];params=r['params'];fu=r['finite_future_rate']
                if fam.startswith('skew'):
                    v=params['p'];eq(ex,-v*math.log(v)-(1-v)*math.log(1-v),'ideal skew exponent')
                    test(all(-math.log(max(v,1-v))-1e-14<=q<=-math.log(min(v,1-v))+1e-14 for q in fu),'finite tangent bounds')
                    rng=np.random.default_rng([prot['namespaces'][split],gid]);parameter=rng.uniform(.30,.45) if fam=='skew_left' else rng.uniform(.55,.70);eq(parameter,v,'fresh seed map p')
                    state=rng.uniform(.015,.985);logs=[]
                    for _ in range(512):
                        step=v if state<v else 1-v
                        logs.append(-math.log(step))
                        state=state/v if state<v else (1-state)/(1-v)
                    eq(fu,[math.fsum(logs[256:256+h])/h for h in prot['horizons']],'finite tangent from seeded ideal recurrence')
                elif fam=='beta_map':eq(ex,math.log(params['beta']),'beta exponent');eq(fu,[ex]*len(fu),'beta exact finite')
                elif fam=='chebyshev3':
                    eq(ex,math.log(3),'Chebyshev ideal exponent')
                    rng=np.random.default_rng([prot['namespaces'][split],gid]);x=math.cos(rng.uniform(0,np.pi));logs=[]
                    for _ in range(512):
                        logs.append(math.log(max(abs(12*x*x-3),np.finfo(float).tiny)))
                        x=min(1.,max(-1.,4*x**3-3*x))
                    eq(fu,[math.fsum(logs[256:256+h])/h for h in prot['horizons']],'Chebyshev finite tangent recurrence')
                elif fam.startswith('rotation'):eq(ex,0.,'rotation exponent');eq(fu,[0.]*len(fu),'rotation finite')
                elif fam.startswith('nonnormal'):
                    mat=np.array(params['matrix']);eq(ex,math.log(max(np.diag(mat))),'nonnormal spectral exponent')
                    eq(fu,[math.log(np.linalg.norm(np.linalg.matrix_power(mat,h),2))/h for h in prot['horizons']],'nonnormal finite singular growth')
                else:test(ex is None and fu is None,'no deterministic exponent assigned stochastic family')
                if fu is not None:test(r['finite_future_expansion']==[int(v>1e-10) for v in fu],'finite label distinct from chaos')
            for vi,v in enumerate(r['views']):
                w=prot['windows'][vi%3]; test(v['w']==w and v['cutoff']==256,'view support/cutoff')
                data=(r['observed'][vi//3] if bank=='a' else r['observed'])
                test(len(data)==256,'no stored future feature input')
                eq(simplecalc(data[-w:]),v['simple'],'simple recomputation')
                test(set(v['qualified']['fields'])==set(names),'29 fields in view')
                expected_quality=v['qualified']['status']=='AVAILABLE_DESCRIPTIVE' and (vi//3==0 if bank=='a' else r['quality']!='noisy')
                test(v['quality_pass']==expected_quality,'explicit C8 input qualification')
    models_checked=predictions_checked=0;max_kkt=max_pred_delta=0.;schema_counts={}
    refnames=prot['ref_families'] if bank=='a' else ['0','.8']
    sensors=prot['sensor_views'] if bank=='a' else [None]
    ntrain=len(dev)*len(sensors)
    # Each training row is group then sensor. Reference pools by window AND sensor/quality.
    for wi,w in enumerate(prot['windows']):
        q=fit['windows'][str(w)];spec=q['spec']
        view=lambda r,s:r['views'][wi+(s*3 if bank=='a' else 0)]
        D=[view(r,s) for r in dev for s in range(len(sensors))]
        Z=[view(r,s) for r in held for s in range(len(sensors))]
        cats=sorted(set(v['qualified']['fields']['SpectralRegime']['value'] for v in D)-{None})
        test(cats==spec['categories'],'development category set')
        for si,s in enumerate(sensors):
            for rf in refnames:
                pool=spec['refs'][s][rf] if bank=='a' else spec['refs'][rf]
                for name in names:
                    vals=[view(r,si)['qualified']['fields'][name]['value'] for r in ref if (r['family']==rf if bank=='a' else r['phi']==float(rf)) and name!='SpectralRegime' and view(r,si)['qualified']['fields'][name]['value'] is not None]
                    test(sorted(vals)==pool[name],'reference pool '+name)
        s,raw,ranks,qual,keys=schema(names,cats,refnames);test(keys==q['keys'] and len(keys)==len(set(keys)),'full ordered schema');schema_counts[str(w)]=len(keys)
        x0=np.array([columns(v,keys,spec,refnames,bank) for v in D]);z0=np.array([columns(v,keys,spec,refnames,bank) for v in Z])
        center,scale,active=normparams(x0);pp=q['pp'];eq(center,pp['center'],'DEV center');eq(scale,pp['scale'],'DEV scale');test(active==pp['active'],'DEV active')
        def norm(a):
            v=(a-np.array(center))/np.array(scale);v[~np.isfinite(v)]=0.;v[:,~np.array(active)]=0.;return v.clip(-12,12)
        X,H=norm(x0),norm(z0)
        modes=models(bank,groups,names,s,raw,ranks,qual,keys,w);test(set(modes)==set(q['fits'])==set(pred[str(w)]),'fit/pred key set')
        for name,fs in q['fits'].items():
            idx,weights=modes[name]
            targets=[]
            if bank=='a':
                mask=np.array([r['finite_future_expansion'] is not None for r in dev for _ in sensors])
                targets=[('chaos',fs['chaos'],X,np.array([r['truth'] for r in dev for _ in sensors]),(len(held),2)),
                         ('expansion',fs['expansion'],X[mask],np.array([r['finite_future_expansion'] for r in dev for _ in sensors if r['finite_future_expansion'] is not None]),(len(held),2,3))]
            else:targets=[('',fs,X,np.array([r['targets'] for r in dev]).reshape(len(dev),18),(len(held),3,6))]
            for kind,model,trainbase,y,shape in targets:
                test(model['idx']==idx,'ordered model indices');eq(model['weights'],weights,'model weights')
                train=trainbase[:,idx]*weights;co=np.array(model['coef']);bias=np.array(model['intercept']);res=train@co+bias-y
                kkt=max(float(np.max(abs(train.T@res+prot['ridge_lambda']*co))),float(np.max(abs(res.sum(axis=0))))) if bank=='b' else max(float(np.max(abs(train.T@res+8*co))),float(np.max(abs(res.sum(axis=0)))))
                max_kkt=max(max_kkt,kkt);test(kkt<1e-8,'DEV KKT, no refit')
                Hm=H[:,idx]*weights
                cal=(np.einsum('ij,j->i',Hm,co) if co.ndim==1 else np.einsum('ij,jk->ik',Hm,co))+bias
                cal=cal.clip(1e-6,1-1e-6).reshape(shape)
                saved=np.array(pred[str(w)][name][kind] if bank=='a' else pred[str(w)][name]);delta=float(np.max(abs(cal-saved)));max_pred_delta=max(max_pred_delta,delta);test(delta<1e-11,'prediction numeric')
                models_checked+=1;predictions_checked+=cal.size
            if bank=='b':
                saved=np.array(pred[str(w)][name]);truth=np.array([r['targets'] for r in held]);loss=(saved-truth)**2;err=(saved>=.5)!=truth
                sc=report['scores'][str(w)][name];eq(loss.mean(axis=0),sc['brier_by_horizon_axis'],'axis brier');eq(loss.mean(axis=(0,2)),sc['brier_by_horizon'],'horizon brier');eq(err.sum(axis=0),sc['errors_by_horizon_axis'],'axis errors');eq(err.sum(axis=(1,2)),sc['group_errors'],'group errors')
            else:
                saved=np.array(pred[str(w)][name]['chaos']);truth=np.array([r['truth'] for r in held]);loss=(saved-truth[:,None])**2;err=(saved>=.5)!=truth[:,None]
                sc=report['scores'][str(w)][name];eq(loss.mean(axis=0),sc['chaos_brier_by_sensor'],'sensor brier');eq(loss.mean(),sc['chaos_brier'],'chaos brier');eq(err.sum(axis=0),sc['chaos_errors_by_sensor'],'sensor errors')
                mask=np.array([r['finite_future_expansion'] is not None for r in held]);exp=np.array([r['finite_future_expansion'] for r in held if r['finite_future_expansion'] is not None]);sv=np.array(pred[str(w)][name]['expansion'])[mask]
                eq(((sv-exp[:,None,:])**2).mean(axis=0),sc['expansion_brier_by_sensor_horizon'],'finite expansion brier');eq(((sv>=.5)!=exp[:,None,:]).sum(axis=0),sc['expansion_errors_by_sensor_horizon'],'finite expansion errors')
    gates,sel=gates_score(bank,held,pred,report);atlas=interactions(p,held,pred) if bank=='b' else None
    rec=load(p/'replay.json');devreceipt=load(p/'dev_refit.json')
    test(rec['exact'] and rec['predictions_exact'] and rec['results_exact'],'campaign replay receipt')
    test(rec['group_replays']==(6 if bank=='a' else 8) and rec['battery_replays']==(36 if bank=='a' else 24),'replay receipt scope')
    test(devreceipt['exact'] and not devreceipt['held_used'] and devreceipt['fit_sha']==sha(p/'fit.json'),'DEV-only refit receipt')

    return dict(status='PASS',checks=TOTAL,models_checked=models_checked,predictions_checked=predictions_checked,max_abs_prediction_delta=max_pred_delta,max_dev_kkt=max_kkt,schema_counts=schema_counts,fit_sha256=sha(p/'fit.json'),checkpoints=checkpoints,held_refit=False,gates=gates,selection=sel,interaction_audit=atlas,campaign_replay_receipt=rec,dev_refit_receipt=devreceipt,scope=('A primary intrinsic generator class, not forecast; finite tangent rate target secondary. Ideal-map asymptotic lambda distinguished from finite float orbit.' if bank=='a' else 'B primary C6 scheduled map phase at horizon, not necessarily cumulative positive finite exponent nor global asymptotic chaos. Synthetic schedule-linked precursor. C7 ranks only clean; reference pools not calibrated p-values. ')+' Equal-realized-coverage comparator uses unlabeled held batch; bootstrap masks fixed; not prospective operating threshold.')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('bank',choices='ab');p.add_argument('folder',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
    result=audit(a.bank,a.folder);a.out.write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n')
    print('PASS',a.bank,result['checks'],'checks',result['models_checked'],'models',result['predictions_checked'],'predictions',result['selection'])
