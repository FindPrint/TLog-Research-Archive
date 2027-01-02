"""Independent brute-force check of the S117-C exact/MC result counts.
Does not import benchmark.py or reuse its cached inverse solver.
"""
import argparse,collections,itertools,json,hashlib
from pathlib import Path
import numpy as np

def op(w):
    p,q,b,h,c=map(int,w)
    return p+c*q+b,p+c*q+b,p-c*q+b,q+h,p+h*q
def targ(ws,n):
    return {w[:n] for w in ws}
def main():
    a=argparse.ArgumentParser();a.add_argument('protocol',type=Path);a.add_argument('results',type=Path);a.add_argument('--out',type=Path,required=True);args=a.parse_args()
    j=json.loads(args.results.read_text());assert hashlib.sha256(args.protocol.read_bytes()).hexdigest()==j['protocol_sha256']
    C=list(itertools.product((-1,0,1),(-1,1),(-1,0,1),(-1,0,1),(-1,1)))
    E=np.random.default_rng(1173107).integers(-1,2,(108,8,6))
    rng=np.random.default_rng(1178903);S=[[rng.permutation(108).tolist() for _ in range(8)] for _ in C]
    names=('R_repeat','O_opposite','Q_complement','M_mixed')
    assertions=0;rows=0;alias_valid=False;overlap_valid=False
    for mode,result in j['scenarios'].items():
        tally=collections.defaultdict(collections.Counter);mt=collections.defaultdict(collections.Counter);choice=collections.Counter()
        for i,nom in enumerate(C):
            if mode=='unannounced_new_mechanism' and nom[0]!=1:continue
            truth=(2,*nom[1:]) if mode=='unannounced_new_mechanism' else nom
            for k in range(8):
                e=E[i,k];y=list(v+int(n) for v,n in zip(op(truth),e))
                if mode=='unannounced_operator_transfer':y[3]+=2;y[4]-=2
                b=truth[2];c=truth[4];eps=0
                if mode.startswith('missing_'):b=None
                if mode=='bounded_declared':b+=int(e[5]);eps=1
                if mode=='biased_declared':b+=1
                if mode.endswith('_unknown'):c=None
                if mode=='exact_wrongcontext':c=-c
                initial=[w for w in C if (b is None or abs(w[2]-b)<=eps) and (c is None or w[4]==c) and abs(op(w)[0]-y[0])<=1]
                def after(a,value):return [w for w in initial if abs(op(w)[a+1]-value)<=1]
                if initial:
                    ranking=[]
                    for q in range(4):
                        values=range(min(op(w)[q+1] for w in initial)-1,max(op(w)[q+1] for w in initial)+2)
                        alternatives=[after(q,x) for x in values]
                        ranking.append((max(len(targ(ws,2)) for ws in alternatives),max(len(targ(ws,1)) for ws in alternatives),q))
                    act=min(ranking)[2];choice[names[act]]+=1
                else:act=None;choice['none']+=1
                fixed={name:after(q,y[q+1]) for q,name in enumerate(names)}
                final=fixed[names[act]] if act is not None else []
                for name,ws in {'baseline':initial,**fixed,'active':final}.items():
                    t=tally[name];t['n']+=1;t['true_latent_feasible']+=truth in ws;t['incompatible']+=not ws
                    for label,n in [('coarse',1),('detailed',2)]:
                        z=targ(ws,n);valid=truth[:n] in z
                        t[label+'_coverage']+=valid;t[label+'_singleton_correct']+=len(z)==1 and valid;t[label+'_singleton_wrong']+=len(z)==1 and not valid;t[label+'_ambiguous']+=len(z)>1;t[label+'_empty']+=not z
                for m in (8,32,108):
                    sample=set(C[v] for v in S[i][k][:m]);part=[w for w in final if w in sample];t=mt[str(m)];t['n']+=1;t['false_incompatible']+=bool(final) and not part
                    for label,n in [('coarse',1),('detailed',2)]:
                        p=targ(part,n);f=targ(final,n);candidates=targ(C,n) if m<108 else f
                        t[label+'_naive_coverage']+=truth[:n] in p;t[label+'_naive_false_singleton']+=len(p)==1 and len(f)>1;t[label+'_naive_wrong_singleton']+=len(p)==1 and truth[:n] not in p;t[label+'_naive_singleton']+=len(p)==1;t[label+'_missed_exact_target']+=p!=f
                        t[label+'_conservative_coverage']+=truth[:n] in candidates;t[label+'_conservative_false_singleton']+=len(candidates)==1 and len(f)>1;t[label+'_conservative_singleton']+=len(candidates)==1
                rows+=1
        assert dict(choice)==result['active_choices'];assertions+=1
        for name,t in tally.items():
            for k,v in t.items():assert v==result['measurements'][name].get(k,0),(mode,name,k,v);assertions+=1
        for level,t in mt.items():
            for k,v in t.items():assert v==result['Monte_Carlo'][level].get(k,0),(mode,level,k,v);assertions+=1
    v=j['exact_baseline_alias'];wa,wb=v['world_A'],v['world_B']
    alias_valid=wa[:2]!=wb[:2] and wa[2]==wb[2] and wa[4]==wb[4] and op(wa)[0]==op(wb)[0]==v['same_baseline'] and op(wa)[1]==op(wb)[1]
    v=j['bounded_all_operator_overlap'];wa,wb=v['world_A'],v['world_B'];y=v['common_possible_observations']
    overlap_valid=wa[:2]!=wb[:2] and wa[2]==wb[2] and wa[4]==wb[4] and all(abs(x-z)<=1 for x,z in zip(op(wa),y)) and all(abs(x-z)<=1 for x,z in zip(op(wb),y))
    assert alias_valid and overlap_valid and rows==j['n_total_noise_cases'];assertions+=3
    args.out.write_text(json.dumps({'cases':rows,'independent_count_assertions':assertions,'exact_alias_valid':alias_valid,'bounded_all_operator_overlap_valid':overlap_valid,'results_sha256':hashlib.sha256(args.results.read_bytes()).hexdigest()},sort_keys=True,indent=2)+'\n')
    print('assertions',assertions)
if __name__=='__main__':main()
