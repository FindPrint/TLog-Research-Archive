"""Independent file/result checks without importing the estimator or experiment module."""
from pathlib import Path
import hashlib,gzip,json,math,itertools
from collections import Counter
import numpy as np
from scipy.stats import beta
HERE=Path(__file__).resolve().parent
def get(n):
    b=(HERE/n).read_bytes()
    return json.loads(gzip.decompress(b) if n.endswith('.gz') else b)
P=get('protocol.json');A=get('results.json');AT=get('signed_atlas.json.gz')
checks=0
def check(x):
    global checks
    assert bool(x)
    checks+=1
SCALES=P['scales'];STAGES=P['stages'];ss={k:get(k+'.json.gz') for k in P['groups']};sizes={}
for split,rs in ss.items():
    check(len(rs)==P['groups'][split])
    check([r['i'] for r in rs]==list(range(len(rs))))
    for row in rs:
        check(row['split']==split)
        p=row['params'];a0,a1=np.array(p['a0']),np.array(p['a1'])
        check((a1[0]-a0[0])*(a1[1]-a0[1])<0)
        for a,r,c in [(a0,p['r0'],p['c0']),(a1,p['r1'],p['c1'])]:
            check(abs(c-r*math.sqrt((1-a[0]**2)*(1-a[1]**2))/(1-a[0]*a[1]))<2e-15)
        check(row['observations']['P']==row['observations']['I'])
        check(np.array_equal(np.array(row['observations']['P'])[:,:P['event_index']],np.array(row['observations']['N'])[:,:P['event_index']]))
        for stage,n in itertools.product(STAGES,SCALES):
            for arm in ('N','P','I'):
                check(row['snapshots'][str(stage)]['N']==row['snapshots'][str(stage)]['I'])
                q=row['arms'][arm];v=np.array(row['observations'][arm])[:,P['event_index']+stage-n:P['event_index']+stage];t=np.array(row['snapshots'][str(stage)][arm])[:,:n//2]
                check(v.size==t.size+n)
                for role,vec in zip(('X','Y','U','V'),(*v,*t)):
                    m=q['measurements'][f'{stage}:{n}:{role}'];check(len(m['fields'])==29)
                    check(m['ordered']==(role in ('X','Y')))
                    check(abs(m['simple']['mean']-sum(map(float,vec))/len(vec))<1e-12)
                    check(abs(m['simple']['range']-(max(vec)-min(vec)))<1e-12)
                    for k,f in m['fields'].items():
                        check(f['model_use']==(role in ('X','Y')))
                        check(f['value'] is None or isinstance(f['value'],str) or math.isfinite(f['value']))
                        if role in ('U','V'):check(f['temporal_qualification']=='NOT_QUALIFIED_UNORDERED_ROWS')
                    if role in ('X','Y'):check(row['arms']['P']['measurements'][f'{stage}:{n}:{role}']==row['arms']['I']['measurements'][f'{stage}:{n}:{role}'])
                for pair,vec in [('XY',v),('UV',t)]:
                    x,y=vec;xx=x-x.mean();yy=y-y.mean();rho=float((xx@yy)/(np.linalg.norm(xx)*np.linalg.norm(yy)))
                    check(abs(q['pairs'][f'{stage}:{n}:{pair}']['pearson']-rho)<2e-15)
    sizes[split]=len(rs)
n=len(ss['HELD']);truth=np.tile([0,1],n);stress=np.tile([0,1,0],n)
for k,m in A['models'].items():
    z=np.array(m['probs']);loss=(z-truth)**2
    check(len(z)==2*n and np.all((z>=0)&(z<=1)))
    check(abs(np.mean(loss)-m['brier'])<1e-14)
    check(np.max(np.abs(loss.reshape(-1,2).mean(1)-m['group_loss']))<1e-14)
    check(abs(np.mean((np.array(m['secondary_stress_probs'])-stress)**2)-m['secondary_stress_brier'])<1e-14)
    if k.startswith('TIME'):check(np.array_equal(z[::2],z[1::2]) and m['brier']>=.25-1e-14)
rr=np.random.default_rng(1090391);ind=rr.integers(n,size=(5000,n))
for m in A['comparisons']:
    a=A['models'][m['lhs']+':'+m['model']];b=A['models'][m['rhs']+':'+m['model']]
    diff=np.array(b['group_loss'])-np.array(a['group_loss'])
    check(abs(diff.mean()-m['gain'])<1e-14)
    check(abs(diff.mean()/b['brier']-m['relative'])<1e-14)
    lo,hi=np.quantile(diff[ind].mean(1),[.05/12,1-.05/12])
    check(np.max(np.abs(np.array([lo,hi])-m['ci']))<1e-14)
    check(m['pass_gate']==(lo>0 and m['relative']>=.05))
for v,c in A['c7'].items():
    mx=c['calibration_max'];check(len(mx)==P['groups']['CAL'])
    check(c['threshold']==max(mx))
    fp=tp=0
    for r in c['records']:
        for ar,s in r.items():
            rank=(1+sum(t>=s['score'] for t in mx))/(len(mx)+1)
            check(s['p']==rank)
            check(all(abs(t)>c['threshold'] for t in s['crossings'].values()))
        fp+=min(r['N']['p'],r['I']['p'])<=.05;tp+=r['P']['p']<=.05
    check(fp==c['group_false_positive'] and tp==c['group_true_positive'])
    if fp<n:check(abs(c['fp_upper95']-beta.ppf(.95,fp+1,n-fp))<1e-14)
    if tp:check(abs(c['tp_lower95']-beta.ppf(.05,tp,n-tp+1))<1e-14)
# independently recover sign counts, all orientations based on raw profile values
counts={};opp={};cat={}
for rr in ss['HELD']:
    for ar in ('N','P','I'):
        data=rr['arms'][ar]['measurements']
        for st,n0,ro in itertools.product(STAGES[1:],SCALES,('X','Y','U','V')):
            x,y=[data[f'{t}:{n0}:{ro}']['fields'] for t in (0,st)]
            orient={}
            for k,f in x.items():
                a,b=f['value'],y[k]['value'];key=f'{ar}:{st}:{n0}:{ro}:{k}'
                if isinstance(a,str) and isinstance(b,str):
                    cat.setdefault(key,Counter())[a+'>'+b]+=1;continue
                z='missing' if not isinstance(a,(float,int)) or not isinstance(b,(float,int)) else '+' if b>a else '-' if b<a else '0'
                counts.setdefault(key,Counter())[z]+=1
                if z in ('+','-'):orient[k]=z
            for k in [k for k,v in orient.items() if v=='+']:
                for l in [l for l,v in orient.items() if v=='-']:
                    if x[k]['class']==x[l]['class']:continue
                    key=f'{ar}:{st}:{n0}:{ro}:{k}:up>{l}:down';opp[key]=opp.get(key,0)+1
check(counts==AT['signs']);check(opp==AT['opposite_orientations']);check(cat==AT['category_transitions'])
out={'checks':checks,'split_sizes':sizes,'raw_and_c7_and_models_signs_consistent':True,'independent_audit_not_independent_new_data':True}
(HERE/'audit.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
print(out)
