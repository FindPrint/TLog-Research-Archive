"""Explicit R0 boundary failure vs exact rational R1, no reserve generation."""
import json,sys
from pathlib import Path
from fractions import Fraction as F
import run
u=run.np.array([True]*run.N+[False]);p=run.prep('nominal')
r=run.score(p,'O',run.np.flatnonzero(u),u)
assert r[1]==0 and int(run.nlabels(u))==28
e=.025;h=.08;z=h+e;lo=z-e
rational=F('.08')+F('.025')-F('.025');assert rational==F('.08')
assert lo>h
# Maximum is 28, attained at observation zero and at exact closed interval endpoints.
assert int(run.nlabels(run.mask('nominal','O',0.)[0]&u))==28
out={'R0_boundary':repr(z),'R0_reconstructed_lower':repr(lo),'R0_prediction_upper':repr(h),'R0_O_score':r,'expected_worst':28,'exact_rational_lower':str(rational),'defect':'one ULP disjoint at boundary; actual O interior no information'}
Path(sys.argv[1]).write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
