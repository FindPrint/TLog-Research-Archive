import json
from decimal import Decimal as D
from pathlib import Path
N=0
def dec(x):return D(str(x))
for part in ['dev','cal','held']:
    data=json.loads(Path(part+'.json').read_text())
    for r in data['rows']:
        if r['condition']=='DECLARED_INVALID':
            assert r['bounds'] is None; N+=1;continue
        ints=[]
        for j in range(2):
            e=dec(r['epsilon']); obs=[D(c[j])+dec(o) for c,o in zip(r['codes'],r['offs'])]
            ints.append((max(obs)-D('.5')-e,min(obs)+D('.5')+e))
        if any(l>u for l,u in ints):
            assert r['bounds'] is None; N+=1;continue
        a=ints[1][0]-ints[0][1]; b=ints[1][1]-ints[0][0]
        ql,qu=map(dec,r['q_bounds']);hl,hu=map(dec,r['h_bounds']);rl,ru=map(dec,r['r_bounds'])
        kl=ql/(2*hu*ru);ku=qu/(2*hl*rl)
        limits=[a*(kl if a>=0 else ku),b*(ku if b>=0 else kl)]
        for actual,expected in zip(r['bounds'],limits):
            assert abs(dec(actual)-expected)<D('1e-12');N+=1
        if r['condition']=='VALID':
            v=dec(r['truth']); assert limits[0]-D('1e-12')<=v<=limits[1]+D('1e-12');N+=1
print(f'{N} assertions indépendantes réussies')
