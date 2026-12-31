from fractions import Fraction as F
from itertools import product
import json

def evaluate(q, r, mode, q0=F(7,8), r0=F(0)):
    prob=F(0);err=F(0);brier=F(0)
    for c,y,good,switch,u in product((0,1), repeat=5):
        mass=F(1,8)*(q if good else 1-q)*(r if switch else 1-r)
        proxy=c if good else 1-c
        operator=proxy if mode=="ADAPT" else 0
        signal=(1-y if switch else y) if operator==c else u
        nominal_info=q0 if mode=="ADAPT" else F(1,2)
        p=F(1,2)+(2*signal-1)*nominal_info*(F(1,2)-r0)
        prob+=mass;err+=mass*(signal!=y);brier+=mass*(p-y)**2
    assert prob==1
    return err,brier

def main():
    rows=[];assertions=0
    for a,b in product(range(17),repeat=2):
        q=F(a,16);r=F(b,16)
        er,br=evaluate(q,r,"FIXED")
        ea,ba=evaluate(q,r,"ADAPT")
        assert er==F(1,2)-F(1,2)*(F(1,2)-r);assertions+=1
        assert ea==F(1,2)-q*(F(1,2)-r);assertions+=1
        assert er-ea==(q-F(1,2))*(F(1,2)-r);assertions+=1
        assert 0<=ea<=1 and 0<=er<=1 and 0<=ba<=1 and 0<=br<=1;assertions+=1
        rows.append({"q":str(q),"r":str(r),"risk_fixed":str(er),"risk_adaptive":str(ea),
                     "gain":str(er-ea),"brier_fixed_nominal":str(br),"brier_adaptive_nominal":str(ba)})
    good=sum(F(row["gain"])>0 for row in rows)
    bad=sum(F(row["gain"])<0 for row in rows)
    equal=len(rows)-good-bad
    assert good==bad==128 and equal==33;assertions+=1
    cases={}
    for label,q,r in (("nominal",F(7,8),F(0)),("uninformative_context",F(1,2),F(0)),
                       ("context_reversed",F(1,8),F(0)),("operator_sign_reversed",F(7,8),F(1))):
        er,br=evaluate(q,r,"FIXED")
        ea,ba=evaluate(q,r,"ADAPT")
        cases[label]={"q":str(q),"r":str(r),"risk_fixed":str(er),"risk_adaptive":str(ea),
                      "brier_fixed_nominal":str(br),"brier_adaptive_nominal":str(ba)}
    print(json.dumps({"scope":"exact finite witness, shared observed context, equal additional measurement cost; not a physical law",
                      "formula_fixed":"1/2 - (1/2)(1/2-r)","formula_adaptive":"1/2 - q(1/2-r)",
                      "gain":"(q-1/2)(1/2-r)","conditions":len(rows),"weighted_elementary_events_per_policy":len(rows)*32,
                      "positive_gain":good,"negative_gain":bad,"equal":equal,"assertions":assertions,
                      "cases":cases,"rows":rows},sort_keys=True,indent=2))

if __name__=="__main__":main()
