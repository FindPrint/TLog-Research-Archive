#!/usr/bin/env python3
"""Full S115 unique-profile replay against S116 and S117 sealed candidates.

This is retrospective software parity only, no independent physical data.
"""
import hashlib,importlib.util,sys,json,math,os,warnings
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
os.environ.update(OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1")
import numpy as np
P=Path(__file__).resolve().parent
old=P.parent.parent/"s116/E/public/TLog_V3_5_1_Universel_Candidate.py"
new=P/"TLog_V3_6_0_Universel_Candidate.py"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);sys.modules[n]=m;s.loader.exec_module(m);return m
A,B=load(old,"s116"),load(new,"s117")
def worker(i):
 d,l,k,n,mode=i["key"]
 t=np.arange(n)*.125
 if mode=="space":x=np.exp(-np.arange(n)*.25*math.sqrt(l/k))
 elif mode=="uniform":x=np.exp(-l*t)
 else:x=np.exp(-l*t-(d/2)*np.log1p(t))
 assert hashlib.sha256(mode.encode()+x.astype("<f8").tobytes()).hexdigest()==i["hash"]
 kw=dict(backend="f3",order="undeclared" if mode=="space" else "ordered_time",
         dt=None if mode=="space" else .125,clock_provenance=None if mode=="space" else "exact synthetic temporal mesh")
 with warnings.catch_warnings():
  warnings.simplefilter("ignore")
  a=A.s57_qualified_battery(x,**kw);b=B.s57_qualified_battery(x,**kw)
 assert a==b
 return {f:int(b["fields"][f]["embedding_dimension_check"]["numerical_bound_conflict"] is True) for f in ("TwoNN","LevinaBickel")}
def main():
 unique={}
 for i in json.loads((P.parent.parent/"s115/root/profile_index.json").read_text()):unique.setdefault(i["hash"],i)
 assert len(unique)==111
 with ProcessPoolExecutor(max_workers=4) as ex:rows=list(ex.map(worker,unique.values()))
 counts={k:sum(r[k] for r in rows) for k in rows[0]}
 assert counts=={"TwoNN":64,"LevinaBickel":1}
 result={"parent_sha256":sha(old),"candidate_sha256":sha(new),"complete_exact_battery_comparisons":len(rows),
         "raw_fields":len(rows)*29,"c8_comparisons":len(rows)*2,"conflicts":counts,"all_passed":True}
 (P/"s116_replay.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
 print(result)
if __name__=="__main__":main()
