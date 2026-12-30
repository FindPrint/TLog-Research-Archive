"""S95-B recovery: fix function-local shadowing, preserve frozen source and HELD."""
import argparse, hashlib, importlib.util, inspect, json, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('s95b_frozen',HERE/'run.py')
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
mod.verify_preheld()
original=inspect.getsource(mod.summarize)
assert original.count("m=t['matched']")==1
assert original.count("m['Q_IQR']")==3
assert original.count("m['BOUND']")==2
fixed=original.replace("m=t['matched']", "matched_scores=t['matched']").replace("m['Q_IQR']", "matched_scores['Q_IQR']").replace("m['BOUND']", "matched_scores['BOUND']")
exec(compile(fixed,'<summarize R1 local-name repair>','exec'),mod.__dict__)
p=argparse.ArgumentParser();p.add_argument('stage',choices=['recover','replay']);a=p.parse_args()
cuts=json.loads((HERE/'cuts.json').read_text());rows=json.loads((HERE/'held.json').read_text())
assert len(rows)==mod.PART['held'][0]*len(mod.CONDS)
if a.stage=='recover':
    assert not (HERE/'results.json').exists()
    mod.write('results.json',mod.summarize(rows,cuts))
    mod.write('RECOVERY_R1.json',dict(
      frozen_file_SHA256=mod.sha(HERE/'run.py'), held_SHA256=mod.sha(HERE/'held.json'),
      source_failure='UnboundLocalError: local m=t[matched] shadows module m in summarize',
      replacement={'local_variable':'matched_scores','occurrences':6},
      data_regenerated=False, criteria_changed=False,
      original_function_SHA256=hashlib.sha256(original.encode()).hexdigest(),
      repaired_function_SHA256=hashlib.sha256(fixed.encode()).hexdigest()))
else:
    assert mod.js(mod.generate('held',4))==mod.js(rows[:4*len(mod.CONDS)])
    assert mod.js(mod.summarize(rows,cuts))==(HERE/'results.json').read_text()
    mod.write('replay.json',{'held_worlds_recomputed':4,'batteries':4*len(mod.CONDS),'all_scores_summary_exact':True,'held_prefix_exact':True,
      'held_sha256':mod.sha(HERE/'held.json'),'results_sha256':mod.sha(HERE/'results.json'),'adapter':'R1 local name shadow repair'})
