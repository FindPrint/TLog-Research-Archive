"""S82-D post-HELD correction diagnostic: sum/mean units. Frozen outputs untouched."""
import gzip,json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).parent
p=json.loads(gzip.decompress((ROOT/'held/predictions.json.gz').read_bytes()))
s=json.loads((ROOT/'held/summary.json').read_text())
rows=[]
for i,c in enumerate(s['gates']['G3_predictive']['cells']):
    chosen=[r for r in p if r['W']==c['W'] and r['H']==c['H'] and r['method']==c['method'] and r['kind'] in ('stable','step','oscillation','stairs')]
    simple={r['id']:abs(r['pred']-r['true']) for r in chosen if r['rep']=='simple'}
    plus={r['id']:abs(r['pred']-r['true']) for r in chosen if r['rep']=='enhanced'}
    d=np.array([simple[key]-plus[key] for key in sorted(simple)])
    assert len(d)==160 and abs(d.mean()-c['gain'])<1e-14
    rng=np.random.default_rng(82028029+300+i)
    signs=rng.choice([-1.,1.],size=(9999,len(d)))
    obs=d.mean()
    p0=float((1+(signs@d>=obs-1e-15).sum())/10000)
    p1=float((1+(signs@d/len(d)>=obs-1e-15).sum())/10000)
    assert p0==c['p']
    rows.append({'W':c['W'],'H':c['H'],'method':c['method'],'gain':c['gain'],'p_R0':p0,'p_R1':p1,'p_holm_R0':c['p_holm'],'other_primary_conditions':bool(c['gain']>=.10 and c['CI95'][0]>0 and min(c['family_gain'].values())>=-.10)})
pv=np.array([r['p_R1'] for r in rows]);order=np.argsort(pv,kind='stable')
q=np.empty_like(pv); q[order]=np.minimum(1.,np.maximum.accumulate(pv[order]*(len(pv)-np.arange(len(pv)))))
for r,a in zip(rows,q): r['p_holm_R1']=float(a);r['pass_R1']=bool(a<.05 and r['other_primary_conditions'])
assert not any(r['pass_R1'] for r in rows)
out={'status':'POST_HELD_ARITHMETIC_CORRECTION_ONLY','note':'R0 compared permutation sums to observed mean; R1 compares means. Original R0 preserved; no refit or new data; no criterion changed.','rows':rows,'G3_R1_pass':False}
(ROOT/'signp_diagnostic_R1.json').write_text(json.dumps(out,sort_keys=True,separators=(',',':'))+'\n')
print('corrected minimum raw',min(r['p_R1'] for r in rows),'minimum Holm',min(r['p_holm_R1'] for r in rows),'passes',sum(r['pass_R1'] for r in rows))
