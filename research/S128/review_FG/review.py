"""Independent exact AR covariance enumeration and finite-sample paired direct/score audit."""
from pathlib import Path
from fractions import Fraction as F
from itertools import product,combinations
from collections import Counter,defaultdict
import numpy as np,json,math,hashlib,subprocess,sys
R=Path(__file__).resolve().parent.parent
def main():
 checks=0
 def ck(v):
  nonlocal checks
  assert bool(v);checks+=1
 def near(a,b):return math.isclose(a,b,rel_tol=3e-13,abs_tol=3e-13)
 exact=json.loads((R/'ar_identifiability.json').read_text())
 # Derive population covariance sequence from recurrences instead of evaluating author's powers.
 def seq(p,S,n):
    v=[S]
    for i in range(n):v.append(v[-1]*p)
    return tuple(v)
 for row in exact['rows']:
    p,q,r=(F(row[k]) for k in ['phi','q','r'])
    s=q/(1-p*p);g=list(seq(p,s,4));g[0]+=r
    ck(F(row['var_level'])==g[0]);ck(F(row['var_increment'])==2*(g[0]-g[1]))
    ck(F(row['rho1'])==g[1]/g[0]);ck(F(row['gamma2'])==g[2])
    if p:ck(g[2]/g[1]==p)
 ck(len(exact['rows'])==372);counts=exact['counts'];ck(counts['recovered_phi_q_r']==360);ck(counts['zero_lag_ratio_undefined']==12)
 for row in exact['examples']['two_moment_aliases']:
    p,q,r=map(F,(row['phi'],row['q'],row['r']))
    s=q/(1-p*p);g=seq(p,s,2);ck(g[0]+r==5 and g[1]==1 and g[2]==p)
 ph=[F(-3,4),F(-1,4),F(1,4),F(3,4)];v=[F(1,2),F(1),F(2),F(4)]
 full=defaultdict(list);even=defaultdict(list)
 for a,b,c,d in product(ph,v,ph,v):
    sa,sb=seq(a,b,16),seq(c,d,16)
    key=tuple(x+y for x,y in zip(sa,sb));world=(a,b,c,d)
    full[key].append(world);even[key[::2]].append(world)
 ck(len(full)==exact['distinct_observed_covariances']);ck(len(even)==exact['distinct_even_covariances'])
 aliases=0;distinct=0;sep=0;sets=0;even_dist=0;persist=0
 for ws in full.values():
    if len(ws)>1:sets+=1
    for a,b in combinations(ws,2):
      aliases+=1
      if a[:2]!=b[:2]:
       distinct+=1;sep+=seq(*a[:2],16)!=seq(*b[:2],16)
 for ws in even.values():
    for a,b in combinations(ws,2):
      if a[:2]!=b[:2]:
       even_dist+=1;persist+=seq(*a[:2],16)[::2]==seq(*b[:2],16)[::2]
 for k,val in [('single_sensor_alias_pairs',aliases),('distinct_latent_alias_pairs',distinct),('independent_sensor_distinguishes_pairs',sep),('single_sensor_alias_sets',sets),('even_cadence_distinct_latent_alias_pairs',even_dist),('even_cadence_alias_persists_cross_sensor',persist)]:ck(counts[k]==val)
 # Exact author script replay into audit directory.
 p=R/'review_FG/ar_replay.json';subprocess.check_output([sys.executable,str(R/'ar_identifiability.py'),str(p)])
 ck(p.read_bytes()==(R/'ar_identifiability.json').read_bytes()==(R/'ar_identifiability_replay.json').read_bytes())
 first=R/'ar_f3_first';replay=R/'ar_f3_replay'
 for fn in ['input.json','measurements.json','ledger.json','summary.json']:ck((first/fn).read_bytes()==(replay/fn).read_bytes())
 inp=json.loads((first/'input.json').read_text());rows=json.loads((first/'measurements.json').read_text());ledger=json.loads((first/'ledger.json').read_text());summary=json.loads((first/'summary.json').read_text())
 by={r['group']:r for r in inp};ck(len(by)==48)
 split=defaultdict(set)
 for g,r in by.items():
    split[r['split']].add(g);ck(len(r['y'])==len(r['z_high'])==len(r['z_low'])==512)
    if r['split']=='TRANSFER':ck(r['y']==r['z_high']==r['z_low'])
 for a,b in product(split,repeat=2):
    if a!=b:ck(not split[a]&split[b])
 ck([len(split[k]) for k in ('DEV','HELD','TRANSFER')]==[16,16,16])
 ct=Counter();bi={};calls=0
 cache=defaultdict(set)
 for n,rr in rows.items():
    n=int(n);ck(len(rr)==96)
    for r in rr:
      fid=(n,r['group'],r['label']);ck(fid not in bi);bi[fid]=r
      g=by[r['group']];ck(g['split']==r['split'])
      y,z=[np.asarray(g[k][:n]) for k in ('y','z_high' if r['label']==1 else 'z_low')]
      for role,x in [('Y',y),('Z',z)]:
       cache[r['group']].add(x.tobytes())
       ck(len(r['fields'][role])==29)
       for f,v0 in r['fields'][role].items():
        ct[v0['status']]+=1
        key=f'F|{role}|{f}';ck(r['feat'][key]==(v0['value'] if v0['status'] in ('AVAILABLE_POINT','AVAILABLE_ZERO','AVAILABLE_CATEGORY') else None))
       cen=x-float(np.mean(x));q={'mean':float(np.mean(x)),'var':sum(cen*cen)/n,'incrvar':float(np.var(np.diff(x)))}
       for lag in (1,2,4):q[f'gamma{lag}']=sum(cen[i]*cen[i-lag] for i in range(lag,n))/(n-lag);q[f'lag{lag}']=q[f'gamma{lag}']/q['var']
       for k,v in q.items():ck(near(v,r['feat'][f'D|{role}|{k}']))
      y0=y-y.mean();z0=z-z.mean();q={}
      for lag in (0,1,2,4):
       q[f'cross{lag}']=sum(y0[i]*z0[i-lag]+z0[i]*y0[i-lag] for i in range(lag,n))/(2*(n-lag))
      q['ratio']=q['cross1']/q['cross0'] if q['cross0']>32*np.spacing(max(abs(q['cross0']),abs(q['cross1']))) else None
      for k,v in q.items():ck(v==r['feat'][f'J|{k}'] if v is None else near(v,r['feat'][f'J|{k}']))
    for g in by:
      a,b=[bi[n,g,l] for l in [0,1]];ck(a['fields']['Y']==b['fields']['Y'])
      if g in split['TRANSFER']:ck(a['fields']==b['fields'] and a['feat']==b['feat'])
 calls=sum(len(x) for x in cache.values());ck(calls==summary['actual_f3_calls']==336);ck(dict(ct)==summary['field_status']);ck(sum(ct.values())==16704)
 ag=defaultdict(list)
 for r in ledger:ag[(r['n'],r['mode'],r['model'],r['split'])].append(r)
 for k,rr in ag.items():
    q=summary['scores']['|'.join(map(str,k))];p=[r['prob'] for r in rr];y=[r['label'] for r in rr]
    ck(len(rr)==q['n']);ck(near(sum((a-b)**2 for a,b in zip(p,y))/len(rr),q['brier']));ck(near(sum((a>=.5)==bool(b) for a,b in zip(p,y))/len(rr),q['accuracy']))
    paired=defaultdict(list)
    for r in rr:paired[r['group']].append(r['prob'])
    ck(q['exact_pair_predictions']==sum(v[0]==v[1] for v in paired.values()))
    if k[1] in ['BASE_Y','29ONLY_Y'] or k[3]=='TRANSFER':ck(all(v[0]==v[1] for v in paired.values()))
 def b(m,mdl):return summary['scores'][f'512|{m}|{mdl}|HELD']['brier']
 ck(summary['gates']['G2_joint_gain']==all(b('BASE_Y',m)-b('JOINT',m)>.05 for m in ['LR','ET']))
 ck(summary['gates']['G3_joint29_rel_gain']==all(b('JOINT29',m)<=.9*b('JOINT',m) for m in ['LR','ET']))
 return {'checks':checks,'white_cases':372,'colored_worlds':256,'aliases':aliases,'distinct_aliases':distinct,'separated':sep,'even_distinct_aliases':even_dist,'even_persist':persist,'actual_f3_calls':calls,'slots':sum(ct.values()),'ledger_rows':len(ledger),'replay_exact':True,'scope':'population exact rational and synthetic derived observations; independent direct scores, not F3/model refit'}
if __name__=='__main__':print(json.dumps(main(),sort_keys=True,indent=2))
