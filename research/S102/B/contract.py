"""S102-B prototype: conditional, explicitly declared interval diagnostics, not a physical classifier."""
from decimal import Decimal as D, localcontext
import math

P = 90
MARGIN = D("1e-65")
# Deliberately bounded input representation, not a statistical tolerance.
def number(v):
    if isinstance(v, bool) or not isinstance(v, (str, int, float, D)):
        raise ValueError("INVALID_NUMERIC_TYPE")
    d = D.from_float(v) if isinstance(v,float) else D(v)
    if not d.is_finite() or d <= 0 or not -300 <= d.adjusted() <= 300:
        raise ValueError("POSITIVE_REPRESENTABLE_REQUIRED")
    if isinstance(v,str) and (len(v)>80 or len(d.as_tuple().digits)>64):
        raise ValueError("DECLARED_PRECISION_OUTSIDE_CONTRACT")
    return d

def pred(a,c,t,mode):
    if mode=="POWER":
        return (1-t)*a+t*c
    m=min(a,c)
    return m-((1-t)*(m-a).exp()+t*(m-c).exp()).ln()

def t_of(scales):
    a,b,c=map(number,scales)
    if not a < b < c: raise ValueError("SCALE_ORDER_REQUIRED")
    t=(b/a).ln()/(c/a).ln()
    if not MARGIN < t < 1-MARGIN: raise ValueError("UNRESOLVED_SCALE_POSITION")
    return t

def gap(r,t):
    # Stable enough for r close to 1 with Decimal precision, never extrapolate.
    return (1+t*(r-1)).ln()-t*r.ln()

def design(r,lo,hi,candidates):
    with localcontext() as ctx:
        ctx.prec=P
        r,lo,hi=map(number,(r,lo,hi))
        if lo>=hi: raise ValueError("SCALE_ORDER_REQUIRED")
        if abs(r-1)<D("1e-30") and r!=1:
            raise ValueError("NOMINAL_CURVATURE_UNRESOLVED")
        t=D(".5") if r==1 else 1/r.ln()-1/(r-1)
        optimum=lo*((hi/lo).ln()*t).exp()
        cand=[number(x) for x in candidates]
        if not cand or any(not lo<x<hi for x in cand) or len(set(cand))!=len(cand):
            raise ValueError("DISCRETE_SUPPORT_INVALID")
        scores=[gap(r,t_of((lo,x,hi))) for x in cand]
        discrete=cand[max(range(len(cand)),key=lambda i:scores[i])]
        mid=lo*(hi/lo).sqrt()
        nearest=min(cand,key=lambda x:abs((x/mid).ln()))
        return {"r_nominal":str(r),"status":"FLAT_ALIAS" if r==1 else "CONDITIONAL_DESIGN","t":str(t),"continuous":str(optimum),"midpoint":str(mid),"discrete":str(discrete),"discrete_midpoint":str(nearest),"J_continuous":str(gap(r,t)),"J_midpoint":str(gap(r,D(".5"))),"J_discrete":str(max(scores)),"physical_certified":False}

def compare(scales, intervals, precision=P):
    with localcontext() as ctx:
        ctx.prec=precision
        t=t_of(scales)
        iv=[tuple(number(x).ln() for x in pair) for pair in intervals]
        if len(iv)!=3 or any(len(pair)!=2 or pair[0]>pair[1] for pair in iv):
            raise ValueError("INVALID_INTERVALS")
        a,b,c=iv
        # Conservative arithmetic padding, not an instrument uncertainty;
        # qualified only within declared numerical input envelope.
        out={}
        for mode in ("POWER","MARGINAL"):
            lo=pred(a[0],c[0],t,mode)
            hi=pred(a[1],c[1],t,mode)
            out[mode]={"compatible":lo-MARGIN<=b[1] and b[0]<=hi+MARGIN,"log_prediction":[str(lo-MARGIN),str(hi+MARGIN)]}
        included=[m for m,o in out.items() if o["compatible"]]
        return {"status":"AMBIGUOUS" if len(included)==2 else included[0]+"_ONLY" if included else "NEITHER","models":out,"t":str(t)}

def qualify(report, intervals, *, bounds_kind, quantity="Q/reference"):
    out={"physical_certified":False,"reference_4_unchanged":True,"C7":{"p_value":None},"C8":{"physical_bounds_verified":False,"status":"DECLARED_CONDITIONAL_ONLY"}}
    try:
        if bounds_kind!="simultaneous_declared_hard_bounds":
            raise ValueError("NOT_SIMULTANEOUS_HARD_BOUNDS")
        if quantity!="Q/reference":raise ValueError("RATIO_REQUIRED")
        if report["status"]!="AVAILABLE_DECLARED_SCALE_PATH_NOT_PHYSICAL" or report["reasons"]:
            raise ValueError("BASE_SCALE_CONTRACT_REFUSED")
        decl=report["declarations"]
        if decl["quantity_unit"]!=decl["reference_unit"] or not decl["scale_unit"]:
            raise ValueError("UNIT_MISMATCH")
        if decl["scale_relation"] not in ("observed_axis_span","independent_declared"):
            raise ValueError("INVALID_SCALE_RELATION")
        if not decl["provenance"] or not decl["reference_provenance"]:
            raise ValueError("MISSING_PROVENANCE")
        p=report["observation_support"]
        if len(p)!=3 or len(intervals)!=3:raise ValueError("REQUIRES_THREE_POINTS")
        prev=None
        with localcontext() as ctx:
            ctx.prec=P
            for item,pair in zip(p,intervals):
                a,b=item["source_window_half_open"]
                if not (0<=a<b and item["available_at_exclusive"]>=b and item["axis_regular"]
                        and number(item["declared_expected_step"])>0 and item["n_slots"]==b-a==item["n_finite"]==item["n_used_external"]):
                    raise ValueError("PARTIAL_OR_IRREGULAR_SUPPORT")
                if prev and not(a<prev[0] and b==prev[1]):raise ValueError("NON_NESTED_SUPPORT")
                prev=a,b
                low,high=map(number,pair)
                q,r=map(number,(item["q_declared"],item["reference_declared"]))
                if not low*r<=q<=high*r:raise ValueError("CENTRAL_VALUE_OUTSIDE_BOUND")
                if decl["scale_relation"]=="observed_axis_span" and (decl["scale_unit"]!=item["axis_unit"] or number(item["b_declared"])!=number(item["observed_axis_span"])):
                    raise ValueError("SCALE_SPAN_MISMATCH")
        return {**out,**compare([item["b_declared"] for item in p],intervals),"n_slots":[i["n_slots"] for i in p],"w_obs":[i["observed_axis_span"] for i in p],"b":[i["b_declared"] for i in p]}
    except (ValueError,KeyError,TypeError,ArithmeticError) as exc:
        return {**out,"status":"REFUSED","reason":str(exc)}
