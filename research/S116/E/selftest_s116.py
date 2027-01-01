def _s116_embedding_selftest():
    check = _s116_embedding_dimension_check
    tc = typed_field_contract("TwoNN")
    known = {"m": 6}
    def result(value, status="AVAILABLE_POINT", support=known, field="TwoNN", contract=tc):
        return check(field, value, status, contract, support)
    x = np.exp(-0.08 * np.arange(512) * 0.125) * (1.0 + np.arange(512)*0.125)**-1
    b = s57_qualified_battery(x, backend="f3")
    historical = f3_compute_29_estimators(x)
    refused = s57_qualified_battery(np.ones(40),backend="f3")
    checks = {
        "strict_above": result(np.nextafter(6.0, math.inf))["numerical_bound_conflict"],
        "exact_equality": result(6)["status"] == "EQUAL_EMBEDDING_AMBIENT_BOUND",
        "below": result(np.nextafter(6.0, -math.inf))["status"] == "BELOW_EMBEDDING_AMBIENT_BOUND",
        "no_estimate": result(None, "NON_ESTIMABLE")["status"] == "NOT_ASSESSED_VALUE_UNAVAILABLE",
        "no_geometry": result(13.0, support=None)["status"] == "NOT_ASSESSED_EMBEDDING_SUPPORT_UNAVAILABLE",
        "bad_geometry": result(13.0, support={"m": True})["status"] == "NOT_ASSESSED_EMBEDDING_SUPPORT_UNAVAILABLE",
        "inconsistent_geometry": result(13.0, support={"m": 6, "qualification": {"ambient_dimension": 5}})["status"] == "NOT_ASSESSED_INCONSISTENT_EMBEDDING_SUPPORT",
        "unrelated_estimand": result(13.0, field="SpectralBeta", contract=typed_field_contract("SpectralBeta"))["status"] == "NOT_APPLICABLE_ESTIMAND",
        "two_fields_only": {name for name, f in b["fields"].items() if "embedding_dimension_check" in f} == {"TwoNN", "LevinaBickel"},
        "values_preserved": all(f["value"] == historical[name] for name, f in b["fields"].items()),
        "no_physical_claim": all(f["physical_qualification"] == "NOT_ESTABLISHED" for f in b["fields"].values()),
        "refusal_named": all(refused["fields"][f]["embedding_dimension_check"]["status"] == "NOT_ASSESSED_VALUE_UNAVAILABLE" for f in ("TwoNN", "LevinaBickel")),
    }
    return {"tests": {k: bool(v) for k,v in checks.items()}, "passed": sum(map(bool, checks.values())),
            "total": len(checks), "all_passed": all(checks.values())}
