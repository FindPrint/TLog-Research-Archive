"""S128-C: acquisition with separate possible, exact-intersection, and contained witnesses."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import argparse,hashlib,itertools,json,math,time,collections
from pathlib import Path
import numpy as np
SEED=12863021
CORE_SHA='d78ab009da529acaa4314c6780284ee75a9424d6ebd9e9b67fb5fefc3f39a83d'
PROTO_SHA='ee27d03fa06b2d0df5211a8ac37e459ea0c9ae80f225dbfa36d2c632619c9898'
STATES=list(itertools.product((-1,0,1),(-1,0,1),(-1,0,1),(1,2)));N=54;OTHER=54
LABELS=[s[:3] for s in STATES]+[('UNKNOWN',)];ACTIONS=('CAL','HA','HM','O','STAT','XA','XM','YA','YM')
CONTEXTS=('nominal','wide_aux','outer','missing');STRESS=('hidden_gain','outside_class','incomplete_declared')
POLICIES=('EXACT_U','JOINT_EXACT','MC8_JOINT','MC_PRIOR8','MC_DUP8','FIX_MAIN','FIX_AUX','RANDOM','OBS_ONLY')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,o):Path(p).write_text(json.dumps(o,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
def groups():return [(split,i,('nominal' if split=='CAL' else CONTEXTS[i%4] if split=='HELD' else STRESS[i//4])) for split,n in [('CAL',12),('HELD',24),('STRESS',12)] for i in range(n)]
def base(a):return 'O' if a.startswith('O') else a
def center(s,a):
    x,y,h,g=s
    return {'XM':g*x,'YM':g*y,'HM':g*h,'XA':x,'YA':y,'HA':h,'CAL':g,'O':0,'STAT':x+y+h}[a]
def eps(cx,a):return .05 if a=='CAL' else .35 if cx=='wide_aux' and a in ('XA','YA','HA') else .06
def radius(a):return .2 if a=='CAL' else .30
def pred(cx,i,a):
    if i==OTHER or a=='STAT':return 'unknown',None
    s=STATES[i];g=s[3];effect=s[{'XA':0,'YA':1,'HA':2}.get(a,0)]
    k='exact';w=radius(a)
    if cx=='outer' and g==2 and a in ('XM','YM','HM'):k='outer';w=.75
    if cx=='missing' and ((g==2 and a in ('XM','YM','HM')) or (a in ('XA','YA','HA') and abs(effect)==1)):return 'unknown',None
    c=center(s,a);return k,(c-w,c+w)
def obs_group(split,rep,cx,state):
    rng=np.random.default_rng(np.random.SeedSequence([SEED,1,('CAL','HELD','STRESS').index(split),rep,state]))
    s=STATES[state]
    if cx=='outside_class' and s[2]==1:s=(s[0],s[1],2,s[3])
    out={}
    for a in (*ACTIONS,'O2','O3','O4'):
        b=base(a);e=eps(cx,b);r=radius(b);mu=center(s,b)
        if cx=='hidden_gain' and b in ('XM','YM','HM'):mu*=-1
        if cx in ('hidden_gain','outside_class') and b=='STAT':mu+=1.
        eta=float(rng.uniform(-r/2,r/2));target=mu+eta
        if b in ('HA','HM'):
            noise=rng.uniform(-e,e,(2,4));contrasts=target+noise@np.array([1.,-1.,-1.,1.])/4
            order=[1,-1,-1,1]
        else:
            order=rng.choice([-1.,1.],size=4)
            noise=rng.uniform(-e/2 if b=='STAT' else -e,e/2 if b=='STAT' else e,(4,2))
            contrasts=target+order*(noise[:,1]-noise[:,0])/(1 if b=='STAT' else 2)
            order=order.tolist()
        value=float(np.mean(contrasts));assert abs(value-target)<=e+1e-12
        out[a]={'value':value,'eps':e,'center':mu,'eta':eta,'contrasts':contrasts.tolist(),'order':order}
    return s,out
def available(cx):
    return np.array([s[3]==1 if cx=='incomplete_declared' else True for s in STATES]+[cx=='incomplete_declared'],bool)
def masks(cx,a,y):
    e=eps(cx,a);lo=y-e;hi=y+e
    U=np.zeros(N+1,bool);L=U.copy();E=U.copy();K=U.copy()
    for i in range(N+1):
        typ,p=pred(cx,i,a)
        if i!=OTHER:
            if a=='STAT':E[i]=True
            else:
                v=center(STATES[i],a);w=radius(a);E[i]=(v-w<=hi and lo<=v+w)
        if typ=='unknown':U[i]=True;continue
        U[i]=(p[0]<=hi and lo<=p[1])
        L[i]=typ=='exact' and U[i]
        K[i]=typ=='exact' and p[0]<=lo and hi<=p[1]
    assert np.all(~K|L) and np.all(~L|E) and np.all(~E|U)
    return U,L,E,K
def labels_count(A):
    q=np.asarray(A,bool);return q[...,:N].reshape(*q.shape[:-1],27,2).any(-1).sum(-1)+q[...,OTHER].astype(int)
def labels_set(A):return {LABELS[i] for i in np.flatnonzero(A)}
def precompute(cx):
    result={}
    for a in ACTIONS:
        ends=[];e=eps(cx,a);ys=[];finite=[]
        for i in range(N+1):
            k,p=pred(cx,i,a)
            if p is None:
                ys.extend([0.,0.,0.]);finite.extend([False]*3)
            else:
                ends.extend([p[0]-e,p[1]+e]);mid=(p[0]+p[1])/2;d=(p[1]-p[0])/4+e/2
                ys.extend([mid-d,mid,mid+d]);finite.extend([True]*3)
        endpoints=sorted(set(ends)) or [0.]
        # Direct interval sweep evaluates boundaries; all unknown can survive outside finite intervals.
        worst=np.array([masks(cx,a,y)[0] for y in endpoints])
        m=[masks(cx,a,y) for y in ys]
        L=np.array([z[1] for z in m]);K=np.array([z[3] for z in m])
        L[~np.array(finite)]=False;K[~np.array(finite)]=False
        result[a]={'worst':worst,'L':L,'K':K}
    return result
def score(pre,a,U,L,K,sample,joint):
    if sample is None:ids=np.flatnonzero(U).tolist()
    else:ids=list(sample)
    scope=np.zeros(N+1,bool);scope[ids]=True
    w=int(np.max(labels_count(pre[a]['worst']&scope)))
    if not joint or not ids:return w,0,0,len(ids)
    si=np.array([3*i+j for i in ids for j in range(3)],int)
    lu=~(pre[a]['L'][si]&L&scope).any(1);ku=~(pre[a]['K'][si]&K&scope).any(1)
    return w,int(lu.sum()),int(ku.sum()),len(ids)
def objective(v):
    w,l,k,nn=v
    # denominator 3*nn equal across actions at each decision
    return w*(3*nn)+4*(l+k)
def status(U,L,E,K,truth,blocked=False):
    ul=labels_set(U);ll=labels_set(L);kl=labels_set(K);label=tuple(truth[:3])
    answer=next(iter(ul)) if len(ul)==1 and L.any() and not blocked and ('UNKNOWN',) not in ul else None
    kanswer=answer if answer is not None and K.any() else None
    sidx=STATES.index(tuple(truth)) if tuple(truth) in STATES else None
    return {'U':np.flatnonzero(U).tolist(),'L':np.flatnonzero(L).tolist(),'E':np.flatnonzero(E).tolist(),'K':np.flatnonzero(K).tolist(),
            'upper_labels':len(ul),'lower_labels':len(ll),'contained_labels':len(kl),'answer_L':list(answer) if answer is not None else None,
            'answer_K':list(kanswer) if kanswer is not None else None,'correct_L':answer==label,'false_L':answer is not None and answer!=label,
            'correct_K':kanswer==label,'false_K':kanswer is not None and kanswer!=label,
            'truth_state_exists':sidx is not None,'truth_state_retained':bool(sidx is not None and U[sidx]),'truth_label_retained':label in ul,
            'unknown_retained':bool(U[OTHER]),'blocked':blocked}
def plan(split,rep,cx,truth,obs,policy,pre,M,timing):
    initial=available(cx);U=initial.copy();L=initial.copy();L[OTHER]=False;E=L.copy();K=L.copy()
    # Shared uniform draws for all MC weights; no latent identity accessible.
    rng=np.random.default_rng(np.random.SeedSequence([SEED,2,('CAL','HELD','STRESS').index(split),rep]))
    unif=rng.random((4,8));history=[];records=[];evaluations=0;draws=0;tplan=0;tupdate=0
    for step in range(4):
        t0=time.perf_counter_ns();choices=[a for a in ACTIONS if a not in history];scores=None
        if policy=='FIX_MAIN':action=('XM','YM','HM','CAL')[step]
        elif policy=='FIX_AUX':action=('XA','YA','HA','CAL')[step]
        elif policy=='OBS_ONLY':action=('O','O2','O3','O4')[step]
        elif policy=='RANDOM':action=choices[min(len(choices)-1,int(unif[step,0]*len(choices)))]
        elif not U.any():action=choices[0]
        else:
            ids=np.flatnonzero(U);sample=None
            if policy.startswith('MC'):
                if policy=='MC_PRIOR8':weight=np.array([6 if i!=OTHER and (STATES[i][3]==1 or STATES[i][:3]==(0,0,0)) else 1 for i in ids],float)
                elif policy=='MC_DUP8':weight=np.array([3 if i!=OTHER and STATES[i][3]==1 else 1 for i in ids],float)
                else:weight=np.ones(len(ids))
                cdf=np.cumsum(weight)/sum(weight);cdf[-1]=1
                sample=ids[np.searchsorted(cdf,unif[step],side='right')].tolist();draws+=8
            joint=policy!='EXACT_U';scores={a:score(pre,a,U,L,K,sample,joint) for a in choices};evaluations+=len(choices)*(len(ids) if sample is None else len(sample))
            action=min(choices,key=lambda q:(objective(scores[q]),q))
        tplan+=time.perf_counter_ns()-t0
        history.append(action);t0=time.perf_counter_ns()
        uu,ll,ee,kk=M[action];U&=uu;L&=ll;E&=ee;K&=kk
        assert np.all(~K|L) and np.all(~L|E) and np.all(~E|U)
        tupdate+=time.perf_counter_ns()-t0
        records.append({'action':action,'scores':scores,'U':np.flatnonzero(U).tolist(),'L':np.flatnonzero(L).tolist(),'E':np.flatnonzero(E).tolist(),'K':np.flatnonzero(K).tolist()})
    timing.append({'split':split,'rep':rep,'context':cx,'policy':policy,'planning_ns':tplan,'update_ns':tupdate,'evaluations':evaluations,'draws':draws})
    return {'policy':policy,'actions':history,'records':records,'cost_readings':32,'evaluations':evaluations,'draws':draws}|status(U,L,E,K,truth,cx=='incomplete_declared')
def main():
    p=argparse.ArgumentParser();p.add_argument('--core',required=True);p.add_argument('--output',required=True);p.add_argument('--timings',required=True);a=p.parse_args()
    assert sha(a.core)==CORE_SHA and sha(Path(__file__).parent/'PROTOCOL_S128_C_FR.md')==PROTO_SHA
    allgroups=[];timing=[];prepare={cx:precompute(cx) for cx in set(CONTEXTS+STRESS)}
    cal_scores=[]
    for split,rep,cx in groups():
        rows=[];pre=prepare[cx]
        for i in range(N):
            s,obs=obs_group(split,rep,cx,i);M={a:masks(cx,base(a),o['value']) for a,o in obs.items()}
            pp=[] if split=='CAL' else [plan(split,rep,cx,s,obs,p,pre,M,timing) for p in POLICIES]
            if split=='HELD':assert all(x['truth_state_retained'] and not x['false_L'] and not x['false_K'] for x in pp)
            rows.append({'state_index':i,'truth':list(s),'observations':obs,'policies':pp})
        stat_score=max(abs(w['observations']['STAT']['value']-center(STATES[w['state_index']],'STAT')) for w in rows)
        if split=='CAL':cal_scores.append(stat_score)
        allgroups.append({'split':split,'rep':rep,'context':cx,'group':f'{split}|{rep}','stat_score':stat_score,'worlds':rows})
        if len(allgroups)%6==0:print('groups',len(allgroups),flush=True)
    rank=math.ceil((len(cal_scores)+1)*.8);width=sorted(cal_scores)[rank-1]
    # Width is frozen by calibration split only; coverage reports are independent groups.
    for g in allgroups:
        g['stat_group_covered']=g['stat_score']<=width
        g['stat_worlds_covered']=sum(abs(w['observations']['STAT']['value']-center(STATES[w['state_index']],'STAT'))<=width for w in g['worlds'])
        g['stat_worlds_contained']=sum(abs(w['observations']['STAT']['value']-center(STATES[w['state_index']],'STAT'))+eps(g['context'],'STAT')<=width for w in g['worlds'])
    out={'core_sha256':CORE_SHA,'protocol_sha256':PROTO_SHA,'calibration':{'rank':rank,'n':len(cal_scores),'alpha':.2,'width':width,'scores':cal_scores,'scope':'statistical envelope only, not deterministic U/L/K'},'groups':allgroups}
    dump(a.output,out);dump(a.timings,{'scope':'non-deterministic monotonic wall planning/update only','records':timing});print('done',len(allgroups),len(timing),flush=True)
if __name__=='__main__':main()
