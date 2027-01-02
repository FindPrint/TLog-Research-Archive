"""Independent finite compatibility, scores and representative frozen V3.6.3 API calls."""
import argparse,json,math,hashlib,collections,sys,importlib.util,itertools
from pathlib import Path
from fractions import Fraction as F
import numpy as np
from run import STATES,ACTIONS,POLICIES,CONTEXTS,STRESS,CORE_SHA,PROTO_SHA,SEED,sha
C=collections.Counter()
def ck(k,b):
    assert bool(b),k;C[k]+=1
def center(s,a):
    x,y,g=s
    return {'XM':g*x,'YM':g*y,'XA':x,'YA':y,'CAL':g,'O':0}[a]
def eps_for(cx,a):return {'XM':.18,'YM':.18,'XA':1.2 if cx=='wide_aux' else .28,'YA':1.2 if cx=='wide_aux' else .28,'CAL':.12,'O':.2}[a]
def prediction(s,a,cx):
    x,y,g=s;kind='robust';width=.05
    if cx=='outer':
        if a in ('XM','YM') and g==2:kind='outer';width=.65
        if (a=='XA' and abs(x)==2) or (a=='YA' and abs(y)==2):kind='outer';width=.45
    if cx=='missing' and ((a in ('XM','YM') and g==2) or (a=='XA' and abs(x)==2) or (a=='YA' and abs(y)==2)):
        return 'unknown',None
    m=center(s,a);return kind,(m-width,m+width)
def project(c):return {STATES[i][:2] for i in c}
def compat(obs,cx):
    M={}
    for action,o in obs.items():
        a=action if action in ACTIONS else 'O';e=eps_for(cx,a);m=o['mean'];L=set();E=set();U=set()
        for i,s in enumerate(STATES):
            d=center(s,a)
            # Independent interval intersection (closed).
            exact=max(d-.05,m-e)<=min(d+.05,m+e)
            if exact:E.add(i)
            k,p=prediction(s,a,cx)
            possible=p is None or max(p[0],m-e)<=min(p[1],m+e)
            if possible:U.add(i)
            if k=='robust' and exact:L.add(i)
        ck('L_E_U_coordinate',L<=E<=U)
        M[action]=L,E,U
    return M
def worst(ids,a,cx):
    # Independent direct endpoint enumeration, using set labels not multiplicities.
    ints=[];unknown=set();e=eps_for(cx,a)
    for i in ids:
        k,p=prediction(STATES[i],a,cx);lab=STATES[i][:2]
        if p is None:unknown.add(lab)
        else:ints.append((lab,p[0]-e,p[1]+e))
    return max([len(unknown)]+[len(unknown|{lab for lab,lo,hi in ints if lo<=v<=hi}) for v in set(x for p in ints for x in p[1:])])
def load(core):
    ck('core_digest',sha(core)==CORE_SHA)
    spec=importlib.util.spec_from_file_location('s127_audit_core',str(core));m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m);return m
def core_request(m,actions,obs,cx,duplicate=False,incomplete=False):
    coords=[];observed={};rows=[]
    for q in actions:
        a=q if q in ACTIONS else 'O';coords.append({'id':q,'level':'fixture','scale':'fixture','role':'probe','field':None,'backend':'external','quantity_type':'declared contrast','unit':'declared','kind':'numeric','support':'Cartesian finite synthetic bounds'})
        o=obs[q];observed[q]={'status':'declared_bound','provenance':'synthetic independent bounded pair errors','bounds':[o['mean']-o['epsilon'],o['mean']+o['epsilon']],'available_at_exclusive':128,'resolution_declared':True,'independence_declared':False}
    for i,s in enumerate(STATES):
        if incomplete and s[2]!=1:continue
        pred={}
        for q in actions:
            kind,b=prediction(s,q if q in ACTIONS else 'O',cx)
            if b is None:continue
            pred[q]={'status':'declared_bound','provenance':'synthetic fixture','bounds':list(b),'fidelity':'robust_exact' if kind=='robust' else 'fast_outer_envelope'}
        for suff in ('', '_copy') if duplicate and s[2]==1 else ('',):
            rows.append({'id':f'H{i:02d}'+suff,'labels':{'mechanism':f'{s[0]},{s[1]}'},'predictions':pred})
    ct={'schema':'tlog-finite-inverse-certificate-v1','scope':'DECLARED_FINITE_RECTANGULAR_CATALOG_ONLY','provenance':'synthetic condition','scope_description':'finite Cartesian boxes'}
    ct.update({k:True for k in m._S120_REQUIRED_GUARANTEES})
    if incomplete:ct['finite_catalog_scope_complete_declared']=False
    return {'schema':'tlog-finite-inverse-v1','cutoff_exclusive':128,'questions':['mechanism'],'coordinates':coords,'observations':observed,'views':[{'id':'all','coordinates':actions,'extends':[]}],
        'catalog':{'id':'s127-c','provenance':'synthetic finite condition','available_at_exclusive':0,'frozen_before_observation_declared':True,'hypotheses':rows},
        'certificate_contract':ct,'mc':{'draws':8,'seed':127}}
def root_alias():
    for i,(a,b,g) in enumerate(STATES):
        for x,y,z in itertools.product(map(F,[-2,0,1]),repeat=3):
            e=z/F(g)-a*x-b*y
            ck('observational_alias_exact',g*(a*x+b*y+e)==z)
            for delta in [F(-1),F(1)]:
                ck('causal_intervention_exact',g*(a*(x+delta)+b*y+e)-z==g*a*delta and g*(a*x+b*(y+delta)+e)-z==g*b*delta)
def main():
    p=argparse.ArgumentParser();p.add_argument('--core',required=True);p.add_argument('--results',required=True);p.add_argument('--summary',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    m=load(a.core);j=json.loads(Path(a.results).read_text());summary=json.loads(Path(a.summary).read_text());groups=j['groups']
    ck('manifest_hash',j['protocol_sha256']==PROTO_SHA==sha(Path(__file__).parent/'PROTOCOL_S127_C_FR.md') and summary['source_sha256']==sha(a.results))
    ck('groups',len(groups)==48 and len(set(g['group'] for g in groups))==48)
    root_alias()
    core_calls=0
    for g in groups:
        cx=g['context'];split=g['split'];rep=g['rep']
        ck('factorial',cx==(STRESS[rep//4] if split=='STRESS' else CONTEXTS[rep%4]))
        ck('worlds',len(g['worlds'])==50 and [w['state_index'] for w in g['worlds']]==list(range(50)))
        for policy in POLICIES:
            first={q['actions'][0] for w in g['worlds'] for q in w['policies'] if q['policy']==policy and q['actions']}
            ck('first_choice_independent_world',len(first)<=1)
        for w in g['worlds']:
            state=w['state_index'];truth=tuple(w['true_state']);obs=w['observations']
            ck('true_state',truth==((*STATES[state][:2],3) if cx=='outside_gain' else STATES[state]))
            for action,o in obs.items():
                aa=action if action in ACTIONS else 'O';mu=center(truth,aa)
                if cx=='hidden_gain' and aa in ('XM','YM'):mu*=-1
                ck('center',o['true_center']==mu);ck('noise_eps',o['epsilon']==eps_for(cx,aa))
                ck('signed_pair_assignment',len(o['signed_pairs'])==len(o['assignment'])==8 and set(o['assignment'])<={-1,1})
                ck('independent_pair_mean',abs(float(np.mean(o['signed_pairs']))-o['mean'])<1e-12 and np.max(np.abs(np.array(o['signed_pairs'])-mu))<=o['epsilon']+1e-12)
            M=compat(obs,cx)
            for q in w['policies']:
                pol=q['policy']
                if cx=='invalid_declared':
                    ck('refusal',q['status']=='REFUSED_C8' and not q['actions'] and q['cost_pairs']==0);continue
                ck('cost_equal',len(q['actions'])==len(set(q['actions']))==3 and q['cost_pairs']==24)
                L=set(range(50));E=L.copy();U=L.copy();remaining=list(ACTIONS)
                rng=np.random.default_rng(np.random.SeedSequence([SEED,2,('DEV','HELD','STRESS').index(split),rep,POLICIES.index(pol)]))
                for k,(qq,rec) in enumerate(zip(q['actions'],q['records'])):
                    ck('record_action',rec['action']==qq)
                    if pol=='RANDOM':ck('random_replay',qq==str(rng.choice(remaining)))
                    if pol in ('EXACT','MC8','MC_PRIOR8','MC_ROW_DUP8') and U:
                        sample=sorted(U)
                        if pol!='EXACT':
                            weights=np.array([8 if (STATES[i][:2]==(0,0) or STATES[i][2]==1) else 1 for i in sample],float) if pol=='MC_PRIOR8' else np.array([3 if STATES[i][2]==1 else 1 for i in sample],float) if pol=='MC_ROW_DUP8' else None
                            sample=rng.choice(sample,8,replace=True,p=None if weights is None else weights/weights.sum()).tolist()
                        # For representative worlds, re-evaluate all action scores via independent endpoint enumeration.
                        if state in (0,17,49):
                            score={aa:worst(sample,aa,cx) for aa in remaining}
                            ck('exact_or_mc_score',score==rec['scores']);ck('choice',qq==min(remaining,key=lambda aa:(score[aa],aa)))
                            if pol=='EXACT':
                                dup=[i for i in sample for _ in range(3 if STATES[i][2]==1 else 1)]
                                ck('duplicate_exact_invariance',score=={aa:worst(dup,aa,cx) for aa in remaining})
                    if qq in remaining:remaining.remove(qq)
                    ll,ee,uu=M[qq];L&=ll;E&=ee;U&=uu
                    ck('L_E_U_joint',L<=E<=U)
                    ck('exact_sets',rec['L']==sorted(L) and rec['E']==sorted(E) and rec['U']==sorted(U))
                label=truth[:2];ans=next(iter(project(U))) if len(project(U))==1 and L else None
                ck('projected_certificate',q['answer']==(list(ans) if ans is not None else None) and q['correct_unique']==(ans==label) and q['false_unique']==(ans is not None and ans!=label))
                ck('truth_label_state',q['label_truth_retained']==(label in project(U)) and q['state_truth_retained']==(truth in STATES and STATES.index(truth) in U))
                if split!='STRESS':ck('true_state_qualified',STATES.index(truth) in E and not q['false_unique'])
                if pol=='OBS_ONLY':ck('observation_nonidentifiability',L==E==U==set(range(50)) and ans is None)
                if state in (0,23,49) and ((split=='HELD' and rep<4) or (split=='STRESS' and rep in (0,4))) and pol in ('EXACT','FIX_MAIN') and split!='DEV':
                    req=core_request(m,q['actions'],obs,cx);v=m.finite_inverse_catalog(req)['views']['all'];core_calls+=1
                    ck('core_L_U',v['fully_tested_compatible_ids']==[f'H{i:02d}' for i in sorted(L)] and v['not_excluded_ids']==[f'H{i:02d}' for i in sorted(U)])
                    cert=v['questions']['mechanism']['conditional_certificate']
                    ck('core_label',cert['answer']==(f'{ans[0]},{ans[1]}' if ans is not None else None))
                    dup=m.finite_inverse_catalog(core_request(m,q['actions'],obs,cx,duplicate=True))['views']['all']['questions']['mechanism']['conditional_certificate'];core_calls+=1
                    ck('core_dup_semantic',all(cert[k]==dup[k] for k in ('answer','status','lower_labels','upper_labels')))
                    no=m.finite_inverse_catalog(core_request(m,q['actions'],obs,cx,incomplete=True))['views']['all']['questions']['mechanism']['conditional_certificate'];core_calls+=1
                    ck('core_incomplete_block',no['answer'] is None and no['status']=='ABSTAIN_UNVALIDATED_DECLARATIONS')
            # Incomplete catalogue stress, reconstruct fixed three measurements.
            if cx!='invalid_declared':
                L={i for i,s in enumerate(STATES) if s[2]==1};U=L.copy()
                for q in ('XM','YM','O'):ll,ee,uu=M[q];L&=ll;U&=uu
                r=w['incomplete'];ck('incomplete_sets',r['ignored_declaration']['L']==sorted(L) and r['ignored_declaration']['U']==sorted(U))
                ck('incomplete_abstention',r['declared_incomplete']['answer'] is None and r['explicit_OTHER']['answer'] is None and 'OTHER' in r['explicit_OTHER']['U'])
    # Independent pre-gelled group bootstrap tests.
    held=[g for g in groups if g['split']=='HELD']
    for pol in ('MC8','FIX_MAIN','FIX_AUX'):
        vals=[]
        for g in held:
            d=[]
            for w in g['worlds']:
                z={q['policy']:q['correct_unique'] for q in w['policies']};d.append(int(z[pol])-int(z['EXACT']))
            vals.append(sum(d)/len(d))
        r=np.array(vals);rng=np.random.default_rng(12763020);draw=r[rng.integers(24,size=(2000,24))].mean(1);bounds=np.percentile(draw,[100*.05/6,100*(1-.05/6)])
        g=summary['gates'][pol+'-EXACT']
        ck('gate_gain',abs(r.mean()-g['gain'])<1e-12);ck('gate_bounds',np.max(abs(bounds-g['bounds']))<1e-12);ck('gate_pass',bool(bounds[0]>0)==g['passes'])
    out={'checks':dict(C),'total':sum(C.values()),'core_calls':core_calls,'source_sha256':sha(a.results),'summary_sha256':sha(a.summary)}
    Path(a.output).write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(out)
if __name__=='__main__':main()
