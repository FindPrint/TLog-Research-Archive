"""Independent S131-E exact oracle; consumes exported results only."""
import argparse,hashlib,itertools,json,math
from pathlib import Path
from fractions import Fraction
from collections import Counter
P=list(itertools.product([-4,0,4,8],repeat=2))
V={'target':['s'],'redundant':['s','r'],'complement':['s','r','d'],'all':['s','r','d','a']}
N=0
def ck(x):global N;assert bool(x);N+=1
def H(a):return f'H{a:02}'
def C(x,y):return {'s':x+y,'r':2*x+2*y,'d':x-y,'a':x}
def label(x,y):return 'above' if x>y else 'below' if x<y else 'equal'
def membership(x,y):
    if (x,y)==P[7]:return None
    return [j for j,t in zip(['C1','C2','C3','C4','C5','C6'],[x<=0,x>=0,x==y,y>=0,x*y<0,y<=0]) if t]
def sample(ids,n=48):
    out=[];lim=(1<<256)-(1<<256)%len(ids)
    for j in range(n):
        for i in range(128):
            v=int.from_bytes(hashlib.sha256(('TLOG-S125-CLASS-MC-V1\0'+str(13105)+'\0'+str(j)+'\0'+str(i)).encode('ascii')).digest(),'big')
            if v<lim:out.append(ids[v%len(ids)]);break
        else:raise AssertionError
    return out
def count(ids,selected,draws):
    n=len(ids);k=len(selected);m=sum(v in selected for v in draws);f=Fraction(abs(m*n-k*len(draws)),len(draws)*n)
    return {'exact_count':k,'sample_count':m,'exact_denominator':n,'sample_denominator':len(draws),'absolute_sampling_discrepancy':{'numerator':f.numerator,'denominator':f.denominator}}
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--result',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args();r=json.loads(a.result.read_text())
    ck(len(r['registry']['fields'])==29);ck(len(r['registry']['rubrics'])==8);ck({k:len(v['field_names']) for k,v in r['registry']['rubrics'].items()}=={'C1':0,'C2':7,'C3':5,'C4':0,'C5':6,'C6':11,'C7':0,'C8':0})
    ck(len(r['inverse'])==144);tot=Counter();cases={}
    for row in r['inverse']:
        i=row['index'];x,y=P[i];truth=H(i);cond=row['condition'];z=row['result'];obs=C(x,y);ck(row['truth']==truth)
        if cond in ('HIDDEN_TRANSFER','DECLARED_TRANSFER'):
            opts=[p for p in P if p!=(x,y) and sum(p)==sum((x,y))];alt=opts[0] if opts else P[-1-i]
            o=C(*alt);obs.update(d=o['d'],a=o['a']);ck(row['alt']==H(P.index(alt)))
        else:ck(row['alt'] is None)
        rad=Fraction(9) if cond=='LARGE' else Fraction(1,2)
        known=set(obs)
        if cond in ('PLAN','FUTURE'):known-= {'d','a'}
        elif cond in ('UNRESOLVED','MISSING_META'):known-={'a'}
        if cond=='UNRESOLVED':known-={'d'}
        valid=set(known)
        if cond in ('MISSING_META','DECLARED_TRANSFER'):valid-={'d'}
        if cond=='DECLARED_TRANSFER':valid-={'a'}
        ids=[H(j) for j in range(16) if cond!='INCOMPLETE' or j!=i];draws=sample(ids)
        ck(z['mc_sample']==draws);sg=sorted(sorted(ids,key=lambda k:(hashlib.sha256(('13105\0'+k).encode()).hexdigest(),k))[:5]);ck(sg==z['mc_subset'])
        ck(z['physical']=='NOT_ESTABLISHED' and z['causal']=='NOT_ESTABLISHED' and not z['independence_verified'])
        for v,cs in V.items():
            legacy=[];unleg=[];possible=[];unpos=[];robust=[]
            for j,(xx,yy) in enumerate(P):
                hid=H(j)
                if hid not in ids:continue
                c=C(xx,yy)
                def overlap(k):return max(Fraction(obs[k])-rad,c[k]-1)<=min(Fraction(obs[k])+rad,c[k]+1)
                def contain(k):return c[k]-1<=Fraction(obs[k])-rad<=Fraction(obs[k])+rad<=c[k]+1
                if all(overlap(k) for k in cs if k in known):
                    legacy.append(hid)
                    if set(cs)-known:unleg.append(hid)
                if all(overlap(k) for k in cs if k in valid):
                    possible.append(hid)
                    if set(cs)-valid:unpos.append(hid)
                    elif all(contain(k) for k in cs):robust.append(hid)
            zz=z['views'][v];ck(zz['legacy']==legacy);ck(zz['legacy_unresolved']==unleg);ck(zz['possible']==possible);ck(zz['unresolved']==unpos);ck(zz['robust']==robust);ck(zz['outside']==sorted(set(ids)-set(possible)))
            ck(zz['mc']==count(ids,legacy,draws));um=[h for h in legacy if membership(*P[int(h[1:])]) is None];ck(zz['unknown']==count(ids,um,draws))
            for c,row2 in zz['mc_members'].items():
                members=[h for h in legacy if c in (membership(*P[int(h[1:])]) or [])];ck(row2['known_member_not_excluded']==count(ids,members,draws));ck(row2['known_member_fully_tested']==count(ids,[h for h in members if h not in unleg],draws));ck(row2['possible_member_with_unknown']==count(ids,members+um,draws))
            for ac in zz['acquisition']:
                k=ac['coordinate']
                if k in known:ck(ac['status']=='ALREADY_QUALIFIED_OBSERVATION');continue
                pairs=list(itertools.combinations(legacy,2));dis=lambda h1,h2: abs(C(*P[int(h1[1:])])[k]-C(*P[int(h2[1:])])[k])>2
                ck(ac['candidate_pairs']==len(pairs));ck(ac['disjoint_pairs']==sum(dis(*p) for p in pairs));ck(ac['unresolved_pairs']==0);ck(not ac['access_verified'] and not ac['cost_optimized'] and not ac['actual_outcome_predicted'])
                for q,qc in ac['by_question'].items():
                    def lab(h):
                        xx,yy=P[int(h[1:])]
                        return str(xx) if q=='x' else str(yy) if q=='y' else label(xx,yy)
                    pp=[p for p in pairs if lab(p[0])!=lab(p[1])]
                    ck(qc['different_label_pairs']==len(pp));ck(qc['disjoint_pairs']==sum(dis(*p) for p in pp))
            zc=cases.setdefault(cond,default_case());zc[v]['n']+=1;zc[v]['possible_total']+=len(possible);zc[v]['legacy_total']+=len(legacy);zc[v]['truth_retained']+=truth in possible;zc[v]['conditional_singleton_true']+=possible==[truth] and not unpos;zc[v]['conditional_singleton_false']+=len(possible)==1 and truth not in possible and not unpos;zc[v]['legacy_false_singleton']+=len(legacy)==1 and truth not in legacy and not unleg;zc[v]['legacy_vs_C9_difference']+=legacy!=possible;zc[v]['robust_contains_true']+=truth in robust;zc[v]['unresolved']+=bool(unpos)
        if cond=='NOMINAL':
            ck(z['views']['target']['possible']==z['views']['redundant']['possible'])
            ck(z['views']['all']['possible']==[truth]);ck(z['views']['all']['robust']==[truth])
        if cond in ('LARGE','PLAN','UNRESOLVED','FUTURE','MISSING_META','DECLARED_TRANSFER'):ck(truth in z['views']['all']['possible'])
    nullsummary={}
    for rr in r['nulls']:
        z=rr['result'];case=rr['case'];ck(z['reference']==4 and z['physical']=='NOT_ESTABLISHED');ck(len(z['windows'])==2)
        vals=[]
        ncase=nullsummary.setdefault(case,Counter())
        for w in z['windows']:
            ck(len(w['fields'])==29);ck(set(w['classes'])==set('C'+str(j) for j in range(1,9)))
            fam=w['nulls'][0];ck(fam['B_requested']==3);ncase[fam['status']]+=1
            if case=='WRONG_AXIS':ck(fam['status']=='REFUSED_NULL_FAMILY' and 'EXTERNAL_REFERENCE_AXIS_MISMATCH' in fam['reasons'])
            if case=='IID_NONEXCHANGEABLE':ck(fam['status']=='DECLARED_REFERENCE_DESCRIPTIVE_NO_RANK')
            if case in ('AR_PERM','IID_DECLARED'):ck(fam['status']=='DESCRIPTIVE_RANK_CONDITIONAL')
            for k,p in fam['fields'].items():
                ck(not p['rejection_certifies_physical'])
                if p['p_rank'] is not None:
                    ge,le=p['n_ge_observed'],p['n_le_observed'];ck(p['p_rank']==min(1.,2*min((1+ge)/4,(1+le)/4)));vals.append(p);ncase['p_ranks']+=1
                else:ck(p['p_holm'] is None)
        m=z['multiplicity']['family_size'];ck(z['multiplicity']['available']==len(vals))
        if m:
            ck(m==56);run=0
            for i,p in enumerate(sorted(vals,key=lambda x:x['p_rank'])):
                run=max(run,min(1,(m-i)*p['p_rank']));ck(p['p_holm']==run)
        else:ck(not vals)
    q=r['integration'];ck(q['historical_match'] and q['suffix_equal'] and q['mono_catalog_does_not_change_C7'])
    ck(q['roles']==4 and q['member_fields']==232 and q['signed_profiles']==116 and q['orientations']==348)
    ck(q['alias']=='CAUTION_TARGET_COPY_CANDIDATE');ck(q['direct_external_value_changes'] and q['direct_availability_key_rejected'])
    rp=q['response'];ck(rp['status']=='NOT_EXCLUDED_BY_OUTER_BOUNDS');ck(not rp['independence_verified'] and not rp['bounds_verified'] and not rp['external_support_link_to_h8_verified'])
    f=rp['fluctuation_outer_bounds'];ck(f['R0']==['4/15','4/15'])
    lo,hi=map(Fraction,f['R1_raw_secant_bracket']);ck(lo<=Fraction(17,225)<=hi)
    ck(q['response_future']['status']=='REFUSED' and 'EXTERNAL_AVAILABILITY_OUTSIDE_DECLARED_PAST' in q['response_future']['reasons'])
    ck('ACQUISITION_IDS_NOT_DISTINCT' in q['response_collision']['reasons'])
    ck(q['errors']['cutoff']=='REFUSED_BY_EXCEPTION');ck(q['errors']['duplicate_role']=='REFUSED_BY_EXCEPTION' or q['errors']['duplicate_role']=='REFUSED_JOINT_SUPPORT');ck(q['errors']['unit']=='REFUSED_JOINT_SUPPORT' or q['errors']['unit']=='REFUSED_BY_EXCEPTION')
    ck(all(v['exact'] for v in r['CLI'].values()))
    a.out.write_text(json.dumps(dict(assertions=N,conditions=cases,nulls=nullsummary,notes=['Rectangular conditional oracle with exact fractions; class MC and acquisition reflect legacy view, not expanded C9 uncertainty possible sets.', 'No null validity/causal independence/physical support claimed.']),sort_keys=True,indent=2)+'\n')
def default_case():return {k:Counter() for k in V}
if __name__=='__main__':main()
