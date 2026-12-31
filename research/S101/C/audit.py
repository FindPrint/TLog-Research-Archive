"""Independent post-run check; no fitting and no use of the analyzer implementation."""
import json, math, sys, csv, hashlib
from pathlib import Path
import numpy as np
src=Path(sys.argv[1]);result=Path(sys.argv[2]);r=json.loads(result.read_text())
checks=0
def ck(b):
    global checks
    assert b
    checks+=1
def near(a,b,rt=1e-10,at=1e-12):ck(math.isclose(a,b,rel_tol=rt,abs_tol=at))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for f,v in r['source_hashes'].items():ck(sha(src/f)==v)
for f,v in r['raw_hashes'].items():ck(sha(src/f)==v)
for t in r['analytic']['two_point_interpolation']:
    l0,l1=t['L0'],t['L1'];p=t['slope']
    near((l1/l0)**p,math.sqrt(math.log(l1)/math.log(l0)))
    l=math.sqrt(l0*l1)
    near(t['abs_log_difference_mid'],abs(math.log(math.sqrt(math.log(l)/math.log(l0))/((l/l0)**p))))
for t in r['analytic']['field_normalization']:
    near(t['ratio'],math.tanh(.8)/.8)
for t in r['analytic']['confounded_crossover']:near(t['apparent_log'],t['power_with_state'])
for c in r['cells']:
    a=c['B']
    if 'computed' not in c:ck(a['qualified']=='0');continue
    computed=c['computed']
    if computed['direct_L2'] is not None:near(computed['direct_L2']*c['L']**2,float(a['response']))
    if computed['fluct_L2'] is not None:near(computed['fluct_L2']*c['L']**2,float(a['chi_fluct']))
    if computed['ratio'] is not None:near(computed['ratio'],float(a['response_ratio']))
    if computed['xi_over_L'] is not None:near(computed['xi_over_L'],float(a['xi_over_L']))
    if c['C_qualified']:ck(a['qualified']=='1' and float(a['xi_over_L_ci_lo'])>=.55-1e-14 and float(a['xi_over_L_ci_hi'])<=.75+1e-14)
for p in r['pairs']:
    if p['qualified']:ck(abs(p['state_delta'])<=.1 and p['state_delta_boot']['ci95'][0]<=0<=p['state_delta_boot']['ci95'][1])
    for target,e in p['comparisons'].items():
        for name,m in e['models'].items():
            ck(m['MAE_log']>=0);near(m['signed_error'],m['log_factor']-e['log_change']);near(m['MAE_log'],abs(m['signed_error']))
            near(m['gain_vs_log_half'],m['MAE_log']-e['models']['log_half']['MAE_log'])
for k,v in r['cross_D'].items():
    errs=[p['comparisons']['direct_L2']['models'][k]['MAE_log'] for p in r['pairs'] if p['qualified']]
    ck(v['n_dimensions']==len(errs))
    if errs:near(v['MAE_log'],sum(errs)/len(errs))
ck(not r['gate_D4'] and not r['gate_R4'])
ck(r['n_qualified_pairs']==sum(p['qualified'] for p in r['pairs']))
print(json.dumps(dict(checks=checks,all_pass=True),indent=2))
