"""Post-reserve replay correction ONLY: source/fit/reserve results/gates untouched.
JSON sort_keys=True changes nested dict iteration order at load. Restore original
declared reverse->permute order prior to evaluating. Preserve original failed replay.
"""
from pathlib import Path
import hashlib
import json
import s80a as a
p=a.ROOT/'replay_r1'; p.mkdir(exist_ok=True)
gs0=a.load(a.ROOT/'dev'/'groups.json'); gs1=a.load(a.ROOT/'held'/'groups.json')
f=a.load(a.ROOT/'dev'/'fit.json')
chosen=[next(g for g in gs0+gs1 if g['family']==fam) for fam in a.PROT['split']['DEV']['families']+a.PROT['split']['HELD']['families']]
rows=[a.one((g['family'],g['d_true'],g['seed'])) for g in chosen]
assert rows==chosen
pr0,ord0,no0,meta0=a.evaluate(gs1,f)
key=lambda r:(r['seed'],r['n'],r['order'])
assert sorted(ord0,key=key)==sorted(a.load(a.ROOT/'held'/'order.json'),key=key)
for g in gs1:
    for v in g['views']: v['orders']={k:v['orders'][k] for k in ('reverse','permute')}
pred,ordrs,noise,meta=a.evaluate(gs1,f); summary=a.summarise(gs1,pred,ordrs,noise,meta)
eq={}
for name,o in [('predictions',pred),('order',ordrs),('noise',noise),('summary',summary)]:
    q=p/(name+'.json'); a.dump(q,o)
    eq[name]=a.hashfile(q)==a.hashfile(a.ROOT/'held'/(name+'.json'))
assert all(eq.values())
a.dump(p/'replay_summary.json',{'exact_groups':len(rows),'exact_views':len(rows)*len(a.SIZES),'keyed_order_exact':True,'equal_result_files':eq,'passed':True,'original_replay_status':'FAILED_ORDER_SERIALIZATION_ONLY','scope':'post-reserve replay correction, no source/fits/science modification'})
print((p/'replay_summary.json').read_text())
