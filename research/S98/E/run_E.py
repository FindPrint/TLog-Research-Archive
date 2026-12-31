"""Pilot descriptif JADE vers OPAL; aucun test de significativité, aucune identification R."""
import csv, json, math, pathlib, sys, hashlib, zipfile, io
P=pathlib.Path(__file__).resolve().parent
def load():
    r=list(csv.DictReader((P/'JADE_OPAL_AGREGATS.csv').open()))
    assert len(r)==20
    for v in r:
        for k in ['Q_GeV','alpha','stat','exp','had','theo']:
            v[k]=float(v[k])
            assert v[k]>0
    return r
def get(r,source,m):
    a=sorted((v for v in r if v['source']==source and v['method']==m),key=lambda v:v['Q_GeV'],reverse=True)
    Q0=a[0]['Q_GeV'];u0=a[0]['alpha']
    return u0,[(v['Q_GeV'],math.log(Q0/v['Q_GeV']),v['alpha']) for v in a]
def slope(a,func):
    return sum(t*func(u) for _,t,u in a)/sum(t*t for _,t,u in a)
def score(a,u0,fun):
    preds=[(q,t,u,fun(t)) for q,t,u in a[1:]]
    if any(z is None or z<=0 or not math.isfinite(z) for _,_,_,z in preds): return {'status':'NON_ESTIMABLE'}
    ae=[abs(z-u) for _,_,u,z in preds]; le=[abs(math.log(z/u)) for _,_,u,z in preds]
    return {'status':'DESCRIPTIF','n_nonanchor':len(preds),'MAE':sum(ae)/len(ae),'MAE_log':sum(le)/len(le),'rows':[dict(Q_GeV=q,b=math.exp(t),observed=u,prediction=z) for q,t,u,z in preds]}
def getfun(model,u0,slopea,p):
    if model=='constant':return lambda t:u0
    if model=='power':return lambda t:u0*math.exp(p*t)
    av=max(0.,slopea) if model=='bernoulli_a_nonnegative' else slopea
    if av==0: return lambda t:u0
    return lambda t:1/(1/u0+av*t) if 1/u0+av*t>0 else None
def audit_s59(path):
    import numpy as np
    raw=path.read_bytes()
    h=hashlib.sha256(raw).hexdigest()
    assert h=='dde7145e3ac0107ddd4f89b86905aa658e75fc6c40394d0a290fc798e073ccdb'
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None
        b=z.read('S59_C_Ising_4D_Public.zip')
        manifest=z.read('MANIFEST_PUBLIC.sha256').decode().split()
        assert len(manifest)==2 and manifest[0]==hashlib.sha256(b).hexdigest()
        with zipfile.ZipFile(io.BytesIO(b)) as a:
            assert a.testzip() is None
            items=[x for x in a.namelist() if x.endswith('.npz')]
            assert len(items)==61
            count={}
            ds={}
            for x in items:
                with np.load(io.BytesIO(a.read(x)),allow_pickle=False) as arr:
                    k=tuple(sorted(arr.files)); count[str(k)]=count.get(str(k),0)+1
                    assert k==('E','M','sample0') and arr['sample0'].shape[0]==2
                    assert arr['M'].shape==arr['E'].shape and arr['M'].shape[0]==2
                    D=int(x.rsplit('/',1)[-1].split('_')[1]);ds[str(D)]=ds.get(str(D),0)+1
            return {'source_outer_sha256':h,'inner_sha256':manifest[0],'npz_groups':len(items),'keys_counts':count,'D_counts':ds,'n_initial_spinsnapshots_per_group':2,'flow_status':'NON_ESTIMABLE_NO_XI_TRAJECTORY'}
def run():
    rows=load();res={'status':'pilot_descriptif_hors_modele','D':'4 dimensions espace-temps, pas D géometrique estimée','reference4':'non identifiable, a positif non applicable','methods':{}}
    for m in ['NNLO','NNLO+NLLA']:
        u0,a=get(rows,'JADE',m)
        u1,b=get(rows,'OPAL',m)
        slopea=slope(a,lambda u:1/u-1/u0)
        p=slope(a,lambda u:math.log(u/u0))
        assert slopea<0 # witness, not inclusion criterion
        modelres={}
        for model in ['constant','power','bernoulli_a_nonnegative','signed_reciprocal']:
            modelres[model]={'DEV':score(a,u0,getfun(model,u0,slopea,p)),'TRANSFER':score(b,u1,getfun(model,u1,slopea,p))}
        assert modelres['constant']==modelres['bernoulli_a_nonnegative']
        res['methods'][m]={'DEV_u0':u0,'TRANSFER_u0':u1,'a_signed_DEV':slopea,'a_constrained_DEV':max(slopea,0),'p_DEV':p,'models':modelres,'T_R4_all_exact_zero':all((4-4)*t==0 for _,t,_ in a+b),'DEV_endpoint_log_ratio':math.log(a[-1][2]/u0),'TRANSFER_endpoint_log_ratio':math.log(b[-1][2]/u1)}
    if len(sys.argv)>1: res['historical_s59C']=audit_s59(pathlib.Path(sys.argv[1]))
    print(json.dumps(res,ensure_ascii=False,indent=2,sort_keys=True,allow_nan=False))
if __name__=='__main__':run()
