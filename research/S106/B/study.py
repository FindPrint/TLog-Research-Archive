"""S106-B independent synthetic three-view, same observation budget."""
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
VN=tuple(P['predictors'])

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
    rng=np.random.default_rng(seed(s,i)); mech='NOVEL' if s=='NOVEL' else ('GRAPH' if i%2==0 else 'LAG')
    a=float(rng.uniform(.1,.55)); gain=float(rng.uniform(.65,1.35));noise=float(rng.uniform(.04,.12)); x=ar(rng,W[-1],a)
    if mech=='LAG':
        # Circular shift within window: avoid artificial padding asymmetry.
        y=np.concatenate([gain*np.roll(x[j:j+48],3)+rng.normal(0,noise,48) for j in range(0,144,48)])
        pos=np.column_stack((x,y)); neg=np.concatenate([pos[j:j+48][::-1] for j in range(0,144,48)])
        xn=ar(rng,144,a);yn=np.concatenate([gain*np.roll(xn[j:j+48],3)+rng.normal(0,noise,48) for j in range(0,144,48)])
        null=np.column_stack((x,yn))
    else:
        y=gain*(np.abs(x) if mech=='GRAPH' else np.sin(2.7*x))+rng.normal(0,noise,144)
        shuffled=lambda : np.concatenate([rng.permutation(y[j:j+48]) for j in range(0,144,48)])
        pos=np.column_stack((x,y));neg=np.column_stack((x,shuffled()));null=np.column_stack((x,shuffled()))
    return mech,{'0':neg,'1':pos,'null':null}, {'a':a,'gain':gain,'noise':noise}

def canon(z):return z[np.lexsort(z[:,::-1].T)]
def rho(x,y):return float(np.corrcoef(x,y)[0,1]) if min(np.std(x),np.std(y))>0 else None

def u_features(z):
    z=canon(z); x,y=z.T; a={};b={}
    for j,v in enumerate((x,y)):
        a.update({f'role{j}.mean':float(v.mean()),f'role{j}.sd':float(v.std()),f'role{j}.C1_range':float(np.ptp(v)),f'role{j}.C1_iqr':float(np.percentile(v,75)-np.percentile(v,25)),f'role{j}.q10':float(np.quantile(v,.1)),f'role{j}.q90':float(np.quantile(v,.9))})
    a['joint.corr']=rho(x,y);b['joint.corr_abs_x_y']=rho(np.abs(x),y);b['joint.corr_x2_y']=rho(x*x,y);b['joint.corr_sin_x_y']=rho(np.sin(x),y);b['joint.corr_sin3_x_y']=rho(np.sin(3*x),y);b['joint.corr_x_y2']=rho(x,y*y)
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
        for lag in (1,3,6):d[f'role{j}.C4_lag{lag}']=rho(v[:-lag],v[lag:])
        d[f'role{j}.mean_abs_diff']=float(np.mean(abs(np.diff(v))))
    for lag in (1,3,6):
        a=rho(x[:-lag],y[lag:]);b=rho(y[:-lag],x[lag:]);d[f'joint.xy_lag{lag}']=a;d[f'joint.yx_lag{lag}']=b;d[f'joint.signed_lag{lag}']=None if a is None or b is None else a-b
    return d

def battery(z):
    with warnings.catch_warnings():
        warnings.simplefilter('ignore'); obs=core.s57_qualified_battery(z,backend='f3',order='ordered_time',dt=1,clock_provenance='S106-B unit synthetic clock')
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

def feats(g,arm,v):
    d={}; hist_on=v in ('T_29','T_SIGNED','J_FULL') or v.startswith('J_C'); signed=v=='T_SIGNED';u_non=v in ('U_NONLINEAR','U_GEOMETRY','J_SIMPLE','J_FULL') or v.startswith('J_C');geo=v in ('U_GEOMETRY','J_FULL') or v.startswith('J_C');temp=v.startswith(('T_','J_'))
    def add(key,val):
        if val is not None:d['num|'+key]=float(val)
    for w in W:
        q=g['views'][arm][str(w)];
        for rep in ['linear']+(['nonlinear'] if u_non else [])+(['temporal'] if temp else []):
            for k,x in q[rep].items():add(f'{w}|{rep}|{k}',x)
        if geo:
            for k,o in q['geometry'].items():
                d[f'flag|{w}|geometry|{k}|{o["status"]}']=1;add(f'{w}|geometry|{k}',value(o))
        if hist_on:
            for j in ('0','1'):
                for k,o in q['historical'][j].items():
                    if v.startswith('J_C') and o['family']!=v[-2:]:continue
                    key=f'{w}|hist|{j}|{k}';d[f'flag|{key}|{o["status"]}']=1
                    add(key,value(o))
                    if o['status']=='AVAILABLE_CATEGORY':d[f'flag|{key}|cat|{o["value"]}']=1
    if signed:
        for a,b in zip(W[:-1],W[1:]):
            z1=g['views'][arm][str(a)]['historical'];z2=g['views'][arm][str(b)]['historical'];delta={}
            for j,k in itertools.product(('0','1'),FIELDS):
                x,y=value(z1[j][k]),value(z2[j][k]);key=f'{a}:{b}|delta|{j}|{k}'
                if x is not None and y is not None and math.isfinite(y-x):
                    delta[j,k]=y-x;add(key,y-x);d[f'flag|{key}|sign|{int(np.sign(y-x))}']=1
                if z1[j][k]['status']!=z2[j][k]['status']:d[f'flag|{key}|status|{z1[j][k]["status"]}->{z2[j][k]["status"]}']=1
            # Retain ordered orientation separately, not compare magnitudes across unlike units.
            for (j,k),(l,m) in itertools.combinations(delta,2):
                if REG[k]['h8_class']!=REG[m]['h8_class'] and delta[j,k]*delta[l,m]<0:d[f'flag|{a}:{b}|opposite|{j}|{k}|{l}|{m}|{int(np.sign(delta[j,k]))}']=1
    return d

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
    fits={};scales={};seal={}
    for v in VN:
        rows=[feats(g,a,v) for g in dev for a in ('0','1')];x,cal=vector(rows);y=np.tile([0,1],len(dev));scales[v]=cal
        for key,model in [('LR',LogisticRegression(C=.1,solver='liblinear',random_state=106,max_iter=1000)),('ET',ExtraTreesClassifier(n_estimators=96,min_samples_leaf=2,max_features='sqrt',random_state=106,n_jobs=1))]:
            model.fit(x,y);fits[v,key]=model
            # Seal training predictions plus complete parameters, no pickle distribution.
            import pickle
            seal[v+'|'+key]=hashlib.sha256(pickle.dumps(model,protocol=4)).hexdigest()
    return fits,scales,seal

def cp(k,n):return [float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k!=n else 1.]
def evaluate(groups,fits,scales):
    out={}
    for v in VN:
        x,_=vector([feats(g,a,v) for g in groups for a in ('0','1')],scales[v]);y=np.tile([0,1],len(groups))
        for key in ('LR','ET'):
            p=fits[v,key].predict_proba(x)[:,1];per=((p-y)**2).reshape(-1,2).mean(axis=1);q={'Brier':float(per.mean()),'accuracy':float(np.mean((p>=.5)==y)),'predictions':p.tolist(),'per_world_brier':per.tolist(),'by_mechanism':{}}
            for mech in sorted({g['mechanism'] for g in groups}):
                keep=np.array([g['mechanism']==mech for g in groups]);q['by_mechanism'][mech]={'Brier':float(per[keep].mean()),'accuracy':float(np.mean(((p>=.5)==y).reshape(-1,2)[keep]))}
            out[v+'|'+key]=q
    return out

def gains(held,res,baseline,better,mech=None,offset=0):
    keep=np.array([mech is None or g['mechanism']==mech for g in held]);rng=np.random.default_rng(P['master_seed']+offset);idx=rng.integers(0,int(keep.sum()),size=(10000,int(keep.sum())));out={}
    for key in ('LR','ET'):
        a=np.array(res[baseline+'|'+key]['per_world_brier'])[keep];b=np.array(res[better+'|'+key]['per_world_brier'])[keep];delta=a-b;ci=np.quantile(delta[idx].mean(1),[.005,.995]);rel=float(delta.mean()/a.mean()) if a.mean()>0 else None
        out[key]={'baseline':float(a.mean()),'candidate':float(b.mean()),'gain':float(delta.mean()),'relative_gain':rel,'CI99':ci.tolist(),'pass':bool(rel is not None and rel>=.05 and ci[0]>0)}
    return out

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
    for mech in ('GRAPH','LAG'):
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
    return {'all':summar(records),'strata':{m:summar([o for o in records if o['mechanism']==m]) for m in ('GRAPH','LAG')},'records':records,'NOVEL':'NO_MATCHED_NULL_CALIBRATION'}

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
    dev=worlds('DEV',args.workers);cal=worlds('CAL',args.workers);fits,scales,seal=training(dev);nc=nullcal(dev,cal)
    bundle={'core':P['core_sha256'],'model_sha':seal,'scale_sha':hashlib.sha256(json.dumps(scales,sort_keys=True,separators=(',',':')).encode()).hexdigest(),'null_sha':hashlib.sha256(json.dumps(nc,sort_keys=True,separators=(',',':')).encode()).hexdigest()}
    sf=HERE/'preheld_seal.json';cf=HERE/'calibration.json'
    if sf.exists():assert load(sf)==bundle and load(cf)=={'model_scales':scales,'null':nc}
    else:
        assert not (HERE/'worlds'/'HELD').exists() and not (HERE/'worlds'/'NOVEL').exists();dump(sf,bundle);dump(cf,{'model_scales':scales,'null':nc})
    print('DEV/CAL frozen and verified',flush=True);held=worlds('HELD',args.workers);novel=worlds('NOVEL',args.workers)
    r=evaluate(held,fits,scales);n=evaluate(novel,fits,scales);c=nulleval(held,nc);a=atlas(dev+cal+held+novel)
    comparisons={}
    for i,(key,base,better,mech) in enumerate([('graph_U_geometry','U_NONLINEAR','U_GEOMETRY','GRAPH'),('lag_chronology','U_GEOMETRY','T_SIMPLE','LAG'),('joint_increment','T_29','J_FULL',None),('signed_increment','T_29','T_SIGNED',None),('graph_nonlinear','U_LINEAR','U_NONLINEAR','GRAPH'),('joint_simple','T_SIMPLE','J_SIMPLE',None),('historical_increment','T_SIMPLE','T_29',None)]+[(f'family_{f}','J_SIMPLE','J_'+f,None) for f in FAM]): comparisons[key]=gains(held,r,base,better,mech,10+i)
    gates={k:all(t['pass'] for t in comparisons[k].values()) for k in ('graph_U_geometry','lag_chronology','joint_increment','signed_increment')}
    c0=c['all'];gates.update(C7_FPR=c0['FPR']<=.05 and c0['FPR_CP95'][1]<=.12,C7_power=c0['power']>=.5 and c0['power_CP95'][0]>=.35,C8=a['historical_numeric_held']['coverage']>=.8)
    # Attribute the exact companion-row misalignment to the observational label, not physics.
    grp=np.array([g['mechanism']=='GRAPH' for g in held]);stress={k:float(np.mean((np.asarray(v['predictions']).reshape(-1,2)[grp,0]-1)**2)) for k,v in r.items()}
    output={'groups':P['groups'],'requested_batteries':sum(P['groups'].values())*len(ARMS)*len(W)*2,'requested_fields':sum(P['groups'].values())*len(ARMS)*len(W)*2*29,'registry':{k:REG[k]['h8_class'] for k in FIELDS},'held_models':r,'novel_models':n,'comparisons':comparisons,'C7':c,'C8':{**a,'held_LAG_exact_unordered_aliases':sum(g['mechanism']=='LAG' for g in held),'held_GRAPH_exact_marginal_aliases':sum(g['mechanism']=='GRAPH' for g in held),'hidden_graph_row_misalignment_loss':stress,'unknown_alignment_status':'PHYSICAL_INTERPRETATION_NOT_ESTABLISHED'},'gates':gates,'environment':{'python':sys.version,'numpy':np.__version__,'scipy':scipy.__version__,'sklearn':sklearn.__version__,'core_sha256':P['core_sha256']}}
    path=HERE/('results_replay.json' if args.replay else 'results.json');dump(path,output)
    print('gates',gates,flush=True)
if __name__=='__main__':main()
