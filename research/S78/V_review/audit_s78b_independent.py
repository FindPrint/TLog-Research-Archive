#!/usr/bin/env python3
"""Verify S78-B archive without importing original runner or fitting HELD."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
from pathlib import Path
from functools import lru_cache
import argparse, json, hashlib, math
import numpy as np
from scipy.special import expit, logsumexp
from scipy.stats import norm,rankdata

FIELD_ORDER=["Higuchi","Katz","Petrosian","Sevcik","BoxCounting","DFA_Dim","PermutationEntropy",
"CorrelationD2","InformationD1","TwoNN","VisibilityGraph","FisherInfo","LevinaBickel","PCAIntrinsic95","LocalPCA",
"GraphDimension","MFA_Dim","LZ76_Witness","SpectralBeta","SpectralR2","SpectralDimension",
"SpectralDimensionBruteInfo","SpectralRegime","Hurst","HurstRS_Raw","SampleEn","MaxLyapunov",
"MultifractalDeltaAlpha","SingularityFmax"]
class Audit:
    def __init__(self):self.n=0
    def check(self,ok,msg):
        self.n+=1
        if not ok:raise AssertionError(msg)
    def close(self,x,y,msg,tol=1e-10):
        self.check(np.shape(x)==np.shape(y) and np.allclose(x,y,rtol=tol,atol=tol,equal_nan=True),msg)

def audit(bank):
    c=Audit()
    read=lambda f:json.loads((bank/f).read_text())
    sha=lambda f:hashlib.sha256((bank/f).read_bytes()).hexdigest()
    p,fit,ref,rows,preds,rs=(read(f) for f in ('protocol.json','fit.json','REF.json','HELD.json','predictions.json','results.json'))
    fs=fit['fits']; thresholds=fit['confidence_threshold']
    for k,f in [('protocol_sha','protocol.json'),('script_sha','s78b.py'),('REF_sha','REF.json'),('DEV_sha','DEV.json'),('CAL_sha','CAL.json'),('source_sha','monolith.py')]:
        if (bank/f).exists():c.check(sha(f)==fit[k],f'fit freeze {f}')
    for k,f in [('fit_sha','fit.json'),('prediction_sha','predictions.json'),('held_sha','HELD.json')]:c.check(sha(f)==rs[k],f'result freeze {f}')
    templates=np.array(ref['templates']);ty=np.array(ref['labels'])
    nom=np.array(ref['nominal']);ny=np.array(ref['nominal_labels'])
    N=96;sigma=.12;width=.18
    def block(x):return np.mean(np.asarray(x).reshape(8,12),axis=1)
    def probweights(obs,T):
        loss=np.zeros(len(T))
        for a,z in obs:loss+=np.sum((T[:,a]-block(z))**2,axis=1)
        logw=-loss/(2*width**2)
        return np.exp(logw-logsumexp(logw))
    def utility(obs,allowed,T,y):
        w=probweights(obs,T);pr=w[y==1].sum();used={a for a,_ in obs}
        vals=[]
        for a in allowed:
            means=[];vars=[]
            for target in (0,1):
                z=T[y==target,a];wt=w[y==target]
                if wt.sum()<1e-250:wt=np.ones(len(z))
                wt=wt/wt.sum();m=np.average(z,axis=0,weights=wt)
                means.append(m);vars.append(np.average((z-m)**2,axis=0,weights=wt))
            val=pr*(1-pr)*np.sum((means[0]-means[1])**2/(vars[0]+vars[1]+width**2)) + .03*(a not in used)
            vals.append([a,float(val)])
        return min(vals,key=lambda av:(-av[1],av[0]))[0],vals
    def decide(policy,obs,seed):
        j=len(obs)
        if j==0 or policy=='REPEAT':return 0,[]
        if policy=='FIXED_FACTORIAL':return j,[]
        if policy=='RANDOM_BALANCED':return int(np.random.default_rng(seed^0x1738B).permutation([1,2,3])[j-1]),[]
        al={'SENSOR_ONLY':[0,1],'EXCITATION_ONLY':[0,2],'JOINT':[0,1,2,3],'CLASSICAL':[0,1,2,3]}[policy]
        return utility(obs,al,nom,ny) if policy=='CLASSICAL' else utility(obs,al,templates,ty)
    def history_features(obs,p):
        feat=[]
        for a,z in obs:feat.extend([int(a==b) for b in range(4)]);feat.extend(block(z))
        def odds(T,y):
            prob=probweights(obs,T)[y==1].sum()
            return math.log(float(np.clip(prob,1e-8,1-1e-8))/float(np.clip(1-prob,1e-8,1-1e-8)))
        feat.append(odds(templates,ty))
        if p=='CLASSICAL':feat.append(odds(nom,ny))
        return np.array(feat)
    def encode(fields):
        out=[]
        for k in FIELD_ORDER:
            v=fields[k]
            if k=='SpectralRegime':out.extend([int(v==x) for x in ('powerlaw_fbm','nonqualified_spectrum')]+[int(v is None)])
            else:out.extend([v,int(v is None)])
        return out
    def pred(x,f):
        x=np.array(x,dtype=float)
        m=np.array(f['median']);x=np.where(np.isfinite(x),x,m)
        z=np.where(f['qualified'],(x-np.array(f['mean']))/np.array(f['sd']),0.)
        return float(expit(z@np.array(f['coef'])+f['intercept']))
    c.check(len(rows)==len(preds)==2*p['splits']['HELD']['groups'],'held dimensions')
    group_ids=set();action_counts={k:np.zeros(4,int) for k in p['policies']}
    cats=set();marginal_alias=0;near_tie_decisions=[];negative_utility_count=0;max_logodds_diff=0.;max_derived_prob_diff=0.
    for i,row in enumerate(rows):
        A=np.array(row['A']);truth=int(np.max(np.abs(np.linalg.eigvals(A)))>1)
        c.check(truth==row['truth'],f'{i} spectral truth')
        c.close(np.max(np.abs(np.linalg.eigvals(A))),row['rho'],f'{i} radius')
        group_ids.add(row['seed'])
        if i%2==0:
            pair=rows[i+1];c.check(not row['alias'] and pair['alias'] and row['A']==pair['A'] and row['seed']==pair['seed'] and row['truth']==pair['truth'] and row['family']==pair['family'],f'{i} paired case')
        # Independently calculate response matrix powers by repeated matrix_power().
        response=np.array([np.linalg.matrix_power(A,t).T.reshape(-1) for t in range(N)]).T
        rr=response[[0,0,2,2]] if row['alias'] else response
        potential_noise=np.random.default_rng(row['seed']).normal(0,sigma,(4,4,N))
        for policy,d in row['policy'].items():
            acts=d['actions'];obs=[]
            c.check(len(acts)==len(d['traces'])==4 and all(len(x)==N for x in d['traces']),f'{i} {policy} budget')
            for j,(action,z) in enumerate(zip(acts,d['traces'])):
                rec,util=decide(policy,obs,row['seed'])
                c.close(util,d['selection'][j],f'{i} {policy} utility {j}')
                if util:
                    archived=d['selection'][j]
                    c.check(min(archived,key=lambda av:(-av[1],av[0]))[0]==action,f'{i} {policy} archived argmax')
                    negative_utility_count+=sum(v<0 for _,v in archived)
                    if rec!=action:
                        gap=dict(util)[rec]-dict(util)[action]
                        c.check(0<=gap<=1e-10,f'{i} {policy} non-tie policy discrepancy gap={gap} recorded={archived} independent={util}')
                        near_tie_decisions.append({'row':i,'policy':policy,'step':j,'archived':action,'independent':rec,'utility_gap':float(gap)})
                    else:c.check(rec==action,'independent action')
                else:c.check(rec==action,f'{i} {policy} fixed action {j}')
                c.close(z,rr[action]+potential_noise[j,action],f'{i} {policy} acquired trace {j}',tol=1e-12)
                obs.append((action,np.array(z)))
                if j+1 in (1,2,4):
                    x=history_features(obs,policy);k=str(j+1)
                    stored_x=np.asarray(d['x'][k]);cut=12*(j+1)
                    c.close(x[:cut],stored_x[:cut],f"{i} {policy} raw feature {k}")
                    # The ill-conditioned log odds transformation magnifies rounding in
                    # p near 1; record discrepancy instead of demanding machine-bit parity.
                    max_logodds_diff=max(max_logodds_diff,float(np.max(np.abs(x[cut:]-stored_x[cut:]))))
                    c.close(x[cut:],stored_x[cut:],f"{i} {policy} odds {k}",tol=1e-7)
                    dp=pred(x,fs[policy][k]);max_derived_prob_diff=max(max_derived_prob_diff,abs(dp-preds[i][policy][k]))
                    c.close(dp,preds[i][policy][k],f'{i} {policy} independently derived prediction {k}',tol=1e-8)
                    c.close(pred(stored_x,fs[policy][k]),preds[i][policy][k],f'{i} {policy} archived prediction {k}')
            actual=[a-a%2 if row['alias'] else a for a in acts]
            c.check(d['actual_actions']==actual and d['actual_rank']==len(set(actual)) and d['declared_rank']==len(set(acts)),f'{i} {policy} rank')
            action_counts[policy][len(set(acts))-1]+=1
            pv=[2*norm.sf(abs(b)/(sigma/np.sqrt(12))) for a,z in obs if a in (1,2) for b in block(z)]
            if pv:c.close(d['p7'],min(1.,32*min(pv)),f'{i} {policy} C7')
            else:c.check(d['p7'] is None,f'{i} {policy} C7 unavailable')
        for n,fields in row['fields'].items():
            c.check(len(fields)==4 and all(set(b)==set(FIELD_ORDER) for b in fields),f'{i} {n} 29 fields')
            cats.update(b['SpectralRegime'] for b in fields)
        x=row['policy']['JOINT']['x']['4']+sum([encode(b) for b in row['fields']['96']],[])
        c.close(np.asarray(x,float),np.asarray(row['joint_29'],float),f'{i} +29 feature')
        c.close(pred(x,fs['JOINT_29']['4']),preds[i]['JOINT_29']['4'],f'{i} +29 prediction')
    c.check(len(group_ids)==p['splits']['HELD']['groups'],'independent group seed count')
    # Recompute every reported subgroup / model aggregate and matched coverage,
    # including rank and C7. No fit, no modification of stored predictions.
    oo={'lower','spiral','oblique'}
    subsets={'clean_all':[i for i,r in enumerate(rows) if not r['alias']],
             'clean_OOD':[i for i,r in enumerate(rows) if not r['alias'] and r['family'] in oo],
             'clean_seen':[i for i,r in enumerate(rows) if not r['alias'] and r['family'] not in oo],
             'alias_all':[i for i,r in enumerate(rows) if r['alias']],
             'alias_diagonal':[i for i,r in enumerate(rows) if r['alias'] and r['family']=='diagonal']}
    for f in p['splits']['HELD']['families']:subsets['clean_'+f]=[i for i,r in enumerate(rows) if not r['alias'] and r['family']==f]
    for sub,ids in subsets.items():
        y=np.array([rows[i]['truth'] for i in ids])
        for policy,model in fs.items():
            for k in model:
                q=np.array([preds[i][policy][k] for i in ids]);rr=rs['scores'][sub][policy][k]
                c.check(rr['n']==len(ids) and rr['positive_n']==int(y.sum()),f'{sub} {policy} {k} counts')
                c.close(np.mean((q-y)**2),rr['brier'],f'{sub} {policy} {k} Brier')
                c.close(np.mean(-(y*np.log(np.clip(q,1e-15,1))+(1-y)*np.log(np.clip(1-q,1e-15,1)))),rr['logloss'],f'{sub} {policy} {k} NLL')
                error=(q>=.5)!=y;c.check(int(error.sum())==rr['errors'],f'{sub} {policy} {k} error')
                conf=np.abs(q-.5);sel=conf>=thresholds[policy][k]
                c.close(sel.mean(),rr['coverage_CAL_rule'],f'{sub} {policy} {k} threshold coverage')
                if sel.any():c.close(error[sel].mean(),rr['risk_CAL_rule'],f'{sub} {policy} {k} threshold risk')
                else:c.check(rr['risk_CAL_rule'] is None,f'{sub} {policy} {k} risk unavailable')
                pos=int(y.sum());neg=len(y)-pos
                if pos and neg:c.close((rankdata(q)[y==1].sum()-pos*(pos+1)/2)/(pos*neg),rr['auc'],f'{sub} {policy} {k} AUC')
                else:c.check(rr['auc'] is None,f'{sub} {policy} {k} AUC unavailable')
                if k=='4':
                    pol='JOINT' if policy=='JOINT_29' else policy
                    rank=np.array([rows[i]['policy'][pol]['declared_rank'] for i in ids])
                    actual=np.array([rows[i]['policy'][pol]['actual_rank'] for i in ids])
                    c.check(list(np.bincount(rank,minlength=5)[1:])==rr['rank_declared_hist'] and list(np.bincount(actual,minlength=5)[1:])==rr['rank_actual_hist'],f'{sub} {policy} rank counts')
                    c.check(int(np.sum(rank!=actual))==rr['rank_misdeclared'],f'{sub} {policy} false declared rank')
                    n=len(ids)//2;ix=list(range(len(ids)))
                    i_conf=sorted(ix,key=lambda v:(-conf[v],v))[:n]
                    i_rank=sorted(ix,key=lambda v:(-rank[v],-conf[v],v))[:n]
                    c.check(n==rr['coverage_matched_n'],f'{sub} {policy} matched count')
                    if n:
                        c.close(error[i_conf].mean(),rr['risk_confidence50'],f'{sub} {policy} confidence risk')
                        c.close(error[i_rank].mean(),rr['risk_rank_confidence50'],f'{sub} {policy} rank risk')
                    pv=[rows[i]['policy'][pol]['p7'] for i in ids]
                    c.check(sum(v is not None for v in pv)==rr['C7_tested_n'] and sum(v is not None and v<=.05 for v in pv)==rr['C7_reject_n'],f'{sub} {policy} C7 counts')
    gg=[]
    for j,((l,r,sub),stored) in enumerate(zip(p['primary'],rs['gates'])):
        ids=subsets[sub];y=np.array([rows[i]['truth'] for i in ids]);u=np.array([preds[i][l]['4'] for i in ids]);v=np.array([preds[i][r]['4'] for i in ids]);d=(u-y)**2-(v-y)**2
        rg=np.random.default_rng(781899+j)
        boot=d[rg.integers(len(d),size=(4000,len(d)))].mean(axis=1)
        null=(rg.choice([-1,1],size=(19999,len(d)))*d).mean(axis=1);g=float(d.mean());pv=(1+int(np.sum(null>=g)))/20000
        ci=np.quantile(boot,[.025,.975])
        c.check((stored['left'],stored['right'],stored['subset'],stored['n'])==(l,r,sub,len(ids)),f'gate {j} ids')
        c.close(g,stored['gain'],f'gate {j} gain');c.close(ci,stored['ci95'],f'gate {j} CI');c.close(pv,stored['p'],f'gate {j} p')
        gg.append([pv,ci[0],g])
    prev=0
    order=sorted(range(len(gg)),key=lambda i:gg[i][0])
    for rank,j in enumerate(order):
        pv,lo,g=gg[j];prev=max(prev,min(1,(len(gg)-rank)*pv))
        c.close(prev,rs['gates'][j]['holm_p'],f'gate {j} Holm')
        c.check(bool(g>=.01 and lo>0 and prev<=.05)==rs['gates'][j]['pass'],f'gate {j} verdict')
    c.check(rs['independent_groups']==len(group_ids),'summary groups')
    for alias in (False,True):
        for n in ('48','64','96'):
            fields=[b for row in rows if row['alias']==alias for b in row['fields'][n]]
            c.check({k:sum(b[k] is not None for b in fields) for k in FIELD_ORDER}==rs['availability'][str(alias)][n],f'availability {alias} {n}')
    order_checked=0
    r1=(bank/'order_results_R1.json').is_file()
    if r1 or (bank/'order_results.json').is_file():
        op='order_predictions_R1.json' if r1 else 'order_predictions.json'
        rp='order_results_R1.json' if r1 else 'order_results.json'
        fo=read('order_fit.json');po=read(op);ro=read(rp)
        for k,f in [('script_sha','order_sensitivity.py'),('plan_sha','ORDER_SENSITIVITY_PLAN.json'),('primary_fit_sha','fit.json'),('dev_sha','DEV.json'),('ref_sha','REF.json')]:
            if (bank/f).is_file():c.check(sha(f)==fo[k],'order fit '+f)
        for k,f in [('fit_sha','order_fit.json'),('held_sha','HELD.json'),('prediction_sha',op)]:c.check(sha(f)==ro[k],'order result '+f)
        for i,row in enumerate(rows):
            for policy in p['policies']:
                d=row['policy'][policy]
                for k in (2,4):
                    obs=list(zip(d['actions'][:k],d['traces'][:k]))
                    if r1:obs=sorted(obs,key=lambda av:(av[0],tuple(av[1])))
                    # Feature set is action-conditioned block averages plus commutative empirical posterior.
                    x=[]
                    for action in range(4):
                        values=[block(z) for a,z in obs if a==action]
                        x.append(len(values));x.extend(np.mean(values,axis=0) if values else [None]*8)
                    v=probweights(obs,templates)[ty==1].sum()
                    x.append(math.log(float(np.clip(v,1e-8,1-1e-8))/float(np.clip(1-v,1e-8,1-1e-8))))
                    c.close(pred(x,fo['fits'][str(k)]),po[i][policy][str(k)],'order prediction',tol=1e-8)
                    order_checked+=1
        subseto={'clean':subsets['clean_all'],'alias':subsets['alias_all'],'clean_OOD':subsets['clean_OOD'],
                 'clean_common_factorial':[i for i in subsets['clean_all'] if all(rows[i]['policy'][k]['declared_rank']==4 for k in ('JOINT','CLASSICAL','RANDOM_BALANCED','FIXED_FACTORIAL'))]}
        for sub,ids in subseto.items():
            y=np.array([rows[i]['truth'] for i in ids])
            for policy in p['policies']:
                for k in ('2','4'):
                    pr=np.array([po[i][policy][k] for i in ids]);rr=ro['scores'][sub][policy][k]
                    c.check(rr['n']==len(y) and rr['errors']==int(np.sum((pr>=.5)!=y)),'order count/errors')
                    if ids:c.close(np.mean((pr-y)**2),rr['brier'],'order Brier',tol=1e-10)
                    else:c.check(rr['brier'] is None,'order empty')
        c.check(ro['descriptive_only'] is True,'order supplement qualitative status')
        if r1:
            c.check(ro['R0_supplement_failed'] and ro['post_HELD_arithmetic_only'],'R1 disclosed status')
            for d in ro['R0_reversal_failures']:
                c.close(abs(d['logodds_original']-d['logodds_reverse']),d['delta'],'R0 documented failure')
                c.check(d['delta']>1e-10+1e-10*abs(d['logodds_reverse']),'failure exceeds R0 tolerance')
            c.check(len(ro['R0_reversal_failures'])==3,'reported failures')
            c.check(ro['exact_order_invariance_checks']==(p['splits']['DEV']['groups']+p['splits']['CAL']['groups']+len(rows))*len(p['policies'])*2,'canonical order check count')
    return {'checks':c.n,'gates_passed':sum(g['pass'] for g in rs['gates']),'group_seed_count':len(group_ids),'order_sensitivity_predictions_verified':order_checked,'action_distinct_hist_both_conditions':{k:v.tolist() for k,v in action_counts.items()},'categories_observed':sorted(cats,key=str),'near_tie_decisions':near_tie_decisions,'negative_roundoff_utilities':negative_utility_count,'maximum_independent_logodds_delta':max_logodds_diff,'maximum_independent_prediction_delta':max_derived_prob_diff,
            'qualification':'Raw F3 features, not s57 fully typed qualifications. Recomputed scores from frozen fit, no HELD training. Declared ranks describe measured entries, not full state-space identifiability.'}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--bank',type=Path,required=True)
    a=p.parse_args();print(json.dumps(audit(a.bank),indent=2,sort_keys=True))
