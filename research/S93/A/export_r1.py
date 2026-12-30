"""Correction d'export seulement: numpy.int64 -> int; aucun calcul ni modèle modifié."""
import json,pickle
import run
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parent
for k,h0 in json.loads((root/"PREHELD.json").read_text()).items():assert run.h(root/k)==h0
rows=json.loads((root/"HELD.json").read_text())
with (root/"models.pkl").open("rb") as f:models=pickle.load(f)
scores,contrasts=run.assess(rows,models)
out={"groups":32,"n_rows":len(rows),"unique_batteries":32*3*5,"scores":scores,"window_vs_count":contrasts,"change_by_field":run.changes(rows),"analytic":run.analytic()}
def encode(o):
    if isinstance(o,np.integer):return int(o)
    raise TypeError(type(o))
(root/"RESULTS.json").write_text(json.dumps(out,sort_keys=True,indent=2,allow_nan=False,default=encode)+"\n")
