"""S107-A independent ablation and three-view replication."""
import os
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[key]='1'
import argparse, hashlib, json, gzip, itertools, math, warnings, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from scipy.spatial.distance import pdist
from scipy.stats import beta
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.linear_model import LogisticRegression
import sklearn, scipy
HERE=Path(__file__).resolve().parent
P=json.loads((HERE/'protocol.json').read_text()); CORE=Path(os.environ.get('TLOG_V346',HERE/'../../s104/root/deliver/TLog_V3_4_6_Universel_Candidate.py')).resolve()
assert hashlib.sha256(CORE.read_bytes()).hexdigest()==P['core_sha256']; sys.path.insert(0,str(CORE.parent))
import TLog_V3_4_6_Universel_Candidate as core
assert Path(core.__file__).resolve()==CORE
W=tuple(P['windows']); FIELDS=tuple(core.V25_BATTERY_NAMES); REG=core.h8_registry()['fields']; assert len(FIELDS)==29 and set(FIELDS)==set(REG)
FAM=('C2','C3','C5','C6'); ARMS=('0','1','null'); SPLIT={'DEV':1,'CAL':2,'HELD':3,'NOVEL':4}


def dump(path,obj):
    raw=(json.dumps(obj,sort_keys=True,ensure_ascii=False,allow_nan=False,separators=(',',':'))+'\n').encode()
    if str(path).endswith('.gz'):raw=gzip.compress(raw,mtime=0)
    Path(path).write_bytes(raw); return hashlib.sha256(raw).hexdigest()
def load(path):
    b=Path(path).read_bytes();return json.loads(gzip.decompress(b) if str(path).endswith('.gz') else b)
def seed(s,i): return P['master_seed']+SPLIT[s]*100000+i

def ar(rng,n,a):
    eps=rng.normal(size=n); x=np.empty(n);x[0]=eps[0]
    for i in range(1,n):x[i]=a*x[i-1]+math.sqrt(1-a*a)*eps[i]
    return x

def make(s,i):
    rng=np.random.default_rng(seed(s,i))
    mech='NOVEL' if s=='NOVEL' else ('CUBIC','RING','LAG')[i%3]
    a=float(rng.uniform(.08,.45)); gain=float(rng.uniform(.7,1.3));noise=float(rng.uniform(.09,.20))
    x=ar(rng,W[-1],a)
    if mech=='LAG':
        y=np.concatenate([gain*np.roll(x[j:j+48],5)+rng.normal(0,noise,48) for j in range(0,144,48)])
        pos=np.column_stack((x,y)); neg=np.concatenate([pos[j:j+48][::-1] for j in range(0,144,48)])
        xn=ar(rng,144,a);yn=np.concatenate([gain*np.roll(xn[j:j+48],5)+rng.normal(0,noise,48) for j in range(0,144,48)])
        null=np.column_stack((x,yn))
    else:
        if mech=='RING':
            theta=rng.uniform(-np.pi,np.pi,144); x=np.cos(theta)+rng.normal(0,noise,144);y=gain*np.sin(theta)+rng.normal(0,noise,144)
        else:y=gain*((x**3-3*x) if mech=='CUBIC' else np.cos(3.3*x))+rng.normal(0,noise,144)
        shuffled=lambda : np.concatenate([rng.permutation(y[j:j+48]) for j in range(0,144,48)])
        pos=np.column_stack((x,y));neg=np.column_stack((x,shuffled()));null=np.column_stack((x,shuffled()))
    return mech,{'0':neg,'1':pos,'null':null}, {'a':a,'gain':gain,'noise':noise}

def canon(z):return z[np.lexsort(z[:,::-1].T)]
def rho(x,y):return float(np.corrcoef(x,y)[0,1]) if min(np.std(x),np.std(y))>0 else None
def u_features(z):
    from scipy.stats import rankdata
    z=canon(z); x,y=z.T; a={};b={}
    for j,v in enumerate((x,y)):
        a.update({f'role{j}.mean':float(v.mean()),f'role{j}.sd':float(v.std()),f'role{j}.C1_range':float(np.ptp(v)),f'role{j}.C1_iqr':float(np.percentile(v,75)-np.percentile(v,25)),f'role{j}.q10':float(np.quantile(v,.1)),f'role{j}.q90':float(np.quantile(v,.9))})
    a['joint.corr']=rho(x,y)
    b['joint.spearman']=rho(rankdata(x),rankdata(y))
    for name,fun in [('abs',np.abs),('square',lambda v:v*v),('cube',lambda v:v**3),('cos',np.cos),('sin',np.sin),('cos3',lambda v:np.cos(3*v)),('sin3',lambda v:np.sin(3*v))]:
        b['joint.'+name+'_x_y']=rho(fun(x),y);b['joint.x_'+name+'_y']=rho(x,fun(y))
    A=np.abs(x[:,None]-x[None,:]); B=np.abs(y[:,None]-y[None,:])
    def center(M):return M-M.mean(0)[None,:]-M.mean(1)[:,None]+M.mean()
    ac=center(A);bc=center(B);den=math.sqrt(np.mean(ac*ac)*np.mean(bc*bc))
    b['joint.distance_correlation']=math.sqrt(max(0.,float(np.mean(ac*bc)/den))) if den>0 else None
    def kernel(M):
        med=np.median(M[np.triu_indices(len(M),1)])
        return center(np.exp(-.5*(M/med)**2)) if med>0 else None
    K,L=kernel(A),kernel(B)
    if K is not None and L is not None:
        den=math.sqrt(np.sum(K*K)*np.sum(L*L));b['joint.HSIC_normalized']=float(np.sum(K*L)/den) if den else None
    return a,b
def compact(q):
    v=q.get('value');st=q.get('status');return {'value':float(v) if isinstance(v,(float,int,np.floating,np.integer)) and math.isfinite(v) else None,'status':st}
def geometry(z):
    z=canon(z)
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        f=core.s80_f3_cloud_detail(z,order='unordered',max_points=420,seed=0,theiler=0)
        out={'native.LevinaBickel':compact(core.levina_bickel_cloud_detail(z)), 'native.TwoNN':compact(core.two_nn_points_detail(z)), 'native.PCA95':compact(core.s46_pca95_cloud_detail(z)), 'f3.LevinaBickel':compact(f['LevinaBickel']), 'f3.TwoNN':compact(f['TwoNN'])}
    eig=np.linalg.eigvalsh(np.cov(z.T));out['direct.cov_ratio']={'value':float(eig[0]/eig[-1]) if eig[-1]>0 else None,'status':'AVAILABLE_DESCRIPTIVE' if eig[-1]>0 else 'NON_ESTIMABLE'}
    dist=pdist(z); q=np.quantile(dist,[.1,.5,.9]);
    for name,v in zip(('q10','q50','q90'),q):out['direct.dist.'+name]={'value':float(v),'status':'AVAILABLE_DESCRIPTIVE'}
    return out

def time_features(z):
    x,y=z.T;d={}
    for j,v in enumerate((x,y)):
        for lag in (1,3,5,6,9):d[f'role{j}.C4_lag{lag}']=rho(v[:-lag],v[lag:])
        d[f'role{j}.mean_abs_diff']=float(np.mean(abs(np.diff(v))))
    for lag in (1,3,5,6,9):
        a=rho(x[:-lag],y[lag:]);b=rho(y[:-lag],x[lag:]);d[f'joint.xy_lag{lag}']=a;d[f'joint.yx_lag{lag}']=b;d[f'joint.signed_lag{lag}']=None if a is None or b is None else a-b
    return d

def battery(z):
    with warnings.catch_warnings():
        warnings.simplefilter('ignore'); obs=core.s57_qualified_battery(z,backend='f3',order='ordered_time',dt=1,clock_provenance='S107-A unit synthetic clock')
    o={k:{'value':q['value'],'status':q['status'],'unit':q['unit'],'family':REG[k]['h8_class']} for k,q in obs['fields'].items()};assert set(o)==set(FIELDS)
    return o

def compute(task):
    s,i=task;mechanism,arms,params=make(s,i); r={'split':s,'world':i,'seed':seed(s,i),'mechanism':mechanism,'parameters':params,'signals':{a:z.tolist() for a,z in arms.items()},'views':{}}
    # Cache same role windows for exact shared signal; no transformation between views.
    cache={}
    for arm,z in arms.items():
        r['views'][arm]={}
        for w in W:
            zz=z[:w]; lin,nonlin=u_features(zz);geo=geometry(zz);temp=time_features(zz);hist={}
            for j in range(2):
                v=np.ascontiguousarray(zz[:,j]);k=v.tobytes();hist[str(j)]=cache.setdefault(k,battery(v)) if k not in cache else cache[k]
            assert u_features(zz[::-1])==(lin,nonlin) and geometry(zz[::-1])==geo
            r['views'][arm][str(w)]={'linear':lin,'nonlinear':nonlin,'geometry':geo,'temporal':temp,'historical':hist}
    for w in W:
        z0,z1=arms['0'][:w],arms['1'][:w]
        if mechanism=='LAG':
            assert np.array_equal(canon(z0),canon(z1));assert all(r['views']['0'][str(w)][key]==r['views']['1'][str(w)][key] for key in ('linear','nonlinear','geometry'))
        else:
            assert all(np.array_equal(np.sort(z0[:,j]),np.sort(z1[:,j])) for j in range(2))
    return r

def worlds(split,workers):
    p=HERE/'worlds'/split;p.mkdir(exist_ok=True,parents=True);tasks=[(split,i) for i in range(P['groups'][split]) if not (p/f'{i:03}.json.gz').exists()]
    if tasks:
        with ProcessPoolExecutor(max_workers=workers) as ex:
            for i,r in enumerate(ex.map(compute,tasks),1):
                dump(p/f'{r["world"]:03}.json.gz',r)
                if i%8==0 or i==len(tasks):print(split,i,'/',len(tasks),flush=True)
    return [load(p/f'{i:03}.json.gz') for i in range(P['groups'][split])]

def value(q):
    v=q['value'];return float(v) if q['status'].startswith('AVAILABLE') and isinstance(v,(float,int)) and math.isfinite(v) else None


GEO_LIST=('native.LevinaBickel','native.TwoNN','native.PCA95','f3.LevinaBickel','f3.TwoNN','direct.cov_ratio','direct.dist.q10','direct.dist.q50','direct.dist.q90')
GEO_BLOCKS={k:{'g:'+k} for k in GEO_LIST};GEO_BLOCKS['DISTANCES']={'g:'+k for k in GEO_LIST if k.startswith('direct.dist.')}
GEO=set.union(*GEO_BLOCKS.values())
HIST={'h:'+k for k in FIELDS}; FAMS={f:{'h:'+k for k in FIELDS if REG[k]['h8_class']==f} for f in FAM}
UL={'lin','c1'}; US=UL|{'nonlin'}; UA=US|GEO
TS=UL|{'time','c4'}; TH=TS|HIST
JB=US|{'time','c4'}; JG=JB|GEO; JF=JG|HIST
def variants():
    v={}; c=[]
    def add(n,fs):v[n]=frozenset(fs)
    def cmp(n,base,alt,subset):c.append((n,base,alt,subset))
    for n,fs in [('U_LIN',UL),('U_STRONG',US),('U_ALL',UA),('T_SIMPLE',TS),('T_29',TH),('T_SIGNED',TH|{'signed'}),('J_BASE',JB),('J_GEO',JG),('J_FULL',JF),('J_SIGNED',JF|{'signed'}),('J_BASE_NO_C1',JB-{'c1'}),('J_BASE_NO_C4',JB-{'c4'})]:add(n,fs)
    for n,b,a,s in [('nonlinear_baseline','U_LIN','U_STRONG','NONLINEAR'),('geometry_all','U_STRONG','U_ALL','NONLINEAR'),('chronology','U_ALL','T_SIMPLE','LAG'),('historical_time','T_SIMPLE','T_29','ALL'),('signed_time','T_29','T_SIGNED','ALL'),('joint_base','T_SIMPLE','J_BASE','ALL'),('joint_geometry','J_BASE','J_GEO','ALL'),('joint_hist','J_GEO','J_FULL','ALL'),('joint_sign','J_FULL','J_SIGNED','ALL'),('joint_vs_temporal','T_29','J_FULL','ALL'),('C1_proxy','J_BASE_NO_C1','J_BASE','ALL'),('C4_proxy','J_BASE_NO_C4','J_BASE','ALL')]:cmp(n,b,a,s)
    for k,block in GEO_BLOCKS.items():
        add('U_ADD_'+k,US|block);add('U_DROP_'+k,UA-block)
        cmp('geo_add_'+k,'U_STRONG','U_ADD_'+k,'NONLINEAR');cmp('geo_drop_'+k,'U_DROP_'+k,'U_ALL','NONLINEAR')
    for k,block in FAMS.items():
        add('J_ADD_'+k,JG|block);add('J_DROP_'+k,JF-block)
        cmp('family_add_'+k,'J_GEO','J_ADD_'+k,'ALL');cmp('family_drop_'+k,'J_DROP_'+k,'J_FULL','ALL')
    for k in FIELDS:
        add('J_ADD_H_'+k,JG|{'h:'+k});add('J_DROP_H_'+k,JF-{'h:'+k})
        cmp('field_add_'+k,'J_GEO','J_ADD_H_'+k,'ALL');cmp('field_drop_'+k,'J_DROP_H_'+k,'J_FULL','ALL')
    return v,c
V,CONTRASTS=variants()

def features(g,arm):
    d={}
    def group(k):return d.setdefault(k,{})
    def num(block,k,x):
        if x is not None and math.isfinite(float(x)):group(block)['num|'+k]=float(x)
    def flag(block,k):group(block)['flag|'+k]=1
    for w in W:
        q=g['views'][arm][str(w)]
        for k,x in q['linear'].items():num('c1' if '.C1_' in k else 'lin',f'{w}|lin|{k}',x)
        for k,x in q['nonlinear'].items():num('nonlin',f'{w}|nonlin|{k}',x)
        for k,x in q['temporal'].items():num('c4' if '.C4_' in k else 'time',f'{w}|time|{k}',x)
        for k,o in q['geometry'].items():
            key=f'{w}|geometry|{k}';flag('g:'+k,key+'|'+o['status']);num('g:'+k,key,value(o))
        for j,k in itertools.product(('0','1'),FIELDS):
            o=q['historical'][j][k];key=f'{w}|hist|{j}|{k}'
            flag('h:'+k,key+'|'+o['status']);num('h:'+k,key,value(o))
            if o['status']=='AVAILABLE_CATEGORY':flag('h:'+k,key+'|cat|'+str(o['value']))
    for a,b in zip(W[:-1],W[1:]):
        q1=g['views'][arm][str(a)]['historical'];q2=g['views'][arm][str(b)]['historical'];deltas={}
        for j,k in itertools.product(('0','1'),FIELDS):
            x,y=value(q1[j][k]),value(q2[j][k]);key=f'{a}:{b}|delta|{j}|{k}'
            if x is not None and y is not None and math.isfinite(y-x):
                deltas[j,k]=int(np.sign(y-x));num('signed',key,y-x);flag('signed',key+'|sign|'+str(deltas[j,k]))
            if q1[j][k]['status']!=q2[j][k]['status']:flag('signed',key+'|'+q1[j][k]['status']+'->'+q2[j][k]['status'])
        for (j,k),(l,m) in itertools.combinations(deltas,2):
            if REG[k]['h8_class']!=REG[m]['h8_class'] and deltas[j,k]*deltas[l,m]<0:flag('signed',f'{a}:{b}|opposite|{j}|{k}|{l}|{m}|{deltas[j,k]}')
    return d
def rows_for(data,blocks):
    return [{k:x for b in sorted(blocks) for k,x in row.get(b,{}).items()} for row in data]

def vector(rows,cal=None):
    if cal is None:
        names=sorted(set().union(*(row.keys() for row in rows))); flags=np.array([k.startswith('flag|') for k in names]);m=raw_matrix(rows,names,flags)
        with warnings.catch_warnings():
            warnings.simplefilter('ignore');med=np.nanmedian(m,axis=0);q=np.nanpercentile(m,[25,75],axis=0);disp=q[1]-q[0];mag=np.maximum(1.,np.nanmax(abs(m),axis=0))
        use=flags|((np.isfinite(m).sum(axis=0)>=.8*len(rows))&(disp>np.maximum(32*np.spacing(mag),1e-12*mag)))
        med[flags]=0;disp[flags]=1;cal={'names':[n for n,u in zip(names,use) if u],'med':med[use].tolist(),'disp':disp[use].tolist()}
    names=cal['names'];flags=np.array([k.startswith('flag|') for k in names]);m=raw_matrix(rows,names,flags); med=np.array(cal['med']);disp=np.array(cal['disp']);m=np.where(np.isfinite(m),m,med);return np.clip((m-med)/disp,-12,12),cal

def raw_matrix(rows,names,flags):
    m=np.full((len(rows),len(names)),np.nan);m[:,flags]=0;idx={n:i for i,n in enumerate(names)}
    for i,row in enumerate(rows):
        for k,v in row.items():
            if k in idx:m[i,idx[k]]=v
    return m

def training(dev):
    X=[features(g,a) for g in dev for a in ('0','1')];y=np.tile([0,1],len(dev));fits={};scales={};seal={}
    import pickle
    for v,blocks in sorted(V.items()):
        x,cal=vector(rows_for(X,blocks));scales[v]=cal
        for k,model in [('LR',LogisticRegression(C=.1,solver='liblinear',random_state=107,max_iter=1000)),('ET',ExtraTreesClassifier(n_estimators=64,min_samples_leaf=2,max_features='sqrt',random_state=107,n_jobs=1))]:
            model.fit(x,y); fits[v,k]=model;seal[v+'|'+k]=hashlib.sha256(pickle.dumps(model,protocol=4)).hexdigest()
    return fits,scales,seal

def cp(k,n):return [float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k!=n else 1.]
def evaluate(groups,fits,scales):
    X=[features(g,a) for g in groups for a in ('0','1')];y=np.tile([0,1],len(groups));out={}
    for v,blocks in sorted(V.items()):
        x,_=vector(rows_for(X,blocks),scales[v])
        for key in ('LR','ET'):
            p=fits[v,key].predict_proba(x)[:,1];per=((p-y)**2).reshape(-1,2).mean(axis=1);q={'Brier':float(per.mean()),'accuracy':float(np.mean((p>=.5)==y)),'predictions':p.tolist(),'per_world_brier':per.tolist(),'by_mechanism':{}}
            for mech in sorted({g['mechanism'] for g in groups}):
                keep=np.array([g['mechanism']==mech for g in groups]);q['by_mechanism'][mech]={'Brier':float(per[keep].mean()),'accuracy':float(np.mean(((p>=.5)==y).reshape(-1,2)[keep]))}
            out[v+'|'+key]=q
    return out

def contrasts(held,res):
    from scipy.stats import binomtest
    all_mech=np.array([g['mechanism'] for g in held]);out={};all_p={}
    for offset,(name,base,alt,subset) in enumerate(CONTRASTS):
        keep=np.ones(len(held),bool) if subset=='ALL' else ((all_mech!='LAG') if subset=='NONLINEAR' else all_mech==subset)
        # Block bootstrap within each mechanism, identical samples for both learners.
        mech=all_mech[keep]; rng=np.random.default_rng(P['master_seed']+500+offset)
        ii=np.concatenate([rng.choice(np.flatnonzero(mech==m),size=(10000,int(np.sum(mech==m))),replace=True) for m in sorted(set(mech))],axis=1)
        out[name]={'base':base,'candidate':alt,'subset':subset,'n':int(keep.sum()),'models':{}}
        for k in ('LR','ET'):
            a=np.array(res[base+'|'+k]['per_world_brier'])[keep];b=np.array(res[alt+'|'+k]['per_world_brier'])[keep];d=a-b
            pos=int((d>0).sum());neg=int((d<0).sum());p=float(binomtest(pos,pos+neg,p=.5,alternative='greater').pvalue) if pos+neg else 1.
            q={'baseline':float(a.mean()),'candidate':float(b.mean()),'gain':float(d.mean()),'relative':float(d.mean()/a.mean()) if a.mean()>0 else None,'wins':pos,'losses':neg,'ties':len(d)-pos-neg,'p_sign':p,'CI99_mean_descriptive':np.quantile(d[ii].mean(1),[.005,.995]).tolist()}
            out[name]['models'][k]=q;all_p[name,k]=p
    m=len(all_p);mx=0.
    for i,key in enumerate(sorted(all_p,key=lambda v:(all_p[v],v))):
        mx=max(mx,(m-i)*all_p[key]);name,k=key
        q=out[name]['models'][k];q['p_Holm']=min(mx,1.);q['pass']=bool(q['relative'] is not None and q['relative']>=.05 and q['p_Holm']<=.05)
    for c in out.values():c['pass_both']=all(q['pass'] for q in c['models'].values())
    return out,m
def null_features(g,a):
    d={}
    for w in W:
        q=g['views'][a][str(w)]
        for k,x in {**q['linear'],**q['nonlinear'],**q['temporal']}.items():
            if k.startswith('joint.') and x is not None:d[f'{w}|{k}']=x
        for k,x in q['geometry'].items():
            if value(x) is not None:d[f'{w}|geometry|{k}']=value(x)
    return d

def nullcal(dev,cal):
    out={}
    for mech in ('CUBIC','RING','LAG'):
        rows=[null_features(g,'null') for g in dev if g['mechanism']==mech];keys=sorted(set.intersection(*(set(r.keys()) for r in rows)));x=np.array([[r[k] for k in keys] for r in rows]);med=np.median(x,axis=0);q=np.percentile(x,[25,75],axis=0);disp=q[1]-q[0];use=disp>np.maximum(32*np.spacing(np.maximum(1.,np.max(abs(x),axis=0))),1e-12*np.maximum(1.,np.max(abs(x),axis=0)))
        d={k:[float(m),float(z)] for k,m,z,u in zip(keys,med,disp,use) if u};scores=[nullscore(g,'null',d) for g in cal if g['mechanism']==mech];out[mech]={'scale':d,'cal_scores':scores}
    return out

def nullscore(g,arm,d):
    r=null_features(g,arm);vs=[abs((r[k]-m)/s) for k,(m,s) in d.items() if k in r]; return float(max(vs)) if vs else None

def nulleval(held,cal):
    records=[]
    for g in held:
        c=cal[g['mechanism']];scores=c['cal_scores'];o={}
        for a in ARMS:
            v=nullscore(g,a,c['scale']);p=(1+sum(q>=v for q in scores))/(1+len(scores)) if v is not None and all(q is not None for q in scores) else None;o[a]={'score':v,'p':p}
        records.append({'world':g['world'],'mechanism':g['mechanism'],'arms':o})
    def hit(o,a):return o['arms'][a]['p'] is not None and o['arms'][a]['p']<=.05
    def summar(rr):
        n=len(rr);f=sum(hit(o,'null') for o in rr);t=sum(hit(o,'1') and (o['mechanism']!='LAG' or hit(o,'0')) for o in rr);return {'n':n,'false':f,'FPR':f/n,'FPR_CP95':cp(f,n),'true':t,'power':t/n,'power_CP95':cp(t,n)}
    return {'all':summar(records),'strata':{m:summar([o for o in records if o['mechanism']==m]) for m in ('CUBIC','RING','LAG')},'records':records,'NOVEL':'NO_MATCHED_NULL_CALIBRATION'}

def atlas(groups):
    f={};pairs={};available=total=0;geo={}
    for g in groups:
        for arm in ARMS:
            for w in W:
                q=g['views'][arm][str(w)]
                for k,o in q['geometry'].items():
                    key=f'{g["split"]}|{g["mechanism"]}|{arm}|{w}|{k}|{o["status"]}';geo[key]=geo.get(key,0)+1
                for j,k in itertools.product(('0','1'),FIELDS):
                    o=q['historical'][j][k];key=f'{g["split"]}|{g["mechanism"]}|{arm}|{w}|{j}|{k}|{o["status"]}';f[key]=f.get(key,0)+1
                    if g['split']=='HELD' and k!='SpectralRegime':total+=1;available+=value(o) is not None
            for a,b in zip(W[:-1],W[1:]):
                x=g['views'][arm][str(a)]['historical'];y=g['views'][arm][str(b)]['historical'];ds={}
                for j,k in itertools.product(('0','1'),FIELDS):
                    u,v=value(x[j][k]),value(y[j][k]);
                    if u is not None and v is not None and math.isfinite(v-u):ds[j,k]=int(np.sign(v-u))
                for (j,k),(l,m) in itertools.permutations(ds,2):
                    if REG[k]['h8_class']==REG[m]['h8_class']:continue
                    key=f'{g["split"]}|{g["mechanism"]}|{arm}|{a}:{b}|{j}|{k}|{l}|{m}';z=pairs.setdefault(key,[0,0,0,0,0,0]);s,t=ds[j,k],ds[l,m];z[0]+=1;z[1]+=s>0 and t<0;z[2]+=s<0 and t>0;z[3]+=s>0 and t>0;z[4]+=s<0 and t<0;z[5]+=s==0 or t==0
    dump(HERE/'field_atlas.json.gz',f);dump(HERE/'geometry_atlas.json.gz',geo);dump(HERE/'pairs_atlas.json.gz',pairs)
    return {'historical_numeric_held':{'available':available,'total':total,'coverage':available/total},'field_atlas_rows':len(f),'geometry_atlas_rows':len(geo),'oriented_pairs_rows':len(pairs),'pair_order':['valid','first_positive_second_negative','first_negative_second_positive','both_positive','both_negative','any_zero']}


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--workers',type=int,default=2);ap.add_argument('--replay',action='store_true');args=ap.parse_args()
    # All study inputs, variants and contrasts are sealed before this stage.
    dev=worlds('DEV',args.workers);cal=worlds('CAL',args.workers);fits,scales,seal=training(dev);nc=nullcal(dev,cal)
    bundle={'core':P['core_sha256'],'model_sha':seal,'scale_sha':hashlib.sha256(json.dumps(scales,sort_keys=True,separators=(',',':')).encode()).hexdigest(),'null_sha':hashlib.sha256(json.dumps(nc,sort_keys=True,separators=(',',':')).encode()).hexdigest()}
    sf=HERE/'preheld_seal.json';cf=HERE/'calibration.json'
    if sf.exists():assert load(sf)==bundle and load(cf)=={'model_scales':scales,'null':nc}
    else:
        assert not (HERE/'worlds'/'HELD').exists() and not (HERE/'worlds'/'NOVEL').exists();dump(sf,bundle);dump(cf,{'model_scales':scales,'null':nc})
    print('DEV/CAL and all '+str(len(seal))+' models frozen and verified',flush=True)
    held=worlds('HELD',args.workers);novel=worlds('NOVEL',args.workers)
    r=evaluate(held,fits,scales);n=evaluate(novel,fits,scales);c=nulleval(held,nc);a=atlas(dev+cal+held+novel);comp,m=contrasts(held,r)
    gates={i:comp[j]['pass_both'] for i,j in [('geometry','geometry_all'),('chronology','chronology'),('historical','joint_hist'),('signed','joint_sign')]}
    c0=c['all'];gates.update(C7_FPR=c0['FPR']<=.05 and c0['FPR_CP95'][1]<=.12,C7_power=c0['power']>=.5 and c0['power_CP95'][0]>=.35,C8=a['historical_numeric_held']['coverage']>=.8)
    lag=np.array([g['mechanism']=='LAG' for g in held]);y=np.tile([0,1],len(held)).reshape(-1,2)
    stress={k:float(np.mean((np.array(rr['predictions']).reshape(-1,2)[lag]-y[lag,::-1])**2)) for k,rr in r.items()}
    groups=dev+cal+held+novel
    distinct=0
    for g in groups:
        seen=set()
        for arm in ARMS:
            for w in W:
                for j in range(2):seen.add(np.asarray(g['signals'][arm],dtype=float)[:w,j].tobytes())
        distinct+=len(seen)
    result={'groups':P['groups'],'requested_batteries':len(groups)*len(ARMS)*len(W)*2,'distinct_batteries':distinct,'requested_fields':len(groups)*len(ARMS)*len(W)*2*29,'registry':{k:REG[k]['h8_class'] for k in FIELDS},'variants':{k:sorted(v) for k,v in V.items()},'contrast_test_count':m,'held_models':r,'novel_models':n,'comparisons':comp,'C7':c,'C8':{**a,'held_LAG_exact_unordered_aliases':int(lag.sum()),'held_exact_marginal_aliases':int((~lag).sum()),'hidden_LAG_reversal_Brier':stress,'unknown_alignment_status':'PHYSICAL_INTERPRETATION_NOT_ESTABLISHED'},'gates':gates,'environment':{'python':sys.version,'numpy':np.__version__,'scipy':scipy.__version__,'sklearn':sklearn.__version__,'core_sha256':P['core_sha256']}}
    dump(HERE/('results_replay.json' if args.replay else 'results.json'),result);print('gates',gates,flush=True)
if __name__=='__main__':main()
