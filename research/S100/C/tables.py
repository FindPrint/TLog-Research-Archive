"""Exact tabular views of the frozen model results; no model selection."""
import json,csv
from pathlib import Path
P=Path(__file__).resolve().parent
r=json.loads((P/'RESULTS.json').read_text())
with (P/'ALL_SCORES.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['target','split','mode','MAE','n_available_pairs','n_cells','gain_vs_BASE','relative_gain_vs_BASE','descriptive_gate'])
    for t,d in sorted(r.items()):
        for split,s in sorted(d.get('sets',{}).items()):
            for mod,v in sorted(s['scores'].items()):
                q=s['duels'].get(mod,{})
                w.writerow([t,split,mod,v,s['n_available'],s['n_cells'],q.get('gain'),q.get('relative_gain'),q.get('descriptive_gate')])
with (P/'SIMPLE_COMMON_SUPPORT.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['target','split','model','direct_MAE','BASE_MAE','BASE_29_MAE','n_pairs','n_cells'])
    for t,d in sorted(r.items()):
        for split,s in sorted(d.get('sets',{}).items()):
            for model,q in sorted(s['simple'].items()):
                w.writerow([t,split,model,q['direct_MAE'],q['BASE_MAE_on_simple_support'],q['BASE_29_MAE_on_simple_support'],q['n'],q['n_cells']])
