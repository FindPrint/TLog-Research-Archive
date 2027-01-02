"""S127-C: finite SCM benchmark, independent acquisition noise, L/E/U and exact vs MC planning."""
import argparse,collections,hashlib,itertools,json,math,time
from pathlib import Path
import numpy as np
SEED=12763017
CORE_SHA='cdad29e3536431c08cfa080cf4b96793baf575ba41c575f4fe096720e7acc5d4'
PROTO_SHA='1ae9f40cfdc4fcd34d06de60a26b21389c9d71078305be85a11f4e5e0c0f34c0'
STATES=list(itertools.product(range(-2,3),range(-2,3),(1,2)))
LABELS=[(a,b) for a,b,g in STATES]
ACTIONS=('CAL','O','XA','XM','YA','YM')
POLICIES=('EXACT','MC8','MC_PRIOR8','MC_ROW_DUP8','FIX_MAIN','FIX_AUX','RANDOM','OBS_ONLY')
CONTEXTS=('nominal','wide_aux','outer','missing')
STRESS=('hidden_gain','outside_gain','invalid_declared')
EPS0={'XM':.18,'YM':.18,'XA':.28,'YA':.28,'CAL':.12,'O':.2}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,o):Path(p).write_text(json.dumps(o,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
def groups():return [(split,i,context) for split,n in [('DEV',12),('HELD',24),('STRESS',12)] for i in range(n) for context in [(STRESS[i//4] if split=='STRESS' else CONTEXTS[i%4])]]
def means(state): 
    a,b,g=state
    return {'XM':g*a,'YM':g*b,'XA':a,'YA':b,'CAL':g,'O':0}
def prediction(context):
    c={a:[] for a in ACTIONS};bounds={a:[] for a in ACTIONS}
    for state in STATES:
        x,y,g=state
        for a,v in means(state).items():
            half=.05;kind='robust'
            if context=='outer':
                if a in ('XM','YM') and g==2:kind='outer';half=.65
                if (a=='XA' and abs(x)==2) or (a=='YA' and abs(y)==2):kind='outer';half=.45
            elif context=='missing':
                if (a in ('XM','YM') and g==2) or (a=='XA' and abs(x)==2) or (a=='YA' and abs(y)==2):kind='unknown'
            c[a].append(kind);bounds[a].append(None if kind=='unknown' else (v-half,v+half))
    eps=EPS0.copy()
    if context=='wide_aux':eps['XA']=eps['YA']=1.2
    return c,bounds,eps
def observations(split,rep,context,state_idx):
    # Independent outcome noise and randomized +/- intervention assignment by action and pair.
    # No policy RNG shares this seed or observes latent world index.
    rng=np.random.default_rng(np.random.SeedSequence([SEED,1,('DEV','HELD','STRESS').index(split),rep,state_idx]))
    state=STATES[state_idx]
    if context=='outside_gain':state=(*state[:2],3)
    mu=means(state)
    if context=='hidden_gain':mu['XM']*=-1;mu['YM']*=-1
    eps=prediction(context)[2];out={}
    for a in (*ACTIONS,'O2','O3'):
        base=a if a in ACTIONS else 'O'
        # Passive probe O uses measurement differences only, no intervention. Zero center by construction.
        d=rng.choice([-1,1],size=8)
        e0=rng.uniform(-eps[base]/2,eps[base]/2,8);e1=rng.uniform(-eps[base]/2,eps[base]/2,8)
        dif=mu[base]+d*(e1-e0);obs=float(np.mean(dif))
        assert abs(obs-mu[base])<=eps[base]+1e-12
        out[a]={'mean':obs,'epsilon':eps[base],'signed_pairs':dif.tolist(),'assignment':d.tolist(),'true_center':mu[base]}
    return state,out
def compat(obs,c,bounds):
    out={}
    for a,o in obs.items():
        base=a if a in ACTIONS else 'O';lo=o['mean']-o['epsilon'];hi=o['mean']+o['epsilon']
        L=set();E=set();U=set()
        for i,s in enumerate(STATES):
            v=means(s)[base];e=(v-.05<=hi and lo<=v+.05)
            if e:E.add(i)
            kind=c[base][i];b=bounds[base][i]
            possible=kind=='unknown' or (b[0]<=hi and lo<=b[1])
            if possible:U.add(i)
            if e and kind=='robust':L.add(i)
        assert L<=E<=U
        out[a]=(L,E,U)
    return out
def worst(ids,a,bounds,eps):
    # Closed 1D intervals: evaluate event starts before event ends at same coordinate.
    counts=collections.Counter();events=[]
    for i in ids:
        label=LABELS[i];b=bounds[a][i]
        if b is None:counts[label]+=1
        else:events.extend([(b[0]-eps[a],0,label),(b[1]+eps[a],1,label)])
    active=len(counts);maximum=active
    for _,kind,label in sorted(events):
        if kind==0:
            if not counts[label]:active+=1
            counts[label]+=1;maximum=max(maximum,active)
        else:
            counts[label]-=1
            if not counts[label]:active-=1
    return maximum
def labelset(ids):return sorted({LABELS[i] for i in ids})
def status(L,U,true_state,blocked=False):
    ls=labelset(L);us=labelset(U);truth=tuple(true_state[:2])
    answer=us[0] if L and len(us)==1 and not blocked else None
    return {'L':sorted(L),'U':sorted(U),'lower_labels':len(ls),'upper_labels':len(us),
            'answer':list(answer) if answer is not None else None,'correct_unique':answer==truth,
            'false_unique':answer is not None and answer!=truth,'state_truth_retained':tuple(true_state) in STATES and STATES.index(tuple(true_state)) in U,
            'truth_state_exists':tuple(true_state) in STATES,'label_truth_retained':truth in us,'blocked':blocked}
def policy_seed(split,rep,policy):
    return np.random.default_rng(np.random.SeedSequence([SEED,2,('DEV','HELD','STRESS').index(split),rep,POLICIES.index(policy)]))
def plan(split,rep,context,true_state,obs,c,bounds,eps,policy,timing):
    if context=='invalid_declared':
        return {'policy':policy,'status':'REFUSED_C8','actions':[],'cost_pairs':0,'correct_unique':False,'false_unique':False,'state_truth_retained':None,'label_truth_retained':None}
    rng=policy_seed(split,rep,policy)
    L=set(range(50));E=L.copy();U=L.copy();history=[];records=[];comparisons=0;sample_total=0;tplan=0;tupdate=0
    M=compat(obs,c,bounds)
    for k in range(3):
        t0=time.perf_counter_ns();choices=[a for a in ACTIONS if a not in history];scores=None
        if policy=='FIX_MAIN':action=('XM','YM','CAL')[k]
        elif policy=='FIX_AUX':action=('XA','YA','CAL')[k]
        elif policy=='OBS_ONLY':action=('O','O2','O3')[k]
        elif policy=='RANDOM':action=str(rng.choice(choices))
        elif not U:action=choices[0]
        else:
            ids=sorted(U)
            if policy!='EXACT':
                weights=np.array([8 if (STATES[i][:2]==(0,0) or STATES[i][2]==1) else 1 for i in ids],float) if policy=='MC_PRIOR8' else np.array([3 if STATES[i][2]==1 else 1 for i in ids],float) if policy=='MC_ROW_DUP8' else None
                ids=rng.choice(ids,8,replace=True,p=None if weights is None else weights/weights.sum()).tolist();sample_total+=8
            scores={a:worst(ids,a,bounds,eps) for a in choices};comparisons+=len(choices)*len(ids)
            action=min(choices,key=lambda a:(scores[a],a))
            if policy=='EXACT':
                dup=[i for i in ids for _ in range(3 if STATES[i][2]==1 else 1)]
                # Verification only, no actual planning cost included below; delay to after timestamp.
        tplan+=time.perf_counter_ns()-t0
        if policy=='EXACT' and scores is not None:
            assert scores=={a:worst(dup,a,bounds,eps) for a in choices}
        history.append(action);t0=time.perf_counter_ns();ll,ee,uu=M[action];L&=ll;E&=ee;U&=uu
        assert L<=E<=U
        tupdate+=time.perf_counter_ns()-t0
        records.append({'action':action,'scores':scores,'L':sorted(L),'E':sorted(E),'U':sorted(U)})
    timing.append({'split':split,'rep':rep,'context':context,'policy':policy,'planning_ns':tplan,'update_ns':tupdate,'interval_row_evaluations':comparisons,'draws':sample_total})
    result=status(L,U,true_state)
    return {'policy':policy,'status':'CONDITIONAL','actions':history,'records':records,'cost_pairs':24,'interval_row_evaluations':comparisons,'draws':sample_total,'E':sorted(E)}|result
def incomplete(true_state,obs,c,bounds):
    M=compat(obs,c,bounds);L={i for i,s in enumerate(STATES) if s[2]==1};U=L.copy()
    for a in ('XM','YM','O'):
        ll,ee,uu=M[a];L&=ll;U&=uu
    hyp=status(L,U,true_state);blocked=status(L,U,true_state,True)
    return {'ignored_declaration':hyp,'declared_incomplete':blocked,
            'explicit_OTHER':{'L':sorted(L),'U':sorted(U)+['OTHER'],'upper_labels':len(labelset(U))+1,'answer':None,'unknown_retained':True}}
def main():
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);p.add_argument('--timings',required=True);p.add_argument('--core',required=True);a=p.parse_args()
    assert sha(a.core)==CORE_SHA and sha(Path(__file__).parent/'PROTOCOL_S127_C_FR.md')==PROTO_SHA
    allgroups=[];timing=[]
    for split,rep,context in groups():
        c,bounds,eps=prediction(context);out=[]
        for state_idx in range(50):
            true_state,obs=observations(split,rep,context,state_idx)
            policies=[plan(split,rep,context,true_state,obs,c,bounds,eps,policy,timing) for policy in POLICIES]
            if split!='STRESS':
                assert all(q['state_truth_retained'] and not q['false_unique'] for q in policies)
            out.append({'state_index':state_idx,'true_state':list(true_state),'observations':obs,'policies':policies,'incomplete':None if context=='invalid_declared' else incomplete(true_state,obs,c,bounds)})
        allgroups.append({'split':split,'rep':rep,'context':context,'group':f'{split}|{rep}','worlds':out})
        if (len(allgroups)%6)==0:print('groups',len(allgroups),flush=True)
    dump(a.output,{'core_sha256':CORE_SHA,'protocol_sha256':PROTO_SHA,'groups':allgroups})
    dump(a.timings,{'scope':'actual perf_counter_ns for planner/update only; verification of duplicate invariance excluded; non-replayable timing','records':timing})
    print('done',len(allgroups),len(timing),flush=True)
if __name__=='__main__':main()
