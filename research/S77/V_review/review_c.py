"""Independent closed-form audit; never imports campaign code."""
import csv,json,math,collections
from pathlib import Path
import numpy as np
from statistics import NormalDist
root=Path(__file__).resolve().parents[1]/'c'; normal=NormalDist(); z95=normal.inv_cdf(.975); se=.2/(math.sqrt(2)*.5)
t=np.arange(1,17); base=.85**t
p={'REP':[(0,0),(0,0)],'DIR':[(0,0),(1,0)],'OBS':[(0,0),(0,1)],'JOINT':[(1,0),(1,1)],'MISDECLARED':[(1,0),(1,0)]}
labs='SUT'
def response(k, plan):
    return np.stack([1.06**t if k=='U' and j==i==1 else base if i==j else .8*t*.85**(t-1) if k=='T' and (j,i)==(1,0) else np.zeros(16) for j,i in plan])
mu={m:{k:response(k,p['JOINT'] if m=='MISDECLARED' else plan) for k in labs} for m,plan in p.items()}
dist={m:{a+b:float(np.linalg.norm(d[a]-d[b])/se) for a,b in ('SU','ST','UT')} for m,d in mu.items()}
q={m:min(d.values())>=4 for m,d in dist.items()}
def wilson(k,n):
    if not n:return None
    a=z95**2; center=(k+a/2)/(n+a); r=z95*math.sqrt(k*(1-k/n)+a/4)/(n+a)
    return [max(0,center-r),min(1,center+r)]
count=0
def eq(a,b):
    global count
    count+=1
    if isinstance(a,(float,np.floating)) or isinstance(b,(float,np.floating)): assert np.isclose(a,b,atol=1e-12,rtol=1e-11),(a,b)
    elif isinstance(a,dict): assert a.keys()==b.keys(); [eq(v,b[k]) for k,v in a.items()]
    elif isinstance(a,list): assert len(a)==len(b); [eq(v,w) for v,w in zip(a,b)]
    else: assert a==b,(a,b)
rows=list(csv.DictReader(open(root/'held/decisions.csv'))); results=collections.defaultdict(list); alias={}
for row in rows:
    g,k,m=int(row['gid']),row['truth'],row['mode']; a=response(k,p[m]); e=np.random.default_rng([77041021,g]).normal(0,.2,(2,2,16)); y=a+e[:,0]-e[:,1]
    for key,val in [('exact_response',a),('observed',y)]: assert np.allclose(json.loads(row[key]),val,rtol=1e-11,atol=1e-12); count+=val.size
    alias[g,k,m]=row['observed']; eq(row['budget'],'64'); eq(row['impulses'],'4'); eq(row['qualified'],str(int(q[m])))
    d=mu[m]; losses={a:np.sum((y-v)**2) for a,v in d.items()}; winners=[a for a,l in losses.items() if l==min(losses.values())]; raw=winners[0] if len(winners)==1 else 'TIED'
    eq(raw,row['raw_ml']); re={}
    for alt in 'UT':
        v=d[alt]-d['S']; n=np.linalg.norm(v)
        z=float(np.vdot(y-d['S'],v)/(se*n)) if n else None; prob=None if z is None else 1-normal.cdf(z)
        re[alt]=None if z is None else int(z>=z95)
        for name,val in [('z',z),('p',prob),('reject',re[alt])]: eq(float(row[name+'_'+alt]) if row[name+'_'+alt] else None,val)
    pred=None if not q[m] else raw if raw!='TIED' and (raw=='S' or re[raw]) else 'UNDECIDED'; eq(row['decision'] or None,pred)
    results[k+'/'+m].append((q[m],pred,re))
for g in range(512):
    for m in ('REP','OBS'): eq(len({alias[g,k,m] for k in labs}),1)
    eq(alias[g,'S','DIR'],alias[g,'U','DIR'])
metrics={}
for key,rr in results.items():
    n=len(rr); c=sum(pred==key[0] for _,pred,_ in rr); qual=sum(q for q,_,_ in rr); union=sum(bool(re['U'] or re['T']) for _,_,re in rr)
    x={'n':n,'qualified':qual,'refused':n-qual,'correct':c,'correct_ci':wilson(c,n),'raw_union':union,'raw_union_ci':wilson(union,n),'decisions':{a:sum(pred==b for _,pred,_ in rr) for a,b in [('S','S'),('U','U'),('T','T'),('undecided','UNDECIDED'),('refused',None)]}}
    for a in 'UT':
        kk=sum(re[a]==1 for _,_,re in rr); nn=sum(re[a] is not None for _,_,re in rr); x.update({'reject_'+a:kk,'estimable_'+a:nn,'reject_'+a+'_ci':wilson(kk,nn)})
    metrics[key]=x
tt=np.arange(1,65); aa=.85**tt; bb=.8*tt*.85**(tt-1); norms={'S':aa,'U':1.06**tt,'T':(np.sqrt(bb**2+4*aa**2)+abs(bb))/2}
summary=json.load(open(root/'held/summary.json'));eq(dist,summary['declared_distance']);eq(metrics,summary['metrics'])
for k in labs: eq(norms[k].tolist(),summary['dynamics'][k]['norms']);eq(.85 if k!='U' else 1.06,summary['dynamics'][k]['radius'])
gates={'G1_alias_full_distance':all(v==0 for m in ('REP','OBS') for v in dist[m].values()) and dist['DIR']['SU']==0 and min(dist['JOINT'].values())>=4,'G2_named_null_joint':all(metrics[k+'/JOINT']['qualified']==512 for k in labs) and metrics['S/JOINT']['raw_union_ci'][1]<=.1 and all(metrics[k+'/JOINT']['reject_'+k+'_ci'][0]>=.8 for k in 'UT'),'G3_joint_classification':all(metrics[k+'/JOINT']['correct_ci'][0]>=.9 for k in labs),'G4_partial_design_refused':all(metrics[k+'/'+m]['refused']==512 for k in labs for m in ('REP','DIR','OBS')),'G5_miscalibration_counterexample':metrics['U/MISDECLARED']['correct']/512<=.2,'G6_transient_vs_stability':max(norms['T'])>1 and max(norms['S'])<1 and 1.06>1}
eq(gates,summary['gate'])
out={'assertions':count,'rows':len(rows),'gates':gates,'metrics':metrics,'distances':dist,'transient_peak':max(norms['T']),'scope':'Known model templates and covariance; no estimator/class law or general physical attribution. DIR partially tests S vs T but cannot identify all 3; declaration failure deliberately misspecified. No chaos tested.'}
Path(__file__).with_name('audit_c.json').write_text(json.dumps(out,indent=2,sort_keys=True))
print(count,gates)
