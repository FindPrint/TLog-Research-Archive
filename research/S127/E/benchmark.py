#!/usr/bin/env python3
"""Local illustrative latency, not a runtime guarantee."""
import argparse,copy,hashlib,importlib.util,json,statistics,sys,time
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--candidate',type=Path,default=Path(__file__).with_name('TLog_V3_6_4_Universel_Candidate.py'));a=p.parse_args()
s=importlib.util.spec_from_file_location('candidate',a.candidate);m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
fixture=json.loads(Path(__file__).with_name('example_uncertainty.json').read_text())
# Remove class_mc for timing uncertainty component in isolation.
fixture.pop('class_mc')
cases=[]
for n,k in [(5,1),(64,16),(128,64)]:
 r=copy.deepcopy(fixture);c=r['coordinates'][0]
 ids=[f'x{i:03d}' for i in range(k)]
 r['coordinates']=[dict(c,id=i) for i in ids];r['views']=[dict(id='v',coordinates=ids,extends=[])]
 r['observations']={i:fixture['observations']['x'] for i in ids}
 hs=[dict(id=f'h{j:04d}',labels={'q':'fixture'},predictions={i:fixture['catalog']['hypotheses'][j%3]['predictions']['x'] for i in ids}) for j in range(n)]
 r['catalog']['hypotheses']=hs
 u=r['uncertainty_contract'];u['observation_metadata']={i:fixture['uncertainty_contract']['observation_metadata']['x'] for i in ids}
 u['prediction_metadata']={h['id']:{i:fixture['uncertainty_contract']['prediction_metadata']['A']['x'] for i in ids} for h in hs}
 base={k:v for k,v in r.items() if k!='uncertainty_contract'}
 old=m.finite_inverse_catalog(base);new=m.finite_inverse_catalog(r);assert old=={k:v for k,v in new.items() if k!='uncertainty'}
 timings=[[],[]]
 for repeat in range(5):
  for i,x in enumerate((base,r)):
   start=time.perf_counter();m.finite_inverse_catalog(x);timings[i].append((time.perf_counter()-start)*1e3)
 cases.append({'hypotheses':n,'coordinates':k,'coordinate_checks':n*k,'median_legacy_ms':statistics.median(timings[0]),'median_optin_ms':statistics.median(timings[1]),'legacy_parity':True})
print(json.dumps({'candidate_sha256':hashlib.sha256(a.candidate.read_bytes()).hexdigest(),'cases':cases,'scope':'local wall-clock illustration, not deterministic or promised speed'},sort_keys=True,indent=2))
