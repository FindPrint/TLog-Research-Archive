"""Independent exact enumeration of sign-test p-values, support and archive checks."""
import gzip, hashlib, json, math
from pathlib import Path
from collections import Counter
import numpy as np
import study as S
H=Path(__file__).resolve().parent
count=0
def ck(x):
    global count
    assert x
    count+=1
def read(p):
    return json.loads(gzip.decompress(p.read_bytes()) if p.suffix=='.gz' else p.read_bytes())
for l in (H/'GEL.sha256').read_text().splitlines():
    digest,name=l.split();ck(hashlib.sha256((H/name).read_bytes()).hexdigest()==digest)
for split in S.P['groups']:
    rows=read(H/(split+'_R2.json.gz')); tables=read(H/(split+'_R2_summary.json'))
    ck(len(rows)==len(S.P['mechanisms'])*S.P['groups'][split])
    ck(len({(r['mechanism'],r['i']) for r in rows})==len(rows))
    for r in rows:
        for k,arm,variant in [('a',0,0),('b',0,1),('n0',2,0),('n1',3,0)]:
            ck(np.array_equal(r['signals'][k],S.make(split,r['mechanism'],r['i'],arm,variant)))
            ck(set(r['fields'][k])==set(S.FIELDS)|{'direct_lag1','direct_range'})
        if r['mechanism']=='C1':
            ck(r['signals']['a']==r['signals']['b']);ck(r['fields']['a']==r['fields']['b'])
        if r['mechanism']=='C2':ck(sorted(r['signals']['a'])==sorted(r['signals']['b']))
    for t,arm in [('effect',('a','b')),('null',('n0','n1'))]:
        table=tables[t]
        ck(len(table)==6*31)
        for item in table:
            rr=[r for r in rows if r['mechanism']==item['mechanism']]
            counts=Counter()
            for r in rr:
                a,b=[r['fields'][j][item['field']]['value'] for j in arm]
                if isinstance(a,str) and isinstance(b,str):k='categorical_same' if a==b else 'categorical_changed'
                elif not isinstance(a,(float,int)) or not isinstance(b,(float,int)):k='unavailable'
                else:k='plus' if b>a else 'minus' if b<a else 'ties'
                counts[k]+=1
            for k in ('plus','minus','ties','unavailable','categorical_same','categorical_changed'):ck(counts[k]==item[k])
            n=counts['plus']+counts['minus'];p=min(1,2*sum(math.comb(n,i) for i in range(min(counts['plus'],counts['minus'])+1))/2**n) if n else 1
            ck(abs(p-item['p'])<1e-14)
        # Independent Holm via cumulative maxima over sorted p.
        sorted_p=sorted(table,key=lambda x:x['p'])
        for j,item in enumerate(sorted_p):ck(abs(item['holm']-min(1,max((len(table)-i)*sorted_p[i]['p'] for i in range(j+1))))<1e-13)
# Explicit support failures. A known high-res synthetic setting does not establish physical confidence.
cases={
 'constant':(np.ones(256),{'order':'ordered_time','dt':1,'clock_provenance':'synthetic'}),
 'gap':(np.r_[np.arange(127.),np.nan,np.arange(128.)],{'order':'ordered_time','dt':1,'clock_provenance':'synthetic'}),
 'below_resolution':(1+1e-10*(np.arange(256)%2),{'order':'ordered_time','dt':1,'clock_provenance':'synthetic','resolution':1e-8}),
 'unordered':(S.make('DEV','C6',1,0,1),{'order':'unordered'}),
 'short':(np.arange(24.),{'order':'ordered_time','dt':1,'clock_provenance':'synthetic'})
}
qual={}
for key,(x,kw) in cases.items():
    out=S.core.s57_qualified_battery(x,backend='f3',**kw)
    fields=out['fields']
    qual[key]={'statuses':dict(Counter(q['status'] for q in fields.values())), 'growth':fields['MaxLyapunov']['status'],'defined':sum(q['value'] is not None for q in fields.values())}
    if key!='unordered':ck(all(q['value'] is None for q in fields.values()))
    else:
        q=fields['MaxLyapunov']; qual[key]['growth_support']=q['support_qualification'];qual[key]['growth_temporal']=q['temporal_qualification'];qual[key]['growth_legacy_value']=q['value'];ck(q['known_support']['value_per_time'] is None and q['support_qualification']=='REFUSED_UNORDERED')
(H/'audit.json').write_text(json.dumps({'checks':count,'C8':qual},indent=2,sort_keys=True)+'\n')
print(count,qual)
