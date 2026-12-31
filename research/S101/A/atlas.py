"""Descriptive atlas only; no additional decision gates or fitted thresholds."""
from run import *
from collections import Counter
from scipy.stats import binomtest
out={}
for part in ['DEV','CAL','HELD']:
    rows=load(P/f'{part}.json');fields={};relations={}
    for a,b in zip(rows[::2],rows[1::2]):
        assert a['world']==b['world'] and a['state']==0 and b['state']==1
        for i,w in enumerate(W):
            for j in range(2):
                signs={}
                for k in F:
                    x=a['views'][i]['fields'][j][k];y=b['views'][i]['fields'][j][k]
                    if k=='SpectralRegime':s='NON_ESTIMABLE' if x['value'] is None or y['value'] is None else 'SAME_CATEGORY' if x['value']==y['value'] else 'CHANGED_CATEGORY'
                    else:
                        c=val(x);d=val(y);e=d-c;q=rad(c)+rad(d)+rad(e);s='NON_ESTIMABLE' if not np.isfinite(e) else 'ZERO_EXACT' if e==0 else 'BELOW_RESOLUTION' if abs(e)<=q else 'UP' if e>0 else 'DOWN'
                    fields.setdefault(f'{w}:{j}:{k}',Counter())[s]+=1;signs[k]=s
                for k,l in itertools.combinations(NUM,2):
                    s,t=signs[k],signs[l];key=f'{w}:{j}:{k}|{l}';relations.setdefault(key,Counter())['SAME_SIGN' if s in ('UP','DOWN') and t==s else 'OPPOSITE' if s in ('UP','DOWN') and t in ('UP','DOWN') else 'NOT_SIGN_COMPARABLE']+=1
    tests=[]
    for k,v in fields.items():
        n=v['UP']+v['DOWN'];p=binomtest(v['UP'],n).pvalue if n else None
        tests.append({'key':k,'p':p,'counts':dict(v),'n_nonzero':n})
    ids=sorted([i for i,v in enumerate(tests) if v['p'] is not None],key=lambda i:tests[i]['p']);prev=0
    for j,i in enumerate(ids):prev=max(prev,min(1,tests[i]['p']*(len(ids)-j)));tests[i]['holm']=prev
    out[part]={'fields':fields,'pairs':relations,'tests':tests,'significant_holm_descriptive':int(sum(t.get('holm',1)<=.05 for t in tests))}
dump(P/'ATLAS.json',out)
