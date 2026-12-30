"""Post-gel independent arithmetic audit, not used for model/criteria selection."""
import hashlib,json,math,statistics,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
data=json.loads((HERE/'held.json').read_text())
summary=json.loads((HERE/'results.json').read_text())
man=(HERE/'PREHELD_SHA256SUMS').read_text().splitlines()
checks=0
def chk(value):
    global checks
    assert value
    checks+=1
def close(x,y):return math.isclose(x,y,rel_tol=2e-12,abs_tol=2e-12)
def median_response(y,u,h,ref):
    p=statistics.median([a for a,b in zip(y,u) if b==h])
    n=statistics.median([a for a,b in zip(y,u) if b==-h])
    return (p-n)/(2*h*ref)
for line in man:
    digest,name=line.split('  ',1);chk(hashlib.sha256((HERE/name).read_bytes()).hexdigest()==digest)
chk(len(data)==480)
worlds={}
for r in data:
    chk(len(r['u'])==len(r['time'])==len(r['observed'])==96)
    chk(len(r['fields'])==29)
    chk(len(r['calibration_quantized'])==3 and all(len(v)==16 for v in r['calibration_quantized']))
    chk(all(close(t1-t0,r['dt']) for t0,t1 in zip(r['time'],r['time'][1:])))
    worlds.setdefault(r['world'],[]).append(r)
    for a in r['responses']:
        h=a['h'];u=r['u'];ref=r['ref'];q=r['q']
        chk(sum(v==h for v in u)==sum(v==-h for v in u)==16)
        b=q/(2*h*ref);chk(close(b,a['scores']['BOUND']))
        chk(close(median_response(r['observed'],u,h,ref),a['observed']))
        chk(close(median_response(r['analog'],u,h,ref),a['analog']))
        chk(close(median_response(r['intrinsic'],u,h,ref),a['finite_truth']))
        chk(close(median_response(r['latent'],u,h,ref),a['population_truth']))
        chk(close(abs(a['observed']-a['analog']),a['rounding_error']))
        chk(close(abs(a['observed']-a['finite_truth']),a['sample_error']))
        chk(close(abs(a['observed']-a['population_truth']),a['population_error']))
        chk(a['rounding_error']<=b+1e-12)
for w,rows in worlds.items():
    chk(len(rows)==5)
    for r in rows[1:]:
        chk(r['u']==rows[0]['u'] and r['time']==rows[0]['time'] and r['intrinsic']==rows[0]['intrinsic'])
chk(len(worlds)==96)
for cond in ('ROUND','NOISE','GAIN','DRIFT','CLIP'):
    pairs=[a for r in data if r['condition']==cond for a in r['responses']]
    for target in ('sample_error','population_error'):
        rs=summary['targets'][target][cond]['hidden_bound_assumption']
        sel=[p for p in pairs if p['scores']['BOUND']<=.15]
        chk(rs['accepted']==len(sel));chk(rs['fail']==sum(a[target]>.15 for a in sel))
        if cond!='ROUND':chk(summary['targets'][target][cond]['declared_bound_only']['accepted']==0)
        for s,cut in summary['cuts_CAL'].items():
            rs2=summary['targets'][target][cond]['fixed'][s]
            sel=[p for p in pairs if p['scores'][s] is not None and p['scores'][s]<=cut]
            chk(rs2['accepted']==len(sel));chk(rs2['fail']==sum(a[target]>.15 for a in sel))
out={'checks':checks,'worlds':len(worlds),'batteries':len(data),'truth_response_math_reconstructed':True,'preheld_manifest_verified':True}
(HERE/'audit_held.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
print(json.dumps(out))
