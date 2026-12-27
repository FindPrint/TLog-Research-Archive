# Independent arithmetic/closed-form audit (no import of analytic_alias.py).
import json, math, pathlib
P=pathlib.Path(__file__).resolve().parent
r=json.loads((P/'ROOT_ANALYTIC_RESULTS.json').read_text()); seen=set(); checks=0
# At original slots, two phases are negatives modulo 2π. At interleaved slots,
# the second phase is the negative of the first plus π, so the position is
# exactly negated. Sum of squares over 16 quarter phases is 8 independent of φ.
# At original slots velocities with common scale 1/3 differ by 4/3 sin, so d²=128/9.
# Nonalias schedule samples 2 periods of the eight phase classes; rates 1 and 3
# orthogonal on this grid, d²=16; independent repeated observations double d².
for row in r['rows']:
    p,s=row['phase'],row['sigma']; assert (p,s) not in seen; seen.add((p,s))
    for name,d2 in [('redundant',0),('interleaved',32),('velocity_common_scale',128/9)]:
        c=row['aliases'][name]; assert math.isclose(c['d2'],d2,rel_tol=0,abs_tol=1e-12); checks+=1
        q=math.erfc(math.sqrt(d2)/(2*s*math.sqrt(2)))/2
        assert math.isclose(c['bayes_error'],q,rel_tol=1e-12,abs_tol=1e-14); checks+=1
    for name,d2 in [('once',16),('twice',32)]:
        c=row['nonalias_repetition_control'][name]; assert math.isclose(c['d2'],d2,abs_tol=1e-12); checks+=1
        assert math.isclose(c['bayes_error'],math.erfc(math.sqrt(d2)/(2*s*math.sqrt(2)))/2,rel_tol=1e-12,abs_tol=1e-14); checks+=1
assert len(seen)==25
print(json.dumps({'scope':'closed-form verification, conditions known; not independent empirical replication','conditions':len(seen),'assertions':checks,'pass':True},sort_keys=True))
