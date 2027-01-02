"""POST HOC only: test robust-witness-preserving tie-break without changing primary results."""
import argparse,json,collections
from pathlib import Path
from run import STATES,ACTIONS,LABELS,prediction,compat,worst,status
p=argparse.ArgumentParser();p.add_argument('--results',required=True);p.add_argument('--output',required=True);a=p.parse_args()
j=json.loads(Path(a.results).read_text());rows=[];summary={}
for g in j['groups']:
    if g['split']=='DEV' or g['context']=='invalid_declared':continue
    c,bounds,eps=prediction(g['context'])
    for w in g['worlds']:
        L=set(range(50));E=L.copy();U=L.copy();hist=[];M=compat(w['observations'],c,bounds)
        for k in range(3):
            choices=[q for q in ACTIONS if q not in hist]
            # Same exact minimax criterion; among equal U worst-case cardinalities, prefer potential robust witness labels.
            # This is not a guarantee of future L, which depends on the unresolved observation.
            vals={q:(worst(sorted(U),q,bounds,eps),-len({LABELS[i] for i in L if c[q][i]=='robust'})) for q in choices}
            q=min(choices,key=lambda q:(vals[q],q));hist.append(q);ll,ee,uu=M[q];L&=ll;E&=ee;U&=uu
            assert L<=E<=U
        st=status(L,U,w['true_state']);rows.append({'group':g['group'],'split':g['split'],'context':g['context'],'state_index':w['state_index'],'actions':hist}|st)
for split in ('HELD','STRESS'):
 for cx in sorted({r['context'] for r in rows if r['split']==split}):
    z=[r for r in rows if (r['split'],r['context'])==(split,cx)]
    summary[f'{split}|{cx}']={'n':len(z),'correct_unique':sum(r['correct_unique'] for r in z),'false_unique':sum(r['false_unique'] for r in z),'label_truth_retained':sum(r['label_truth_retained'] for r in z),'no_witness':sum(not r['L'] for r in z)}
Path(a.output).write_text(json.dumps({'scope':'POST_HOC witness-aware tie-break, not a guarantee or primary gate','summary':summary,'rows':rows},sort_keys=True,separators=(',',':'))+'\n');print(summary)
