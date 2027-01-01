"""Independent structural and numerical replay audit for S104-A."""
from pathlib import Path
import gzip, json, math, hashlib
from fractions import Fraction
import os, sys
os.environ['OPENBLAS_NUM_THREADS']='1'; os.environ['OMP_NUM_THREADS']='1'; os.environ['MKL_NUM_THREADS']='1'
import numpy as np
from scipy.stats import beta
from study import compute, FIELDS, NUM, W, STAGES, ROLES, ON, core, SLOTS, delta, fit_scales, rank, maximum, scores, SHA
HERE=Path(__file__).resolve().parent
checks=0
def check(value,message=''):
    global checks
    if not value: raise AssertionError(message)
    checks+=1

def read_world(path): return json.loads(gzip.decompress(path.read_bytes()))

def main():
    A={s:[read_world(p) for p in sorted((HERE/'worlds'/s).glob('*.json.gz'))] for s in ('DEV','CAL','HELD')}
    check([len(A[s]) for s in A]==[48,59,64])
    groups=[g for gg in A.values() for g in gg]
    res=json.loads((HERE/'results.json').read_text())
    calib=json.loads((HERE/'calibration.json').read_text())
    stats={k:tuple(v) for k,v in zip(SLOTS,[calib['scales']['|'.join(map(str,k))] for k in SLOTS])}
    check(len({g['seed'] for g in groups})==171)
    check(len(FIELDS)==29)
    check(hashlib.sha256(Path(core.__file__).read_bytes()).hexdigest()==SHA)
    check(sum(g['unique_batteries'] for g in groups)==res['unique_batteries'])
    check(all(g['requests']==72 for g in groups)) # 3 arms*2 roles*4 stages*3 windows
    check(sum(g['requests'] for g in groups)==res['requested_batteries'])
    # Independently verify every field/status/category and alias. Check windows
    # from raw arrays without using the study's feature extraction functions.
    counter=0
    for g in groups:
        for arm,row in g['arms'].items():
            for role in ROLES:
                v=np.array(row['signals'][role])
                check(v.shape==(240,) and np.isfinite(v).all())
                for stage in STAGES:
                    for w in W:
                        r=row['measurements'][f'{role}:{stage}:{w}']
                        vals=v[ON+stage-w:ON+stage]
                        check(len(vals)==w)
                        check(set(r['fields'])==set(FIELDS))
                        check(r['simple']['range_C1_proxy']==float(np.max(vals)-np.min(vals)))
                        acf=np.corrcoef(vals[1:],vals[:-1])[0,1]
                        check(abs(r['simple']['lag1_C4_proxy']-acf)<=2e-15)
                        for k,f in r['fields'].items():
                            check(f['h8'] in ('C2','C3','C5','C6'))
                            check(isinstance(f['status'],str))
                            check(f['value'] is None or isinstance(f['value'],str) or math.isfinite(f['value']))
                            check(k=='SpectralRegime' or not isinstance(f['value'],str))
                            counter+=1
            check(row['signals']['target'][:ON]==g['arms']['N']['signals']['target'][:ON])
        check(g['arms']['I']['signals']['complement']==g['arms']['N']['signals']['complement'])
        if g['family']=='AR1_amp':
            check(g['arms']['I']['signals']['target']==g['arms']['P']['signals']['target'])
    # Independent rank calculation via rational p-value formula.
    independent={}
    for scope,roles in [('primary',ROLES[:1]),('joint',ROLES)]:
        cc=[]
        for g in A['CAL']:
            armmax=[]
            for a in ('N','I'):
                vals=[]
                for slot in SLOTS:
                    if slot[0] not in roles or stats[slot][1] is None:continue
                    role,stage,w,k=slot
                    x=g['arms'][a]['measurements'][f'{role}:0:{w}']['fields'][k]
                    y=g['arms'][a]['measurements'][f'{role}:{stage}:{w}']['fields'][k]
                    if x['value'] is None or y['value'] is None:continue
                    if not x['status'].startswith('AVAILABLE') or not y['status'].startswith('AVAILABLE'):continue
                    mid,sd,_,_=stats[slot]
                    vals.append(abs(((y['value']-x['value'])-mid)/sd))
                if vals:armmax.append(max(vals))
            cc.append(max(armmax))
        check(cc==calib['group_max_null'][scope])
        for g,r in zip(A['HELD'],res['C7'][scope]['rows']):
            check(g['index']==r['world'])
            for a in ('N','P','I'):
                scores=[]
                q=0
                for role,stage,w,k in SLOTS:
                    if role not in roles:continue
                    v=stats[(role,stage,w,k)]
                    if v[1] is None:continue
                    b=g['arms'][a]['measurements'][f'{role}:0:{w}']['fields'][k]
                    c=g['arms'][a]['measurements'][f'{role}:{stage}:{w}']['fields'][k]
                    if b['value'] is None or c['value'] is None:continue
                    if not b['status'].startswith('AVAILABLE') or not c['status'].startswith('AVAILABLE'):continue
                    scores.append(abs(((c['value']-b['value'])-v[0])/v[1])); q+=1
                p=float(Fraction(1+sum(z>=max(scores) for z in cc),len(cc)+1)) if scores else None
                check(p==r['arms'][a]['p'])
                check(q==r['arms'][a]['qualified_slots'])
        independent[scope]=len(cc)
    # Brier calculation independent, verify exact alias predictions.
    for key,e in res['models'].items():
        p=np.asarray(e['predictions']); y=np.tile([0,1,0],64)
        check(len(p)==192 and np.isfinite(p).all())
        check(abs(float(np.sum((p-y)**2)/len(p))-e['Brier'])<1e-15)
        if key.startswith('primary'):
            for i,g in enumerate(A['HELD']):
                if g['family']=='AR1_amp': check(p[3*i+1]==p[3*i+2])
    # Audit each opposition edge versus exact reverse.
    opp=json.loads(gzip.decompress((HERE/'opposition_atlas.json.gz').read_bytes()))
    for key,row in opp.items():
        tokens=key.split('|')
        rev='|'.join(tokens[:-2]+tokens[-2:][::-1])
        other=opp[rev]
        check(row['valid']==other['valid'])
        check(row['first_positive_second_negative']==other['first_negative_second_positive'])
        check(row['first_negative_second_positive']==other['first_positive_second_negative'])
    # Fixed index 0 in each split; direct F3 + whole H8 request on the micro/meso/macro windows,
    # verification of the public interface without modifying the numerical engine.
    replays=[]; h8_checks=0
    for s in ('DEV','CAL','HELD'):
        g=A[s][0]; replay=compute((s,0))
        check(replay==g)
        replays.append({'split':s,'index':0,'byte_canonical_equal':True})
        for a in ('P','I'):
            v=g['arms'][a]['signals']['target']
            req={'schema':'tlog-h8-v1','values':v,'axis':list(range(len(v))),
                 'axis_kind':'time','axis_unit':'s','value_unit':'unit','source':'S104-A synthetic replay',
                 'order':'ordered','expected_step':1,'clock_provenance':'declared synthetic sample clock',
                 'backend':'f3','cutoff':ON+64,'proxies':True,
                 'windows':[{'name':name,'start':ON+64-w,'stop':ON+64} for name,w in zip(('micro','meso','macro'),W)]}
            full=core.h8_analyze(req)
            for r,w in zip(full['windows'],W):
                raw=r['representations']['raw']; want=g['arms'][a]['measurements'][f'target:64:{w}']
                for k,entry in raw['fields'].items():
                    check(entry['value']==want['fields'][k]['value'])
                    check(entry['status']==want['fields'][k]['status'])
                    h8_checks+=2
                check(set(raw['classes'])==set(core.H8_RUBRICS))
                check(raw['classes']['C7']['status']=='NOT_REQUESTED') # external C7 separate
                check(raw['classes']['C1']['proxies'][0]['value']==want['simple']['range_C1_proxy'])
                check(abs(raw['classes']['C4']['proxies'][0]['value']-want['simple']['lag1_C4_proxy'])<2e-15)
    out={'checks':checks,'field_slots':counter,'H8_field_parity_checks':h8_checks,'independent_rank_null_sizes':independent,'fixed_world_replays':replays,
        'scope':'synthetic controls only; exact reverse orientation, direct H8 parity, no scientific validation claims'}
    (HERE/'audit.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
    print(json.dumps(out,indent=2))
if __name__=='__main__':main()
