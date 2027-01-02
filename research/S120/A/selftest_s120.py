def _s120_certificate_selftest():
    import copy
    def coord(cid, level):
        return {"id":cid,"level":level,"scale":level,"role":"probe","field":None,
                "backend":"external","quantity_type":"fixture","unit":"declared",
                "kind":"numeric","support":"Cartesian fixture"}
    def packet(lo, hi, fidelity=None):
        p={"status":"declared_bound","provenance":"fixture","bounds":[lo,hi]}
        if fidelity is None:
            p.update(available_at_exclusive=128,resolution_declared=True,independence_declared=False)
        else:
            p["fidelity"]=fidelity
        return p
    contract={"schema":"tlog-finite-inverse-certificate-v1",
              "scope":"DECLARED_FINITE_RECTANGULAR_CATALOG_ONLY",
              "provenance":"synthetic finite test","scope_description":"independent rectangular supports"}
    contract.update({k:True for k in _S120_REQUIRED_GUARANTEES})
    request={"schema":"tlog-finite-inverse-v1","cutoff_exclusive":128,
             "certificate_contract":contract,
             "questions":["mechanism","transport"],
             "coordinates":[coord("x","micro"),coord("y","macro")],
             "observations":{"x":packet(1,1),"y":packet(1,1)},
             "views":[{"id":"micro","coordinates":["x"],"extends":[]},
                      {"id":"macro","coordinates":["y"],"extends":["micro"]}],
             "catalog":{"id":"test","provenance":"fixture","available_at_exclusive":0,
                        "frozen_before_observation_declared":True,"hypotheses":[
                {"id":"A","labels":{"mechanism":"m1","transport":"t1"},
                 "predictions":{"x":packet(1,1,"robust_exact"),"y":packet(0,1,"robust_exact")}},
                {"id":"B","labels":{"mechanism":"m2","transport":"t1"},
                 "predictions":{"x":packet(1,2,"robust_exact"),"y":packet(1,3,"fast_outer_envelope")}},
                {"id":"C","labels":{"mechanism":"m3","transport":"t2"},
                 "predictions":{"x":packet(2,3,"fast_outer_envelope")}}]},
             "mc":{"draws":1,"seed":120}}
    result=finite_inverse_catalog(request)
    macro=result["views"]["macro"]
    def c(q, r=macro): return r["questions"][q]["conditional_certificate"]
    checks={
        "outer_disjoint_excludes": macro["excluded_ids"]==["C"],
        "fast_overlap_not_witness": macro["fully_tested_compatible_ids"]==["A"] and macro["unresolved_not_excluded_ids"]==["B"],
        "logical_unique_with_partial_support": c("transport")["status"]=="CONDITIONAL_UNIQUE_LABEL" and c("transport")["answer"]=="t1" and macro["status"]=="ABSTAIN_INCOMPLETE_SUPPORT",
        "other_question_indeterminate":c("mechanism")["status"]=="CONDITIONAL_LABEL_UNDETERMINED",
        "micro_ambiguity_proven":c("mechanism",result["views"]["micro"])["status"]=="CONDITIONAL_PROVEN_LABEL_AMBIGUITY",
        "mc_is_not_certificate":not result["mc_diagnostic"]["certificate_uses_mc"] and c("transport")["posterior_probability"] is None,
        "scope_non_physical":result["physical_qualification"]=="NOT_ESTABLISHED" and result["causal_inference"]=="NOT_ESTABLISHED",
        "legacy_reproducibility":result==finite_inverse_catalog(request),
    }
    no_witness=copy.deepcopy(request)
    no_witness["catalog"]["hypotheses"][0]["predictions"]["y"]=packet(0,2,"fast_outer_envelope")
    v=finite_inverse_catalog(no_witness)["views"]["macro"]
    checks["singleton_without_witness_abstains"]=c("transport",v)["status"]=="NO_EXACT_COMPATIBILITY_WITNESS" and c("transport",v)["answer"] is None
    joint=copy.deepcopy(request);joint["certificate_contract"]["joint_cartesian_feasibility_declared"]=False
    v=finite_inverse_catalog(joint)["views"]["macro"]
    checks["marginal_overlap_not_joint_witness"]=v["fully_tested_compatible_ids"]==[] and c("transport",v)["status"]=="ABSTAIN_UNVALIDATED_DECLARATIONS"
    no_bound=copy.deepcopy(request);no_bound["certificate_contract"]["outer_envelopes_valid_declared"]=False
    v=finite_inverse_catalog(no_bound)["views"]["macro"]
    checks["unqualified_envelope_not_exclusion"]="C" in v["not_excluded_ids"] and c("transport",v)["answer"] is None
    nofit=copy.deepcopy(request);nofit["observations"]["x"]=packet(8,8)
    v=finite_inverse_catalog(nofit)["views"]["macro"]
    checks["conditional_refutation"]=c("transport",v)["status"]=="CONDITIONAL_CATALOG_REFUTED"
    finite=copy.deepcopy(request);finite["certificate_contract"]["finite_catalog_scope_complete_declared"]=False
    checks["incomplete_declared_scope_blocks"]=c("transport",finite_inverse_catalog(finite)["views"]["macro"])["status"]=="ABSTAIN_UNVALIDATED_DECLARATIONS"
    bad=copy.deepcopy(request)
    bad["catalog"]["hypotheses"][0]["predictions"]["x"]["outer_envelope"]={"provenance":"fixture","bounds":[2,3]}
    try: finite_inverse_catalog(bad)
    except ValueError:checks["invalid_containment_refused"]=True
    else:checks["invalid_containment_refused"]=False
    return {"tests":checks,"passed":sum(checks.values()),"total":len(checks),
            "all_passed":all(checks.values()),"scope":"conditional finite Cartesian software only"}
