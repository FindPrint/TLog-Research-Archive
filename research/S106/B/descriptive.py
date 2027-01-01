"""Prespecified descriptive summaries of individual fields only; no new criterion."""
import json,gzip,itertools
from pathlib import Path
import numpy as np
p=Path(__file__).resolve().parent
r=json.loads((p/'results.json').read_text());worlds=[json.load(gzip.open(f,'rt')) for f in sorted((p/'worlds'/'HELD').glob('*.gz'))]
out={'geometry_per_estimand':{},'ordered_history_per_estimand':{},'cross_family_signed_pairs':{}}
for mech in ('GRAPH','LAG'):
    gg=[g for g in worlds if g['mechanism']==mech]
    for w in (48,96,144):
        for k in gg[0]['views']['0'][str(w)]['geometry']:
            v=[]
            for g in gg:
                a=g['views']['0'][str(w)]['geometry'][k]['value'];b=g['views']['1'][str(w)]['geometry'][k]['value'];
                if isinstance(a,(float,int)) and isinstance(b,(float,int)):v.append((a,b))
            if v:
                z=np.asarray(v);d=z[:,1]-z[:,0];out['geometry_per_estimand'][f'{mech}|{w}|{k}']={'paired':len(v),'median_label0':float(np.median(z[:,0])),'median_label1':float(np.median(z[:,1])),'contrast_median':float(np.median(d)),'sign_counts':[int(np.sum(d<0)),int(np.sum(d==0)),int(np.sum(d>0))]}
        for j,k in itertools.product(('0','1'),r['registry']):
            v=[]
            for g in gg:
                a=g['views']['0'][str(w)]['historical'][j][k];b=g['views']['1'][str(w)]['historical'][j][k];
                if isinstance(a['value'],(float,int)) and isinstance(b['value'],(float,int)) and a['status'].startswith('AVAILABLE') and b['status'].startswith('AVAILABLE'):v.append((a['value'],b['value']))
            if v:
                z=np.asarray(v);d=z[:,1]-z[:,0];out['ordered_history_per_estimand'][f'{mech}|{w}|{j}|{k}']={'paired':len(v),'median_label0':float(np.median(z[:,0])),'median_label1':float(np.median(z[:,1])),'contrast_median':float(np.median(d)),'sign_counts':[int(np.sum(d<0)),int(np.sum(d==0)),int(np.sum(d>0))]}
pa=json.load(gzip.open(p/'pairs_atlas.json.gz','rt'))
for key,counts in pa.items():
    sp,mech,arm,horizon,j,k,l,m=key.split('|')
    if sp!='HELD':continue
    group='|'.join((mech,arm,horizon,r['registry'][k],r['registry'][m]));d=out['cross_family_signed_pairs'].setdefault(group,[0]*6)
    out['cross_family_signed_pairs'][group]=[a+b for a,b in zip(d,counts)]
(p/'descriptive.json').write_text(json.dumps(out,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
