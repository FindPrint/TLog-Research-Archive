"""S136-A conditional variable-dimension/acquisition geometry."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import argparse,json,math,itertools,collections,hashlib
from pathlib import Path
from fractions import Fraction as F
import numpy as np
from scipy.optimize import linprog
SEED=1369187;EPS=.04;TOL=1e-8
PROTO='982214141ce89623d316d58a929fb2084cad6c514a09a764e7310f3c40a0e8b4'
L=np.array([1.,2.,1.]);W=L/4
N=12
def basisrow(k):
    v=np.zeros(N);v[k]=1.;return v
D=np.array([basisrow(i) for i in range(3)]);B=np.array([basisrow(3+i) for i in range(3)]);A=np.array([basisrow(6+i) for i in range(3)]);BE=np.array([basisrow(9+i) for i in range(3)])
RET=D-2*A+BE;RG=D-2*A
BASE={f'Z{i+1}':D[i]+B[i] for i in range(3)}|{'Abar':W@A,'Betabar':W@BE}
ACTIONS={'Bbar':W@B,'D12':D[0]-D[1],'D13':D[0]-D[2]}
for i in range(3):
    ACTIONS.update({f'B{i+1}':B[i],f'D{i+1}':D[i],f'A{i+1}':A[i],f'Beta{i+1}':BE[i],f'RET{i+1}':RET[i],f'Zrep{i+1}':D[i]+B[i]})
# Total D is mean primitive for reference grid; total tensions retain the integral length.
TARGET={'Dbar':W@D,'Tret_total':L@RET,'Trg_total':L@RG,'D12':D[0]-D[1],'D13':D[0]-D[2]}
for i in range(3):
    TARGET.update({f'D{i+1}':D[i],f'Tret{i+1}':RET[i],f'Trg{i+1}':RG[i]})
QGROUPS={'total':('Dbar','Tret_total','Trg_total'),'variation':('D12','D13'),'geometry_local':('D1','D2','D3'),'physical_local':('Tret1','Tret2','Tret3','Trg1','Trg2','Trg3')}
FIXED={'FIX_REPEAT':('Zrep1','Zrep2','Zrep3'),'FIX_AGG':('Bbar','D2','Zrep2'),'FIX_LOCAL':('D1','D2','D3'),'FIX_CONTRAST':('Bbar','D12','D13'),'FIX_TRANSPORT':('A1','A2','Beta1'),'FIX_RET':('RET1','RET2','RET3'),'FIX_MIX':('D1','D3','A1')}
BOUNDS=[(2.,6.)]*3+[(-1.,1.)]*3+[(1.,3.)]*3+[(-.5,.5)]*3
WORLDS=('F','V','B','T')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x):Path(p).write_text(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False,default=lambda o:o.item() if isinstance(o,np.generic) else (_ for _ in ()).throw(TypeError(type(o))))+'\n')
def frow(v):return [F(str(float(x))) for x in v]
def reduce_row(v,bs):
    v=frow(v) if not isinstance(v[0],F) else list(v)
    for i,b in bs:
        if v[i]:c=v[i];v=[x-c*y for x,y in zip(v,b)]
    return v
def add(v,bs):
    w=reduce_row(v,bs)
    for i,x in enumerate(w):
        if x:
            w=[z/x for z in w];return sorted([*bs,(i,w)],key=lambda p:p[0])
    return bs
def rowbasis(rows):
    b=[]
    for r in rows:b=add(r,b)
    return b
def id_targets(b):return tuple(k for k,v in TARGET.items() if not any(reduce_row(v,b)))
def structure():
    b0=rowbasis(BASE.values());rows=[];maxes={}
    for n in range(4):
        for acts in itertools.combinations(sorted(ACTIONS),n):
            b=rowbasis([*BASE.values(),*[ACTIONS[k] for k in acts]])
            ids=id_targets(b);counts={k:sum(t in ids for t in v) for k,v in QGROUPS.items()}
            rows.append({'actions':acts,'rank':len(b),'identifiable':ids,'question_counts':counts})
    final=[r for r in rows if len(r['actions'])==3]
    for k in QGROUPS:
        mx=max(r['question_counts'][k] for r in final)
        cand=[r['actions'] for r in final if r['question_counts'][k]==mx];maxes[k]={'max':mx,'n_sets':len(cand),'examples':cand[:5]}
    seq=[];b=b0
    for _ in range(3):
        choices=[]
        last=set(id_targets(b))
        for k in sorted(set(ACTIONS)-set(seq)):
            bb=add(ACTIONS[k],b);gain=len(set(id_targets(bb))-last)
            choices.append((-gain,k,bb))
        _,k,b=min(choices,key=lambda r:(r[0],r[1]));seq.append(k)
    policies=FIXED|{'RANK_POLICY':tuple(seq)};policy_info={}
    for k,acts in policies.items():
        bb=rowbasis([*BASE.values(),*[ACTIONS[x] for x in acts]]);ids=id_targets(bb)
        lost={}
        for x in acts:
            aa=[y for y in acts if y!=x];lost[x]=sorted(set(ids)-set(id_targets(rowbasis([*BASE.values(),*[ACTIONS[z] for z in aa]]))))
        policy_info[k]={'actions':acts,'rank':len(bb),'identifiable':ids,'lost_on_removal':lost}
    return {'rows':rows,'base_rank':len(b0),'base_targets':id_targets(b0),'best_by_question':maxes,'policies':policies,'policy_info':policy_info}
def generate():
    out=[]
    for split,n in [('HELD',24),('HIDDEN_BIAS',12)]:
        for i in range(n):
            rr=np.random.default_rng(np.random.SeedSequence([SEED,1,int(split!='HELD'),i]));d0=float(rr.uniform(3.85,4.15));v=float(rr.uniform(.35,.75));a0=float(rr.uniform(1.8,2.2));b0=float(rr.uniform(-.1,.1));h=np.array([v,0.,-v]);jj=np.array([.15,0.,-.15])
            e=rr.uniform(-EPS,EPS,len(BASE));worlds=[]
            for j,w in enumerate(WORLDS):
                dd=np.full(3,d0)+(h if w in ('V','T') else 0)
                bb=-h if w=='V' else h.copy() if w=='B' else np.zeros(3)
                if split!='HELD':bb[0]+=.8
                aa=np.full(3,a0)+(jj if w=='V' else 0);be=np.full(3,b0)
                x=np.r_[dd,bb,aa,be]
                # Canonical paired baseline centers computed separately to avoid floating cancellation breaking byte equality.
                z0=np.full(3,d0)+(h if w in ('B','T') else 0);z0[0]+=.8 if split!='HELD' else 0
                vals=np.r_[z0,a0,b0]+e
                base=dict(zip(BASE,map(float,vals)))
                rng=np.random.default_rng(np.random.SeedSequence([SEED,2,int(split!='HELD'),i,j]))
                add={}
                for name,r in ACTIONS.items():
                    bias=.25 if split!='HELD' and name.startswith('B') and not name.startswith('Beta') else 0.
                    add[name]=float(r@x+rng.uniform(-EPS,EPS)+bias)
                worlds.append({'world':w,'truth':x.tolist(),'base':base,'acquisition':add})
            assert worlds[0]['base']==worlds[1]['base'] and worlds[2]['base']==worlds[3]['base']
            out.append({'split':split,'i':i,'worlds':worlds})
    return out
def matrices(w,acts):
    rows=np.array([*BASE.values(),*[ACTIONS[a] for a in acts]])
    y=np.array([*w['base'].values(),*[w['acquisition'][a] for a in acts]])
    return np.vstack([rows,-rows]),np.r_[y+EPS,-y+EPS]
def solve(w,acts):
    M,b=matrices(w,acts);x=np.array(w['truth']);valid=bool(all(l-TOL<=z<=h+TOL for z,(l,h) in zip(x,BOUNDS)) and np.max(M@x-b)<=TOL)
    res=linprog(np.zeros(N),A_ub=M,b_ub=b,bounds=BOUNDS,method='highs')
    if not res.success:
        return {'status':'EMPTY_DECLARED_REGION','truth_retained':False}
    extrema={}
    def opt(c):
        lo=linprog(c,A_ub=M,b_ub=b,bounds=BOUNDS,method='highs');hi=linprog(-c,A_ub=M,b_ub=b,bounds=BOUNDS,method='highs')
        assert lo.success and hi.success;return [float(lo.fun),float(-hi.fun)]
    for k,c in TARGET.items():
        extrema[k]=opt(c)
    extrema['D23']=opt(D[1]-D[2])
    # Minimum feasible range = min t s.t. every ordered dimension difference ≤ t.
    M2=np.column_stack([M,np.zeros(len(M))]);b2=np.r_[b,np.zeros(6)]
    rows=np.array([np.r_[D[i]-D[j],-1.] for i in range(3) for j in range(3) if i!=j])
    re=linprog(np.r_[np.zeros(N),1.],A_ub=np.vstack([M2,rows]),b_ub=b2,bounds=BOUNDS+[(0.,4.)],method='highs')
    assert re.success;low_range=float(re.fun);high_range=max(max(abs(v) for v in extrema[k]) for k in ('D12','D13','D23'))
    var='CERTIFIED_VARIABLE' if low_range>.10+TOL else 'CERTIFIED_NEAR_FIXED' if high_range<=.10-TOL else 'AMBIGUOUS'
    true_range=float(np.ptp(x[:3]));wrong_var=(var=='CERTIFIED_VARIABLE' and true_range<=.10) or (var=='CERTIFIED_NEAR_FIXED' and true_range>.10)
    def sign(iv):return 1 if iv[0]>TOL else -1 if iv[1]<-TOL else None
    def check(iv,y):
        sig=sign(iv);tr=1 if y>TOL else -1 if y<-TOL else 0
        return {'sign':sig,'true':tr,'covered':iv[0]-TOL<=y<=iv[1]+TOL,'wrong':sig is not None and sig!=tr}
    targets={k:check(v,float(TARGET[k]@x)) for k,v in extrema.items() if k in TARGET}
    diag={}
    for i in range(3):
        iv=extrema[f'D{i+1}'];diag[str(i+1)]=[check([iv[0]-r,iv[1]-r],x[i]-r) for r in range(1,11)]
    tot=extrema['Dbar'];diag['TOTAL']=[check([4*(tot[0]-r),4*(tot[1]-r)],4*(float(W@x[:3])-r)) for r in range(1,11)]
    return {'status':'FEASIBLE_DECLARED_REGION','truth_retained':valid,'extrema':extrema,'range':[low_range,high_range],'fixed_compatible':low_range<=TOL,'variation':var,'wrong_variation':wrong_var,'true_range':true_range,'targets':targets,'grid':diag}
def analyze(g,st):
    rows=[]
    for group in g:
        for w in group['worlds']:
            for pol,acts in st['policies'].items():
                s=solve(w,acts);rows.append({'split':group['split'],'i':group['i'],'world':w['world'],'policy':pol,'result':s})
    summaries={}
    for split in ('HELD','HIDDEN_BIAS'):
        summaries[split]={}
        for pol in st['policies']:
            a=[r['result'] for r in rows if r['split']==split and r['policy']==pol];b=[r for r in a if r['status'].startswith('FEASIBLE')]
            s={'n':len(a),'feasible':len(b),'truth_retained':sum(r['truth_retained'] for r in a),'variation':{},'wrong_variation':sum(r['wrong_variation'] for r in b),'fixed_compatible':sum(r['fixed_compatible'] for r in b),'question':{},'grid_certified':0,'grid_wrong':0}
            for k in ('CERTIFIED_VARIABLE','CERTIFIED_NEAR_FIXED','AMBIGUOUS'):s['variation'][k]=sum(r['variation']==k for r in b)
            for k,ts in QGROUPS.items():
                zz=[r['targets'][t] for r in b for t in ts]
                s['question'][k]={'n_slots':len(zz),'certified':sum(x['sign'] is not None for x in zz),'wrong':sum(x['wrong'] for x in zz),'covered':sum(x['covered'] for x in zz),'mean_width':float(np.mean([r['extrema'][t][1]-r['extrema'][t][0] for r in b for t in ts])) if b else None}
            zz=[z for r in b for a0 in r['grid'].values() for z in a0];s['grid_certified']=sum(z['sign'] is not None for z in zz);s['grid_wrong']=sum(z['wrong'] for z in zz);s['grid_covered']=sum(z['covered'] for z in zz);s['grid_slots']=len(zz)
            summaries[split][pol]=s
    return rows,summaries
def main():
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args();assert sha(Path(__file__).parent/'PROTOCOL_FR.md')==PROTO
    st=structure();g=generate();r,s=analyze(g,st)
    ok=all(v['truth_retained']==v['n'] and v['wrong_variation']==v['grid_wrong']==0 and all(q['wrong']==0 for q in v['question'].values()) for v in s['HELD'].values())
    dump(a.output,{'protocol_sha':PROTO,'structural':st,'groups':g,'decisions':r,'summary':s,'gates':{'G1':'EXACT_RANK_AUDIT','G2':ok,'G3':'QUESTION_SPECIFIC_DESCRIPTIVE'}});print('G2',ok,st['policies']['RANK_POLICY'])
if __name__=='__main__':main()
