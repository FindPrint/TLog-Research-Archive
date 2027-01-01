"""Additional witness requested after root independent mathematical review.
The product of two marginal reachable intervals is not the joint region."""
from pathlib import Path
from fractions import Fraction as F
import importlib.util, sys, json, hashlib, itertools, xml.etree.ElementTree as ET
p=Path(sys.argv[1]).resolve()
spec=importlib.util.spec_from_file_location("candidate_marginality",p)
m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
request={'schema':'tlog-h8-c8-envelope-v1','available_at_exclusive':96,
'coordinate_definition':'ln b/b0','coordinate_provenance':'declared coordinates',
'value_definition':'declaration X','value_provenance':'declared X observations',
'variation_bound':2,'variation_provenance':'independent bound witness','variation_independence_declared':True,
'points':[{'t':0,'x':0},{'t':3,'x':0}],
'queries':[{'t':1,'threshold':0},{'t':2,'threshold':0}]}
r=m._h8_c8_envelope(request,cutoff=96)
def bound(row):
    return [F(int(x['numerator']),int(x['denominator'])) for x in row['bounds']]
assert [bound(x) for x in r['queries']]==[[F(-1),F(1)],[F(-1),F(1)]]
assert r['joint_extrema_certified'] is False
assert r['status']=='QUALIFIED_CONDITIONAL_ONLY'
grid=[F(i,20) for i in range(-20,21)]
feasible=[(u,v) for u,v in itertools.product(grid,repeat=2) if abs(u)+abs(v-u)+abs(v)<=2]
assert (F(1),F(-1)) not in feasible
assert min(v-u for u,v in feasible)==-1 and max(v-u for u,v in feasible)==1
figures=m._h8_observability_svg({'observability':{'envelope':r}})
assert any('marginal' in page.decode().lower() for page in figures.values())
for page in figures.values():ET.fromstring(page)
assert (r['queries'][0]['threshold_sign'],r['queries'][1]['threshold_sign'])==('AMBIGUOUS','AMBIGUOUS')
o={'candidate_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'all_passed':True,'grid_pairs':len(list(itertools.product(grid,repeat=2))),'feasible_grid_pairs':len(feasible),'joint_delta_enumerated_bounds':['-1','1'],'nondemonstrated_joint_extrema':r['joint_extrema_certified'],'marginal_bounds':[[-1,1],[-1,1]],'svg_marginal_label':True,'scope':'mathematical conditional witness, no physical claim'}
Path(sys.argv[2]).write_text(json.dumps(o,indent=2,sort_keys=True)+'\n')
print(json.dumps(o,sort_keys=True))
