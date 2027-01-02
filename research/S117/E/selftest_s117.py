def _s117_inverse_selftest():
    import copy
    def coordinate(cid, level, kind="numeric"):
        return {"id": cid, "level": level, "scale": level, "role": "declared",
                "field": None, "backend": "external", "kind": kind,
                "quantity_type": "fixture", "unit": "declared", "support": "fixture"}
    def packet(lo,hi,obs=False):
        q={"status":"declared_bound","provenance":"fixture","bounds":[lo,hi]}
        if obs:q.update(available_at_exclusive=128,resolution_declared=True,independence_declared=False)
        return q
    request={
        "schema":"tlog-finite-inverse-v1","cutoff_exclusive":128,
        "questions":["mechanism","transport"],
        "coordinates":[coordinate("a","micro"),coordinate("b","macro"),coordinate("c","unmeasured")],
        "observations":{"a":packet("1.0","1.0",True),"b":packet(3,4,True)},
        "views":[{"id":"micro","coordinates":["a"],"extends":[]},
                 {"id":"joint","coordinates":["b"],"extends":["micro"]},
                 {"id":"separate","coordinates":["b"],"extends":[]}],
        "catalog":{"id":"test","provenance":"synthetic fixture","available_at_exclusive":0,
                   "frozen_before_observation_declared":True,"hypotheses":[
            {"id":"A","labels":{"mechanism":"direct","transport":"one"},"predictions":{"a":packet(0,1),"b":packet(3,3),"c":packet(0,1)}},
            {"id":"B","labels":{"mechanism":"alias","transport":"one"},"predictions":{"a":packet(1,2),"b":packet(4,5),"c":packet(2,3)}},
            {"id":"C","labels":{"mechanism":"other","transport":"two"},"predictions":{"a":packet(2,3),"b":packet(3,4),"c":packet(2,3)}},
            {"id":"D","labels":{"mechanism":"unknown","transport":"two"},"predictions":{"a":packet(1,1)}}]},
        "mc":{"draws":1,"seed":116},
        "acquisition_candidates":["c"],
    }
    result=finite_inverse_catalog(request)
    v=result["views"]
    variants=copy.deepcopy(request)
    for key in ("coordinates","views","questions"):
        variants[key].reverse()
    variants["catalog"]["hypotheses"].reverse()
    alt=finite_inverse_catalog(variants)
    nofit=copy.deepcopy(request)
    nofit["observations"]["a"]=packet(9,10,True)
    nofit["observations"]["b"]=packet(9,10,True)
    nofit["catalog"]["hypotheses"][-1]["predictions"]["b"]=packet(1,2)
    singleton=copy.deepcopy(request)
    singleton["catalog"]["hypotheses"]=singleton["catalog"]["hypotheses"][:1]
    singleton["mc"]["draws"]=1
    single=finite_inverse_catalog(singleton)
    singleton["observations"].pop("b")
    single_missing=finite_inverse_catalog(singleton)
    checks={
        "closed_interval_ties_retained":v["micro"]["not_excluded_ids"]==["A","B","D"],
        "unknown_retained":v["joint"]["unresolved_not_excluded_ids"]==["D"],
        "separate_not_implicit_chain":v["separate"]["not_excluded_ids"]==["A","B","C","D"],
        "abstain_incomplete":v["joint"]["status"]=="ABSTAIN_INCOMPLETE_SUPPORT",
        "projection_same_set":v["joint"]["questions"]["transport"]["labels"]==["one","two"],
        "mc_does_not_prune":len(result["mc_diagnostic"]["views"]["joint"]["missed_exact_not_excluded_ids"])>=2 and v["joint"]["not_excluded_ids"]==["A","B","D"],
        "permutation_invariance":result==alt,
        "reproducibility":result==finite_inverse_catalog(request),
        "no_fit_not_new_class":finite_inverse_catalog(nofit)["views"]["joint"]["status"]=="OUT_OF_CATALOG_GIVEN_QUALIFIED_CONSTRAINTS",
        "singleton_not_certified":single["views"]["joint"]["status"]=="CONDITIONAL_SINGLETON_NOT_CERTIFIED" and single["physical_qualification"]=="NOT_ESTABLISHED",
        "false_singleton_abstain":single_missing["views"]["joint"]["status"]=="ABSTAIN_INCOMPLETE_SUPPORT",
        "acquisition_disjoint_and_unknown":result["acquisition_diagnostic"]["views"]["joint"]["candidates"][0]["disjoint_pairs"]==1 and result["acquisition_diagnostic"]["views"]["joint"]["candidates"][0]["unresolved_pairs"]==2,
        "unchanged_theory":result["historical_classes_unchanged"] and result["automatic_regime"] is None and result["posterior_probability"] is None and tension_formula(3.,100)==-math.log(100),
    }
    future=copy.deepcopy(request)
    future["observations"]["a"].update(available_at_exclusive=129,bounds={"future":"not decoded"})
    checks["future_unavailable"]=finite_inverse_catalog(future)["views"]["micro"]["not_excluded_ids"]==["A","B","C","D"]
    for name,changed in [
        ("inverted_interval",dict(request,observations={"a":packet(2,1,True)})),
        ("unknown_observation",dict(request,observations={"undeclared":packet(0,1,True)})),
        ("cyclic_views",dict(request,views=[{"id":"x","coordinates":["a"],"extends":["x"]}])),
        ("mc_overdraw",dict(request,mc={"draws":5,"seed":0})),
    ]:
        try:finite_inverse_catalog(changed)
        except ValueError:checks[name]=True
        else:checks[name]=False
    return {"tests":checks,"passed":sum(checks.values()),"total":len(checks),
            "all_passed":all(checks.values()),"scope":"software conditional compatibility only"}
