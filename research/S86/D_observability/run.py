import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import argparse, collections, hashlib, importlib.util, json, math, pathlib, sys
import numpy as np
P=pathlib.Path(__file__).resolve().parent
PRO=json.loads((P/'protocol.json').read_text())
NS=PRO['scales']
ARMS=['redundant','complement']
NULLS=PRO['nulls']
def sha(b):return hashlib.sha256(b).hexdigest()
def dump(path,v):
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_text(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n')
def seed_rng(seed,fi,D,j,tag=0):return np.random.default_rng(np.random.SeedSequence([seed,fi,D,j,tag]))
def ar(rng,n,rho=.8):
    x=rng.normal(size=n); x[0]/=math.sqrt(1-rho*rho)
    for i in range(1,n):x[i]+=rho*x[i-1]
    return x*math.sqrt(1-rho*rho)
def control(f,t):
    if f=='sine':z=np.sin(2*np.pi*3*t)
    elif f=='square':z=np.where(np.sin(2*np.pi*4*t)>=0,1.,-1.)
    elif f=='chirp':z=np.sin(2*np.pi*(t+4*t*t))
    elif f=='pulse':z=np.exp(-((t-.32)/.07)**2)-.6*np.exp(-((t-.73)/.09)**2)
    else:raise ValueError(f)
    return (z-z.mean())/z.std()
def world(seed,fi,f,D,j,n,null=None):
    r=seed_rng(seed,fi,D,j,n+(0 if null is None else 1000+NULLS.index(null)*1000))
    t=np.linspace(0,1,n); u=control(f,t)
    # Stratify weak, medium, strong signals; positive nuisance density common to both labels.
    A=[.12,.35,.8][j%3]
    if null=='independent_ar':v=ar(r,n)
    elif null=='random_phase':
        # Named cyclic phase-misaligned input plus weak noise (potentially confounded null).
        v=np.roll(u,int(r.integers(1,n)))+.35*ar(r,n)
    else:v=A*u+ar(r,n)*.8
    nuisance=np.stack([ar(r,n) for _ in range(D-1)]) if D>1 else np.zeros((0,n))
    x=np.abs(v)+(0.2*nuisance.sum(axis=0)/math.sqrt(max(1,D-1)))
    redundant=2*x+1+.1*r.normal(size=n)
    eps=.2*r.normal(size=n)
    return u,x,redundant,v+eps,-v+eps
def corr(a,b):
    aa=a-a.mean();bb=b-b.mean();d=np.linalg.norm(aa)*np.linalg.norm(bb)
    return float(np.clip(np.dot(aa,bb)/d,-1,1)) if d>0 else 0.
def score(q):return q[np.argmax(abs(q))]
def predict(s):return 1 if s>=0 else -1
def guard(q,*,orientation='known',grid_ok=True):
    a=np.asarray(q)
    if orientation!='known' or not grid_ok or a.shape!=(len(NS),) or not np.isfinite(a).all():
        return None
    return score(a)
def cadence_witness():
    # Same duration and number of observations; even cadence misses all antisymmetric odd positions.
    all_t=np.arange(65);u=np.sin(np.pi*all_t/2).round(8)
    even=np.arange(0,65,2);mixed=np.r_[0,np.arange(1,63,2),64]
    assert len(even)==len(mixed)==33 and even[0]==mixed[0] and even[-1]==mixed[-1]
    assert np.array_equal(u[even],-u[even]) and np.any(u[mixed]!=-u[mixed])
    return {'budget_each':33,'duration_each':64,'even_alias':True,'mixed_alias':False}
def rows(phase,null=None):
    fam=PRO['families_dev'] if phase in ('dev','cal') else PRO['families_held']
    seed=PRO['seeds']['held' if phase.startswith('held') else phase]
    count=24 if phase=='cal' or null else 12
    out=[]
    for fi,f in enumerate(fam):
        for D in range(1,11):
            for j in range(count):
                q={a:{'1':[],'-1':[]} for a in ARMS}
                for n in NS:
                    u,x,dup,pos,neg=world(seed,fi,f,D,j,n,null)
                    q['redundant']['1'].append(corr(u,dup));q['redundant']['-1'].append(corr(u,dup))
                    q['complement']['1'].append(corr(u,pos));q['complement']['-1'].append(corr(u,neg))
                    # Declared affine and orientation inversion: correct before scoring.
                    assert abs(corr(u,(7+2*pos-7)/2)-corr(u,pos))<1e-12
                    assert abs(corr(u,-(-3*pos)/3)-corr(u,pos))<1e-12
                out.append({'family':f,'D':D,'rep':j,'q':q})
    return out
def thresholds(dev,cal):
    out={'per_null':{},'risk':{}}
    for name,rs in cal.items():
        out['per_null'][name]={}
        for a in ARMS:
            s=np.sort([max(map(abs,r['q'][a]['1'])) for r in rs])
            i=min(len(s)-1,math.ceil(.95*(len(s)+1))-1)
            out['per_null'][name][a]=float(s[i])
    out['union']={a:max(q[a] for q in out['per_null'].values()) for a in ARMS}
    for a in ARMS:
        cs=[max(map(abs,r['q'][a][str(y)])) for r in dev for y in (1,-1)]
        out['risk'][a]=np.quantile(cs,[0,.15,.25,.5]).tolist()
    return out
def wilson(k,n):
    z=1.959963984540054
    c=(k/n+z*z/(2*n))/(1+z*z/n)
    h=z*math.sqrt((k/n*(1-k/n)+z*z/(4*n))/n)/(1+z*z/n)
    return [c-h,c+h]
def evaluate(rs,ts,nulls):
    ans={'groups':len(rs),'scales':NS,'errors':{},'risk':{},'nulls':{},'C7_signal_exceedance':{}}
    paired={}
    for a in ARMS:
        byD={str(D):[] for D in range(1,11)}
        byfamily=collections.defaultdict(list)
        errors=[];conf=[];correct=[]
        horizon=[[] for _ in NS]
        for r in rs:
            es=[]
            for y in (1,-1):
                q=np.asarray(r['q'][a][str(y)]);s=score(q);e=int(predict(s)!=y)
                es.append(e);correct.append(1-e);conf.append(abs(s))
                for k,v in enumerate(q):horizon[k].append(int(predict(v)!=y))
            errors.append(sum(es)/2);byD[str(r['D'])].extend(es);byfamily[r['family']].extend(es)
        paired[a]=np.asarray(errors)
        ans['errors'][a]={'total':int(2*sum(errors)),'rate':float(np.mean(errors)),'by_D':{D:float(np.mean(v)) for D,v in byD.items()},'by_family':{D:float(np.mean(v)) for D,v in byfamily.items()},'by_n':{str(n):float(np.mean(e)) for n,e in zip(NS,horizon)}}
        co=np.asarray(correct);cf=np.asarray(conf)
        accepted=cf>ts['union'][a];ans['C7_signal_exceedance'][a]={'n':int(accepted.sum()),'N':len(cf),'fraction':float(accepted.mean()),'correct_among_exceedance':int(co[accepted].sum())}
        ans['risk'][a]=[]
        for th in ts['risk'][a]:
            kept=cf>=th;k=int(kept.sum());c=int(co[kept].sum())
            ans['risk'][a].append({'threshold':th,'kept':k,'total':len(co),'coverage':k/len(co),'risk':(k-c)/k if k else None,'oracle_bound':max(0,k-int(co.sum()))/k if k else None})
    diff=paired['redundant']-paired['complement'];r=np.random.default_rng(PRO['seeds']['bootstrap'])
    inds=r.integers(0,len(diff),size=(20000,len(diff)))
    ci=np.quantile(diff[inds].mean(axis=1),[.025,.975]).tolist()
    ans['paired_gain']={'absolute':float(diff.mean()),'CI95':ci,'pass':bool(diff.mean()>=.1 and ci[0]>0)}
    for n,rr in nulls.items():
        ans['nulls'][n]={}
        for a in ARMS:
            s=np.asarray([max(map(abs,r['q'][a]['1'])) for r in rr])
            d={}
            for key,th in [('union',ts['union'][a])]+[(q,ts['per_null'][q][a]) for q in NULLS]:
                k=int((s>th).sum());d[key]={'count':k,'N':len(s),'rate':k/len(s),'CI95_Wilson':wilson(k,len(s))}
            ans['nulls'][n][a]=d
    ans['null_passes']={n:ans['nulls'][n]['complement']['union']['CI95_Wilson'][1]<=.10 for n in NULLS}
    ans['alias_pairs']=sum(all(r['q']['redundant']['1'][i]==r['q']['redundant']['-1'][i] for i in range(len(NS))) for r in rs)
    ans['alias_expected']=len(rs)
    cases=[(np.asarray(r['q']['complement'][str(y)]),y) for r in rs for y in (1,-1)]
    hidden=[guard(-q) for q,y in cases]
    ans['hidden_sign_flip_error']=sum(predict(s)!=y for s,(q,y) in zip(hidden,cases))/len(cases)
    ans['C8']={'declared_unknown_orientation':{'refused':sum(guard(q,orientation='unknown') is None for q,y in cases),'N':len(cases)},'declared_missing_grid':{'refused':sum(guard(q,grid_ok=False) is None for q,y in cases),'N':len(cases)},'hidden_sign_orientation':{'admitted':sum(s is not None for s in hidden),'N':len(cases)}}
    ans['cadence_witness']=cadence_witness()
    return ans
def load_engine(path):
    path=pathlib.Path(path);assert sha(path.read_bytes())==PRO['engine_sha']
    spec=importlib.util.spec_from_file_location('s86_frozen',path);e=importlib.util.module_from_spec(spec);sys.modules[spec.name]=e;spec.loader.exec_module(e)
    return e
def diagnostic(phase,path):
    e=load_engine(path);f=PRO['families_dev' if phase=='dev' else 'families_held'][0];res={}
    for b in ('native','f3'):
        status=collections.Counter();classes=collections.Counter();equal=collections.Counter();different=collections.Counter()
        for D in range(1,11):
            u,x,dup,pos,neg=world(PRO['seeds'][phase],0,f,D,0,64)
            for name,arrs in [('redundant',(dup,dup)),('complement',(pos,neg))]:
                data=[]
                for arr in arrs:
                    k=e.s57_qualified_battery(arr,backend=b,order='ordered_time',dt=1/63,clock_provenance='synthetic uniformly sampled control axis')
                    fields=k['fields'];assert len(fields)==29
                    status.update(v['status'] for v in fields.values())
                    classes.update(v['class']+'|'+v['status'] for v in fields.values())
                    data.append(fields)
                for key in data[0]:
                    a,c=[x[key].get('value') for x in data]
                    if a==c:equal[name]+=1
                    else:different[name]+=1
        res[b]={'status':dict(status),'historical_classes_status':dict(classes),'equal_fields':dict(equal),'different_fields':dict(different)}
    return res
def main():
    a=argparse.ArgumentParser();a.add_argument('phase',choices=['dev','held']);a.add_argument('--out',type=pathlib.Path);a.add_argument('--engine',default=str(P.parent.parent/'s85/shared/TLog_V3_3_0_Universel_Candidate.py'));a.add_argument('--no-diagnostics',action='store_true');a=a.parse_args()
    o=a.out or P/a.phase
    if a.phase=='dev':
        d=rows('dev');nulls={n:rows('cal',n) for n in NULLS};ts=thresholds(d,nulls)
        dump(o/'frozen.json',ts);r=evaluate(d,ts,nulls)
    else:
        ts=json.loads((P/'dev/frozen.json').read_text());d=rows('held');nulls={n:rows('held',n) for n in NULLS};r=evaluate(d,ts,nulls)
    if not a.no_diagnostics:r['diagnostic29']=diagnostic(a.phase,a.engine)
    dump(o/'results.json',r)
if __name__=='__main__':main()
