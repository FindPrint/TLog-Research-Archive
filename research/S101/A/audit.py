from run import *
from collections import Counter
def audit():
    checks=0
    def check(x):
        nonlocal checks
        assert x; checks+=1
    summary={}
    for part,n in [('DEV',32),('CAL',16),('HELD',32)]:
        rows=load(P/f'{part}.json');counter=Counter();affected={};nativecommon=[]
        check(len(rows)==n*2);check(len({(r['world'],r['state']) for r in rows})==n*2)
        for r in rows:
            check(r['part']==part);check([v['w'] for v in r['views']]==list(W))
            for b in r['views']:
                for a in b['fields']:
                    check(set(a)==set(F))
                    for k,v in a.items():
                        check(isinstance(v['status'],str));check(isinstance(v['unit'],str));counter[v['status']]+=1
            for variant,f in r['meta'].items():
                check(set(f)==set(F));a=r['views'][1]['fields'][0]
                for k in F:
                    q=affected.setdefault(variant,{}).setdefault(k,{'same':0,'changed':0,'noncomparable':0})
                    x=val(a[k]);y=val(f[k]);q['noncomparable' if not np.isfinite(x+y) else 'same' if math.isclose(x,y,rel_tol=1e-8,abs_tol=1e-10) else 'changed']+=1
            a,b,names,s=vector(r,'SIGN');check(len(set(names))==len(names));check(len(a)==len(b)==len(s))
            for v,q,z in zip(a,b,s):
                if z=='BELOW_RESOLUTION' and np.isfinite(q) and q>0:check(abs(v)<=q)
                if z=='ZERO_EXACT':check(v==0)
        summary[part]={'statuses':dict(counter),'metamorphics':affected}
    dev=load(P/'DEV.json');held=load(P/'HELD.json')
    for mode in ['BASE','29','SIGN','C2','C3','C5','C6']:
        a,sets=prepare(dev,[held],mode,'RES_OOD');check(np.isfinite(a).all());check(np.isfinite(sets[0][0]).all())
    # witness derived subtraction round-off, actual large measurement, exact zero
    e=np.spacing(.25);check(abs(e)<=rad(.25)+rad(.25+e)+rad(e));check(.01>rad(.25)+rad(.26)+rad(.01));check(rad(0)>0)
    result=load(P/'RESULTS.json');pred=load(P/'PRED.json')
    for k,v in result['models'].items():
        for model,w in v.items():
            for part,q in w.items():
                rows=load(P/f'{part}.json');p=pred[k][model][part];check(len(p)==len(rows));check(np.all((np.array(p)>=0)&(np.array(p)<=1)));check(math.isclose(q['brier'],np.mean((np.array(p)-[r['state'] for r in rows])**2),abs_tol=1e-14))
    for r in result['tests']:check(1/4096<=r['p']<=r['holm']<=1)
    dump(P/'AUDIT.json',{'checks':checks,'summary':summary})
if __name__=='__main__':audit()
