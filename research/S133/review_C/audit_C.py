"""Independent S133-C summary, sets, costs, STOP, gate and observed stress review."""
import argparse,collections,hashlib,itertools,json,math
from functools import lru_cache
from pathlib import Path
import numpy as np
P=list(itertools.product((1,1.5,2,2.5,3),(0,1/256),(-.5,0,.5)));OTHER=30
A=('R0','R1','R2','L1','F1','C1','I1','G');COST={x:300 if x=='F1' else 180 for x in A};READ={x:16 if x=='F1' else 8 for x in A}
CTX=('nominal','wide','outer','missing');STRESS=('hidden_gain','hidden_cadence','outside','incomplete')
POL=('FIX_CAL','FIX_RED','FIX_Q','FIX_CUT','GREEDY','MC4','MC8','MC8_FORM','RANDOM','OBS_R1')
FIX={'FIX_CAL':('R1','L1','G'),'FIX_RED':('R1','L1','C1'),'FIX_Q':('R0','R1','R2'),'FIX_CUT':('R1','L1','I1'),'OBS_R1':('R1',)}
C=collections.Counter()
def ck(v,k):assert bool(v),k;C[k]+=1
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def labels(s):
    p,l,g=s;f='CUTOFF' if l else 'MARGINAL' if p==2 else 'POWER';phase='CUTOFF' if l else str(int(p<2)-int(p>2))
    return str(float(p)),f,str(float(g)),phase,f'{float(p)}|{f}|{float(g)}|{phase}'
LAB=[labels(s) for s in P]+[('UNKNOWN',)*5]
def spec(a):return (0 if a=='R0' else 2 if a=='R2' else 1),(128 if a in ('L1','F1','I1') else 16),(8 if a=='F1' else 4)
def calc(s,a,us=None,vs=None):
    p,l,g=s
    if a=='G':return g
    q,t,n=spec(a);grid=[.1,.3,.7,.9] if a=='I1' else [(j+.5)/n for j in range(n)]
    us=grid if us is None else us;vs=grid if vs is None else vs
    # Direct scalar weighted sum (no source module or vectorized implementation).
    def integ(tt,z):return tt/n*math.fsum((tt*(1+u))**(q-p)*math.exp(-l*tt*(1+u)) for u in z)
    return math.log2(integ(2*t,vs)/integ(t,us))+g
@lru_cache(None)
def cent(i,a):return round(calc(P[i],a)*1e6)
@lru_cache(None)
def delta(cx,a):
    if a=='G':return 8002
    q,t,n=spec(a);r=(.035 if cx=='wide' else .005)/n
    bound=(2*max(abs(q-1),abs(q-3))*(-math.log1p(-r))+3*t*r/256)/math.log(2)+.008
    return math.ceil(bound*1e6)+2
def box(cx,i,a):
    if i==OTHER or cx=='missing' and a=='G' and P[i][2]==.5:return None
    o=cx=='outer' and a in ('L1','F1','I1') and P[i][1]>0;rad=200001 if o else 75001;c=cent(i,a)
    return c-rad,c+rad,not o
def masks(cx,a,z):
    lo=z-delta(cx,a);hi=z+delta(cx,a);U=set();L=set();K=set()
    for i in range(31):
        b=box(cx,i,a)
        if b is None:U.add(i);continue
        lower,upper,exact=b
        if lower<=hi and lo<=upper:
            U.add(i)
            if exact:
                L.add(i)
                if lower<=lo and hi<=upper:K.add(i)
    return U,L,K
def initial(cx):return set(range(30)) if cx!='incomplete' else {i for i,t in enumerate(P) if t[2]!=.5}|{OTHER}
def projections(U):return [sorted({LAB[i][j] for i in U}) for j in range(5)]
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--C',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args();p=a.C/'public'
    E=json.loads((p/'evidence.json').read_text());S=json.loads((p/'summary.json').read_text());gs=E['groups']
    ck(E['protocol_sha']==sha(p/'PROTOCOL_FR.md'),'protocol');ck(S['source_sha']==sha(p/'evidence.json'),'data_hash')
    ck(len(gs)==72,'group_count');ck(collections.Counter(g['split'] for g in gs)=={0:8,1:16,2:32,3:16},'split_sizes')
    cal=[];stop_counts=collections.Counter();truth_in_valid=0
    for g in gs:
        sp,rep,cx=g['split'],g['rep'],g['context'];ck(cx==(CTX[rep%4] if sp<3 else STRESS[rep//4]),'context')
        ck(len(g['worlds'])==30,'world_count');cs=[]
        for w in g['worlds']:
            i=w['i'];truth=tuple(w['truth']);ck(truth==((P[i][0],1/512,P[i][2]) if cx=='outside' and P[i][1]>0 else P[i]),'truth')
            o=w['observations'];ck(set(o)==set(A),'observations')
            M={}
            for action,v in o.items():
                nominal=calc(truth,action);actual=calc(truth,action,v['u'],v['v']) if action!='G' else nominal
                if cx=='hidden_gain' and action!='G':actual+=.35
                ck(abs(nominal-v['nominal'])<1e-12 and abs(actual-v['actual'])<1e-12,'raw_signal_model')
                ck(round((actual+v['eta']+v['noise'])*1e6)==v['z'],'quantized_observation')
                ck(v['delta']==delta(cx,action) and len(v['readings'])==READ[action],'instrument_bound')
                if sp<3:ck(abs(v['z']-(nominal+v['eta'])*1e6)<=v['delta'],'instrument_coverage')
                M[action]=masks(cx,action,v['z']);cs.append(abs(v['z']-cent(i,action))/v['delta'])
            if sp<2:ck(not w['policies'],'DEV_CAL_no_policy');continue
            ck([r['policy'] for r in w['policies']]==list(POL),'policies')
            for r in w['policies']:
                pol=r['policy'];state=initial(cx);U=state.copy();L=state-{OTHER};K=L.copy();acq=pl=reads=0;path=[]
                for j,t in enumerate(r['trace']):
                    av=[a for a in A if a not in path and acq+pl+COST[a]<=900 and reads+READ[a]<=32]
                    action=t['action'];debit=t['debit']
                    if pol.startswith('MC') or pol=='GREEDY':
                        n=(4 if pol=='MC4' else 8) if pol.startswith('MC') else len(U)
                        ck(debit==len(av)*n and acq+pl+debit<=900,'planning_debit')
                        av=[a for a in av if acq+pl+debit+COST[a]<=900]
                        if not av:ck(action=='STOP' and t['scores'] is None,'stop_no_action')
                        else:
                            ck(set(t['scores'])==set(av),'score_menu')
                            # The archived score vector itself is checked against
                            # tie-breaking and the chosen action on every step.
                            best=min(av,key=lambda a:(-t['scores'][a][0],COST[a],a))
                            ck(action==(best if t['scores'][best][0]>0 else 'STOP'),'score_choice')
                    else:
                        ck(debit==0,'nonadaptive_debit')
                        if pol in FIX:ck(action==FIX[pol][j],'fixed_sequence')
                        elif pol=='RANDOM':
                            u=np.random.default_rng(np.random.SeedSequence([13297381,2,sp,rep])).random((4,8))[j,0]
                            ck(action==av[int(u*len(av))],'random_choice')
                    pl+=debit
                    if action=='STOP':ck(j==len(r['trace'])-1,'STOP_last')
                    else:
                        ck(action in av,'admissible');path.append(action);acq+=COST[action];reads+=READ[action]
                        uu,ll,kk=M[action];U.intersection_update(uu);L.intersection_update(ll);K.intersection_update(kk)
                    ck(K<=L<=U and t['U']==sorted(U) and t['L']==sorted(L) and t['K']==sorted(K),'K_L_U_trace')
                ck(path==r['path'] and reads==r['readings']<=32 and acq==r['acq'] and pl==r['planning'] and acq+pl==r['total']<=900,'budget')
                answers=[v[0] if len(v)==1 and K and L and cx!='incomplete' and v[0]!='UNKNOWN' else None for v in projections(U)]
                ck(r['labels']==projections(U) and r['ans']==answers,'answers')
                ck(r['correct']==[v==y for v,y in zip(answers,labels(truth))] and r['false']==[v is not None and v!=y for v,y in zip(answers,labels(truth))],'answer_flags')
                retained=truth in P and P.index(truth) in U
                ck(r['truth_retained']==retained,'truth_retained')
                if sp==2:ck(retained and not any(r['false']),'HELD_guarantees');truth_in_valid+=1
                if cx=='incomplete':ck(OTHER in U and all(v is None for v in answers),'open_catalogue')
                stop_counts[r['stop']]+=1
                # Final STOP cause, including termination with no trace entry.
                if r['stop']=='budget':
                    av=[a for a in A if a not in path and acq+pl+COST[a]<=900 and reads+READ[a]<=32]
                    ck(not av or pol in FIX and FIX[pol][len(path)] not in av,'stop_budget')
                elif r['stop']=='fixed':ck(pol in FIX and len(path)==len(FIX[pol]),'stop_fixed')
                elif r['stop']=='empty':ck(not U,'stop_empty')
                elif r['stop']=='planning_budget':
                    av=[a for a in A if a not in path and acq+pl+COST[a]<=900 and reads+READ[a]<=32];n=4 if pol=='MC4' else 8 if pol.startswith('MC') else len(U)
                    ck(acq+pl+len(av)*n>900,'stop_plan_budget')
                elif r['stop']=='nonpositive':ck(r['trace'][-1]['action']=='STOP' and max(v[0] for v in r['trace'][-1]['scores'].values())<=0,'stop_nonpositive')
                elif r['stop']=='no_acquisition_after_planning':ck(r['trace'][-1]['action']=='STOP' and r['trace'][-1]['scores'] is None,'stop_noacq')
                else:ck(r['stop']=='limit' and len(path)==4,'stop_limit')
        mx=max(cs);ck(abs(mx-g['cal_score'])<1e-13 and g['cal_covered']==(mx<=E['calibration']['width']),'group_calibration')
        if sp==1:cal.append(mx)
    ck(E['calibration']['rank']==16 and E['calibration']['width']==max(cal) and np.allclose(E['calibration']['scores'],cal,rtol=0,atol=1e-13),'CAL_rank')
    # Entire aggregate policy tables and bootstrap are independently rebuilt.
    tables={}
    for key,gset in [('HELD',[g for g in gs if g['split']==2])]+[(cx,[g for g in gs if g['context']==cx and g['split']>=2]) for cx in CTX+STRESS]:
        tables[key]={}
        for pol in POL:
            rr=[r for g in gset for w in g['worlds'] for r in w['policies'] if r['policy']==pol];n=len(rr)
            out=dict(n=n,correct=[sum(r['correct'][j] for r in rr) for j in range(5)],false=[sum(r['false'][j] for r in rr) for j in range(5)],abstained=[sum(r['ans'][j] is None for r in rr) for j in range(5)],truth_retained=sum(r['truth_retained'] for r in rr),stop=dict(collections.Counter(r['stop'] for r in rr)))
            out.update({k:sum(r[k] for r in rr)/n for k in ('acq','planning','total','readings')})
            ck(out==S['tables'][key][pol],'aggregate_policy_table')
            tables[key][pol]=out
    held=[g for g in gs if g['split']==2];rng=np.random.default_rng(13297382);ix=np.concatenate([rng.choice([j for j,g in enumerate(held) if g['context']==cx],(10000,8),replace=True) for cx in CTX],axis=1)
    contrasts=[]
    for a1,b1,j in [('FIX_CAL','FIX_RED',4),('MC8','FIX_CAL',4),('MC8_FORM','MC8',1)]:
        d=np.array([sum(int(next(r for r in w['policies'] if r['policy']==a1)['correct'][j])-int(next(r for r in w['policies'] if r['policy']==b1)['correct'][j]) for w in g['worlds'])/30 for g in held])
        lo,hi=np.quantile(d[ix].mean(axis=1),[.05/6,1-.05/6]);gate=bool(lo>0 and not any(tables['HELD'][p]['false'][j] for p in (a1,b1)) and all(tables['HELD'][p]['truth_retained']==960 for p in (a1,b1)))
        contrasts.append(dict(P=a1,Q=b1,question=j,difference=float(d.mean()),CI=[float(lo),float(hi)],gate=gate))
    ck(contrasts==S['contrasts'],'three_gates')
    for k,g in S['calibration'].items():
        ss=[v for v in gs if v['split']==int(k)];ck(g=={'covered':sum(z['cal_covered'] for z in ss),'n':len(ss)},'coverage_CAL')
    for cx,r in S['coverage'].items():
        gg=[g for g in gs if g['split']>=2 and g['context']==cx];n=0;good=0;ag=0
        for g in gg:
            allgood=True
            for w in g['worlds']:
                for ac,v in w['observations'].items():
                    n+=1;ok=abs(v['z']-(v['nominal']+v['eta'])*1e6)<=v['delta'];good+=ok;allgood &=ok
            ag+=allgood
        ck(r==dict(groups=len(gg),measurements=n,local_instrument_covered=good,all_covered_group=ag),'local_coverage_summary')
    out=dict(assertions=sum(C.values()),checks=dict(C),all_HELD_truth_retained=truth_in_valid,contrasts=contrasts,stop_counts=stop_counts,HELD=tables['HELD'],stress={k:tables[k] for k in STRESS},scope='Independent sets/costs/STOP/summary; scores choice audited all steps, score numerical derivation already separate by primary audit; no physical claim.')
    a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
