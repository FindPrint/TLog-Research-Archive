"""S111-A: prospective independent simulated worlds, qualified 29 fields, paired equal-budget views."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import argparse, gzip, hashlib, itertools as it, json, math, sys, warnings
from collections import Counter
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.stats import spearmanr, beta
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier
HERE=Path(__file__).resolve().parent
P=json.loads((HERE/'protocol.json').read_text())
CORE=Path(os.environ.get('TLOG_V350',HERE/'../../s110/D/R1/TLog_V3_5_0_Universel_Candidate.py')).resolve()
assert hashlib.sha256(CORE.read_bytes()).hexdigest()==P['core_sha256']
sys.path.insert(0,str(CORE.parent))
import TLog_V3_5_0_Universel_Candidate as core
FIELDS=tuple(core.V25_BATTERY_NAMES)
REG=core.h8_registry()['fields']
assert len(FIELDS)==29 and set(FIELDS)==set(REG)
NUM=[k for k in FIELDS if k!='SpectralRegime']
SCALES=P['scales'];STAGES=P['stages'];ON=P['event_index'];ARMS=('N','P','I')
ROLES=('X','Y','U','V')
def dump(p,obj):
    raw=(json.dumps(obj,sort_keys=True,allow_nan=False,separators=(',',':'))+'\n').encode()
    if str(p).endswith('.gz'):raw=gzip.compress(raw,mtime=0)
    Path(p).write_bytes(raw)
def get(p):
    return json.loads(gzip.decompress(Path(p).read_bytes())) if str(p).endswith('.gz') else json.loads(Path(p).read_text())
def rng(split,i,k=0):return np.random.default_rng(np.random.SeedSequence([P['seed'],list(P['groups']).index(split),i,k]))
def family(i): return P['families'][i%4]
def latent(g,n,mode,strength,orient):
    x,y,z=g.normal(size=(3,n))
    if mode=='heavy_tail_increase':
        # shared positive t5 radial multiplier; exact correlation parameter in population
        radial=np.sqrt(3/g.chisquare(5,n));return np.stack((x,strength*orient*x+np.sqrt(1-strength**2)*y))*radial
    if mode=='binary_state_increase':
        h=g.choice([-1.,1.],n)
        return np.stack((np.sqrt(strength)*h+np.sqrt(1-strength)*x,orient*np.sqrt(strength)*h+np.sqrt(1-strength)*y))
    if mode=='context_decrease':return np.stack((x,orient*strength*x+np.sqrt(1-strength**2)*y))
    if mode=='quadratic_dependence':
        return np.stack((x,orient*strength*(x*x-1)/np.sqrt(2)+np.sqrt(1-strength**2)*z))
    raise ValueError(mode)
def make_world(split,i):
    g=rng(split,i);mode=family(i);orient=int(g.choice([-1,1]))
    lo=float(g.uniform(.03,.14));hi=float(g.uniform(.68,.88))
    s0,s1=(hi,lo) if mode=='context_decrease' else (lo,hi)
    t=ON+192+2
    z0=latent(rng(split,i,100),t,mode,s0,orient);z1=latent(rng(split,i,100),t,mode,s1,orient)
    q0=np.array([.55,.15]);q1=np.array([.10,.70])
    if g.integers(2):q0=q0[::-1];q1=q1[::-1]
    def filt(z,q):
        return (z[:,2:]+q[:,None]*z[:,1:-1]+.23*z[:,:-2])/np.sqrt(1+q*q+.23**2)[:,None]
    x=filt(z0,q0);y=filt(z1,q1);y[:,:ON]=x[:,:ON]
    obs={'N':x,'P':y,'I':y}
    tr={}
    for stage in STAGES:
        vv=latent(rng(split,i,1+stage),max(SCALES)//2,mode,s0,orient)
        wp=latent(rng(split,i,1+stage),max(SCALES)//2,mode,s1,orient) if stage else vv
        tr[stage]={'N':vv,'I':vv,'P':wp}
    return obs,tr,dict(family=mode,orientation=orient,s0=s0,s1=s1,ma0=q0.tolist(),ma1=q1.tolist())
def pair_stats(v):
    x,y=v;pc=lambda a,b:float(np.corrcoef(a,b)[0,1])
    r=pc(x,y);sr=float(spearmanr(x,y).statistic)
    return dict(pearson=r,spearman=sr,abs_pearson=abs(r),abs_spearman=abs(sr),
       quad_xy=pc((x-np.mean(x))**2,y),quad_yx=pc((y-np.mean(y))**2,x),
       abs_quad_xy=abs(pc((x-np.mean(x))**2,y)),abs_quad_yx=abs(pc((y-np.mean(y))**2,x)),
       abs_centered_spearman=float(spearmanr(abs(x-np.median(x)),abs(y-np.median(y))).statistic))
def summaries(v,ordered):
    sd=float(np.std(v));out={'mean':float(np.mean(v)),'log_std':math.log(sd) if sd else None,'range':float(np.ptp(v))}
    if ordered:
        out['lag1']=float(np.corrcoef(v[:-1],v[1:])[0,1])
        out['lag2']=float(np.corrcoef(v[:-2],v[2:])[0,1])
    return out
def measure(v,ordered):
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        result=core.s57_qualified_battery(v,backend='f3',order='ordered_time' if ordered else 'unordered',dt=1 if ordered else None,clock_provenance='synthetic unit clock' if ordered else None)
    out={}
    for k,r in result['fields'].items():
        val=r['value']
        assert val is None or isinstance(val,str) or math.isfinite(val)
        out[k]={'value':val,'status':r['status'],'unit':r['unit'],'class':REG[k]['h8_class'],'temporal_qualification':r['temporal_qualification'],'model_use':bool(ordered)}
    assert len(out)==29
    return {'fields':out,'simple':summaries(v,ordered),'C8':result['status'],'ordered':ordered}
def work(task):
    split,i=task;obs,tr,params=make_world(split,i);cache={};out={};requests=0
    for arm in ARMS:
        o={};snap={}
        for st,n in it.product(STAGES,SCALES):
            xx=obs[arm][:,ON+st-n:ON+st];uv=tr[st][arm][:,:n//2]
            for role,v in zip(ROLES,(*xx,*uv)):
                ordered=role in ('X','Y');key=(ordered,v.tobytes());requests+=int(ordered)
                if ordered:
                    if key not in cache:cache[key]=measure(v,ordered)
                    o[f'{st}:{n}:{role}']=cache[key]
                else:
                    o[f'{st}:{n}:{role}']={'fields':{},'simple':summaries(v,False),'C8':'UNORDERED_NO_TEMPORAL_QUALIFICATION','ordered':False}
            for pair,v in [('XY',xx),('UV',uv)]:
                snap[f'{st}:{n}:{pair}']=pair_stats(v)
        out[arm]={'measurements':o,'pairs':snap}
    return {'split':split,'i':i,'params':params,'arms':out,'requested':requests,'unique':len(cache),'observations':{a:v.tolist() for a,v in obs.items()},'snapshots':{str(s):{a:v.tolist() for a,v in r.items()} for s,r in tr.items()}}
def measure_split(split,jobs,suffix):
    tasks=[(split,i) for i in range(P['groups'][split])]
    with ProcessPoolExecutor(max_workers=jobs) as pool:rows=list(pool.map(work,tasks))
    dump(HERE/(split+suffix+'.json.gz'),rows)
def key_split(k):return k.split(':',3)
def feats(row,a,view,mode):
    r=row['arms'][a];d={};signed={}
    roles=('X','Y') if view=='TIME' else ('X','U','V')
    pair='XY' if view=='TIME' else 'UV'
    for st,n in it.product(STAGES,SCALES):
        for role in roles:
            m=r['measurements'][f'{st}:{n}:{role}'];base=r['measurements'][f'0:{n}:{role}']
            for k,v in m['simple'].items():d[f'{st}:{n}:{role}:simple:{k}']=v
            if mode=='BASE' or role in ('U','V'):continue
            for k,v in m['fields'].items():
                code=f'{st}:{n}:{role}:field:{k}'
                if isinstance(v['value'],str):
                    d[code+':cat']=v['value']
                else:d[code]=v['value']
                d[code+':status']=v['status']
                if mode=='SIGN' and st:
                    b=base['fields'][k]['value'];t=v['value']
                    if isinstance(b,str) and isinstance(t,str):
                        d[code+':transition']=b+'>'+t
                    elif isinstance(b,(float,int)) and isinstance(t,(float,int)):
                        signed[(st,n,role,k)]=float(t-b);d[code+':delta']=float(t-b)
                    else:
                        d[code+':delta']=None
                    d[code+':status_transition']=base['fields'][k]['status']+'>'+v['status']
        for k,v in r['pairs'][f'{st}:{n}:{pair}'].items():d[f'{st}:{n}:{pair}:simple:{k}']=v
    # Signed products are created after standardization of deltas, not raw units.
    return d,signed
def robust(x):
    ar=np.array([i for i in x if i is not None],float)
    if len(ar)==0:return None
    med=float(np.median(ar));s=float(np.quantile(ar,.75)-np.quantile(ar,.25));floor=32*math.ulp(max(abs(med),float(np.max(np.abs(ar))),1e-300))
    return med,s if s>floor else None,len(ar)
def transform(train,test,mode):
    # Categorical and missingness remain explicit. Train-only feature schema and robust scale.
    keys=sorted(set().union(*(r[0].keys() for r in train)));numeric=[];cats=[];drops=0
    for k in keys:
        va=[a[0].get(k) for a in train]
        if any(isinstance(v,str) for v in va):
            cats.append((k,sorted(set(v for v in va if isinstance(v,str)))));continue
        v=robust(va)
        if v is None or v[1] is None:
            drops+=1;numeric.append((k,None,None))
        else:numeric.append((k,v[0],v[1]))
    def conv(data):
        arr=[];deltas={}
        for ix,(k,m,s) in enumerate(numeric):
            x=np.asarray([np.nan if a[0].get(k) is None else a[0][k] for a in data],float);mask=np.isfinite(x)
            z=np.zeros(len(x))
            if s is not None:z[mask]=np.clip((x[mask]-m)/s,-12,12)
            arr.extend([z,(~mask).astype(float)])
            if k.endswith(':delta') and s is not None:
                st,n,role,_,name,_=k.split(':');deltas[(st,n,role,name)]=(z,mask)
        for k,v in cats:
            a=np.asarray([x[0].get(k) for x in data],object)
            arr.extend([(a==i).astype(float) for i in v]);arr.append((~np.isin(a,v)).astype(float))
        if mode=='SIGN':
            # One signed product for every eligible cross-family pair on common support;
            # explicit coverage mask, no arithmetic across unrelated raw units.
            for st,n,ro in sorted(set((a,b,c) for a,b,c,_ in deltas)):
                names=sorted(k for a,b,c,k in deltas if (a,b,c)==(st,n,ro))
                for k,l in it.combinations(names,2):
                    if REG[k]['h8_class']==REG[l]['h8_class']:continue
                    z1,m1=deltas[(st,n,ro,k)];z2,m2=deltas[(st,n,ro,l)]
                    arr.extend([z1*z2,(m1&m2).astype(float)])
        return np.asarray(arr).T
    return conv(train),conv(test),{'refused_dispersion':drops,'numeric_candidates':len(numeric),'categorical_candidates':len(cats)}
def brier(probs,truth):return float(np.mean((np.array(probs)-truth)**2))
def models(dev,held):
    scores={};truth=np.array([0,1]*len(held));yd=np.array([0,1]*len(dev))
    # P versus I exactly balanced pairs. Deliberate primary estimand.
    for view in ('TIME','MIX'):
        for mode in ('BASE','PLUS','SIGN'):
            fdev=[feats(r,a,view,mode) for r in dev for a in ('I','P')]
            fheld=[feats(r,a,view,mode) for r in held for a in ('I','P')]
            fstress=[feats(r,a,view,mode) for r in held for a in ARMS]
            x,y,meta=transform(fdev,fheld+fstress,mode)
            y,ystress=y[:len(fheld)],y[len(fheld):]
            assert np.all(np.isfinite(x)) and np.all(np.isfinite(y))
            if view=='TIME':
                assert np.array_equal(x[::2],x[1::2]) and np.array_equal(y[::2],y[1::2])
            for name,model in [('LR',LogisticRegression(C=.1,max_iter=2000,solver='lbfgs')),('ET',ExtraTreesClassifier(n_estimators=128,min_samples_leaf=3,max_features='sqrt',random_state=1110133,n_jobs=1))]:
                model.fit(x,yd);pr=model.predict_proba(y)[:,1]
                ec=(pr-truth)**2
                sp=model.predict_proba(ystress)[:,1]; sy=np.tile((0,1,0),len(held)); stress=(sp-sy)**2
                scores[f'{view}:{mode}:{name}']={'probs':pr.tolist(),'brier':float(np.mean(ec)),'group_loss':ec.reshape(-1,2).mean(axis=1).tolist(),'features':x.shape[1],'secondary_stress_probs':sp.tolist(),'secondary_stress_brier':float(np.mean(stress)),**meta}
    out=[]
    rr=np.random.default_rng(1110191);ind=np.concatenate([rr.choice(np.arange(j,len(held),4),size=(5000,len(held)//4)) for j in range(4)],axis=1)
    for name in ('LR','ET'):
        for lhs,rhs in [('MIX:BASE','TIME:BASE'),('MIX:PLUS','MIX:BASE'),('MIX:SIGN','MIX:PLUS')]:
            l=scores[lhs+':'+name];r=scores[rhs+':'+name];dd=np.array(r['group_loss'])-np.array(l['group_loss'])
            ci=np.quantile(dd[ind].mean(axis=1),[.05/(2*6),1-.05/(2*6)])
            gain=float(np.mean(dd));out.append(dict(model=name,lhs=lhs,rhs=rhs,gain=gain,relative=gain/r['brier'],ci=ci.tolist(),pass_gate=bool(ci[0]>0 and gain/r['brier']>=.05)))
    return scores,out
def change(row,a,view):
    r=row['arms'][a];out={};roles=('X','Y') if view=='TIME' else ('X','U','V')
    pair='XY' if view=='TIME' else 'UV'
    for st,n in it.product(STAGES[1:],SCALES):
        for role in roles:
            m,b=[r['measurements'][f'{j}:{n}:{role}'] for j in (st,0)]
            for k,v in m['simple'].items():
                t=b['simple'][k];out[f'{st}:{n}:{role}:simple:{k}']=v-t if v is not None and t is not None else None
            if role not in ('U','V'):
                for k in NUM:
                    v,t=[q['fields'][k]['value'] for q in (m,b)]
                    out[f'{st}:{n}:{role}:field:{k}']=v-t if isinstance(v,(int,float)) and isinstance(t,(int,float)) else None
        for k,v in r['pairs'][f'{st}:{n}:{pair}'].items():out[f'{st}:{n}:{pair}:simple:{k}']=v-r['pairs'][f'0:{n}:{pair}'][k]
    return out
def c7(dev,cal,held,view):
    neg=[change(r,a,view) for r in dev for a in ('N','I')]
    keys=sorted(neg[0]);qualified={}
    for k in keys:
        p=robust([r[k] for r in neg])
        if p and p[1] is not None and p[2]>=.8*len(neg):qualified[k]=p[:2]
    def calc(r,a):
        raw=change(r,a,view);z={k:(raw[k]-m)/s for k,(m,s) in qualified.items() if raw[k] is not None}
        return max((abs(t) for t in z.values()),default=0.),z
    calmax=[max(calc(r,a)[0] for a in ('N','I')) for r in cal]
    threshold=max(calmax) # n=24, p=.04 only when exceeding max, no tie
    records=[]
    for row in held:
        rr={}
        for a in ARMS:
            mx,z=calc(row,a);p=(1+sum(c>=mx for c in calmax))/(1+len(calmax))
            hits={k:float(v) for k,v in z.items() if abs(v)>threshold}
            rr[a]={'p':p,'score':mx,'qual':len(z),'crossings':hits}
        records.append(rr)
    n=len(held);fp=sum(min(r['N']['p'],r['I']['p'])<=.05 for r in records);tp=sum(r['P']['p']<=.05 for r in records)
    upper=float(beta.ppf(.95,fp+1,n-fp)) if fp<n else 1.
    lower=float(beta.ppf(.05,tp,n-tp+1)) if tp else 0.
    first={a:Counter() for a in ARMS};first_by_family={a:Counter() for a in ARMS}
    for rr in records:
        for a in ARMS:
            events={}
            for k,v in rr[a]['crossings'].items():
                st,rest=k.split(':',1);st=int(st)
                if rest not in events or st<events[rest][0]:events[rest]=(st,v)
            for k,(st,v) in events.items():
                first[a][str(st)+('+' if v>0 else '-')]+=1
                n,role,kind,name=k.split(':');family=REG[name]['h8_class'] if kind=='field' else 'direct'
                first_by_family[a][f'{st}:{family}:'+('+' if v>0 else '-')]+=1
    return {'first_crossings':first,'first_crossings_by_family':first_by_family,'eligible':len(keys),'qualified':len(qualified),'calibration_max':calmax,'threshold':threshold,'records':records,'group_false_positive':fp,'group_true_positive':tp,'n':n,'fp_upper95':upper,'tp_lower95':lower,'by_family':{f:{'n':sum(row['params']['family']==f for row in held),'false':sum(min(r['N']['p'],r['I']['p'])<=.05 for row,r in zip(held,records) if row['params']['family']==f),'true':sum(r['P']['p']<=.05 for row,r in zip(held,records) if row['params']['family']==f)} for f in P['families']}}
def atlas(held):
    signs={};opposition={};opposite_lead={};cats={}
    for row in held:
        for a in ARMS:
            r=row['arms'][a]['measurements']
            for ro,st,n in it.product(('X','Y'),STAGES[1:],SCALES):
                ms=[r[f'{j}:{n}:{ro}']['fields'] for j in (0,st)];s={}
                for k in FIELDS:
                    v,w=ms[0][k]['value'],ms[1][k]['value'];key=f"{row['params']['family']}:{a}:{st}:{n}:{ro}:{k}"
                    if isinstance(v,str) and isinstance(w,str):
                        arr=cats.setdefault(key,Counter());arr[v+'>'+w]+=1
                        continue
                    t='missing' if not isinstance(v,(int,float)) or not isinstance(w,(int,float)) else '+' if w>v else '-' if w<v else '0'
                    signs.setdefault(key,Counter())[t]+=1
                    if t in ('+','-'):s[k]=t
                # Opposite directions separately; counts over worlds, not independent pair tests.
                for k,l in it.permutations(s,2):
                    if REG[k]['h8_class']!=REG[l]['h8_class'] and s[k]=='+' and s[l]=='-':
                        key=f"{row['params']['family']}:{a}:{st}:{n}:{ro}:{k}:up>{l}:down"
                        opposition[key]=opposition.get(key,0)+1
    return {'signs':signs,'opposite_orientations':opposition,'category_transitions':cats}
def prospective(dev,held):
    def contrast(row,a):
        p=row['arms'][a]['pairs']
        return abs(p['192:192:UV']['pearson'])-abs(p['0:192:UV']['pearson'])
    x=np.asarray([[contrast(r,a) for a in ('I','P')] for r in dev if r['i']%4<2])
    y=np.asarray([[contrast(r,a) for a in ('I','P')] for r in held])
    cut=float((np.median(x[:,0])+np.median(x[:,1]))/2)
    labels=np.tile((0,1),(len(held),1));hard=y>cut
    model=LogisticRegression(C=1,solver='lbfgs',max_iter=1000).fit(x.reshape(-1,1),np.tile((0,1),len(x)))
    pr=model.predict_proba(y.reshape(-1,1))[:,1].reshape(-1,2)
    corr=(hard==labels).mean(axis=1)
    ranks=y[:,1]>y[:,0];res={}
    for j,f in enumerate(P['families']):
        ix=np.arange(j,len(held),4)
        res[f]=dict(n_pairs=len(ix),correct=int(np.sum(hard[ix]==labels[ix])),accuracy=float(np.mean(corr[ix])),ranks=int(sum(ranks[ix])),rank_fraction=float(np.mean(ranks[ix])),brier_logistic=float(np.mean((pr[ix]-labels[ix])**2)))
    q=np.arange(len(held))%4<2;num=int(sum(ranks[q]));N=sum(q)
    rank_lower=float(beta.ppf(.05,num,N-num+1)) if num else 0.
    rng2=np.random.default_rng(1110192)
    idx=np.concatenate([rng2.choice(np.arange(j,len(held),4),size=(5000,len(held)//4)) for j in (0,1)],axis=1)
    acc_lower=float(np.quantile(corr[idx].mean(axis=1),.05))
    # exact Pearson orientation inversion (same set of unordered pairs), both endpoints reversed.
    errs=[]
    for row in held:
        for a in ('I','P'):
            vv=np.asarray(row['snapshots']['192'][a]);bb=np.asarray(row['snapshots']['0'][a])
            v=abs(float(np.corrcoef(vv[0],-vv[1])[0,1]))-abs(float(np.corrcoef(bb[0],-bb[1])[0,1]))
            errs.append(abs(v-contrast(row,a)))
    gate=all(res[f]['accuracy']>=.8 and res[f]['rank_fraction']>=.8 for f in P['families'][:2]) and rank_lower>.5 and acc_lower>.5
    return dict(formula='abs(Pearson(U,V) macro stage192)-abs(Pearson(U,V) macro baseline)',dev_pairs=len(x),threshold=cut,dev_medians=np.median(x,axis=0).tolist(),families=res,rank_lower95=rank_lower,accuracy_lower95=acc_lower,scoped_gate=bool(gate),universal=False,orientation_inversion_max_error=max(errs),held_values=y.tolist(),held_probs=pr.tolist(),hard=hard.tolist())
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--split',choices=list(P['groups']));ap.add_argument('--jobs',type=int,default=2);ap.add_argument('--suffix',default='');ap.add_argument('--analyze',action='store_true');args=ap.parse_args()
    if args.split:measure_split(args.split,args.jobs,args.suffix)
    if args.analyze:
        dev,cal,held=[get(HERE/(s+'.json.gz')) for s in P['groups']]
        scores,tests=models(dev,held)
        dump(HERE/'results.json',{'models':scores,'prospective':prospective(dev,held),'comparisons':tests,'c7':{v:c7(dev,cal,held,v) for v in ('TIME','MIX')},'groups':len(held),'total_requests':sum(r['requested'] for r in dev+cal+held),'unique':sum(r['unique'] for r in dev+cal+held)})
        dump(HERE/'signed_atlas.json.gz',atlas(held))
if __name__=='__main__':main()
