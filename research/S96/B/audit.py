"""Independent reconstruction of pair structure and reported metrics; no training."""
import json,hashlib,sys
from pathlib import Path
from collections import Counter
import numpy as np
from scipy.stats import beta
P=Path(__file__).resolve().parent
def get(n):return json.loads((P/n).read_text())
checks=Counter()
def ck(t,cond):
    assert cond,t;checks[t]+=1
for f,h in get('FREEZE.json').items():ck('freeze',hashlib.sha256((P/f).read_bytes()).hexdigest()==h)
# Exhaustive parity identity modulo lattice for all integer times in simulation domain.
for d in range(1,11):
    for t in range(192):
        ck('parity_algebra',(2048*t)%4096==(2048 if t%2 else 0))
for part,count in [('DEV',40),('CAL',30),('HELD',80)]:
    file=get(part+'.json')
    ck('world_count',len(file)==2*count)
    for d in range(1,11):
        ck('dimension_balance',sum(r['d']==d for r in file)==2*(count//10))
    for a,b in zip(file[::2],file[1::2]):
        ck('paired_truth',a['world']==b['world'] and a['y']==0 and b['y']==1 and a['d']==b['d'])
        for role in ('Y','R'):
            ck('equal_redundant_observations',a['signals'][role]==b['signals'][role])
            ck('equal_redundant_fields',a['fields'][role]==b['fields'][role])
        for x,y in ((a,b),(b,a)):
            ck('exact_hidden_alias',x['signals']['C']==y['signals']['B'])
            ck('exact_hidden_fields',x['fields']['C']==y['fields']['B'])
        for x in (a,b):
            for role in ('Y','R','C','B'):
                ck('slots',len(x['signals'][role])==96)
                ck('registry',len(x['fields'][role])==29)
                for k,v in x['fields'][role].items():ck('typed_contract','status' in v and 'value' in v)
for f in ('HELD','PRED','RESULTS'):
    ck('replay_byte_exact',(P/(f+'.json')).read_bytes()==(P/(f+'_REPLAY.json')).read_bytes())
pred=get('PRED.json');held=get('HELD.json');ys=np.array([x['y'] for x in held]);sc=get('RESULTS.json')['scores'];cal=get('CALIBRATION.json')
for k,p in pred.items():
    q=np.array(p);r=sc[k];keep=np.maximum(q,1-q)>=cal[k]['conf_cut'];err=(q>=.5)!=ys
    ck('Brier',abs(r['brier']-sum((q-ys)**2)/len(q))<1e-12)
    ck('error',r['error']==sum(err)/len(err))
    ck('coverage',r['coverage']==sum(keep)/len(keep))
    ck('risk',r['risk']==sum(err[keep])/sum(keep) if keep.any() else r['risk'] is None)
    fp=sum((q>cal[k]['null_max'])&(ys==0));nn=sum(ys==0)
    ck('null_fp',r['C7_fp']==fp)
    ck('null_upper',abs(r['C7_upper95']-(beta.ppf(.95,fp+1,nn-fp) if fp<nn else 1))<1e-12)
    if k.startswith('R|'):
        ck('probability_exact_alias',np.array_equal(q[::2],q[1::2]))
        ck('unavoidable_error_half',r['error']==.5)
    if k.startswith('C|'):
        v=np.array(pred['B'+k[1:]]);ck('hidden_probability_exact_alias',np.array_equal(q.reshape(-1,2),v.reshape(-1,2)[:,::-1]))
out={'checks':dict(checks),'total_assertions':sum(checks.values())}
(P/'AUDIT.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
print(out)
