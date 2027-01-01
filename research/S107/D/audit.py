"""Independent reference decoder, dataset integrity and split/feature audits."""
import json,hashlib,numpy as np
from pathlib import Path
from fetch import ROOT,LOC,META,WAV,head,split
import study
from convert_local_csv import decode212_reference
h=lambda b:hashlib.sha256(b).hexdigest()
nchecks=0
recs=(META/'RECORDS').read_text().split()
assert set(recs)=={f's{i}_{j}' for i in range(1,23) for j in ('sit','walk','run')};nchecks+=1
assert len(set(recs))==66;nchecks+=1
for r in recs:
    # No printed or serialized specific header information.
    n,g,b=head(r,(META/(r+'.hea')).read_bytes());assert len(g)==len(b)==18 and n>=50768;nchecks+=3
groups={k:{int(r[1:r.index('_')]) for r in recs if split(int(r[1:r.index('_')]))==k} for k in ['DEV','CAL','HELD']}
assert [len(groups[s]) for s in ['DEV','CAL','HELD']]==[10,4,8]; nchecks+=1
assert not (groups['DEV']&groups['CAL'] or groups['DEV']&groups['HELD'] or groups['CAL']&groups['HELD']);nchecks+=1
c=0
for mode in ['preheld','held']:
    rr=json.loads((LOC/f'ranges_{mode}.json').read_text())
    assert len(rr)==(126 if mode=='preheld' else 72);nchecks+=1
    for rec,t,digest in rr:
        b=(WAV/f'{rec}_{t}.bin').read_bytes();assert h(b)==digest and len(b)==20736;nchecks+=2
        assert np.array_equal(study.decode212(b,768),decode212_reference(b,768));nchecks+=768*18;c+=1
rows=study.load(LOC/'features_preheld.json')+study.load(LOC/'features_held.json')
by=study.completed(rows)
assert len({(r['rec'],r['t'],r['n']) for r in rows})==len(rows);nchecks+=1
for r in rows:
    assert len(r['H'])==58 and len(r['G'])==5;nchecks+=2
    assert r['n'] in (256,512,768) and r['t'] in (20,60,100);nchecks+=2
    z,x=study.data(r['rec'],r['t']);z0=z[:r['n']]
    # Independently verify declared data gate.
    assert not np.any(x[:r['n']]==-2048) and np.isfinite(z0).all() and np.all(np.max(z0,axis=0)>np.min(z0,axis=0));nchecks+=3
    assert np.isclose(r['U']['0.mean'],sum(z0[:,0])/len(z0),rtol=1e-12,atol=1e-12);nchecks+=1
    assert np.isclose(r['U']['1.mean'],sum(z0[:,1])/len(z0),rtol=1e-12,atol=1e-12);nchecks+=1
replayed=0
for s,g in groups.items():
    sample=min((r for r in recs if int(r[1:r.index('_')]) in g),key=lambda r:h(('audit:'+r).encode()))
    _,rr=study.compute(sample)
    orig=[r for r in rows if r['rec']==sample]
    assert rr==orig;replayed+=len(rr);nchecks+=1
result=study.load(ROOT/'results.json')
for k,v in result['models'].items():
    assert 0<=v['brier']<=2 and 0<=v['accuracy']<=1;nchecks+=2
for k,v in result['checks'].items():
    base,full=k.split('->');model,alg=full.split('|'); a=result['models'][base+'|'+alg]['brier'];b=result['models'][full]['brier']
    assert abs((a-b)-v['gain'])<1e-12;nchecks+=1
    assert v['pass']==(v['relative']>=.05 and v['CI99'][0]>0);nchecks+=1
print(json.dumps({'pass':True,'assertions':nchecks,'decoded_ranges':c,'features_replayed_exact':replayed,'scope':'same human study, independent decoder and numerical audit; no external clinical validation'},sort_keys=True))
