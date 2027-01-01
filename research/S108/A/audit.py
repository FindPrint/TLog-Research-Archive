"""Independent audit of S108-A results and summaries, no engine imports."""
from collections import defaultdict,Counter
from fractions import Fraction
import hashlib,itertools,json,math
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
r=json.loads((ROOT/'results.json').read_text())
p=json.loads((ROOT/'protocol.json').read_text())
checks=0
def ck(x):
    global checks
    assert x
    checks+=1
for line in (ROOT/'GEL.sha256').read_text().splitlines():
    h,n=line.split()
    ck(hashlib.sha256((ROOT/n).read_bytes()).hexdigest()==h)
ck(r['protocol_sha256']==hashlib.sha256((ROOT/'protocol.json').read_bytes()).hexdigest())
ck(r['core_sha256']==p['engine_sha256'])
# independent enumeration of exact small uniform and ternary grid boxes.
for base in (2,3):
    for d in (1,2):
        radix=base**3
        for shift in (0,1):
            values=[sum(a*(base-1)*base**(2-i) for i,a in enumerate(ds)) for ds in itertools.product((0,1),repeat=3)]
            for k in range(7):
                ct=Counter(tuple((z//base**shift)//base**(3-k) if k<=3 else (z//base**shift)*base**(k-3) for z in row) for row in itertools.product(values,repeat=d))
                N=sum(ct.values())
                q=Fraction(sum(z*z for z in ct.values()),N*N)
                ck(q==Fraction(1,2**(d*min(max(k-shift,0),3-shift))))
# independent count exact pair fractions and slope identities.
for split,rep in [('dev',2),('held',4)]:
    rows=r[split]
    ck(len(rows)==3*10*rep*2)
    ck(len({(a['family'],a['D'],a['rep'],a['n']) for a in rows})==len(rows))
    for x in rows:
        n=x['n'];base=x['base'];d=x['D'];shift=x['shift']
        ck(x['observation_exact_alias'] and len(x['alias_sha256'])==64)
        for tag,finite in [('continuous_proxy',False),('lattice_observed',True),('duplicated_profile',True)]:
            if tag not in x: continue
            rows=x[tag]
            N=n*2 if tag=='duplicated_profile' else n
            ck(len(rows)==8)
            for k,a in enumerate(rows):
                exp=sum(max(0,min(k,3)-s) if finite else max(0,k-s) for s in shift)
                ck(a['population_exponent_binary']==exp)
                ck(a['population_probability']==2.0**-exp)
                ck(a['pair_total']==N*(N-1))
                ck(a['pair_matches']%2==0 and 0<=a['pair_matches']<=a['pair_total'])
                ck(1<=a['occupied']<=N)
                if k==0: ck(a['pair_matches']==a['pair_total'])
                else:
                    prev=rows[k-1]
                    ck(prev['occupied']<=a['occupied'] and prev['pair_matches']>=a['pair_matches'])
                    v=a['empirical_slope']
                    if a['pair_matches']>0 and prev['pair_matches']>0:
                        ck(abs(v-math.log(prev['pair_matches']/a['pair_matches'],base))<1e-12)
                    else: ck(v is None)
                    ck(abs(a['population_slope']-(exp-prev['population_exponent_binary'])*math.log(2,base))<1e-12)
            if tag=='duplicated_profile':
                for a,b in zip(rows,x['lattice_observed']):
                    ck(a['occupied']==b['occupied'])
                    ck(a['pair_matches']==4*b['pair_matches']+2*n)
        for a,b in zip(x['continuous_proxy'][:4],x['lattice_observed'][:4]):
            ck(a['pair_matches']==b['pair_matches'])
            ck(a['occupied']==b['occupied'])
            ck(a['population_probability']==b['population_probability'])
        for a in x['lattice_observed'][4:]:
            ck(a['population_slope']==0)
            ck(a['pair_matches']==x['lattice_observed'][3]['pair_matches'])
summary={}
held=r['held']
for f in p['families']:
    for n in p['n']:
        rr=[x for x in held if x['family']==f and x['n']==n]
        for key in ['continuous_proxy','lattice_observed']:
            out=[]
            for k in range(1,8):
                z=[x[key][k] for x in rr]
                err=[abs(a['empirical_slope']-a['population_slope']) for a in z if a['empirical_slope'] is not None]
                out.append({'k':k,'eligible':len(err),'total':len(z),'mae':float(np.mean(err)) if err else None})
            summary[f'{f}/{n}/{key}']=out
core={}
for f in p['families']:
    for name in ['core_latent_proxy','core_observed']:
        rr=[x for x in held if x['family']==f]
        core[f+'/'+name]={}
        for m in ['LB','TwoNN','PCA95','rank']:
            vs=[(x[name][m],x['D']) for x in rr if x[name][m] is not None]
            core[f+'/'+name][m]={'eligible':len(vs),'total':len(rr),'raw_D_mae':float(np.mean([abs(a-b) for a,b in vs])) if vs else None}
stress={}
for m in ['LB','TwoNN','PCA95','rank']:
    rr=[x for x in held if 'core_reversed' in x]
    for tag in ['core_reversed','core_duplicated']:
        pairs=[(x['core_observed'][m],x[tag][m]) for x in rr]
        both=[abs(a-b) for a,b in pairs if a is not None and b is not None]
        stress[m+'/'+tag]={'n':len(pairs),'availability_changes':sum((a is None)!=(b is None) for a,b in pairs),'max_abs_delta':max(both,default=None),'nonzero_gt_1e-10':sum(z>1e-10 for z in both)}
out={'assertions':checks,'held_groups':120,'held_rows':240,'dev_groups':60,'dev_rows':120,'summary':summary,'core':core,'stress':stress}
(ROOT/'audit.json').write_text(json.dumps(out,indent=2,sort_keys=True,allow_nan=False)+'\n')
print('assertions',checks)
