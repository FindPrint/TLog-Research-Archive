import argparse, collections, hashlib, itertools, json, random
from pathlib import Path
QUESTIONS=('system','instrument','context','transport')
CAT=dict(enumerate(itertools.product((-1,0,1),(-1,0,1),(-1,1),(1,2))))
COST={'repeat':16,'cadence':28,'independent':44,'reference':36,'system_do':72,'instrument_do':60}
FIXED=('repeat','cadence','independent','reference','system_do','instrument_do')
SCENARIOS=('nominal','masked','wrong_context','hidden_bias')
POLICIES=('fixed','random','minimax','adaptive')
BUDGETS=(240,480,960)

def center(q,h):
    a,b,c,g=h
    return {'axis':12*c,'target':12*(a+b),'control':12*(a+b+g),'flux':12*(a+b),
            'repeat':12*(a+b),'cadence':12*(a+b*g),'independent':12*a,
            'reference':12*b,'system_do':12*(2*a+b),'instrument_do':12*(a+2*b)}[q]

def overlap(p,y): return abs(p-y)<=2

def sortkey(h,qs): return tuple(CAT[h][QUESTIONS.index(q)] for q in qs)
def projection(ids,qs): return len({sortkey(h,qs) for h in ids})
def measure(world,q):
    h=CAT[world['truth']]
    val=center(q,h)
    sc=world['scenario']
    if q=='axis' and sc=='masked': return None
    if q=='axis' and sc=='wrong_context': val=-val
    if sc=='hidden_bias' and q in ('independent','reference'):
        val += 12 if q=='independent' else -12
    return val+world['noise'][q]

def run(world,policy,budget,intervene):
    ids=list(CAT)
    spent=24; evals=0; paid=24; trace=[]
    for q in ('axis','target','control','flux'):
        y=measure(world,q)
        if y is None: continue
        if spent+2*len(ids)>budget: raise AssertionError('initial cap')
        spent+=2*len(ids); evals+=2*len(ids)
        ids=[h for h in ids if overlap(center(q,CAT[h]),y)]
    initial=ids[:]
    available=[q for q in FIXED if intervene or not q.endswith('_do')]
    if policy=='random':
        random.Random(world['random']).shuffle(available)
    while ids and available:
        if all(projection(ids,(q,))==1 for q in QUESTIONS): break
        n=len(ids); selected=None; predictions={}
        if policy in ('fixed','random'):
            for q in available:
                if spent+2*n+COST[q]<=budget:
                    selected=q;break
            if selected is None:break
            predictions[selected]={h:center(selected,CAT[h]) for h in ids}
            spent+=2*n; evals+=2*n
        else:
            focus=QUESTIONS if policy=='minimax' else next(((q,) for q in ('system','instrument','transport','context') if projection(ids,(q,))>1), QUESTIONS)
            # Evaluate only if one affordable acquisition remains after this plan.
            feasible=[q for q in available if spent+2*n+COST[q]<=budget]
            if not feasible:break
            scores=[]
            # Explicitly charge each evaluated prediction, no hidden samples.
            for q in sorted(feasible,key=lambda q:(COST[q],q)):
                if spent+2*n+COST[q]>budget:continue
                # Charge prediction construction (n), support enumeration (3n),
                # and each candidate/outcome overlap and label projection (2n per outcome).
                if spent+4*n+COST[q]+n>budget:continue
                p={h:center(q,CAT[h]) for h in ids};spent+=4*n;evals+=4*n
                possible={v+delta for v in p.values() for delta in (-1,0,1)}
                score_cost=2*n*len(possible)
                # If scoring does not fit, keep charged work but do not use partial score.
                if spent+score_cost+COST[q]+n>budget:continue
                spent+=score_cost;evals+=score_cost
                predictions[q]=p
                worst=max(projection([h for h,v in p.items() if overlap(v,y)],focus) for y in possible)
                scores.append((worst, COST[q],q))
            scores=[(a,b,q) for a,b,q in scores if spent+COST[q]+n<=budget]
            if not scores:break
            # objective worst remaining ambiguity, then operation cost, not oracle truth
            selected=min(scores)[2]
            spent+=n;evals+=n  # terminal filtering comparisons, cached predictions
        y=measure(world,selected);assert y is not None
        paid+=COST[selected];spent+=COST[selected]
        ids=[h for h,v in predictions[selected].items() if overlap(v,y)]
        trace.append({'query':selected,'value':y,'ids':ids[:],'cost':spent})
        available.remove(selected)
    assert spent==paid+evals and spent<=budget
    assert set(ids)<=set(initial)
    out={}
    for q in QUESTIONS:
        labels=sorted({CAT[h][QUESTIONS.index(q)] for h in ids})
        truth=CAT[world['truth']][QUESTIONS.index(q)]
        out[q]={'labels':labels,'correct_singleton':labels==[truth],
                'false_singleton':len(labels)==1 and labels!=[truth]}
    return {'scenario':world['scenario'],'truth':world['truth'],'group':world['group'],'policy':policy,'budget':budget,'intervention_available':intervene,
            'initial':initial,'remaining':ids,'true_retained':world['truth'] in ids,
            'questions':out,'cost':spent,'query_eval_cost':evals,'acquisition_cost':paid,'trace':trace}

def worlds(seed,n):
    r=random.Random(seed)
    return [{'group':i,'truth':r.randrange(len(CAT)),'scenario':SCENARIOS[i%4],
             'noise':{q:r.choice((-1,0,1)) for q in ('axis','target','control','flux')+FIXED},
             'random':r.randrange(2**32)} for i in range(n)]

def aggregate(rows):
    ret={}
    for key, grp in itertools.groupby(sorted(rows,key=lambda z:(z['budget'],z['intervention_available'],z['scenario'],z['policy'])),key=lambda z:(z['budget'],z['intervention_available'],z['scenario'],z['policy'])):
        g=list(grp); info={'n':len(g),'true_retained':sum(z['true_retained'] for z in g),'no_fit':sum(not z['remaining'] for z in g),
            'mean_cost':sum(z['cost'] for z in g)/len(g),'sum_query_eval':sum(z['query_eval_cost'] for z in g),'sum_acquisition_cost':sum(z['acquisition_cost'] for z in g),
            'queries':dict(sorted(collections.Counter(t['query'] for z in g for t in z['trace']).items()))}
        for q in QUESTIONS:
            info[q]={v:sum(z['questions'][q][v] for z in g) for v in ('correct_singleton','false_singleton')}
        ret['|'.join(map(str,key))]=info
    return ret

def write(path,j):
    path.write_text(json.dumps(j,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
def main():
    p=argparse.ArgumentParser();p.add_argument('--cohort',choices=('DEV','HELD'),required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    seed,n=(1191301,48) if a.cohort=='DEV' else (1191399,240)
    w=worlds(seed,n)
    rows=[run(x,p,b,i) for x,p,b,i in itertools.product(w,POLICIES,BUDGETS,(False,True))]
    a.output.mkdir(parents=True,exist_ok=True);write(a.output/'rows.json',rows);write(a.output/'summary.json',{'cohort':a.cohort,'worlds':n,'seed':seed,'decisions':len(rows),'summary':aggregate(rows)})
if __name__=='__main__':main()
