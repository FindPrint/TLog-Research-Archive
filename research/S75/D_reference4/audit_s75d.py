#!/usr/bin/env python3
"""Independent structural and numerical recomputation of S75-D outputs; never executes tests or changes protocol."""
import argparse,json,math,pathlib,statistics
p=argparse.ArgumentParser();p.add_argument('directory',type=pathlib.Path);a=p.parse_args(); q=json.loads(pathlib.Path(__file__).with_name('protocol.json').read_text())
load=lambda n:json.loads((a.directory/n).read_text())
rows=load('estimates.json');bat=load('batteries.json');pm=load('physical_modes.json');s=load('summary.json');
assert len(rows)==72*3*21==4536 and len(bat)==54 and len(pm)==54
keys=[(r['D'],r['d'],r['g'],r['topology'],r['source'],r['view']) for r in rows]; assert len(set(keys))==len(rows)
ix=dict(zip(keys,rows)); groups={(r['D'],r['d'],r['g']) for r in rows}; assert len(groups)==72
checks=0
for D,d in q['dimension_pairs_D_d']:
 for g in range(12):
  for top in q['topologies']:
   for src,V in [('iid_direct',q['iid_views']),('path_direct',q['observed_views_n_w_L_unit'])]:
    for v in V:
     r=ix[(D,d,g,top,src,v)]; n,w,L,u=q['observed_views_n_w_L_unit'][v]
     assert (r['n'],r['w'],r['L'],r['unit'])==(n,w if src=='path_direct' else None,L,u);checks+=1
   for m,t in q['embedding_m_tau']:
    r=ix[(D,d,g,top,'scalar_delay',f'm{m}_tau{t}')];assert r['n_vectors']==r['n']-(m-1)*t;checks+=1
for b in bat:
 assert b['g']<3 and len(b['raw'])==b['n']==256 and len(b['qualified']['fields'])==29;checks+=1
 assert b['qualified']['physical_qualification']=='NOT_ESTABLISHED';checks+=1
for x in pm:
 if x['topology']=='free': exp=x['d']*x['t']; assert x['rate'] is None
 else:
  lam=(math.pi**2 if x['topology']=='reflect' else 4*math.pi**2)/(2*x['L']**2)
  assert math.isclose(lam,x['rate'],rel_tol=1e-15);exp=math.exp(-lam*x['t'])
 assert math.isclose(exp,x['expected'],rel_tol=1e-15);assert math.isclose((x['estimated']-exp)/x['SE'],x['standardized_error'],rel_tol=1e-12,abs_tol=1e-12);checks+=1
band=q['sign_band']; signs=lambda v,r: None if v is None else (-1 if v<r-band else 1 if v>r+band else 0)
for x in s['sign_accuracy']:
 rr=[r['estimates'][x['estimator']]['value'] for r in rows if (r['source'],r['topology'],r['view'],r['d'])==(x['source'],x['topology'],'base',x['d'])]
 assert sum(v is not None for v in rr)==x['available'] and len(rr)==x['groups']; assert sum(signs(v,x['reference'])==signs(x['d'],x['reference']) for v in rr)==x['correct'];checks+=1
for x in s['measurement_stability']:
 both=[]
 for D,d,g in sorted(groups):
  k=(D,d,g,x['topology'],x['source']); e=x['estimator']; va=ix[k+('base',)]['estimates'][e]['value'];vb=ix[k+(x['view'],)]['estimates'][e]['value']
  if va is not None and vb is not None:both.append((va,vb))
 assert len(both)==x['comparable']; assert sum(signs(v,x['reference'])!=signs(w,x['reference']) for v,w in both)==x['flips'];checks+=1
for x in s['paired_ranking']:
 vals=[]
 for D,d,g in sorted(groups):
  aa=ix[(D,d,g,x['confined_topology'],x['source'],x['view'])];bb=ix[(D,d,g,'free',x['source'],x['view'])]; e=x['estimator'];a0=aa['estimates'][e]['value'];b0=bb['estimates'][e]['value']
  if a0 is None or b0 is None:continue
  # sign of common factor determines ranking, not numerical transformed scores.
  k=math.log(aa['L']) if x['function']=='tlog_L' else 1
  vals.append(0.5 if k==0 or a0==b0 else float((a0<b0)==(k>0)))
 assert len(vals)==x['comparable'];assert (statistics.mean(vals) if vals else None)==x['paired_ranking_accuracy'];checks+=1
for x in s['analytic_exact']:
 assert x['Tlog']==(x['d']-x['r'])*math.log(x['n']);assert x['Tlog_L']==(x['d']-x['r'])*math.log(x['L']);checks+=1
print(json.dumps({'structural_and_recomputation_checks':checks,'status':'PASS','scope':'Does not establish estimator validity or a universal physical interpretation.'},indent=2))
