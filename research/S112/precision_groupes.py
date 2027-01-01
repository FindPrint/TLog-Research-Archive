"""Exact one-sided zero-event binomial upper limit; independent groups assumption."""
import math, json
from pathlib import Path

def upper_zero(n, alpha=.05):
    if not isinstance(n,int) or n<=0 or not 0<alpha<1:
        raise ValueError("n or alpha")
    return -math.expm1(math.log(alpha)/n)

ns=[2,6,10,20,29,59]
upper={str(n):upper_zero(n) for n in ns}
required=math.ceil(math.log(.05)/math.log(.95))
assert required==59
assert upper_zero(required)<=.05<upper_zero(required-1)
for n in ns:
    assert abs((1-upper_zero(n))**n-.05)<1e-14
print(json.dumps(dict(assumption="independent Bernoulli groups, zero events; one-sided 95% confidence",upper=upper,required_for_upper_at_most_5_percent=required,checks=7),sort_keys=True,indent=2))
