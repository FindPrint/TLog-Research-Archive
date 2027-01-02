"""Independent S122 counter-audit; no campaign imports or third-party raw inputs."""
from fractions import Fraction as F
from collections import Counter,defaultdict
from itertools import product
from pathlib import Path
import hashlib,json,math,random
ROOT=Path(__file__).resolve().parents[2]
counter=Counter()
def ck(k,v):counter[k]+=1;assert v,k
def read(p):return json.loads((ROOT/p).read_text())
def root():
    original=read('root/joint_results.json');records={(r['k'],r['p'],F(r['rho']),r['encoding']):r for r in original['records']}
    extrema=[];cad=read('root/cadence_results.json');cadrows={(x['k'],x['p'],F(x['rho'])):x for x in cad['rows']};cadcases=0
    for k in (2,3,4):
        states=list(product(range(k),repeat=2))
        for fam,weights in [('uniform',[1]*k),('triangular',list(range(1,k+1))),('geometric',[2**i for i in range(k)])]:
            p=[F(w,sum(weights)) for w in weights]
            for r in (F(0),F(1,4),F(1,2),F(1)):
                pi={s:p[s[0]]*p[s[1]] for s in states}
                # Independent fresh innovation, Bernoulli selector, and optional copy as event enumeration.
                def transitions(s,sgn):
                    d=defaultdict(F)
                    for fresh,other,copy in product(range(k),range(k),(False,True)):
                        prob=p[fresh]*p[other]*(r if copy else 1-r)
                        j=(fresh,s[0] if copy else other) if sgn==1 else (s[1] if copy else other,fresh)
                        d[j]+=prob
                    return dict(d)
                P={sgn:{s:transitions(s,sgn) for s in states} for sgn in (1,-1)}
                for sg in P:
                    for j in states:ck('stationary',sum(pi[s]*P[sg][s][j] for s in states)==pi[j])
                    for s in states:ck('stochastic',sum(P[sg][s].values())==1)
                for s,j in product(states,repeat=2):ck('reverse',pi[s]*P[1][s][j]==pi[j]*P[-1][j][s])
                hist={}
                for s in states:
                    hist[s]={}
                    for sg in P:
                        seq=[{j:F(int(j==s)) for j in states}]
                        for _ in range(5):
                            out={j:sum(seq[-1][z]*P[sg][z][j] for z in states) for j in states}
                            seq.append(out)
                        hist[s][sg]=seq
                    for lag in range(6):ck('return',hist[s][1][lag][s]==hist[s][-1][lag][s])
                for st in states:
                    for sg in P:
                        for lag in range(2,6):ck('cadence_reset',hist[st][sg][lag]==pi)
                tvfull=sum(pi[st]*abs(P[1][st][j]-P[-1][st][j]) for st,j in product(states,repeat=2))/2
                qcad=cadrows[k,fam,r]
                ck('cadence_risk',F(qcad['irregular_risk'])==(1-tvfull)/2 and F(qcad['tv_pair'])==tvfull and F(qcad['even_risk'])==F(1,2))
                for gaps in product((1,2,3),repeat=3):
                    # Since pi positive, the marginal pair across each gap
                    # identifies its transition whenever the joint laws differ.
                    different=any(any(hist[st][1][lag]!=hist[st][-1][lag] for st in states) for lag in gaps)
                    ck('cadence_pattern',different==(r>0 and 1 in gaps));cadcases+=1
                # Match marginal words length4 by forward recursion independent of original.
                for sg in P:
                    for coord in (0,1):
                        for word in product(range(k),repeat=4):
                            v=pi.copy()
                            for l,a in enumerate(word):
                                v={s:x for s,x in v.items() if s[coord]==a}
                                if l<3:v={j:sum(x*P[sg][s][j] for s,x in v.items()) for j in states}
                            ck('iid_word',sum(v.values())==math.prod(p[a] for a in word))
                ids=tuple(range(k));b=tuple(int(i>=k//2) for i in range(k));inv=tuple(1-v for v in b)
                enc=[('identity',ids,ids),('same_binary',b,b),('inverse_binary',b,inv)]
                if k==4:enc.append(('different_bits',(0,0,1,1),(0,1,0,1)))
                for name,f,g in enc:
                    Q={sg:{} for sg in P}
                    for sg in P:
                        for lag in (-2,-1,0,1,2):
                            d=defaultdict(F)
                            for x,y in product(states,repeat=2):
                                a,b=(f[x[0]],g[y[1]]) if lag>=0 else (f[y[0]],g[x[1]])
                                d[a,b]+=pi[x]*hist[x][sg][abs(lag)][y]
                            Q[sg][lag]=d
                    pf={a:sum(p[i] for i in range(k) if f[i]==a) for a in set(f)};pg={a:sum(p[i] for i in range(k) if g[i]==a) for a in set(g)}
                    prodlaw={ab:pf[ab[0]]*pg[ab[1]] for ab in product(pf,pg)}
                    pairlaw={ab:sum(p[i] for i in range(k) if (f[i],g[i])==ab) for ab in prodlaw}
                    linked={ab:(1-r)*v+r*pairlaw[ab] for ab,v in prodlaw.items()}
                    for sg in P:
                        for lag,d in Q[sg].items():ck('lag_law',d==(linked if lag==sg else prodlaw))
                    U,V=Q[1][1],Q[-1][1]
                    tv=sum(abs(U[ab]-V[ab]) for ab in U)/2
                    risk=sum(min(U[ab],V[ab]) for ab in U)/2
                    cv=sum(a*b*(U[a,b]-V[a,b]) for a,b in U)
                    row=records[k,fam,r,name]
                    ck('risk',risk==F(row['bayes_error'])==(1-tv)/2)
                    ck('tv',tv==F(row['total_variation']))
                    ck('covariance',cv==F(row['covariance_delta']))
                    if name=='identity':ck('identity_formula',tv==r*(1-sum(x*x for x in p)))
                    if name=='same_binary' and r:ck('sign',cv>0)
                    if name=='inverse_binary' and r:ck('sign',cv<0)
                    if name=='different_bits' and fam=='uniform':
                        # Stronger than pair alias: exhaust length-four paired observed words (4^4).
                        for sg in P:
                            for word in product(list(product(range(2),repeat=2)),repeat=4):
                                z=pi.copy()
                                for l,a in enumerate(word):
                                    z={s:v for s,v in z.items() if (f[s[0]],g[s[1]])==a}
                                    if l<3:z={j:sum(v*P[sg][s][j] for s,v in z.items()) for j in states}
                                ck('paired_iid_bits',sum(z.values())==F(1,4**4))
                    extrema.append(float(risk))
    ck('root_record_count',len(records)==120);ck('cadence_reconciled',cadcases==cad['schedules']==972)
    return {'cases':len(records),'cadence_patterns':cadcases,'min_single_pair_bayes_risk':min(extrema),'max_single_pair_bayes_risk':max(extrema)}
def C():
    CAT=list(product((.125,.25,.375),repeat=2));ques=('orientation','speed','transition','action_effect');N=256
    rad=math.sqrt(math.log(240)/512)
    def pred(k,p,q):
        return dict(calibration=q/(p+q),repeat=q/(p+q),xlag=p,ylag=q,lag2=1-(1-p)**2-p*q,action=p/2)[k]
    def label(p,q,k):
        return dict(orientation='X' if q>p else 'Y' if q<p else 'equal',speed=str(p+q),transition=str(p),action_effect=str(-p/2))[k]
    def projection(U,q):return sorted({label(*CAT[i],q) for i in U})
    output={}
    for cohort,n in [('DEV',64),('HELD',320)]:
        rr=read('C/private/'+cohort+'/rows.json');ww=read('C/private/'+cohort+'/worlds.json')
        ck('C_count',len(rr)==n*16 and len(ww)==n)
        ids=set();summary=defaultdict(Counter)
        for r in rr:
            w=ww[r['group']];sc=r['scenario'];q=r['question'];U=list(range(9));qualification=False
            ck('C_unique_config',(key:=(r['group'],r['policy'],r['budget'],r['intervention'])) not in ids);ids.add(key)
            ck('C_world',all(r[k]==w[k] for k in ('group','scenario','question','p','q','true')))
            meas=inf=qual=0
            for ob in r['obs']:
                k=ob['packet'];c=w['count'][k];ck('C_count_packet',c==ob['count'])
                if c is None:
                    ck('C_missing_unchanged',ob['U']==U and ob['status']=='MISSING_CALIBRATION');continue
                meas+=272;qual+=2
                b=[max(0,c/N-rad),min(1,c/N+rad)]
                ck('C_hoeffding',max(abs(b[i]-ob['bounds'][i]) for i in range(2))<1e-15)
                if k in ('calibration','repeat'):
                    wb=[x/(1-x) if x<1 else None for x in b]
                    ck('C_odds',all(x==y or (x is not None and y is not None and abs(x-y)<1e-14) for x,y in zip(wb,ob['w_bounds'])))
                if k=='calibration' and sc=='nonstationary_declared':
                    ck('C_declared_nonstationary',U==ob['U'] and ob['status']=='NONSTATIONARY_NOT_TRANSPORTABLE');continue
                qualification=True;inf+=3*len(U)
                U=[i for i in U if b[0]-1e-15<=pred(k,*CAT[i])<=b[1]+1e-15]
                ck('C_filter',U==ob['U'])
                ck('C_action_access',r['intervention'] or k!='action')
            ck('C_U',U==r['U']);ck('C_L_nominal_noncategorical',r['L']==(U if qualification else []))
            labs=projection(U,q)
            cert=bool(U) and qualification and len(labs)==1 and sc!='unknown_declared'
            answer=labs[0] if cert else None
            ck('C_answer',r['answer']==answer)
            ck('C_all_labels',all(projection(U,v)==r['all_labels'][v] for v in ques))
            ck('C_truth',r['correct']==(answer==label(w['p'],w['q'],q)) and r['false']==(answer is not None and answer!=label(w['p'],w['q'],q)))
            ck('C_cost',r['charges'].get('acquisition',0)==meas and r['charges'].get('qualification',0)==qual and r['charges'].get('inference',0)>=inf and sum(r['charges'].values())==r['cost']<=r['budget'])
            s=summary[sc];s['n']+=1;s['correct']+=r['correct'];s['false']+=r['false'];s['retained']+=r['retained']
        for nm,s in summary.items():
            if nm=='unknown_declared':ck('C_incomplete_scope_abstention',s['correct']==s['false']==0)
        # Disjoint seeded worlds and repeated output files are checked separately.
        for name in ('rows.json','worlds.json','summary.json'):
            ck('C_replay',(ROOT/'C/private'/cohort/name).read_bytes()==(ROOT/'C/private'/('replay_'+cohort)/name).read_bytes())
        output[cohort]=dict(summary)
    return output
def A():
    import numpy as np
    report=read('A/public/result.json');raw=read('A/private/derived.json')['rows']
    ck('A_count',len(raw)==384 and report['batteries']==768 and report['requested_fields']==768*29)
    g=defaultdict(list);statuses=defaultdict(Counter);direct=defaultdict(Counter)
    for x in raw:
        g[x['group']].append(x)
        ck('A_split',x['group']<24 if x['split']=='DEV' else x['group']>=24)
        ck('A_distinct_constant_tiny',x['constant_status']=='exact_constant' and x['tiny_status'] in ('exact_constant','below_resolution','unresolved_resolution','under_resolution','below_resolution_nonzero','below_resolution_by_declared_support'))
        if x['group']<24:continue
        sc=x['context'];q=x['qraw'];resolution=x['resolution']
        if q is None:expected='support_missing'
        elif resolution>=1:expected='resolution_inadequate'
        else:expected='resolved_rare_level'
        ck('A_status',x['q_status']==expected);statuses[sc][expected]+=1
        direct[sc]['n']+=1
        if expected=='resolved_rare_level':
            c=(q-x['offset'])/x['gain']
            ck('A_resolved',c in (0,1));direct[sc]['covered']+=1
            direct[sc]['correct']+=int(c==x['target']);direct[sc]['false_positive']+=int(c==1 and x['target']==0)
    for k,rr in g.items():
        ck('A_independent_group',len(rr)==8 and sum(x['target'] for x in rr)==(1 if k<24 else 2))
    ck('A_status_reconciled',statuses==report['held_status_counts'])
    for k,d in direct.items():ck('A_direct_reconciled',all(v==d.get(z,0) for z,v in report['rule'][k].items()))
    return {'groups':len(g),'held_status_counts':statuses,'rule':{k:dict(v) for k,v in direct.items()},'scope':'sensor target constructed nominally, not independent physical detection'}
def B():
    import numpy as np
    d=read('B/public/oracle.json');z=np.load(ROOT/'B/private/paths.npz',allow_pickle=False);X=z['X']
    ck('B_sha',hashlib.sha256((ROOT/'B/private/paths.npz').read_bytes()).hexdigest()==d['data_sha256'])
    ck('B_count',X.shape==(2,2,2,8,3,256,2))
    for i,j,sp,k,o in np.ndindex(X.shape[:5]):
        p=X[i,j,sp,k,o];L=(8,12)[j];delta=(np.diff(p,axis=0)+L//2)%L-L//2
        ck('B_nearest_step',np.all(np.sum(abs(delta),axis=1)<=1))
        ck('B_support',np.all((p>=0)&(p<L)))
        if sp==1:
            r=z['reflected'][i,j,k,o]
            axis=1 if i==0 else 0
            ck('B_projected_equal',np.array_equal(p[:,axis],r[:,axis]))
            expected=p.copy()
            if i==0:expected[:,0]=(-expected[:,0])%L
            else:expected[:,1]=L-1-expected[:,1]
            ck('B_reflect',np.array_equal(r,expected))
    for mech,L in product(('drift','vortex'),(8,12)):
        q=d['oracle'][f'{mech}:L{L}']
        # Given oriented edge weights (3,1) vs symmetric reverse (1,3),
        # average signed current equals (3-1)/16, entropy production=(3-1)ln(3)/16.
        ck('B_current',q['true_oriented_current']==[-.125,0.,.125])
        ck('B_entropy',abs(q['entropy_production_nats_per_tick'][0]-.125*math.log(3))<1e-14 and abs(q['entropy_production_nats_per_tick'][2]-.125*math.log(3))<1e-14)
    return {'paths':192,'held_paths':96,'reflection_aliases':96,'scope':'raw generated paths and structural oracle, not model refit'}
def D():
    # Source provenance and aggregate outputs only, no third-party coordinate payload.
    import numpy as np
    r=read('D/public/results.json');a=read('D/public/source_audit.json');proto=read('D/public/protocol.json')
    ck('D_source_attested',a['source']['sha256']==proto['source_sha256'] and a['source']['bytes']==proto['source_bytes'])
    seen=set();qual=Counter()
    for x in r['rows']:
        k=(x['condition'],x['id']);ck('D_id_unique',k not in seen);seen.add(k)
        ck('D_split',x['split']==('DEV' if x['block']%2 else 'HELD'))
        ck('D_derived_scope',set(x)<=set(('MSD_log_slope_prefix','MSD_log_slope_suffix','block','condition','duplicate_xy_trace','fps','id','lags','n_frames','sha256_xy_px','split','status','um_per_px')))
        if x['status']=='QUALIFIED_PROJECTED_COORDINATES_ONLY':qual[x['split']]+=1
        ck('D_calibration',x['um_per_px']==.11)
    q=r['prediction_evaluation'];ck('D_groupcount',len(seen)==50 and qual['DEV']==q['DEV_qualified'] and qual['HELD']==q['HELD_qualified'])
    for kind in ('radial','signed'):
        for method,val in q['summary'][kind]['MAE'].items():
            ck('D_aggregate',abs(np.mean([g['MAE'][method][kind] for g in q['per_GUV']])-val)<1e-15)
    return {'n_GUV':len(seen),'qualified':dict(qual),'scope':'metadata and derived-only aggregation, no HELD raw coordinates loaded'}
if __name__=='__main__':
    out={'root':root(),'C':C(),'A':A(),'B':B(),'D':D()}
    out['counts']=dict(counter);out['assertions']=sum(counter.values());print(json.dumps(out,sort_keys=True,indent=2))
