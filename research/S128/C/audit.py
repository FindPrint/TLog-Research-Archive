"""Independent audit: declared set geometry, plan scores, strict V3.6.4 API, calibrated-envelope distinction."""
import argparse,json,collections,math,itertools,sys,importlib.util
from fractions import Fraction as F
from pathlib import Path
import numpy as np
from run import STATES,POLICIES,ACTIONS,OTHER,N,CONTEXTS,STRESS,SEED,CORE_SHA,PROTO_SHA,sha
C=collections.Counter()
LABELS=[s[:3] for s in STATES]+[('UNKNOWN',)]
def ck(k,v):
    assert bool(v),k;C[k]+=1
def center(s,a):
    x,y,h,g=s;return {'XM':g*x,'YM':g*y,'HM':g*h,'XA':x,'YA':y,'HA':h,'CAL':g,'O':0,'STAT':x+y+h}[a]
def ep(cx,a):return .05 if a=='CAL' else .35 if cx=='wide_aux' and a in ('XA','YA','HA') else .06
def rad(a):return .2 if a=='CAL' else .3
def base(a):return 'O' if a.startswith('O') else a
def pred(cx,i,a):
    if i==OTHER or a=='STAT':return 'unknown',None
    s=STATES[i];k='exact';r=rad(a);effect=s[{'XA':0,'YA':1,'HA':2}.get(a,0)]
    if cx=='outer' and s[3]==2 and a in ('XM','YM','HM'):k='outer';r=.75
    if cx=='missing' and ((s[3]==2 and a in ('XM','YM','HM')) or (a in ('XA','YA','HA') and abs(effect)==1)):return 'unknown',None
    mu=center(s,a);return k,(mu-r,mu+r)
def geometry(cx,a,y):
    e=ep(cx,a);lo=y-e;hi=y+e;U=set();L=set();E=set();K=set()
    for i in range(N+1):
        k,p=pred(cx,i,a)
        if i!=OTHER and (a=='STAT' or max(center(STATES[i],a)-rad(a),lo)<=min(center(STATES[i],a)+rad(a),hi)):E.add(i)
        if p is None:U.add(i);continue
        if max(lo,p[0])<=min(hi,p[1]):
            U.add(i)
            if k=='exact':
                L.add(i)
                if lo>=p[0] and hi<=p[1]:K.add(i)
    ck('coordinate_K_L_E_U',K<=L<=E<=U)
    return U,L,E,K
def projection(ids):return {LABELS[i] for i in ids}
def score(cx,a,U,L,K,sample,joint):
    # Exact evaluation by direct endpoint sets (independent of precomputed NumPy masks).
    # Closed floating intervals are tested using the same reported observation center
    # convention to avoid incorrectly turning a one-ulp boundary into a containment.
    ids=sorted(U) if sample is None else sample
    scope=set(ids);e=ep(cx,a);ends=set()
    for i in scope:
        k,p=pred(cx,i,a)
        if p is not None:ends|={p[0]-e,p[1]+e}
    if not ends:ends={0.}
    # Include every candidate endpoint of the declared catalogue, not only the sample.
    # This reproduces the primary convention at floating endpoint rounding.
    for i in range(N+1):
        _,p=pred(cx,i,a)
        if p is not None:ends|={p[0]-e,p[1]+e}
    worst=max(len(projection(geometry(cx,a,x)[0]&scope)) for x in ends)
    if not joint or not ids:return [worst,0,0,len(ids)]
    l=k=0
    for i in ids:
        typ,p=pred(cx,i,a)
        if p is None:l+=3;k+=3;continue
        mid=(p[0]+p[1])/2;d=(p[1]-p[0])/4+e/2
        for z in (mid-d,mid,mid+d):
            _,ll,_,kk=geometry(cx,a,z);l+=int(not (ll&L&scope));k+=int(not (kk&K&scope))
    return [worst,l,k,len(ids)]
def objective(v):return v[0]*3*v[3]+4*(v[1]+v[2])
def load(path):
    ck('core_sha',sha(path)==CORE_SHA)
    spec=importlib.util.spec_from_file_location('s128_audit_core',str(path));m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m);return m
def meta(basis):return {'basis':basis,'unit':'u','support':'slots','provenance':'synthetic declaration'}
def core_request(m,cx,actions,obs,duplicate=False):
    incomplete=cx=='incomplete_declared'
    coord=[{'id':a,'level':'micro','scale':'micro','role':'probe','field':None,'backend':'external','kind':'numeric','quantity_type':'contrast','unit':'u','support':'slots'} for a in actions]
    observations={a:{'status':'declared_bound','provenance':'synthetic bounded instrument','bounds':[obs[a]['value']-obs[a]['eps'],obs[a]['value']+obs[a]['eps']],
        'available_at_exclusive':128,'resolution_declared':True,'independence_declared':False} for a in actions}
    rows=[];metas={}
    for i in range(N+1):
        if incomplete:
            if i!=OTHER and STATES[i][3]!=1:continue
        elif i==OTHER:continue
        predictions={};mm={}
        for q in actions:
            kind,b=pred(cx,i,base(q))
            if b is None:continue
            predictions[q]={'status':'declared_bound','provenance':'synthetic model box','bounds':list(b),'fidelity':'robust_exact' if kind=='exact' else 'fast_outer_envelope'}
            mm[q]=meta('declared_model_box')
        for suff in ('','_copy') if duplicate and i!=OTHER and STATES[i][3]==1 else ('',):
            name=f'H{i:02}'+suff;rows.append({'id':name,'labels':{'mechanism':','.join(map(str,LABELS[i]))},'predictions':predictions});metas[name]=mm
    contract={'schema':'tlog-finite-inverse-certificate-v1','scope':'DECLARED_FINITE_RECTANGULAR_CATALOG_ONLY','provenance':'synthetic model','scope_description':'finite Cartesian model'}
    contract.update({k:True for k in m._S120_REQUIRED_GUARANTEES})
    contract['finite_catalog_scope_complete_declared']=not incomplete
    uncertainty={'schema':'tlog-finite-inverse-uncertainty-v1','available_at_exclusive':0,'provenance':'synthetic independent interval declarations',
        'catalog_scope_complete_declared':not incomplete,'observation_metadata':{a:meta('instrument_interval') for a in actions},'prediction_metadata':metas}
    return {'schema':'tlog-finite-inverse-v1','cutoff_exclusive':128,'questions':['mechanism'],'coordinates':coord,'observations':observations,
      'views':[{'id':'v','coordinates':actions,'extends':[]}],'catalog':{'id':'s128-fixture','provenance':'synthetic declared catalogue','available_at_exclusive':0,'frozen_before_observation_declared':True,'hypotheses':rows},
      'certificate_contract':contract,'uncertainty_contract':uncertainty,'mc':{'draws':8,'seed':128}}
def core_stat(m,obs,width):
    coordinate={'id':'s','level':'micro','scale':'micro','role':'probe','field':None,'backend':'external','kind':'numeric','quantity_type':'contrast','unit':'u','support':'slots'}
    y=obs['STAT']['value'];e=obs['STAT']['eps'];o={'status':'declared_bound','provenance':'bounded instrument interval','bounds':[y-e,y+e],'available_at_exclusive':128,'resolution_declared':True,'independence_declared':False}
    hs=[];pm={}
    for i,s in enumerate(STATES):
        mu=center(s,'STAT');name=f'H{i:02}'
        hs.append({'id':name,'labels':{'mechanism':','.join(map(str,s[:3]))},'predictions':{'s':{'status':'declared_bound','provenance':'CAL group envelope','bounds':[mu-width,mu+width]}}})
        pm[name]={'s':meta('group_calibrated_envelope')|{'calibration':{'group_unit':'independent synthetic group','split_provenance':'12 CAL groups before HELD','n_calibration_groups':12,'rank':11,'alpha':'0.2','exchangeability_declared':True,'frozen_before_observation_declared':True,'simultaneous_coordinates':['s']}}}
    req={'schema':'tlog-finite-inverse-v1','cutoff_exclusive':128,'questions':['mechanism'],'coordinates':[coordinate],'observations':{'s':o},'views':[{'id':'v','coordinates':['s'],'extends':[]}],
       'catalog':{'id':'stat-fixture','provenance':'statistical envelope','available_at_exclusive':0,'frozen_before_observation_declared':True,'hypotheses':hs},
       'uncertainty_contract':{'schema':'tlog-finite-inverse-uncertainty-v1','available_at_exclusive':0,'provenance':'CAL envelope only','catalog_scope_complete_declared':True,'observation_metadata':{'s':meta('instrument_interval')},'prediction_metadata':pm}}
    r=m.finite_inverse_catalog(req)['uncertainty']['views']['v'];expected=[f'H{i:02}' for i,s in enumerate(STATES) if center(s,'STAT')-width<=y-e and y+e<=center(s,'STAT')+width]
    ck('core_group_calibration_not_K',r['robust_contained_ids']==[] and r['statistical_envelope_contained_ids']==expected)
def main():
    p=argparse.ArgumentParser();p.add_argument('--results',required=True);p.add_argument('--summary',required=True);p.add_argument('--core',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    j=json.loads(Path(a.results).read_text());summary=json.loads(Path(a.summary).read_text());groups=j['groups'];m=load(a.core)
    ck('hashes',j['protocol_sha256']==PROTO_SHA==sha(Path(__file__).parent/'PROTOCOL_S128_C_FR.md') and summary['source_sha256']==sha(a.results))
    ck('group_count',len(groups)==48 and len(set(g['group'] for g in groups))==48)
    # Exact SCM counterexample with dependent exogenous residuals, no observational causal inference.
    for aa,bb,h,g in STATES:
        for x,y,z in itertools.product(map(F,(-2,0,1)),repeat=3):
            e=z/g-aa*x-bb*y-h*x*y
            def obs(X,Y):return g*(aa*X+bb*Y+h*X*Y+e)
            ck('SCM_observational_alias',obs(x,y)==z)
            ck('SCM_main_intervention',(obs(1,0)-obs(-1,0))/2==g*aa and (obs(0,1)-obs(0,-1))/2==g*bb)
            ck('SCM_factorial_intervention',(obs(1,1)-obs(1,-1)-obs(-1,1)+obs(-1,-1))/4==g*h)
    cal=[];api_calls=0
    for g in groups:
        cx=g['context'];split=g['split'];rep=g['rep']
        ck('factorial_context',cx==('nominal' if split=='CAL' else CONTEXTS[rep%4] if split=='HELD' else STRESS[rep//4]))
        ck('world_count',len(g['worlds'])==54 and [w['state_index'] for w in g['worlds']]==list(range(54)))
        if split!='CAL':
            for p in POLICIES:ck('first_action_independent_truth',len({q['actions'][0] for w in g['worlds'] for q in w['policies'] if q['policy']==p})==1)
        stat_score=0
        for w in g['worlds']:
            i=w['state_index'];s=STATES[i];truth=tuple(w['truth']);o=w['observations']
            ck('truth_fixture',truth==((s[0],s[1],2,s[3]) if cx=='outside_class' and s[2]==1 else s))
            for aa,v in o.items():
                b=base(aa);mu=center(truth,b)
                if cx=='hidden_gain' and b in ('XM','YM','HM'):mu=-mu
                if cx in ('hidden_gain','outside_class') and b=='STAT':mu+=1
                ck('obs_declared_center',mu==v['center'] and v['eps']==ep(cx,b))
                ck('instrument_bound',abs(v['value']-mu-v['eta'])<=v['eps']+1e-12 and abs(v['eta'])<=rad(b)/2+1e-12)
                ck('eight_reading_aggregate',(len(v['contrasts'])==2 if b in ('HA','HM') else len(v['contrasts'])==4) and abs(np.mean(v['contrasts'])-v['value'])<1e-12)
            stat_score=max(stat_score,abs(o['STAT']['value']-center(s,'STAT')))
            M={a:geometry(cx,base(a),v['value']) for a,v in o.items()}
            for q in w['policies']:
                pol=q['policy'];ck('equal_cost',q['cost_readings']==32 and len(q['actions'])==len(set(q['actions']))==4)
                known=set(i for i,s in enumerate(STATES) if cx!='incomplete_declared' or s[3]==1);U0=known|({OTHER} if cx=='incomplete_declared' else set());L=known.copy();E=L.copy();K=L.copy();U=U0.copy();remaining=list(ACTIONS)
                rng=np.random.default_rng(np.random.SeedSequence([SEED,2,('CAL','HELD','STRESS').index(split),rep]));unif=rng.random((4,8))
                for k,(aa,step) in enumerate(zip(q['actions'],q['records'])):
                    ck('record_action',aa==step['action'])
                    if pol=='RANDOM':ck('random_choice',aa==remaining[min(len(remaining)-1,int(unif[k,0]*len(remaining)))])
                    # Independent scores for the representative states in one group per context.
                    if pol in ('EXACT_U','JOINT_EXACT','MC8_JOINT','MC_PRIOR8','MC_DUP8') and U and i in (0,26,53) and ((split=='HELD' and rep<4) or (split=='STRESS' and rep in (0,4,8))):
                        ids=sorted(U);sample=None
                        if pol.startswith('MC'):
                            weights=np.array([6 if z!=OTHER and (STATES[z][3]==1 or STATES[z][:3]==(0,0,0)) else 1 for z in ids],float) if pol=='MC_PRIOR8' else np.array([3 if z!=OTHER and STATES[z][3]==1 else 1 for z in ids],float) if pol=='MC_DUP8' else np.ones(len(ids))
                            cdf=np.cumsum(weights)/sum(weights);cdf[-1]=1.;sample=[ids[jj] for jj in np.searchsorted(cdf,unif[k],side='right')]
                        scores={a0:score(cx,a0,U,L,K,sample,pol!='EXACT_U') for a0 in remaining}
                        ck('plan_scores',scores==step['scores'])
                        ck('plan_choice',aa==min(remaining,key=lambda a0:(objective(scores[a0]),a0)))
                        if pol in ('EXACT_U','JOINT_EXACT'):
                            dup=set(z for z in ids for _ in range(3 if z!=OTHER and STATES[z][3]==1 else 1))
                            ck('exact_duplicate_projection',dup==U and projection(dup)==projection(U))
                    if aa in remaining:remaining.remove(aa)
                    uu,ll,ee,kk=M[aa];U&=uu;L&=ll;E&=ee;K&=kk
                    ck('record_sets',step['U']==sorted(U) and step['L']==sorted(L) and step['E']==sorted(E) and step['K']==sorted(K))
                    ck('nested_K_L_E_U',K<=L<=E<=U)
                ul=projection(U);label=truth[:3];answer=next(iter(ul)) if len(ul)==1 and L and cx!='incomplete_declared' and ('UNKNOWN',) not in ul else None
                ka=answer if K else None
                ck('label_K_L',q['answer_L']==(list(answer) if answer is not None else None) and q['answer_K']==(list(ka) if ka is not None else None))
                ck('flags',q['correct_L']==(answer==label) and q['correct_K']==(ka==label) and q['false_K']==(ka is not None and ka!=label))
                if split=='HELD':ck('truth_qualified',STATES.index(truth) in U and not q['false_K'] and not q['false_L'])
                if cx=='incomplete_declared':ck('unknown_blocks',OTHER in U and q['blocked'] and q['answer_L'] is None and q['answer_K'] is None)
                if pol=='OBS_ONLY':ck('observational_no_cause',len(ul)==(28 if cx=='incomplete_declared' else 27) and q['answer_L'] is None)
                if pol in ('EXACT_U','JOINT_EXACT') and i in (0,26,53) and ((split=='HELD' and rep<4) or (split=='STRESS' and rep in (0,4,8))):
                    r=m.finite_inverse_catalog(core_request(m,cx,q['actions'],o));api_calls+=1
                    v=r['views']['v'];unc=r['uncertainty']['views']['v'];fmt=lambda ids:[f'H{z:02}' for z in sorted(ids)]
                    ck('core_U',v['not_excluded_ids']==fmt(U) and unc['possible_ids']==fmt(U))
                    # Incomplete declared scope blocks robust witnesses even for geometrically contained known boxes.
                    ck('core_L',v['fully_tested_compatible_ids']==fmt(L))
                    ck('core_K',unc['robust_contained_ids']==([] if cx=='incomplete_declared' else fmt(K)))
                    cert=v['questions']['mechanism']['conditional_certificate']
                    ck('core_label',cert['answer']==(','.join(map(str,answer)) if answer is not None else None))
                    dup=m.finite_inverse_catalog(core_request(m,cx,q['actions'],o,True));api_calls+=1
                    dupcert=dup['views']['v']['questions']['mechanism']['conditional_certificate']
                    ck('core_duplicate_label',all(cert[k]==dupcert[k] for k in ('status','answer','lower_labels','upper_labels')))
            if i in (0,53) and ((split=='HELD' and rep<4) or (split=='STRESS' and rep in (0,4,8))):
                core_stat(m,o,j['calibration']['width']);api_calls+=1
        ck('stat_group_score',abs(stat_score-g['stat_score'])<1e-12)
        if split=='CAL':cal.append(stat_score)
        ck('stat_group_coverage',g['stat_group_covered']==(stat_score<=j['calibration']['width']))
        ck('stat_world_coverage',g['stat_worlds_covered']==sum(abs(w['observations']['STAT']['value']-center(STATES[w['state_index']],'STAT'))<=j['calibration']['width'] for w in g['worlds']))
        ck('stat_containment',g['stat_worlds_contained']==sum(abs(w['observations']['STAT']['value']-center(STATES[w['state_index']],'STAT'))+.06<=j['calibration']['width'] for w in g['worlds']))
    rank=math.ceil((len(cal)+1)*.8);ck('CAL_rank_only',len(cal)==12 and rank==11 and sorted(cal)[rank-1]==j['calibration']['width'])
    held=[g for g in groups if g['split']=='HELD']
    for p in ('JOINT_EXACT','MC8_JOINT','FIX_MAIN','FIX_AUX'):
        per=[]
        for g in held:
            d=[]
            for w in g['worlds']:
                q={z['policy']:z for z in w['policies']};d.append(int(q[p]['correct_K'])-int(q['EXACT_U']['correct_K']))
            per.append(sum(d)/len(d))
        r=np.array(per);rng=np.random.default_rng(12863025);draw=r[rng.integers(24,size=(2000,24))].mean(1);q=np.percentile(draw,[100*.05/8,100*(1-.05/8)])
        out=summary['primary_gates_K'][p+'-EXACT_U'];ck('gate_gain',abs(r.mean()-out['gain'])<1e-12);ck('gate_bounds',np.max(abs(q-out['bounds']))<1e-12);ck('gate_pass',bool(q[0]>0)==out['passes'])
    out={'checks':dict(C),'total':sum(C.values()),'core_api_calls':api_calls,'source_sha256':sha(a.results),'summary_sha256':sha(a.summary)}
    Path(a.output).write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(out)
if __name__=='__main__':main()
