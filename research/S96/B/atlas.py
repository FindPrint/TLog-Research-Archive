"""Descriptive signed atlas of every field; not an additional confirmatory test."""
import json,math
from pathlib import Path
from collections import Counter
P=Path(__file__).resolve().parent
r=json.loads((P/'HELD.json').read_text())
fields=list(r[0]['fields']['Y'])
out={'description':'Counts of paired C-high minus C-low; 8 worlds per D. No averaging or significance inference. 4 crossing for eligible dimension-like fields only; not a physical diagnosis. R exact equality checked separately.'}
dimensionlike={'Higuchi','Katz','Petrosian','Sevcik','BoxCounting','DFA_Dim','CorrelationD2','InformationD1','TwoNN','VisibilityGraph','LevinaBickel','PCAIntrinsic95','LocalPCA','GraphDimension','MFA_Dim','SpectralDimension','SpectralDimensionBruteInfo'}
for d in range(1,11):
    a=[x for x in r if x['d']==d]
    tab={}
    for f in fields:
        c=Counter(); ref=Counter(); entries=[]
        for low,high in zip(a[::2],a[1::2]):
            x=low['fields']['C'][f];y=high['fields']['C'][f]
            u,v=x['value'],y['value']
            if f=='SpectralRegime':
                c['categorical_changed' if u!=v else 'categorical_equal']+=1;continue
            if any(z['status'] not in ('AVAILABLE_POINT','AVAILABLE_ZERO') for z in (x,y)) or u is None or v is None:
                c['not_comparable']+=1;continue
            s='increase' if v>u else 'decrease' if v<u else 'equal'
            c[s]+=1;entries.append({'world':low['world'],'delta':v-u})
            if f in dimensionlike:
                sg=lambda q:(q>4)-(q<4)
                ref['crossing' if sg(u)!=sg(v) else 'same_side']+=1
        assert sum(c.values())==8
        tab[f]={'direction':dict(c),'ref4_descriptive':dict(ref),'signed_deltas':entries}
    out[str(d)]=tab
(P/'ATLAS_D1_D10.json').write_text(json.dumps(out,ensure_ascii=False,sort_keys=True,allow_nan=False,separators=(',',':'))+'\n')
