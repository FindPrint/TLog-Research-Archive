"""S107-B hydraulics study; no raw source rows in deliverable."""
import os
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[key]='1'
import json,math,hashlib,sys,zipfile,argparse,warnings
from pathlib import Path
import numpy as np
from scipy.signal import resample_poly
from scipy.spatial.distance import pdist
from scipy.stats import beta
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.linear_model import LogisticRegression
import sklearn,scipy
HERE=Path(__file__).resolve().parent
P=json.loads((HERE/'protocol.json').read_text()); CORE=Path(os.environ.get('TLOG_V346',HERE/'../../s104/root/deliver/TLog_V3_4_6_Universel_Candidate.py')).resolve()
assert hashlib.sha256(CORE.read_bytes()).hexdigest()==P['core_sha256'];sys.path.insert(0,str(CORE.parent))
import TLog_V3_4_6_Universel_Candidate as core
assert Path(core.__file__).resolve()==CORE
REG=core.h8_registry()['fields'];assert len(REG)==29
W=(75,150,300)

def dump(path,x):
    b=(json.dumps(x,sort_keys=True,ensure_ascii=False,allow_nan=False,separators=(',',':'))+'\n').encode()
    Path(path).write_bytes(b);return hashlib.sha256(b).hexdigest()
def sh(b):return hashlib.sha256(b).hexdigest()

def member(z,name):
    found=[x for x in z.namelist() if Path(x).name==name]
    assert len(found)==1,(name,found);return found[0]
def readprofile(z):
    b=z.read(member(z,'profile.txt'));p=np.loadtxt(b.splitlines(),dtype=int)
    assert p.shape==(2205,5);assert all(set(p[:,k])<=allow for k,allow in enumerate(({3,20,100},{73,80,90,100},{0,1,2},{90,100,115,130},{0,1})))
    return p,sh(b)
def split_profile(p):
    groups={}
    for row,r in enumerate(p):
        if r[1] not in (73,100) or r[4]!=0:continue
        k=tuple(map(int,r[[0,2,3]]));y=int(r[1]==73)
        groups.setdefault(k,{0:[],1:[]})[y].append(row)
    valid=[k for k,v in groups.items() if min(map(len,v.values()))>=4]
    valid.sort(key=lambda k:sh(('S107-B:'+':'.join(map(str,k))).encode()))
    G=len(valid);ntr=int(.5*G);nca=int(.2*G)
    assert ntr>=6 and nca>=3 and G-ntr-nca>=6,('insufficient groups',G,ntr,nca)
    out={}
    for i,k in enumerate(valid):
        s='TRAIN' if i<ntr else ('CAL' if i<ntr+nca else 'HELD')
        rows=[]
        for y in (0,1):
            ids=groups[k][y]
            for frac in (.25,.75):rows.append((ids[int((len(ids)-1)*frac)],y))
        out[k]=(s,rows)
    return out
def read_sensor(z,name,selected):
    h=hashlib.sha256(); result={};n=0
    with z.open(member(z,name)) as f:
        for i,line in enumerate(f):
            n+=1;h.update(line)
            v=np.fromstring(line,sep=' ',dtype=float)
            assert v.shape==(6000,) and np.isfinite(v).all(),(name,i,v.shape)
            if i in selected:result[i]=v
    assert n==2205 and set(result)==selected
    return result,h.hexdigest()
def rho(x,y):
    if min(np.std(x),np.std(y))<=0:return None
    return float(np.corrcoef(x,y)[0,1])
def canon(z):return z[np.lexsort(z[:,::-1].T)]
def compact(q):
    v=q.get('value');return {'value':float(v) if isinstance(v,(float,int,np.floating,np.integer)) and math.isfinite(v) else None,'status':q.get('status')}
def geometry(z):
    z=canon(z)
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        f=core.s80_f3_cloud_detail(z,order='unordered',max_points=420,seed=0,theiler=0)
        g={'native.LevinaBickel':compact(core.levina_bickel_cloud_detail(z)), 'native.TwoNN':compact(core.two_nn_points_detail(z)), 'native.PCA95':compact(core.s46_pca95_cloud_detail(z)), 'f3.LevinaBickel':compact(f['LevinaBickel']), 'f3.TwoNN':compact(f['TwoNN'])}
    eig=np.linalg.eigvalsh(np.cov(z.T));g['cov_ratio']={'value':float(eig[0]/eig[-1]) if eig[-1]>0 else None,'status':'AVAILABLE_DESCRIPTIVE' if eig[-1]>0 else 'NON_ESTIMABLE'}
    for k,v in zip(('dist10','dist50','dist90'),np.quantile(pdist(z),[.1,.5,.9])):g[k]={'value':float(v),'status':'AVAILABLE_DESCRIPTIVE'}
    return g
def simple(z):
    z=canon(z);x,y=z.T;a={};b={}
    for i,v in enumerate((x,y)):
        a.update({f'role{i}.mean':float(v.mean()),f'role{i}.sd':float(v.std()),f'role{i}.range':float(np.ptp(v)),f'role{i}.iqr':float(np.quantile(v,.75)-np.quantile(v,.25))})
        for k,q in zip(('q10','q25','q50','q75','q90'),np.quantile(v,[.1,.25,.5,.75,.9])):a[f'role{i}.{k}']=float(q)
    a['corr']=rho(x,y);a['cov']=float(np.cov(x,y)[0,1])
    for k,v in [('x2_y',rho(x*x,y)),('x_y2',rho(x,y*y)),('x2_y2',rho(x*x,y*y)),('abs_xmean_y',rho(abs(x-x.mean()),y)),('x_abs_ymean',rho(x,abs(y-y.mean()))),('abs_both',rho(abs(x-x.mean()),abs(y-y.mean())))]:b[k]=v
    return a,b
def temporal(z):
    d={};x,y=z.T
    for i,v in enumerate((x,y)):
        for lag in (1,3,6):d[f'role{i}.lag{lag}']=rho(v[:-lag],v[lag:])
        d[f'role{i}.diff']=float(np.mean(abs(np.diff(v))))
        for j,num in enumerate(v):d[f'role{i}.raw{j}']=float(num)
    for l in (1,3,6):d[f'xy{l}']=rho(x[:-l],y[l:]);d[f'yx{l}']=rho(y[:-l],x[l:])
    return d
def hist(v):
    with warnings.catch_warnings():
        warnings.simplefilter('ignore');d=core.s57_qualified_battery(v,backend='f3',order='ordered_time',dt=.2,clock_provenance='UCI nominal 100 Hz per cycle resample_poly to 5 Hz')
    assert set(d['fields'])==set(REG)
    out={}
    for k,q in d['fields'].items():
        val=q['value']
        if isinstance(val,(int,float,np.number)) and not math.isfinite(float(val)):val=None
        if isinstance(val,np.generic):val=val.item()
        out[k]={'value':val,'status':q['status'],'family':REG[k]['h8_class']}
    return out
def calculate(z):
    d={}
    for w in W:
        zz=z[:w];a,b=simple(zz)
        g=geometry(zz)
        assert geometry(zz[::-1])==g and simple(zz[::-1])==(a,b)
        d[str(w)]={'linear':a,'nonlinear':b,'temporal':temporal(zz),'geometry':g,'hist':[hist(zz[:,j]) for j in (0,1)]}
    return d
def features(views,kind):
    d={}
    for w,q in views.items():
        sets=['linear']
        if kind in ('U_NONLINEAR','U_GEOMETRY','J_SIMPLE','J_FULL') or kind.startswith('J_C'):sets.append('nonlinear')
        if kind.startswith(('T_','J_')):sets.append('temporal')
        for s in sets:
            d.update({f'{w}|{s}|{k}':v for k,v in q[s].items() if v is not None})
        if kind in ('U_GEOMETRY','J_FULL'):
            for k,r in q['geometry'].items():
                d[f'flag|{w}|g|{k}|{r["status"]}']=1
                if r['value'] is not None and str(r['status']).startswith('AVAILABLE'):d[f'{w}|g|{k}']=r['value']
        if kind in ('T_29','J_FULL') or kind.startswith('J_C'):
            for i,h in enumerate(q['hist']):
                for k,r in h.items():
                    if kind.startswith('J_C') and r['family']!=kind[2:]:continue
                    key=f'{w}|hist|{i}|{k}';d[f'flag|{key}|{r["status"]}']=1;x=r['value']
                    if str(r['status']).startswith('AVAILABLE'):
                        if isinstance(x,(int,float)):d[key]=x
                        elif isinstance(x,str):d[f'flag|{key}|category|{x}']=1
    return d
def matrix(rows,names,flags):
    a=np.full((len(rows),len(names)),np.nan);a[:,flags]=0;idx={x:i for i,x in enumerate(names)}
    for i,r in enumerate(rows):
        for k,v in r.items():
            if k in idx:a[i,idx[k]]=v
    return a
def vec(rows,cal=None):
    if cal is None:
        names=sorted(set().union(*(r.keys() for r in rows)));flags=np.array([n.startswith('flag|') for n in names]);m=matrix(rows,names,flags)
        with warnings.catch_warnings():
            warnings.simplefilter('ignore');med=np.nanmedian(m,axis=0);q=np.nanpercentile(m,[25,75],axis=0);disp=q[1]-q[0];mag=np.maximum(1.,np.nanmax(abs(m),axis=0))
        use=flags|((np.isfinite(m).sum(axis=0)>=.8*len(rows))&(disp>np.maximum(32*np.spacing(mag),1e-12*mag)))
        med[flags]=0;disp[flags]=1;cal={'names':[n for n,u in zip(names,use) if u],'med':med[use].tolist(),'disp':disp[use].tolist()}
    names=cal['names'];flags=np.array([x.startswith('flag|') for x in names]);m=matrix(rows,names,flags);med=np.array(cal['med']);m=np.where(np.isfinite(m),m,med)
    return np.clip((m-med)/np.array(cal['disp']),-12,12),cal
def models(rows):
    tr=[r for r in rows if r['split']=='TRAIN']; y=[r['y'] for r in tr];out={};seal={}
    for name in P['predictors']:
        X,cal=vec([features(r['views'],name) for r in tr]);seal[name]={'calibration':sh(json.dumps(cal,sort_keys=True).encode())}
        for m,fit in [('LR',LogisticRegression(C=.1,solver='liblinear',random_state=107,max_iter=1000)),('ET',ExtraTreesClassifier(n_estimators=128,min_samples_leaf=2,max_features='sqrt',random_state=107,n_jobs=1))]:
            fit.fit(X,y);out[name,m]=(fit,cal);seal[name][m]=sh(fit.predict_proba(X).tobytes())
    return out,seal
def score(rows,fits):
    y=np.array([r['y'] for r in rows]);g=np.array([r['group'] for r in rows]);z={}
    for (n,m),(f,cal) in fits.items():
        p=f.predict_proba(vec([features(r['views'],n) for r in rows],cal)[0])[:,1]
        e=(p-y)**2;by=[float(np.mean(e[g==k])) for k in np.unique(g)]
        z[n+'|'+m]={'brier':float(e.mean()),'accuracy':float(np.mean((p>=.5)==y)),'group_brier':by,'n':len(y),'groups':len(by),'dim':len(cal['names'])}
    return z
def run(source,out):
    assert sh((HERE/'protocol.json').read_bytes())==(HERE/'GEL_PROTOCOL.sha256').read_text().split()[0]
    with zipfile.ZipFile(source) as z:
        assert z.testzip() is None
        p,ph=readprofile(z);groups=split_profile(p)
        # Group selections sealed before sensor data and model fitting.
        seal=sh(json.dumps([(list(k),s,rows) for k,(s,rows) in groups.items()],sort_keys=True).encode())
        print('groups', {s:sum(v[0]==s for v in groups.values()) for s in ('TRAIN','CAL','HELD')},'split seal',seal,flush=True)
        selected={i for s,rr in groups.values() for i,y in rr}
        a,ah=read_sensor(z,'PS1.txt',selected);b,bh=read_sensor(z,'PS2.txt',selected)
    rows=[];fits=None;fs=None
    for phase in ('TRAIN','CAL','HELD'):
        for gi,(k,(s,rr)) in enumerate(groups.items()):
            if s!=phase:continue
            for i,y in rr:
                sig=np.column_stack([resample_poly(v,1,20,padtype='line') for v in (a[i],b[i])])
                assert sig.shape==(300,2) and np.isfinite(sig).all()
                rows.append({'group':gi,'split':s,'y':y,'views':calculate(sig)})
            print('computed',s,gi,flush=True)
        if phase=='TRAIN':
            fits,fs=models(rows)
            print('TRAIN model seals',sh(json.dumps(fs,sort_keys=True).encode()),flush=True)
    held=[r for r in rows if r['split']=='HELD'];cal=[r for r in rows if r['split']=='CAL'];scores=score(held,fits);cs=score(cal,fits)
    contrasts={}
    for key,base,new in [('geometry','U_NONLINEAR','U_GEOMETRY'),('29','T_RAW','T_29'),('joint','J_SIMPLE','J_FULL')]:
        st={}
        for m in ('LR','ET'):
            x=np.array(scores[base+'|'+m]['group_brier']);y=np.array(scores[new+'|'+m]['group_brier']);d=x-y;rng=np.random.default_rng(107);ci=np.quantile(d[rng.integers(0,len(d),(10000,len(d)))].mean(axis=1),[.005,.995])
            st[m]={'gain':float(d.mean()/x.mean()) if x.mean()>0 else None,'ci99_absolute':ci.tolist(),'pass':bool(x.mean()>0 and d.mean()/x.mean()>=.05 and ci[0]>0)}
        st['pass']=all(st[m]['pass'] for m in ('LR','ET'));contrasts[key]=st
    counts={};family={}
    for r in rows:
        for w,q in r['views'].items():
            for h in q['hist']:
                for k,x in h.items():
                    counts.setdefault(k,{});st=x['status'];counts[k][st]=counts[k].get(st,0)+1
                    family.setdefault(x['family'],{});f=family[x['family']];f[st]=f.get(st,0)+1
    # Phase perturbation only for direct geometry descriptors (nominal alignment not externally certified).
    stress={}
    for gi,(k,(s,rr)) in enumerate(groups.items()):
        if s!='HELD':continue
        for i,y in rr:
            z=np.column_stack([resample_poly(v,1,20,padtype='line') for v in (a[i],b[i])]);gg=geometry(z)
            for shft in (-1,1):
                z1=np.column_stack([z[:,0],np.roll(z[:,1],shft)]);g1=geometry(z1)
                for name,v in gg.items():
                    st=stress.setdefault(name,{'pairs':0,'same_status':0,'same_value':0,'both_numeric':0,'abs_changes':[]});st['pairs']+=1;st['same_status']+=int(v['status']==g1[name]['status']);st['same_value']+=int(v['value']==g1[name]['value'])
                    if v['value'] is not None and g1[name]['value'] is not None:st['both_numeric']+=1;st['abs_changes'].append(abs(v['value']-g1[name]['value']))
    for v in stress.values():
        d=v.pop('abs_changes');v['median_absolute_change']=float(np.median(d)) if d else None
    res={'source_hashes':{'zip':sh(Path(source).read_bytes()),'profile':ph,'PS1':ah,'PS2':bh},'split_seal':seal,'groups':{s:sum(v[0]==s for v in groups.values()) for s in ('TRAIN','CAL','HELD')},'rows':len(rows),'model_seals':fs,'held':scores,'cal':cs,'contrasts':contrasts,'field_status_counts':counts,'family_status_counts':family,'phase_stress':stress,'environment':{'numpy':np.__version__,'scipy':scipy.__version__,'sklearn':sklearn.__version__,'python':sys.version.split()[0]}}
    print('RESULT',dump(out,res),contrasts,flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--source',default=str(HERE/'source.zip'));ap.add_argument('--output',default=str(HERE/'results.json'));args=ap.parse_args();run(args.source,args.output)
