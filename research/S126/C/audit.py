"""Independent exact box update, policy terminal verification, F3 and classifier scores."""
import argparse,collections,itertools,json,math
from pathlib import Path
import numpy as np
import run
from run import STATES,ACTIONS,FIELDS,sha,load,group,specs,clean
C=collections.Counter()
def ck(k,x):
    assert bool(x),k;C[k]+=1
def direction(a):return int(a.startswith('Y'))
def shifted(d,k):
    if k==0:return d
    return np.r_[np.zeros(k),d[:-k]]
def actual(state,a,cx):
    return STATES[state][1-direction(a) if cx=='hidden_swap' else direction(a)]
def main():
    p=argparse.ArgumentParser();p.add_argument('--core',required=True);p.add_argument('--evidence',required=True);p.add_argument('--results',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    j=json.loads(Path(a.evidence).read_text());r=json.loads(Path(a.results).read_text());groups=j['groups']
    ck('hash',j['core_sha256']==sha(a.core)==run.CORE_SHA and j['protocol_sha256']==sha(Path(__file__).parent/'PROTOCOL_S126_C_FR.md')==run.PROTO_SHA and r['input_sha256']==sha(a.evidence))
    ck('group_count',len(groups)==60 and len({g['group'] for g in groups})==60)
    ck('counts',j['semantic_batteries']==sum(g['semantic_batteries'] for g in groups)==12960 and j['unique_batteries']==sum(g['unique_batteries'] for g in groups))
    for index,g in enumerate(groups):
        spec=specs()[index];ck('split_rep',(g['split'],g['rep'])==spec)
        cx,rho,x,y,opts=group(spec)
        ck('baseline_exact',g['baseline_sha256']==run.hashlib.sha256(np.column_stack((x,y)).astype('<f8').tobytes()).hexdigest())
        ck('rho',rho==g['rho'] and cx==g['context'] and .45<=abs(rho)<=.75)
        yy={};compat={}
        for action,o in g['evidence'].items():
            d=np.asarray(o['delta']);p0=np.asarray(o['ideal']);obs=np.asarray(o['responses']);eps=o['eps']
            expected=np.array([np.zeros(64),rho*d[1::2],rho*d[::2]])
            ck('ideal_model',np.array_equal(p0,expected))
            true=np.array([np.zeros(64),rho*d[1::2],rho*shifted(d,2 if cx=='outside_delay2' else 1)[1::2]])
            ck('noise_bound',np.max(abs(obs-true))<=eps+1e-12)
            ck('pair_alias',np.array_equal(p0[1],p0[2])==action.endswith('PAIR'))
            # Independent box intersection for every subset of *direction effect categories*, expanded to 9 states.
            mm=[]
            for k in range(1,4):
                for ss in itertools.combinations(range(3),k):
                    lo=np.max(p0[list(ss)]-eps,axis=0);hi=np.min(p0[list(ss)]+eps,axis=0)
                    if np.all(lo<=hi+1e-12):mm.append({i for i,s in enumerate(STATES) if s[direction(action)] in ss})
            compat[action]=mm
            yy[action]=(p0,obs,eps)
        # Verify direct observed alias: controls do not depend on state, responses depend on selected direction only.
        for action in ACTIONS:
            q=[z for z in g['rows'] if z['action']==action];ck('states',len(q)==9 and [z['state'] for z in q]==list(range(9)))
            for n in ('24','40','64'):
                ck('control_alias',all(z['views'][n]['control']==q[0]['views'][n]['control'] for z in q))
                for k in range(3):
                    s=[z['views'][n]['response'] for z in q if actual(z['state'],action,cx)==k]
                    ck('response_alias',len(s)==3 and all(x==s[0] for x in s))
                for z in q:
                    view=z['views'][n]
                    for role in ('response','control'):
                        ck('all_fields',set(view[role]['fields'])==set(FIELDS))
                        for f in view[role]['fields'].values():ck('typed_slots','value' in f and isinstance(f['status'],str) and 'unit' in f)
                    # direct fit independently via design and least squares
                    o=g['evidence'][action];nn=int(n);d=np.asarray(o['delta']);X=np.column_stack((d[1::2][:nn],d[::2][:nn]));y0=np.array(o['responses'][actual(z['state'],action,cx)][:nn])
                    coef=np.linalg.pinv(X)@y0
                    ck('direct_slopes',np.max(abs(coef-np.array([view['direct']['slope_now'],view['direct']['slope_delay']])))<1e-10)
        for pol in g['policies']:
            policy=pol['policy'];state=pol['state']
            if cx=='invalid_declared':ck('refusal',pol['status']=='REFUSED_C8' and pol['remaining'] is None and pol['actions']==[]);continue
            ck('cost',len(pol['actions'])==2 and len(set(pol['actions']))==2)
            cands=list(range(9));seed=[run.SEED,('DEV','HELD','STRESS').index(g['split']),g['rep'],state,('EXACT','MC4','MC16','FIX_PAIR','FIX_VAR','RANDOM','INCOMPLETE','UNSAFE_MC_VERIFY').index(policy)]
            rng=np.random.default_rng(np.random.SeedSequence(seed))
            if policy=='INCOMPLETE':cands=[i for i,s in enumerate(STATES) if 2 not in s]
            if policy=='UNSAFE_MC_VERIFY':cands=sorted(set(rng.choice(9,4,replace=True).tolist()))
            remaining=list(ACTIONS)
            for k,action in enumerate(pol['actions']):
                if policy in ('EXACT','MC4','MC16') and cands:
                    sample=cands if policy=='EXACT' else rng.choice(cands,4 if policy=='MC4' else 16,replace=True).tolist()
                    obj={aa:max(sum(s in z for s in sample) for z in compat[aa]) for aa in remaining}
                    ck('plan_score',obj==pol['planning'][k]['scores'])
                    ck('plan_choice',action==min(remaining,key=lambda aa:(obj[aa],aa)))
                elif policy=='RANDOM':ck('plan_random',action==str(rng.choice(remaining)))
                elif policy.startswith('FIX_'):ck('fixed_scheme',action==('X_' if k==0 else 'Y_')+('PAIR' if policy=='FIX_PAIR' else 'VAR'))
                p0,obs,eps=yy[action];actual_y=obs[actual(state,action,cx)]
                cands=[s for s in cands if np.all(abs(actual_y-p0[STATES[s][direction(action)]])<=eps+1e-12)]
                remaining.remove(action)
            ck('remaining_exact',cands==pol['remaining'])
            ck('flags',pol['retained']==(state in cands) and pol['correct_unique']==(cands==[state]) and pol['false_unique']==(len(cands)==1 and cands!=[state]))
            if g['split']!='STRESS' and policy not in ('INCOMPLETE','UNSAFE_MC_VERIFY'):
                ck('qualified_truth_retained',state in cands and not pol['false_unique'])
    # Selected independent actual frozen engine entries, including stress.
    load(a.core)
    for g in [groups[i] for i in (0,25,46,49,54)]:
      for action in ('X_PAIR','Y_VAR'):
       o=g['evidence'][action]
       for state in (0,4,8):
        row=next(z for z in g['rows'] if z['state']==state and z['action']==action)
        for n in (24,64):
         for role in ('control','response'):
          xx=np.array(o['control'] if role=='control' else o['responses'][actual(state,action,g['context'])])[:n]
          bb=run.M.s57_qualified_battery(np.ascontiguousarray(xx),backend='f3',order='ordered_time',dt=2.,clock_provenance='synthetic declared physical tick and sampling at odd ticks')
          prev=row['views'][str(n)][role]
          ck('battery_status',bb['status']==prev['status'])
          for f,t in bb['fields'].items():ck('actual_F3_fields',clean(t['value'])==prev['fields'][f]['value'] and t['status']==prev['fields'][f]['status'] and t['unit']==prev['fields'][f]['unit'])
    rows=[row|{'group':g['group'],'context':g['context']} for g in groups if g['split']=='HELD' for row in g['rows'] if row['action'].endswith('VAR')]
    y=np.array([z['label'] for z in rows]);gg=np.array([z['group'] for z in rows]);loss=lambda p:((np.eye(3)[y]-p)**2).sum(1)
    ck('held_group_count',len(set(gg))==24 and len(y)==432)
    for mode,m in r['models'].items():
      for typ,q in m.items():
        p0=np.asarray(q['probabilities']);ck('simplex',p0.shape==(432,3) and np.all(p0>=0) and np.allclose(p0.sum(1),1))
        ck('brier',abs(loss(p0).mean()-q['HELD']['brier'])<1e-12)
        ck('accuracy',np.mean(np.argmax(p0,axis=1)==y)==q['HELD']['accuracy'])
        if mode=='OBS29':
          for gr in sorted(set(gg)):
            for action in ('X_VAR','Y_VAR'):
                idx=np.array([(z['group'],z['action'])==(gr,action) for z in rows]);p1=p0[idx]
                ck('observational_prediction_alias',np.all(p1==p1[0]))
                ck('observational_alias_brier_bound',np.mean(loss(p0)[idx])>=2/3-1e-12)
    for a0,b0 in (('DIRECT','DIRECT+29'),('DIRECT+29','DIRECT+SIGN')):
      for typ in ('LR','ET'):
        p0=np.asarray(r['models'][a0][typ]['probabilities']);p1=np.asarray(r['models'][b0][typ]['probabilities'])
        dif=loss(p0)-loss(p1);per=np.array([dif[gg==g].mean() for g in sorted(set(gg))]);rng=np.random.default_rng(12663008)
        sample=per[rng.integers(len(per),size=(2000,len(per)))].mean(1);q=np.percentile(sample,[100*.05/8,100*(1-.05/8)])
        z=r['gates'][a0+'->'+b0][typ]
        ck('gate_gain',abs(per.mean()-z['gain'])<1e-12);ck('gate_bounds',np.max(abs(q-z['bounds']))<1e-12);ck('gate_pass',bool(q[0]>0)==z['passes'])
    for typ in ('LR','ET'):
        choice=min((m for m in r['models'] if m.startswith(('IND_','FAM_'))),key=lambda m:(r['models'][m][typ]['CAL']['brier'],m));ck('CAL_selection',choice==r['chosen_CAL'][typ])
    tests={}
    for label,x in [('short',np.arange(4.)),('constant',np.ones(64)),('gap',np.r_[np.ones(32),np.nan,np.ones(31)])]:
        q=run.M.s57_qualified_battery(x,backend='f3',order='ordered_time',dt=2.,clock_provenance='synthetic check')
        tests[label]=q['status'];ck('entry_refusal',not any(t['status'].startswith('AVAILABLE') for t in q['fields'].values()))
    out={'checks':dict(C),'total':sum(C.values()),'entry_statuses':tests,'input_sha256':sha(a.evidence),'results_sha256':sha(a.results)}
    Path(a.output).write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(out)
if __name__=='__main__':main()
