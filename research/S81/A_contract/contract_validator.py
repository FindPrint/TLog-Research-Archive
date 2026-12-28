"""Candidate documentaire séparée de la banque S81-A gelée.

Aucune découverte de mécanisme, aucun accès réseau, aucun seuil physique universel.
"""
from math import isfinite
import re

# Units explicitly supported by this prototype. Extend by registered conversions.
UNITS = {"m":("physical_length",1.), "cm":("physical_length",.01),
         "mm":("physical_length",.001), "s":("time",1.),
         "ms":("time",.001), "Hz":("frequency",1.),
         "kHz":("frequency",1e3), "count":("physical_count",1.),
         "1":("dimensionless_scale",1.)}


def number(x):
    if not isinstance(x,(int,float)) or isinstance(x,bool):
        return False
    try:
        return isfinite(x)
    except OverflowError:
        return False


def posint(x):
    return isinstance(x,int) and not isinstance(x,bool) and x>0


def positive_list(x):
    return isinstance(x,list) and bool(x) and all(number(v) and v>0 for v in x)


def text(x):
    return isinstance(x,str) and bool(x.strip())


def mapping(record, key):
    obj=record.get(key,{})
    return obj if isinstance(obj,dict) else {}


def validate(record):
    """Retourne des raisons vérifiables; les preuves externes restent à auditer."""
    if not isinstance(record,dict):
        return {"status":"ABSTAIN","reasons":["INVALID_DOCUMENT"],"physical_qualification":"NOT_ESTABLISHED"}
    a,s,d,q,r,i,c7=[mapping(record,k) for k in ("axis","support","dimension","response","reference","interaction","C7")]
    reasons=[]
    unit=a.get("unit")
    if not isinstance(unit,str) or unit not in UNITS or UNITS[unit][0]!=a.get("kind") or not text(a.get("source")):
        reasons.append("AXIS_UNQUALIFIED")
    x=s.get("coordinates"); n=s.get("n_retained"); nominal=s.get("n_nominal"); eff=s.get("n_effective")
    if (not positive_list(x) or len(x)<3 or any(b<=a for a,b in zip(x,x[1:]))
            or not posint(n) or n!=len(x) or not posint(nominal) or nominal<n):
        reasons.append("SUPPORT_UNQUALIFIED")
    if eff is not None and (not number(eff) or not posint(n) or not 1<=eff<=n or not text(s.get("n_effective_method"))):
        reasons.append("EFFECTIVE_COUNT_UNJUSTIFIED")
    if d.get("spatial_D") is not None and not posint(d.get("spatial_D")):
        reasons.append("SPATIAL_DIMENSION_UNQUALIFIED")
    if d.get("embedding_m") is not None and not posint(d.get("embedding_m")):
        reasons.append("EMBEDDING_UNQUALIFIED")
    f=d.get("fractal_d")
    if f is not None and (not number(f) or f<0 or not text(d.get("fractal_method")) or not text(d.get("fractal_support"))):
        reasons.append("FRACTAL_DIMENSION_UNQUALIFIED")
    if not text(q.get("quantity")) or q.get("quantity")!=r.get("quantity") or not text(q.get("unit")) or q.get("unit")!=r.get("unit"):
        reasons.append("INCOMMENSURABLE_RESPONSE")
    for values in (q.get("values"),r.get("values")):
        if not positive_list(values) or len(values)!=n:
            reasons.append("RESPONSE_SUPPORT_UNQUALIFIED")
    policy=r.get("policy")
    if policy not in ("external_mechanism","dev_calibrated") or not text(r.get("source")):
        reasons.append("REFERENCE_UNQUALIFIED")
    if policy=="dev_calibrated" and not re.fullmatch(r"[0-9a-f]{64}",str(r.get("fit_sha256",""))):
        reasons.append("DEV_REFERENCE_NOT_SEALED")
    if policy=="external_mechanism" and (not text(i.get("name")) or not text(i.get("evidence")) or i.get("identifiability")!="qualified"):
        reasons.append("MECHANISM_UNQUALIFIED")
    if i.get("identifiability")=="nonidentifiable":
        reasons.append("NONIDENTIFIABLE")
    if not text(c7.get("null_name")) or not text(c7.get("calibration_source")):
        reasons.append("NULL_UNQUALIFIED")
    return {"status":"ABSTAIN" if reasons else "CONTRACT_CONSISTENT", "reasons":sorted(set(reasons)),
            "physical_qualification":"NOT_ESTABLISHED",
            "limitations":["PROVENANCE_NOT_VERIFIED","NO_CAUSAL_CERTIFICATE","NO_UNIVERSAL_REFERENCE","NO_UNDECLARED_UNIT_CONVERSION"]}
