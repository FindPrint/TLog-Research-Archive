#!/usr/bin/env python3
"""Independent S76-C cross-check; never import campaign code or SciPy."""
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
from statistics import NormalDist
import argparse, csv, hashlib, itertools, json, math, zipfile
import numpy as np
A=0
def check(test,desc):
    global A
    A+=1
    if not test:
        raise AssertionError(desc)

def sha(b): return hashlib.sha256(b).hexdigest()
def bits(x): return ''.join(str(int(i)) for i in x)
def binom_tail(k,n,p):
    return sum((Fraction(math.comb(n,j))*p**j*(1-p)**(n-j) for j in range(k,n+1)),Fraction(0))
def wilson(k,n):
    if n==0:return None
    z=NormalDist().inv_cdf(.975); phat=k/n
    center=(phat+z*z/(2*n))/(1+z*z/n)
    rad=z/(1+z*z/n)*math.sqrt(phat*(1-phat)/n+z*z/(4*n*n))
    return [max(0.,center-rad),min(1.,center+rad)]
def same(want,actual,label):
    if isinstance(want,(list,tuple)):
        check(len(want)==len(actual),label)
        for i,(x,y) in enumerate(zip(want,actual)):same(x,y,f'{label}/{i}')
    elif isinstance(want,float):
        check(math.isclose(want,actual,rel_tol=2e-13,abs_tol=2e-15),f'{label}: {want} vs {actual}')
    else:
        check(want==actual,f'{label}: {want} vs {actual}')
def main(root,out):
    modes=("redundant","complementary","buffered","shifted_context","noisy")
    N,M,S=512,24,64
    src=root/'S76_C_PREHELD.zip'
    check(sha(src.read_bytes())=='abe59d41d10824632cd6efab389aab4493221b7051fb8a633cd61f10f83aa97f','frozen ZIP digest')
    with zipfile.ZipFile(src) as z:
        check(z.testzip() is None,'frozen ZIP CRC')
        check(set(z.namelist())=={'PROTOCOL_FR.md','s76_c.py','FROZEN.sha256'},'frozen ZIP members')
        for n in z.namelist():
            check(z.read(n)==(root/n).read_bytes(),'preheld bytes '+n)
        for line in z.read('FROZEN.sha256').decode().splitlines():
            digest,n=line.split()
            check(sha(z.read(n))==digest,'frozen member '+n)
    rows=list(csv.DictReader((root/'held/decisions.csv').open()))
    ref=json.loads((root/'held/summary.json').read_text())
    check(len(rows)==5120,'5120 paired views')
    index={(int(r['gid']),r['truth'],r['mode']):r for r in rows}
    expected_keys=set(itertools.product(range(N),['D','R'],modes))
    check(len(index)==len(rows),'unique table keys')
    check(set(index)==expected_keys,'complete independent groups/truths/views Cartesian grid')
    tails=[binom_tail(k,S-1,Fraction(1,2)) for k in range(S)]
    threshold=next(k for k,p in enumerate(tails) if p<=Fraction(1,20))
    check(threshold==39 and tails[threshold-1]>Fraction(1,20),'exact threshold and minimality')
    check(ref['threshold']==threshold,'reproduced threshold')
    same(float(tails[threshold]),ref['exact_null_tail'],'exact size')
    pow_by={}
    for eb in [Fraction(3,100),Fraction(45,100)]:
        pa=Fraction(3,100)
        corr=(1-pa)*(1-eb)+pa*eb
        pow_by[eb]=float(binom_tail(threshold,S-1,corr))
    same(pow_by[Fraction(3,100)],ref['exact_power_clean'],'exact power')
    # Enumerate shorter independent fair bit vectors to independently verify
    # the XOR of successive bits is uniform (integer bijection given first bit).
    # Analytically, given initial bit and XOR sequence, recover every bit uniquely.
    counts=defaultdict(int)
    for arr in itertools.product([0,1],repeat=8):
        counts[tuple(x^y for x,y in zip(arr,arr[1:]))]+=1
    check(len(counts)==128 and set(counts.values())=={2},'fair XOR symbolic bijection witness')
    stats=defaultdict(list)
    for gid in range(N):
        # Independent replay of each group's declared random draws without importing campaign.
        rng=np.random.default_rng([76031017,gid])
        a=rng.integers(0,2,S+1,dtype=np.int8)
        breset=rng.integers(0,2,S,dtype=np.int8)
        ea=rng.random(S)
        eb=rng.random(S)
        ca=rng.integers(0,2,M+1,dtype=np.int8)
        cb=rng.integers(0,2,M,dtype=np.int8)
        ec=rng.random(M)
        observed_a=bits([int(x)^int(u<.03) for x,u in zip(a[:S],ea)])
        for truth,mode in itertools.product(('D','R'),modes):
            r=index[(gid,truth,mode)]
            check(int(r['reading_budget'])==2*S+M,'budget includes 24 known-state B challenge responses')
            true_b=a[1:] if truth=='D' else breset
            obsB={
                'redundant':a[:-1], 'complementary':true_b, 'buffered':a[1:],
                'shifted_context':a[1:], 'noisy':true_b
            }[mode]
            obsC={
                'redundant':ca[:-1], 'buffered':ca[1:],
                'complementary':cb,'shifted_context':cb,'noisy':cb
            }[mode]
            err=Fraction(45 if mode=='noisy' else 3,100)
            b=bits(int(x)^int(u<float(err)) for x,u in zip(obsB,eb))
            c=bits(int(x)^int(u<float(err)) for x,u in zip(obsC,ec))
            for key,want in [('latent_a',bits(a)),('true_b',bits(true_b)),
                             ('observed_a',observed_a),('observed_b',b),
                             ('calibration_truth',bits(cb)),('calibration_observed',c)]:
                check(r[key]==want,key)
            check(Fraction(r['error_b'])==err,'reading error profile')
            k=sum(x==y for x,y in zip(observed_a[1:],b[:-1]))
            ck=sum(x==y for x,y in zip(bits(cb),c))
            power=pow_by[err]
            challenge=ck>=22
            qualify=mode!='redundant' and power>=.8 and challenge
            labels=('DECLARED_REDUNDANT' if mode=='redundant' else
                    'INSUFFICIENT_DESIGN_POWER' if power<.8 else
                    'CALIBRATION_CHALLENGE_FAILED' if not challenge else 'QUALIFIED')
            reject=k>=threshold
            for key,want in [('k',k),('challenge_k',ck),('challenge_pass',int(challenge)),
                             ('status',labels),('qualified',int(qualify)),('reject_c7',int(reject))]:
                check(r[key]==str(want),key)
            check(r['reject_qualified']==(str(int(reject)) if qualify else ''),'abstention is not negative prediction')
            check(r['oracle_dynamic_label']==('ln2_per_step' if truth=='D' else 'stochastic_reset_no_deterministic_exponent'),'truth label')
            same(power,float(r['design_power']),'exact rational power')
            same(float(tails[k]),float(r['p_c7']),'exact rational tail p')
            stats[(truth,mode)].append((int(reject),int(qualify),int(reject and qualify),int(challenge),power))
        # Actual paired aliases including calibration and qualification where expected.
        for mode in ('redundant','buffered','shifted_context'):
            d,r=(index[(gid,x,mode)] for x in ('D','R'))
            for k in ('observed_a','observed_b','calibration_truth','calibration_observed','k','challenge_k','status','qualified','reject_c7','reject_qualified'):
                check(d[k]==r[k],f'exact coupled alias {mode}/{k}')
    mets={}
    for (t,m),r in stats.items():
        n=len(r); x,q,h,c=map(sum,zip(*(a[:4] for a in r)))
        v={'n':n,'qualified':q,'raw_rejected':x,'qualified_rejected':h,'refused':n-q,
           'coverage':q/n,'op_rej':h/n,'op_ci':wilson(h,n),
           'cond_rej':h/q if q else None,'cond_ci':wilson(h,q),'design_power':r[0][-1],'challenge_pass':c}
        key=t+'/'+m
        mets[key]=v
        for field,val in v.items():same(val,ref['metrics'][key][field],key+'/'+field)
    d,r=mets['D/complementary'],mets['R/complementary']
    bo=mets['R/buffered']
    gates={
        'G1_complementary': all(x['coverage']>=.9 for x in [d,r]) and r['op_ci'][1]<=.10 and d['op_ci'][0]>=.80,
        'G2_redundant_refused': sum(mets[t+'/redundant']['qualified'] for t in 'DR')==0,
        'G3_buffer_detected': bo['raw_rejected']/N>=.90 and bo['refused']/N>=.90 and bo['op_rej']<=.10,
        'G4_context_shift_counterexample':mets['R/shifted_context']['op_rej']>=.90,
        'G5_noisy_refused':all(mets[t+'/noisy']['qualified']==0 and mets[t+'/noisy']['design_power']<.80 for t in 'DR')
    }
    same(gates,ref['gates'],'gate recomputation')
    check(sum(gates.values())==ref['n_pass'],'gate count')
    check(ref['views']==len(rows) and ref['paired_independent_group_count']==N,'counts')
    check(ref['reading_budget_per_view']==2*S+M,'summary budget')
    hashes={}
    for f in ['decisions.csv','summary.json']:
        b=(root/'held'/f).read_bytes()
        check(b==(root/'replay'/f).read_bytes(),'existing replay '+f)
        hashes[f]=sha(b)
    with zipfile.ZipFile(root/'S76_C_Chaos_Observation_Alias_Public.zip') as z:
        check(z.testzip() is None,'public ZIP CRC')
        names=set(z.namelist())
        manifest={}
        for l in z.read('MANIFEST.sha256').decode().splitlines():
            h,n=l.split(maxsplit=1); n=n.removeprefix('./'); manifest[n]=h
            check(sha(z.read(n))==h,'public ZIP member '+n)
            check((root/n).read_bytes()==z.read(n),'public ZIP actual '+n)
        check(names==set(manifest)|{'MANIFEST.sha256'},'public ZIP coverage')
    raw_false=512
    result={
      'checks':A,'paired_groups':N,'views':len(rows),'reading_budget':152,'exact_tail_numerator':str(tails[threshold].numerator),
      'exact_tail_denominator':str(tails[threshold].denominator),'exact_size':float(tails[threshold]),'threshold':threshold,
      'clean_power':pow_by[Fraction(3,100)],'noisy_power':pow_by[Fraction(45,100)],'gates':gates,
      'all_512_A_aliases_exact':True,'all_512_redundant_buffered_shifted_observations_and_challenge_aliases_exact':True,
      'metrics':mets,'replay_sha256':hashes,'monte_carlo_rows_used_as_independent_units':False,
      'scope':'Controlled exact binary model. Equal 152 reads per view includes only B challenge responses at 24 known input states; assumes challenge states and expected bits are free known interventions, not measured extra sensor samples. No physical acquisition cost claim. C7 rejects association null, not proves deterministic chaos. G4 expected failure of physical attribution under unseen context shift, not an efficacy gate. G2/G5 refusal rules are structural. Calibration applicability itself is not inferred. Bayes risk of A-only and aliased views is .5 under equal priors.'
    }
    out.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(f'PASS {A:,} checks; {len(rows)} rows; binomial {tails[threshold]} ({float(tails[threshold]):.12f}); {sum(gates.values())}/5 checks not efficacy')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('out',type=Path);a=p.parse_args();main(a.root,a.out)
