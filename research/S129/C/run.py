"""S129-C frozen synthetic protocol; standalone with supplied frozen V3.6.4."""
import argparse, hashlib, importlib.util, itertools, json, math, sys
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier

CORE_SHA='d78ab009da529acaa4314c6780284ee75a9424d6ebd9e9b67fb5fefc3f39a83d'
P=2147483629
MECH=('ROT','EXP','IID')
CLASSES=['C2','C3','C5','C6']
VIEWS=['FIRST','MIX_LO','MIX_HI','MIX_HI_DECIM','MIX_HI_PERM','MIX_HI_SHORT']
FAMILIES=[tuple(c) for r in range(1,5) for c in itertools.combinations(CLASSES,r)]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(p):
    assert sha(p)==CORE_SHA
    sp=importlib.util.spec_from_file_location('tlog_s129c',p)
    m=importlib.util.module_from_spec(sp);sys.modules[sp.name]=m;sp.loader.exec_module(m)
    return m
def dump(p,obj):
    Path(p).write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n')
def finite(x):
    return isinstance(x,(int,float,np.integer,np.floating)) and math.isfinite(float(x))
def sign(a,b):
    if isinstance(a,str) or isinstance(b,str):
        return 'CATEGORY_SAME' if a==b else ('CATEGORY_CHANGED' if isinstance(a,str) and isinstance(b,str) else 'UNAVAILABLE')
    if not finite(a) or not finite(b): return 'UNAVAILABLE'
    delta=b-a;tol=32*math.ulp(max(abs(a),abs(b)))
    return 'UP' if delta>tol else ('DOWN' if delta< -tol else 'UNRESOLVED')
def split(g):return 'DEV' if g<12 else ('CAL' if g<20 else ('HELD_KNOWN' if g<26 else 'HELD_NEW'))
def generate(g):
    rng=np.random.default_rng(12913000+g)
    lo,hi=((1,5) if g%2==0 else (3,7)) if g>=26 else ((2,6) if g%2==0 else (4,8))
    init=rng.integers(0,P,size=8,dtype=np.int64)
    inc=rng.integers(P//20,P//4,size=8,dtype=np.int64)
    t=np.arange(256,dtype=np.int64)
    rot=(init+t[:,None]*inc)%P
    exp=np.empty((256,8),dtype=np.int64);exp[0]=init
    for i in range(1,len(exp)):exp[i]=(2*exp[i-1])%P
    iid=rng.integers(0,P,size=(256,8),dtype=np.int64);iid[0]=init
    snap=rng.integers(0,P,size=(128,8),dtype=np.int64)
    perm={k:rng.permutation(128) for k in MECH}
    return lo,hi,(rot,exp,iid),snap,perm
def coords(a,d):
    ang=2*np.pi*a[:,:d]/P
    return np.column_stack((np.cos(ang),np.sin(ang)))
def fluxes(a,lo,hi,perm):
    c=np.cos(2*np.pi*a/P);mixlo=c[:,:lo].sum(axis=1)/np.sqrt(lo);mixhi=c[:,:hi].sum(axis=1)/np.sqrt(hi)
    return [c[:128,0],mixlo[:128],mixhi[:128],mixhi[::2],mixhi[:128][perm],mixhi[:64]]
def base(x):
    ac=lambda a,l:float(np.corrcoef(a[:-l],a[l:])[0,1])
    ps=np.abs(np.fft.rfft(x-x.mean()))**2;ps=ps[1:];ps=ps/ps.sum();pp=ps[ps>0]
    vals=[*[ac(x,j) for j in (1,2,4,8)],*np.quantile(x,[.1,.25,.5,.75,.9]).tolist(),float(x.var()),float(np.median(abs(np.diff(x)))),float(np.ptp(x)),float(x.mean()),float(-np.sum(pp*np.log(pp))/np.log(len(ps))),ac(x*x,1)]
    return vals
def angular(a):
    # Residues on modular phase, declared mechanism comparator (privileged).
    def err(v):return float(np.max(np.minimum(v%P,(-v)%P))/P)
    tr=err(np.diff(a,axis=0)-np.diff(a,axis=0)[0])
    ex=err(a[1:]-2*a[:-1])
    return {'translation_error':tr,'doubling_error':ex,'pred':'ROT' if tr<1e-10 else ('EXP' if ex<1e-10 else 'IID')}
def compact(m,x,view):
    b=m.s57_qualified_battery(x,backend='f3',m_embed=6,tau_override=1,order='unordered' if view=='MIX_HI_PERM' else 'ordered_time',dt=None if view=='MIX_HI_PERM' else (2 if view=='MIX_HI_DECIM' else 1),clock_provenance=None if view=='MIX_HI_PERM' else 'synthetic map iteration (not physical clock)')
    assert b['registry_count']==29 and b['physical_qualification']=='NOT_ESTABLISHED'
    return m.clean_json({k:{j:v.get(j) for j in ('value','status','kind','unit','quantity_type','known_support','embedding_dimension_check','support_qualification','temporal_qualification')} for k,v in b['fields'].items()})
def measure(m):
    rows=[];geo=[];alias_count=0
    assert all(pow(2,j,P)!=1 for j in range(1,257))
    assert all(P%d for d in range(2,math.isqrt(P)+1))
    for g in range(32):
        lo,hi,data,snap,perms=generate(g)
        assert len(np.unique(data[1],axis=0))==256
        for d in (lo,hi):
            c=coords(snap,d)
            rank=int(np.linalg.matrix_rank(c-c.mean(axis=0)))
            geo.append(dict(group=g,split=split(g),D=d,ambient=2*d,n=len(c),rank=rank,rank_div2=rank/2,TwoNN=m.clean_json(m.f3_twonn_dimension(c,0)),LevinaBickel=m.clean_json(m.f3_levina_bickel_mle(c,k=10,theiler=0))))
        for mech,a in zip(MECH,data):
            fs=fluxes(a,lo,hi,perms[mech]);rec={}
            same=np.array_equal(np.cos(2*np.pi*a[:,:lo]/P)[:,0],np.cos(2*np.pi*a[:,:hi]/P)[:,0])
            assert same;alias_count+=int(same)
            assert np.array_equal(np.sort(fs[2]),np.sort(fs[4]))
            assert np.array_equal(fs[2][:64],fs[5])
            for view,x in zip(VIEWS,fs):
                rec[view]=dict(sha=hashlib.sha256(x.tobytes()).hexdigest(),n=len(x),base=base(x),fields=compact(m,x,view))
            rows.append(dict(group=g,split=split(g),lo=lo,hi=hi,mech=mech,views=rec,angular=angular(a[:128,:hi])))
        print('group',g,flush=True)
    return rows,geo,alias_count
def pair_rows(rows,names):
    pairs=[]
    def pair(row,a,b,label,other=None):
        other=row if other is None else other
        vals={}
        for k in names:
            x=row['views'][a]['fields'][k]['value'];y=other['views'][b]['fields'][k]['value']
            vals[k]=dict(a=x,b=y,sign=sign(x,y))
        pairs.append(dict(group=row['group'],split=row['split'],mech=row['mech'],contrast=label,fields=vals))
    for row in rows:
        for view,label in [('MIX_LO','D'),('FIRST','PROJECTION'),('MIX_HI_DECIM','CADENCE'),('MIX_HI_PERM','PERM'),('MIX_HI_SHORT','N')]:
            if label in ('D','PROJECTION'):pair(row,view,'MIX_HI',label)
            else:pair(row,'MIX_HI',view,label)
    for g in range(32):
        r=[q for q in rows if q['group']==g];pair(r[0],'MIX_HI','MIX_HI','EXP_V_ROT',r[1]);pair(r[0],'MIX_HI','MIX_HI','IID_V_ROT',r[2])
    return pairs
def model_data(rows,names,selected,kind):
    # A vector of individual fields, not a class mean. Missing mask handled before fitting.
    v=[]
    for r in rows:
        a=r['views']['MIX_HI'];b=r['views']['FIRST']
        x=list(a['base'])
        if kind in ('BASE_FIRST','SIGN'):x+=b['base']
        for k in selected:
            x.append(a['fields'][k]['value'])
            if kind=='SIGN':
                x.append(b['fields'][k]['value'])
                x.append(sign(b['fields'][k]['value'],a['fields'][k]['value']))
        v.append(x)
    return v
def encode(x,dev):
    columns=[]
    for j in range(len(x[0])):
        a=[r[j] for r in x];train=[a[i] for i in dev];num=[float(v) for v in train if finite(v)]
        if any(isinstance(v,str) for v in train):
            cats=sorted({v for v in train if isinstance(v,str)})
            for c in cats:columns.append(np.array([v==c for v in a],float))
            columns.append(np.array([v not in cats for v in a],float))
        else:
            columns.append(np.array([not finite(v) for v in a],float))
            if num:
                med=float(np.median(num));iqr=float(np.quantile(num,.75)-np.quantile(num,.25))
                if iqr>32*math.ulp(max(abs(med),max(map(abs,num)))):
                    columns.append(np.array([(float(v)-med)/iqr if finite(v) else 0. for v in a]))
    return np.column_stack(columns)
def predictions(rows,names,fam):
    configs={'BASE':([], 'BASE'),'BASE_FIRST':([], 'BASE_FIRST'),'ALL29':(names,'BASE'),'SIGN':(names,'SIGN')}
    configs.update({'ONE_'+k:([k],'BASE') for k in names})
    configs.update({'FAM_'+'_'.join(c):([k for k in names if fam[k] in c],'BASE') for c in FAMILIES})
    dev=[i for i,r in enumerate(rows) if r['split']=='DEV'];held=[i for i,r in enumerate(rows) if r['split'].startswith('HELD')]
    y=np.array([MECH.index(r['mech']) for r in rows]);out={}
    for key,(chosen,kind) in configs.items():
        x=encode(model_data(rows,names,chosen,kind),dev)
        for mod in ['LR','ET']:
            mdl=LogisticRegression(C=1,max_iter=3000,random_state=12903) if mod=='LR' else ExtraTreesClassifier(n_estimators=200,min_samples_leaf=2,random_state=12903,n_jobs=1)
            mdl.fit(x[dev],y[dev]);p=mdl.predict_proba(x)
            br=((p-np.eye(3)[y])**2).mean(axis=1)
            scores={}
            for s in ('DEV','CAL','HELD_KNOWN','HELD_NEW','HELD'):
                ids=[i for i,r in enumerate(rows) if (r['split']==s or s=='HELD' and i in held)]
                scores[s]=dict(Brier=float(br[ids].mean()),accuracy=float((p[ids].argmax(axis=1)==y[ids]).mean()),n=len(ids))
            out[mod+'_'+key]=dict(columns=x.shape[1],scores=scores,p=p.tolist(),loss=br.tolist())
    rng=np.random.default_rng(12913999);boots=rng.integers(0,12,size=(4000,12));contrasts={}
    for mod in ('LR','ET'):
        keys=[k for k in out if k.startswith(mod+'_FAM_')];sel=min(keys,key=lambda k:(out[k]['scores']['CAL']['Brier'],k))
        for key in [mod+'_ALL29',sel,mod+'_SIGN']:
            ref=mod+('_BASE_FIRST' if key.endswith('_SIGN') else '_BASE')
            gains=np.array(out[ref]['loss'])-np.array(out[key]['loss'])
            gr=np.array([np.mean([gains[i] for i in held if rows[i]['group']==g]) for g in range(20,32)])
            q=np.quantile(gr[boots].mean(axis=1),[.025,.975])
            contrasts[key]=dict(ref=ref,selected_on_CAL=key==sel,gain=float(gr.mean()),CI95=q.tolist(),per_group=gr.tolist())
    return out,contrasts
def summary(rows,geo,pairs,names,models,contrasts,alias_count):
    out={}
    for label in sorted(set(p['contrast'] for p in pairs)):
        out[label]={}
        for s in ('DEV','CAL','HELD_KNOWN','HELD_NEW'):
            out[label][s]={}
            for mech in MECH:
                ps=[p for p in pairs if p['contrast']==label and p['split']==s and p['mech']==mech]
                if not ps:continue
                out[label][s][mech]={k:{z:sum(p['fields'][k]['sign']==z for p in ps) for z in ('UP','DOWN','UNRESOLVED','UNAVAILABLE','CATEGORY_SAME','CATEGORY_CHANGED')} for k in names}
    nuls={}
    cal=[p for p in pairs if p['contrast']=='PERM' and p['split']=='CAL' and p['mech']=='IID']
    for k in names:
        t=[p['fields'][k] for p in cal];num=[abs(v['b']-v['a']) for v in t if finite(v['a']) and finite(v['b'])]
        cat=[(v['a'],v['b']) for v in t if isinstance(v['a'],str) and isinstance(v['b'],str)]
        limit=max(num) if num else None
        nuls[k]=dict(ncal_num=len(num),ncal_cat=len(cat),limit=limit,category_transitions=sorted(set(cat)),held={})
        for s in ('HELD_KNOWN','HELD_NEW'):
            for mech in MECH:
                tt=[p['fields'][k] for p in pairs if p['contrast']=='PERM' and p['split']==s and p['mech']==mech]
                v=[abs(u['b']-u['a']) for u in tt if finite(u['a']) and finite(u['b'])];c=[(u['a'],u['b']) for u in tt if isinstance(u['a'],str) and isinstance(u['b'],str)]
                nuls[k]['held'][s+'_'+mech]=dict(n_num=len(v),n_cat=len(c),unavailable=len(tt)-len(v)-len(c),exceed=sum(z>limit for z in v) if limit is not None else None,cat_exceed=sum(z not in cat for z in c) if cat else None)
    g4={k:sum(finite(geo[2*g+1][k]) and finite(geo[2*g][k]) and geo[2*g+1][k]>geo[2*g][k] for g in range(32)) for k in ('TwoNN','LevinaBickel')}
    g5={k:(z['CI95'][0]>0) for k,z in contrasts.items() if not k.endswith('_SIGN')}
    g6={k:(v['held']['HELD_KNOWN_IID']['n_num']-v['held']['HELD_KNOWN_IID']['exceed']>=5) for k,v in nuls.items() if v['ncal_num']==8 and v['held']['HELD_KNOWN_IID']['exceed'] is not None}
    return dict(contrasts=out,nulls=nuls,gates={'G1_first_alias_pairs':alias_count,'G2_rank_correct':sum(r['rank_div2']==r['D'] for r in geo),'G3_angular_correct':sum(r['angular']['pred']==r['mech'] for r in rows),'G4_ordered':g4,'G5_positive_CI':g5,'G6_qualified':sum(g6.values()),'G6_total':len(g6)},models={k:v['scores'] for k,v in models.items()},bootstrap=contrasts)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--core',required=True);ap.add_argument('--out',required=True,type=Path);a=ap.parse_args()
    a.out.mkdir(parents=True,exist_ok=True);m=load(a.core)
    names=list(m.V25_BATTERY_NAMES)
    fam={k:m._OBS_SUPPORT_REGISTRY[k]['class'] for k in names}
    # Historical C1/C2/C3/C4 renamed dynamic families explicitly and without changing registry.
    # Old grouping C1 rugosity, C2 transition, C3 complexity, C4 spectral/chaos.
    assert set(fam.values())=={'C1','C2','C3','C4'}
    fam={k:{'C1':'C2','C2':'C3','C3':'C5','C4':'C6'}[v] for k,v in fam.items()}
    rows,geo,alias_count=measure(m);pairs=pair_rows(rows,names);models,contrasts=predictions(rows,names,fam);summ=summary(rows,geo,pairs,names,models,contrasts,alias_count)
    for fn,obj in [('measurements.json',rows),('geometry.json',geo),('pairs.json',pairs),('predictions.json',models),('results.json',summ),('registry.json',fam)]:dump(a.out/fn,obj)
if __name__=='__main__':main()
