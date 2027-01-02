"""S130-B controlled oscillator, frozen V3.6.4. Synthetic only."""
import argparse,hashlib,importlib.util,itertools,json,math,sys
from pathlib import Path
from collections import Counter
import numpy as np
from scipy.signal import lfilter
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier
SHA='d78ab009da529acaa4314c6780284ee75a9424d6ebd9e9b67fb5fefc3f39a83d'
DIRS=['DOWN','SAME','UP'];STATES=['PRE']+DIRS;VIEWS=['RAW','RED','COR'];SCALES=[64,128]
STRESS=['GAIN','OFFSET','POLARITY','CADENCE','PERM','CONSTANT','GAP'];CLASSES=['C2','C3','C5','C6']
def load(p):
    assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==SHA
    s=importlib.util.spec_from_file_location('s130b_tlog',p);m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m);return m
def dump(p,o):Path(p).write_text(json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+'\n')
def split(g):return 'DEV' if g<10 else ('CAL' if g<18 else ('HELD_KNOWN' if g<23 else 'HELD_NEW'))
def finite(v):return isinstance(v,(int,float,np.integer,np.floating)) and math.isfinite(float(v))
def sign(a,b):
    if isinstance(a,str) and isinstance(b,str):return 'CATEGORY_SAME' if a==b else 'CATEGORY_CHANGED'
    if not finite(a) or not finite(b):return 'UNAVAILABLE'
    t=32*math.ulp(max(abs(a),abs(b)));return 'UP' if b-a>t else ('DOWN' if a-b>t else 'UNRESOLVED')
def hs(x):return hashlib.sha256(x.tobytes()).hexdigest()
def coefficients(r,w):
    a=2*r*np.cos(w);b=-r*r;g1=a/(1-b);g2=a*g1+b;var=1-a*g1-b*g2
    return float(a),float(b),float(var)
def simulate(r,w,z):
    a,b,var=coefficients(r,w);return lfilter([np.sqrt(var)],[1,-a,-b],z)[512:]
def observations(rng,sd,delta):
    u=lfilter([sd*np.sqrt(1-.93**2)],[1,-.93],rng.normal(size=768))[512:]
    e=rng.uniform(-delta,delta,size=(3,256));return u,e
def generate(g):
    rng=np.random.default_rng(13002000+g);new=g>=23;r0=(.70 if g%2==0 else .86) if new else (.76 if g%2==0 else .82)
    w=(.25 if g%2==0 else 1.10) if new else (.47 if g%2==0 else .73)
    sd=.95 if new else .55;delta=.05 if new else .025
    zpre=rng.normal(size=768);zpost=rng.normal(size=768);pr=observations(rng,sd,delta);po=observations(rng,sd,delta)
    values={};probes={};radii={'PRE':r0,'DOWN':r0-.08,'SAME':r0,'UP':r0+.08}
    for st in STATES:
        r=radii[st];a,b,var=coefficients(r,w);x=simulate(r,w,zpre if st=='PRE' else zpost);u,e=pr if st=='PRE' else po
        raw=x+u+e[0];red=x+u+e[1];marker=u+e[2];cor=raw-marker
        assert np.max(abs(cor-x))<=2*delta+16*np.finfo(float).eps
        y=np.zeros(32);y[0]=1;y[1]=a
        for j in range(2,32):y[j]=a*y[j-1]+b*y[j-2]
        probes[st]=y+rng.uniform(-delta,delta,size=32)
        values[st]=dict(x=x,RAW=raw,RED=red,COR=cor,marker=marker,r=r,tau=float(-1/np.log(r)),innovation_var=var,cor_bound=float(np.max(abs(cor-x))))
    raw=values['PRE']['RAW'];stress={'GAIN':3*raw[:128],'OFFSET':raw[:128]+7,'POLARITY':-raw[:128],'CADENCE':raw[::2],'PERM':raw[:128][rng.permutation(128)],'CONSTANT':np.ones(128),'GAP':raw[:128].copy()};stress['GAP'][64]=np.nan
    return dict(g=g,split=split(g),r0=r0,w=w,delta=delta,sd=sd,values=values,stress=stress,probes=probes)
def ar(x):
    X=np.column_stack((x[1:-1],x[:-2],np.ones(len(x)-2)));b=np.linalg.lstsq(X,x[2:],rcond=None)[0];roots=np.roots([1,-b[0],-b[1]])
    return [float(max(abs(roots))),float(max(abs(np.angle(roots)))),float(np.mean((x[2:]-X@b)**2)),float(b[0]),float(b[1])]
def base(x):
    ac=lambda l:float(np.corrcoef(x[:-l],x[l:])[0,1]);ps=abs(np.fft.rfft(x-x.mean()))[1:]**2;ps/=ps.sum();p=ps[ps>0]
    return [float(x.mean()),float(x.var()),float(np.ptp(x)),*np.quantile(x,[.1,.25,.5,.75,.9]).tolist(),*[ac(j) for j in (1,2,4,8)],float(np.median(abs(np.diff(x)))),float(ps.max()),float(-np.sum(p*np.log(p))/np.log(len(ps))),*ar(x)]
def battery(m,x,view,n):
    perm=view=='PERM';dt=2 if view=='CADENCE' else 1
    b=m.s57_qualified_battery(x,backend='f3',m_embed=6,tau_override=1,order='unordered' if perm else 'ordered_time',dt=None if perm else dt,clock_provenance=None if perm else 'synthetic AR(2) step')
    assert b['registry_count']==29 and b['physical_qualification']=='NOT_ESTABLISHED'
    f=m.clean_json({k:{j:v.get(j) for j in ('value','status','kind','unit','quantity_type','known_support','embedding_dimension_check','support_qualification','temporal_qualification')} for k,v in b['fields'].items()})
    return dict(sha=hs(x),n=n,status=b['status'],fields=f)
def measurements(m):
    allrows=[]
    for g in range(28):
        z=generate(g);d={k:z[k] for k in ('g','split','r0','w','delta','sd')};d['states']={};d['stress']={};d['probes']={}
        for st in STATES:
            a=z['values'][st];rec={k:a[k] for k in ('r','tau','innovation_var','cor_bound')}
            rec['marker_sha']=hs(a['marker']);rec['x_sha']=hs(a['x']);rec['views']={}
            for view in VIEWS:
                rec['views'][view]={str(n):dict(battery(m,a[view][:n],view,n),base=base(a[view][:n])) for n in SCALES}
            d['states'][st]=rec
            probe=z['probes'][st];d['probes'][st]=dict(sha=hs(probe),ar=ar(probe))
        for view,x in z['stress'].items():d['stress'][view]=battery(m,x,view,128)
        allrows.append(d);print('group',g,flush=True)
    return allrows
def ledger(rows,names):
    out=[]
    def pair(g,st,view,n,a,b,label):
        fields={k:dict(a=a[k]['value'],b=b[k]['value'],sign=sign(a[k]['value'],b[k]['value'])) for k in names}
        out.append(dict(g=g['g'],split=g['split'],state=st,view=view,n=n,contrast=label,fields=fields))
    for g in rows:
        for st in DIRS:
            for view in VIEWS:
                for n in SCALES:pair(g,st,view,n,g['states']['PRE']['views'][view][str(n)]['fields'],g['states'][st]['views'][view][str(n)]['fields'],'PRE_POST')
        for view in STRESS:
            pair(g,'PRE',view,128,g['states']['PRE']['views']['RAW']['128']['fields'],g['stress'][view]['fields'],'STRESS')
    return out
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
def vectors(rows,views,selected,signs=False,multiscale=False):
    allx=[]
    for r in rows:
        for st in DIRS:
            x=[]
            for view in views:
                for n in ([64,128] if multiscale else [128]):
                    a=r['states']['PRE']['views'][view][str(n)];b=r['states'][st]['views'][view][str(n)];x+=a['base']+b['base']+[bb-aa for aa,bb in zip(a['base'],b['base'])]
                    for k in selected:
                        aa=a['fields'][k]['value'];bb=b['fields'][k]['value'];x +=[aa,bb]
                        if signs:x += [sign(aa,bb)]
            allx.append(x)
    return allx
def fits(rows,names,fam):
    cfg={'BASE':(['RAW'],[],False,False),'ALL29':(['RAW'],names,False,False),'SCALE_RAW':(['RAW'],names,False,True),'SCALE_SIGN':(['RAW'],names,True,True)}
    cfg.update({'ONE_'+k:(['RAW'],[k],False,False) for k in names})
    for j in range(1,5):
        for c in itertools.combinations(CLASSES,j):cfg['FAM_'+'_'.join(c)]=(['RAW'],[k for k in names if fam[k] in c],False,False)
    for view in ('RED','COR'):
        cfg['BASE_'+view]=(['RAW',view],[],False,False);cfg['ALL29_'+view]=(['RAW',view],names,False,False);cfg['SIGN_'+view]=(['RAW',view],names,True,False)
    dev=list(range(30));y=np.tile(np.arange(3),28);result={}
    for key,args in cfg.items():
        x=encode(vectors(rows,*args),dev)
        for mod in ('LR','ET'):
            m=LogisticRegression(C=1,max_iter=3000,random_state=13002) if mod=='LR' else ExtraTreesClassifier(n_estimators=200,min_samples_leaf=2,random_state=13002,n_jobs=1)
            m.fit(x[dev],y[dev]);p=m.predict_proba(x);br=((p-np.eye(3)[y])**2).mean(1);scores={}
            for s in ('DEV','CAL','HELD_KNOWN','HELD_NEW','HELD'):
                ids=[i for i in range(len(y)) if rows[i//3]['split']==s or s=='HELD' and rows[i//3]['split'].startswith('HELD')]
                scores[s]=dict(Brier=float(br[ids].mean()),accuracy=float((p[ids].argmax(1)==y[ids]).mean()),n=len(ids))
            result[mod+'_'+key]=dict(columns=x.shape[1],scores=scores,p=p.tolist(),loss=br.tolist())
    rng=np.random.default_rng(13002999);bs=rng.integers(0,10,size=(4000,10));co={}
    for mod in ('LR','ET'):
        sel=min([k for k in result if k.startswith(mod+'_FAM_')],key=lambda k:(result[k]['scores']['CAL']['Brier'],k))
        for key,ref in [('ALL29','BASE'),(sel[3:],'BASE'),('BASE_COR','BASE_RED'),('ALL29_COR','ALL29_RED'),('SIGN_COR','ALL29_COR'),('SIGN_RED','ALL29_RED'),('SCALE_SIGN','SCALE_RAW')]:
            gain=(np.array(result[mod+'_'+ref]['loss'])-np.array(result[mod+'_'+key]['loss']))[54:].reshape(10,3).mean(1)
            co[mod+'_'+key]=dict(ref=mod+'_'+ref,gain=float(gain.mean()),CI95=np.quantile(gain[bs].mean(1),[.025,.975]).tolist(),per_group=gain.tolist(),selected_CAL=mod+'_'+key==sel)
    return result,co
def summarize(rows,led,names,models,co):
    out={};null={};opposites={}
    for typ in ('PRE_POST','STRESS'):
        for ss in ('DEV','CAL','HELD_KNOWN','HELD_NEW'):
            pp=[p for p in led if p['contrast']==typ and p['split']==ss]
            for st,view,n in sorted({(p['state'],p['view'],p['n']) for p in pp}):
                q=[p for p in pp if (p['state'],p['view'],p['n'])==(st,view,n)];key='|'.join(map(str,(typ,ss,st,view,n)))
                out[key]={k:dict(Counter(p['fields'][k]['sign'] for p in q)) for k in names}
                opposites[key]=sum(sum(v['sign']=='UP' for v in p['fields'].values())*sum(v['sign']=='DOWN' for v in p['fields'].values()) for p in q)
    for n in SCALES:
        cal=[p for p in led if p['contrast']=='PRE_POST' and p['split']=='CAL' and p['state']=='SAME' and p['view']=='COR' and p['n']==n]
        for k in names:
            v=[p['fields'][k] for p in cal];num=[abs(x['b']-x['a']) for x in v if finite(x['a']) and finite(x['b'])];ca=[(x['a'],x['b']) for x in v if isinstance(x['a'],str) and isinstance(x['b'],str)]
            limit=max(num) if len(num)==8 else None;rec=dict(cal_n=len(num),cal_cat=len(ca),limit=limit,cats=sorted(set(ca)) if len(ca)==8 else [],held={})
            for s in ('HELD_KNOWN','HELD_NEW'):
                for st in DIRS:
                    q=[p['fields'][k] for p in led if p['contrast']=='PRE_POST' and p['split']==s and p['state']==st and p['view']=='COR' and p['n']==n]
                    vv=[abs(x['b']-x['a']) for x in q if finite(x['a']) and finite(x['b'])];cc=[(x['a'],x['b']) for x in q if isinstance(x['a'],str) and isinstance(x['b'],str)]
                    rec['held'][s+'_'+st]=dict(num=len(vv),cat=len(cc),unavailable=len(q)-len(vv)-len(cc),exceed=sum(x>limit for x in vv) if limit is not None else None,cat_exceed=sum(x not in ca for x in cc) if len(ca)==8 else None)
            null[str(n)+'|'+k]=rec
    probe=[]
    for g in rows:
        for st in DIRS:
            diff=g['probes'][st]['ar'][0]-g['probes']['PRE']['ar'][0];pred='DOWN' if diff<-.04 else ('UP' if diff>.04 else 'SAME');probe.append(dict(g=g['g'],split=g['split'],state=st,diff=diff,pred=pred))
    g7={}
    for n in SCALES:
        rec=[v for k,v in null.items() if k.startswith(str(n)+'|') and v['limit'] is not None];g7[str(n)]=dict(total=len(rec),passes=sum(v['held']['HELD_KNOWN_SAME']['num']-v['held']['HELD_KNOWN_SAME']['exceed']>=4 for v in rec))
    return dict(responses=out,opposite_pairs=opposites,nulls=null,models={k:v['scores'] for k,v in models.items()},bootstrap=co,probe=probe,gates=dict(G1_bound=all(g['states'][st]['cor_bound']<=2*g['delta']+16*np.finfo(float).eps for g in rows for st in STATES),G2_tau_order=all(g['states']['DOWN']['tau']<g['states']['SAME']['tau']<g['states']['UP']['tau'] for g in rows),G4={k:v['CI95'][0]>0 for k,v in co.items() if k.endswith('_ALL29') or v['selected_CAL']},G5={k:v['CI95'][0]>0 for k,v in co.items() if k.endswith('_BASE_COR') or k.endswith('_ALL29_COR')},G6_probe_correct=sum(p['state']==p['pred'] for p in probe if p['split'].startswith('HELD')),G7=g7))
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--core',required=True);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args();a.out.mkdir(parents=True,exist_ok=True);m=load(a.core)
    names=list(m.V25_BATTERY_NAMES);fam={k:{'C1':'C2','C2':'C3','C3':'C5','C4':'C6'}[m._OBS_SUPPORT_REGISTRY[k]['class']] for k in names}
    rows=measurements(m);led=ledger(rows,names);models,co=fits(rows,names,fam);res=summarize(rows,led,names,models,co)
    for fn,obj in [('measurements.json',rows),('pairs.json',led),('predictions.json',models),('results.json',res),('registry.json',fam)]:dump(a.out/fn,obj)
if __name__=='__main__':main()
