import os
for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS']:os.environ[k]='1'
import argparse, collections, hashlib, importlib.util, io, itertools, json, pathlib, sys, zipfile
import numpy as np
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
P=pathlib.Path(__file__).resolve().parent
PRO=json.loads((P/'protocol.json').read_text())
MODELS=PRO['models']
def sha(b):return hashlib.sha256(b).hexdigest()
def out(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,sort_keys=True,allow_nan=False,indent=2)+'\n')
def load_source():
    b=(P/'source.zip').read_bytes();assert sha(b)==PRO['source_zip_sha']
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        assert z.testzip() is None and z.namelist()==['yacht_hydrodynamics.data']
        b=z.read(z.namelist()[0])
    assert sha(b)==PRO['source_data_sha']
    lines=[l.split() for l in b.splitlines() if l.strip()]
    assert len(lines)==308 and all(len(l)==7 for l in lines)
    X=np.array([[float(t) for t in l[:6]] for l in lines])
    g=np.array([sha(('S85D-8519|'+','.join(map(str,r[:5]))).encode()) for r in X])
    gids=sorted(set(g));assert len(gids)==22
    for gg in gids:
        i=np.flatnonzero(g==gg); assert len(i)==14
        np.testing.assert_allclose(np.sort(X[i,5]),np.arange(5,19)*.025,atol=1e-12)
    return X,lines,g,gids[8:],gids[:8]
def get(ids,X,lines,g):
    ix=np.flatnonzero(np.isin(g,ids));assert len(ix)==14*len(ids)
    y=np.array([float(lines[i][6]) for i in ix]);assert np.isfinite(y).all()
    return X[ix],y,g[ix]
def feat(X,kind,p):
    b=X[:,5]/.125
    if kind=='linear':q=b-1
    elif kind=='log':q=np.log(b)
    elif kind=='power':q=(b**p-1)/p
    elif kind=='quadratic':q=b-1
    else:raise ValueError(kind)
    geo=X[:,:5];parts=[geo,q[:,None],geo*q[:,None]]
    if kind=='quadratic':parts.extend([q[:,None]**2,geo*q[:,None]**2])
    return np.column_stack(parts)
def fit(X,y,kind,p):
    v=feat(X,kind,p);s=StandardScaler().fit(v);r=Ridge(alpha=1.).fit(s.transform(v),y)
    return {'p':p,'mean':s.mean_.tolist(),'scale':s.scale_.tolist(),'coef':r.coef_.tolist(),'intercept':float(r.intercept_)}
def pred(X,kind,m):
    return ((feat(X,kind,m['p'])-m['mean'])/m['scale'])@m['coef']+m['intercept']
def qual(X,y,g,engine):
    path=pathlib.Path(engine)
    assert sha(path.read_bytes())==PRO['engine_sha']
    spec=importlib.util.spec_from_file_location('s85_frozen',path); e=importlib.util.module_from_spec(spec);sys.modules[spec.name]=e;spec.loader.exec_module(e)
    totals={}
    for backend in ('native','f3'):
        states=collections.Counter();nfields=0
        for gg in sorted(set(g)):
            mask=np.flatnonzero(g==gg);mask=mask[np.argsort(X[mask,5])]
            v=e.s57_qualified_battery(y[mask],backend=backend,order='undeclared')
            fields=v['fields']
            assert len(fields)==29
            for vv in fields.values():
                states[vv['status']]+=1
                nfields+=1
        totals[backend]={'fields':nfields,'status':dict(states)}
    return totals
def dev(X,y,g,engine):
    ps=[.5,1.5,2.,3.,4.,5.]
    cv={}
    for p in ps:
        scores=[]
        for gg in sorted(set(g)):
            keep=g!=gg;m=fit(X[keep],y[keep],'power',p)
            scores.append(float(np.mean(abs(pred(X[~keep],'power',m)-y[~keep]))))
        cv[str(p)]=float(np.mean(scores))
    p=min(ps,key=lambda p:(cv[str(p)],p))
    models={k:fit(X,y,k,p if k=='power' else 1.) for k in MODELS}
    return models,{'groups':len(set(g)),'rows':len(y),'power_cv':cv,'p_selected':p,'train_mae':{k:float(np.mean(abs(pred(X,k,models[k])-y))) for k in MODELS},'qualification':qual(X,y,g,engine)}
def held(X,y,g,models,engine):
    ids=sorted(set(g)); allscores={}; group_scores={}
    for kind in MODELS:
        yp=pred(X,kind,models[kind]); scores=collections.defaultdict(list)
        for gg in ids:
            i=np.flatnonzero(g==gg);i=i[np.argsort(X[i,5])]
            err=yp[i]-y[i]; offset=float(np.mean(err[:4]))
            for name,j in [('full',slice(None)),('low',slice(0,4)),('middle',slice(4,9)),('high',slice(9,14))]:
                scores[name].append(float(np.mean(abs(err[j]))))
            scores['assisted'].append(float(np.mean(abs(err[4:]-offset))))
        group_scores[kind]=dict(scores);allscores[kind]={k:float(np.mean(v)) for k,v in scores.items()}
    rng=np.random.default_rng(8517);inds=rng.integers(0,len(ids),size=(20000,len(ids)))
    duels={}
    for kind in MODELS[1:]:
        d=np.asarray(group_scores['linear']['full'])-group_scores[kind]['full']
        ci=np.quantile(d[inds].mean(axis=1),[.025,.975]).tolist()
        flips=np.array(list(itertools.product([-1,1],repeat=len(d))))
        p=float(np.mean(abs((flips*d).mean(axis=1))>=abs(d.mean())-1e-12))
        rel=float(d.mean()/allscores['linear']['full'])
        duels[kind]={'absolute_gain':float(d.mean()),'relative_gain':rel,'CI95':ci,'sign_flip_p':p,'adjusted_p':min(1,3*p),'groups_improved':int(np.sum(d>0)),'pass':bool(rel>=.05 and ci[0]>0 and 3*p<=.05)}
    return {'groups':len(ids),'rows':len(y),'mae':allscores,'paired_group_mae':group_scores,'duels':duels,'qualification':qual(X,y,g,engine),'physical_D':'NON_ESTIMABLE','TLog_regimes':'NOT_QUALIFIED'}
def main():
    a=argparse.ArgumentParser();a.add_argument('phase',choices=['dev','held']);a.add_argument('--out',type=pathlib.Path);a.add_argument('--engine',default=str(P.parent/'shared/TLog_V3_3_0_Universel_Candidate.py')); a.add_argument('--frozen',type=pathlib.Path,default=P/'dev/models.json');a=a.parse_args()
    X,lines,g,dev_ids,held_ids=load_source();o=a.out or P/a.phase
    if a.phase=='dev':
        xx,yy,gg=get(dev_ids,X,lines,g);models,result=dev(xx,yy,gg,a.engine);out(o/'models.json',models);out(o/'results.json',result)
        out(o/'split.json',{'dev':dev_ids,'held':held_ids})
    else:
        m=json.loads(a.frozen.read_text());xx,yy,gg=get(held_ids,X,lines,g);out(o/'results.json',held(xx,yy,gg,m,a.engine))
if __name__=='__main__':main()
