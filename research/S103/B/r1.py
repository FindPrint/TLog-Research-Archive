import itertools,json
from pathlib import Path
from collections import Counter
import numpy as np
from run import library,EPS,HET,BUDGETS,POLICIES,FAMS,Design,T,seed,qualify
def main():
 lib,meta=library();rows=[]; checks=0
 for e in EPS:
  designs={(n,b):Design(lib,meta,e*HET,n,b) for n,b in BUDGETS}
  for fam,delta in itertools.product(FAMS,(.002,.01,.04,.1)):
   ids=[i for i,v in enumerate(meta) if v["family"]==fam]
   rng=np.random.default_rng(seed("S103-B-R1",e,fam,delta))
   group_stats={n:{p:Counter() for p in POLICIES} for n,b in BUDGETS}
   for j in range(32):
    i=int(rng.choice(ids));actual=lib[i]+delta*np.sin(np.pi*T)
    assert np.min(np.max(abs(lib-actual),axis=1))>1e-12;checks+=1
    obs=actual+rng.uniform(-1,1,9)*e*HET
    for (n,b),d in designs.items():
     for policy in POLICIES:
      p=d.get(obs,policy)
      outcome=qualify(lib,meta,obs,[0,8]+list(p),d.eps)
      assert not outcome["physical_certified"];checks+=1
      group_stats[n][policy][outcome["status"]]+=1
   for n,stats in group_stats.items():rows.append({"e":e,"delta":delta,"family_origin":fam,"n":n+2,"policies":stats})
 return {"checks":checks,"decisions":sum(sum(sum(x.values()) for x in r["policies"].values()) for r in rows),"rows":rows}
if __name__=="__main__":
 import sys
 Path(sys.argv[1]).write_text(json.dumps(main(),sort_keys=True,indent=2)+"\n")
