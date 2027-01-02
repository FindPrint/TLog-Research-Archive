# S117 — finite, explicit rectangular reference catalog; exact conditional
# compatibility, multiple named projections and optional MC audit.
def _s117_text(value, label):
    if (type(value) is not str or not value or len(value) > 256 or
            value != value.strip() or any(ord(ch) < 32 or 0xD800 <= ord(ch) <= 0xDFFF or ord(ch) in (0xFFFE, 0xFFFF) for ch in value)):
        raise ValueError(label + ": nonempty literal text of 1..256 characters required")
    return value


def _s117_int(value, label, low, high):
    if type(value) is not int or not low <= value <= high:
        raise ValueError(label + ": integer outside declared contract")
    return value


def _s117_bool(value, label):
    if type(value) is not bool:
        raise ValueError(label + ": explicit boolean declaration required")
    return value


def _s117_unique_labels(values, label, low=0, high=128):
    if type(values) is not list or not low <= len(values) <= high:
        raise ValueError(label + ": array outside declared size limits")
    result = [_s117_text(v, label) for v in values]
    if len(result) != len(set(result)):
        raise ValueError(label + ": duplicate identifiers")
    return sorted(result)


def _s117_packet(packet, kind, *, observed, cutoff):
    """Decode only a qualified available closed set; unknown is not empty."""
    required = {"status", "provenance"}
    if observed:
        required |= {"available_at_exclusive", "resolution_declared", "independence_declared"}
    _h8_keys(packet, required, {"bounds", "categories"}, "inverse packet")
    status = packet["status"]
    if status not in ("declared_bound", "not_established"):
        raise ValueError("inverse packet: unknown bound status")
    meta = {"declared_status": status,
            "provenance": _s117_text(packet["provenance"], "packet provenance"),
            "status": "NOT_ESTABLISHED", "bound": None}
    if observed:
        at = _s117_int(packet["available_at_exclusive"], "availability", 0, 10**12)
        resolution = _s117_bool(packet["resolution_declared"], "resolution_declared")
        independent = _s117_bool(packet["independence_declared"], "independence_declared")
        meta.update(available_at_exclusive=at, resolution_declared=resolution,
                    independence_declared=independent)
        # Do not decode or echo unavailable future values.
        if at > cutoff:
            meta["status"] = "FUTURE_UNAVAILABLE"
            return meta, None
    bound_key = "bounds" if kind == "numeric" else "categories"
    wrong_key = "categories" if kind == "numeric" else "bounds"
    if wrong_key in packet:
        raise ValueError("inverse packet: bound incompatible with quantity kind")
    if status == "not_established":
        if bound_key in packet:
            raise ValueError("inverse packet: unqualified bounds must not be supplied")
        return meta, None
    if bound_key not in packet:
        raise ValueError("inverse packet: missing declared bound")
    if observed and not resolution:
        meta["status"] = "RESOLUTION_NOT_DECLARED"
        return meta, None
    if kind == "numeric":
        pair = packet[bound_key]
        if type(pair) is not list or len(pair) != 2:
            raise ValueError("inverse packet: two closed endpoints required")
        lo, hi = (_h8_c8_exact_scalar(value) for value in pair)
        if lo > hi:
            raise ValueError("inverse packet: inverted endpoints")
        bound = (lo, hi)
        meta["bound"] = [_h8_c8_ratio(v) for v in bound]
    else:
        categories = _s117_unique_labels(packet[bound_key], "categories", 1, 64)
        bound = frozenset(categories)
        meta["bound"] = categories
    # A declaration does not establish calibrated uncertainty or independence.
    meta["status"] = "DECLARED_BOUND_CONDITIONAL"
    return meta, bound


def _s117_overlap(left, right, kind):
    """Exact intersection of closed decoded sets; equality is compatible."""
    if kind == "numeric":
        return max(left[0], right[0]) <= min(left[1], right[1])
    return not left.isdisjoint(right)


def _s117_coordinates(packets):
    if type(packets) is not list or not 1 <= len(packets) <= 128:
        raise ValueError("inverse coordinates: between 1 and 128 required")
    result = {}
    for packet in packets:
        _h8_keys(packet, {"id", "level", "scale", "role", "field", "backend",
                         "quantity_type", "unit", "kind", "support"}, set(),
                 "inverse coordinate")
        coord = {k: _s117_text(packet[k], "coordinate "+k)
                 for k in packet if k != "field"}
        cid = coord["id"]
        if cid in result:
            raise ValueError("inverse coordinate: duplicate identifier")
        field = packet["field"]
        backend, kind = coord["backend"], coord["kind"]
        if kind not in ("numeric", "categorical"):
            raise ValueError("inverse coordinate: unknown kind")
        if field is None:
            if backend != "external":
                raise ValueError("inverse coordinate: external observable requires backend external")
        else:
            if (type(field) is not str or field not in V25_BATTERY_NAMES or
                    backend not in ("native", "f3")):
                raise ValueError("inverse coordinate: unknown historical field or backend")
            # Exactly the same backend-specific contract as qualified H8.
            typed = s57_typed_field_contract(field, backend)
            expected_kind = "categorical" if field == "SpectralRegime" else "numeric"
            if ((coord["quantity_type"], coord["unit"], kind) !=
                    (typed["quantity_type"], typed["unit"], expected_kind)):
                raise ValueError("inverse coordinate: estimator quantity/unit/kind mismatch")
        coord["field"] = field
        result[cid] = coord
    return dict(sorted(result.items()))


def _s117_views(packets, coordinates):
    """Resolve explicitly declared DAG; no implicit ordering by level name."""
    if type(packets) is not list or not 1 <= len(packets) <= 16:
        raise ValueError("inverse views: between 1 and 16 required")
    views = {}
    for packet in packets:
        _h8_keys(packet, {"id", "coordinates", "extends"}, set(), "inverse view")
        vid = _s117_text(packet["id"], "view id")
        if vid in views:
            raise ValueError("inverse view: duplicate identifier")
        local = _s117_unique_labels(packet["coordinates"], "view coordinates")
        parents = _s117_unique_labels(packet["extends"], "view extends", 0, 15)
        if not set(local) <= set(coordinates):
            raise ValueError("inverse view: unknown coordinate")
        views[vid] = {"id": vid, "coordinates": local, "extends": parents}
    pending, done = set(views), {}
    for item in views.values():
        if not set(item["extends"]) <= pending:
            raise ValueError("inverse view: unknown parent")
    while pending:
        ready = sorted(v for v in pending if set(views[v]["extends"]) <= set(done))
        if not ready:
            raise ValueError("inverse view: cyclic cumulative declarations")
        for vid in ready:
            item = views[vid]
            included = set(item["coordinates"])
            for parent in item["extends"]:
                included.update(done[parent]["included_coordinates"])
            if not included:
                raise ValueError("inverse view: empty declared comparison")
            done[vid] = {**item, "included_coordinates": sorted(included)}
        pending.difference_update(ready)
    return done


def _s117_questions(rows, compatible, questions, unresolved):
    """Project the same complete not-excluded set into each named question."""
    result = {}
    for question in questions:
        grouped = {}
        for hid in compatible:
            grouped.setdefault(rows[hid]["labels"][question], []).append(hid)
        if not compatible:
            status = "OUT_OF_CATALOG_GIVEN_QUALIFIED_CONSTRAINTS"
        elif unresolved:
            status = "ABSTAIN_INCOMPLETE_SUPPORT"
        elif len(grouped) == 1:
            status = "CONDITIONAL_SINGLE_LABEL_NOT_CERTIFIED"
        else:
            status = "AMBIGUOUS_LABEL_SET"
        result[question] = {"status": status, "labels": sorted(grouped),
                            "label_members": dict(sorted(grouped.items())),
                            "physical_certification": False}
    return result


def _s117_acquisition(vid, ids, requested, predictions, coordinates, observations,
                      rows, questions):
    """Declared action menu only: count disjoint box predictions for pairs.

    Counts condition on the supplied catalog and rectangle interpretation.
    They say nothing about costs, actual intervention, likelihood or access
    to an undeclared measurement, correlated errors or catalog completeness.
    """
    candidates = []
    for cid in requested:
        if observations[cid][1] is not None:
            candidates.append({"coordinate": cid, "status": "ALREADY_QUALIFIED_OBSERVATION"})
            continue
        total = disjoint = unknown = 0
        qcounts = {q: {"different_label_pairs": 0, "disjoint_pairs": 0,
                       "unresolved_pairs": 0} for q in questions}
        for i, a in enumerate(ids):
            for b in ids[i+1:]:
                p, r = predictions[a].get(cid), predictions[b].get(cid)
                total += 1
                missing = p is None or r is None or p[1] is None or r[1] is None
                separated = not missing and not _s117_overlap(p[1], r[1], coordinates[cid]["kind"])
                unknown += int(missing)
                disjoint += int(separated)
                for q in questions:
                    if rows[a]["labels"][q] != rows[b]["labels"][q]:
                        count = qcounts[q]
                        count["different_label_pairs"] += 1
                        count["disjoint_pairs"] += int(separated)
                        count["unresolved_pairs"] += int(missing)
        candidates.append({"coordinate": cid, "status": "CONDITIONAL_PAIR_SEPARATION_COUNTS",
                           "candidate_pairs": total, "disjoint_pairs": disjoint,
                           "unresolved_pairs": unknown, "by_question": qcounts,
                           "access_verified": False, "cost_optimized": False,
                           "actual_outcome_predicted": False})
    return {"view": vid, "scope": "DECLARED_ACQUISITION_MENU_RECTANGULAR_CATALOG_ONLY",
            "candidates": candidates, "universal_discrimination_guarantee": False}


def finite_inverse_catalog(request, *, expected_cutoff=None):
    """Opt-in exact set compatibility on a finite declared reference catalog.

    No inference of latent hypotheses, estimators, regimes or probabilities.
    Coordinate-level prediction intervals are Cartesian products: intersection
    is exact for that rectangular abstraction, not for unmodeled correlations
    or a physical system. Missing support retains candidates as unresolved.
    """
    _h8_keys(request, {"schema", "cutoff_exclusive", "catalog", "questions",
                      "coordinates", "observations", "views"},
             {"mc", "acquisition_candidates"}, "finite inverse")
    if request["schema"] != "tlog-finite-inverse-v1":
        raise ValueError("inverse schema tlog-finite-inverse-v1 required")
    cutoff = _s117_int(request["cutoff_exclusive"], "cutoff", 1, 10**12)
    if expected_cutoff is not None and cutoff != expected_cutoff:
        raise ValueError("inverse cutoff must equal H8 cutoff")
    coordinates = _s117_coordinates(request["coordinates"])
    questions = _s117_unique_labels(request["questions"], "questions", 1, 16)
    views = _s117_views(request["views"], coordinates)
    cat = request["catalog"]
    _h8_keys(cat, {"id", "provenance", "available_at_exclusive",
                   "frozen_before_observation_declared", "hypotheses"}, set(), "inverse catalog")
    catalog_id = _s117_text(cat["id"], "catalog id")
    provenance = _s117_text(cat["provenance"], "catalog provenance")
    available_at = _s117_int(cat["available_at_exclusive"], "catalog availability", 0, 10**12)
    frozen = _s117_bool(cat["frozen_before_observation_declared"], "catalog frozen declaration")
    if available_at > cutoff:
        raise ValueError("inverse catalog unavailable at cutoff")
    hypotheses = cat["hypotheses"]
    if type(hypotheses) is not list or not 1 <= len(hypotheses) <= 16384:
        raise ValueError("inverse catalog: between 1 and 16384 hypotheses required")
    n = len(hypotheses)
    if n * len(coordinates) > 262144:
        raise ValueError("inverse prediction matrix budget exceeded")
    if n * sum(len(v["included_coordinates"]) for v in views.values()) > 1000000:
        raise ValueError("inverse view-coordinate comparison budget exceeded")
    if n * len(views) > 131072:
        raise ValueError("inverse candidate-view output row budget exceeded")
    if n * len(views) * len(questions) > 262144:
        raise ValueError("inverse question projection output budget exceeded")
    observations = request["observations"]
    if type(observations) is not dict or not set(observations) <= set(coordinates):
        raise ValueError("inverse observations: undeclared coordinate")
    obs = {
        cid: (_s117_packet(observations[cid], c["kind"], observed=True, cutoff=cutoff)
              if cid in observations else ({"status": "MISSING_OBSERVATION", "bound": None}, None))
        for cid, c in coordinates.items()
    }
    rows, predictions = {}, {}
    for packet in hypotheses:
        _h8_keys(packet, {"id", "labels", "predictions"}, set(), "inverse hypothesis")
        hid = _s117_text(packet["id"], "hypothesis id")
        if hid in rows:
            raise ValueError("inverse hypothesis: duplicate identifier")
        labels, pred = packet["labels"], packet["predictions"]
        if type(labels) is not dict or set(labels) != set(questions):
            raise ValueError("inverse hypothesis: one label for every question required")
        if type(pred) is not dict or not set(pred) <= set(coordinates):
            raise ValueError("inverse prediction: undeclared coordinate")
        rows[hid] = {"id": hid,
                     "labels": {q: _s117_text(labels[q], "hypothesis label") for q in questions}}
        predictions[hid] = {cid: _s117_packet(pred[cid], coordinates[cid]["kind"],
                                               observed=False, cutoff=cutoff)
                            for cid in sorted(pred)}
    ids = sorted(rows)

    # Per-coordinate ternary result is computed once; view unions reuse it.
    matrix = {}
    for hid in ids:
        matrix[hid] = {}
        for cid, c in coordinates.items():
            p = predictions[hid].get(cid)
            observed = obs[cid][1]
            if observed is None:
                matrix[hid][cid] = "OBSERVATION_UNRESOLVED"
            elif p is None or p[1] is None:
                matrix[hid][cid] = "PREDICTION_UNRESOLVED"
            else:
                matrix[hid][cid] = ("OVERLAP" if _s117_overlap(observed,p[1],c["kind"])
                                    else "DISJOINT")

    mc = None
    if "mc" in request:
        packet = request["mc"]
        _h8_keys(packet, {"draws", "seed"}, set(), "inverse MC")
        draws = _s117_int(packet["draws"], "MC draws", 1, len(ids))
        seed = _s117_int(packet["seed"], "MC seed", 0, 2**64-1)
        sampled = sorted(sorted(ids, key=lambda h: (
            hashlib.sha256((str(seed)+"\0"+h).encode("utf8")).hexdigest(), h))[:draws])
        mc = {"method": "DETERMINISTIC_SHA256_PSEUDORANDOM_RANK_WITHOUT_REPLACEMENT",
              "seed": seed, "draws": draws, "sampled_catalog_ids": sampled,
              "exact_catalog_enumerated": True, "used_to_prune": False,
              "probability_estimated": False, "views": {}}
    acquisition = _s117_unique_labels(request.get("acquisition_candidates", []),
                                      "acquisition candidates", 0, 16)
    if not set(acquisition) <= set(coordinates):
        raise ValueError("inverse acquisition: undeclared coordinate")
    out = {
        "schema": "tlog-finite-inverse-result-v1",
        "scope": "EXACT_CONDITIONAL_COMPATIBILITY_IN_DECLARED_RECTANGULAR_CATALOG",
        "cutoff_exclusive": cutoff,
        "catalog": {"id": catalog_id, "provenance": provenance,
                    "available_at_exclusive": available_at,
                    "frozen_before_observation_declared": frozen,
                    "freeze_independently_verified": False,
                    "complete_physical_catalog_verified": False,
                    "hypotheses": [{**rows[hid], "qualified_prediction_count": sum(item[1] is not None for item in predictions[hid].values())} for hid in ids],
                    "prediction_packets": "DECLARED_INPUT_AUTHORITATIVE_NOT_DUPLICATED"},
        "coordinates": [{"id": cid, "definition": c, "observation": obs[cid][0]}
                        for cid,c in coordinates.items()],
        "questions": questions,
        "views": {},
        "mc_diagnostic": mc,
        "acquisition_diagnostic": None,
        "candidate_meta_roles": {
            "historical_C8_scope": "OBSERVABILITY_AND_METROLOGICAL_QUALIFICATION_RETAINED",
            "C8_candidate": "CONDITIONAL_FINITE_REFERENCE_OBSERVABILITY_AND_SEPARABILITY",
            "C9_candidate": "DECLARED_MEASUREMENT_METROLOGY_RESOLUTION_QUALIFICATION_NOT_HISTORICAL_CLASS",
            "C10_candidate": "DECLARED_ACQUISITION_DISCRIMINATION_NOT_HISTORICAL_CLASS",
        },
        "historical_classes_unchanged": True,
        "historical_29_fields_unchanged": True,
        "historical_reference4_unchanged": True,
        "independence_verified": False,
        "joint_prediction_dependencies_verified": False,
        "uncertainty_calibrated": False,
        "physical_qualification": "NOT_ESTABLISHED",
        "causal_inference": "NOT_ESTABLISHED",
        "automatic_regime": None,
        "posterior_probability": None,
        "prediction_validated": False,
    }
    for vid, view in views.items():
        coords = view["included_coordinates"]
        records = []
        compatible, fully, unresolved = [], [], []
        for hid in ids:
            status = matrix[hid]
            excluded = [cid for cid in coords if status[cid] == "DISJOINT"]
            missing = [cid for cid in coords if status[cid].endswith("UNRESOLVED")]
            state = ("EXCLUDED_BY_QUALIFIED_DISJOINT_BOUND" if excluded else
                     "NOT_EXCLUDED_UNRESOLVED_SUPPORT" if missing else
                     "COMPATIBLE_ALL_DECLARED_COORDINATES_TESTED")
            if not excluded:
                compatible.append(hid)
                (unresolved if missing else fully).append(hid)
            records.append({"id": hid, "status": state, "disjoint_coordinates": excluded,
                            "unresolved_coordinates": [
                                {"id": cid, "reason": status[cid]} for cid in missing],
                            "overlap_count": sum(status[cid] == "OVERLAP" for cid in coords)})
        # Declared supersets can only retain or remove candidates, never add.
        for parent in view["extends"]:
            if not set(compatible) <= set(out["views"][parent]["not_excluded_ids"]):
                raise RuntimeError("cumulative compatibility invariant")
        if not compatible:
            state = "OUT_OF_CATALOG_GIVEN_QUALIFIED_CONSTRAINTS"
        elif unresolved:
            state = "ABSTAIN_INCOMPLETE_SUPPORT"
        elif len(compatible) == 1:
            state = "CONDITIONAL_SINGLETON_NOT_CERTIFIED"
        else:
            state = "AMBIGUOUS_FINITE_COMPATIBILITY_SET"
        out["views"][vid] = {**view, "status": state,
                             "all_hypotheses": records,
                             "not_excluded_ids": compatible,
                             "fully_tested_compatible_ids": fully,
                             "unresolved_not_excluded_ids": unresolved,
                             "excluded_ids": sorted(set(ids)-set(compatible)),
                             "questions": _s117_questions(rows, compatible, questions, unresolved),
                             "physical_qualification": "NOT_ESTABLISHED"}
        if mc is not None:
            hit = sorted(set(compatible) & set(mc["sampled_catalog_ids"]))
            miss = sorted(set(compatible)-set(hit))
            mc["views"][vid] = {
                "sample_not_excluded_ids": hit, "missed_exact_not_excluded_ids": miss,
                "exact_not_excluded_count": len(compatible), "sample_count": len(hit),
                "missed_count": len(miss),
                "complete_not_excluded_coverage": not miss,
                "exact_coverage_ratio": (None if not compatible else
                                         {"numerator": len(hit), "denominator": len(compatible)}),
                "sampled_labels": {q: sorted({rows[h]["labels"][q] for h in hit}) for q in questions},
                "missed_labels": {q: sorted({rows[h]["labels"][q] for h in compatible} -
                                            {rows[h]["labels"][q] for h in hit}) for q in questions},
                "computational_scope": "SUBSET_DIAGNOSTIC_NOT_PROBABILITY",
            }
    if acquisition:
        work = len(acquisition)*sum(
            len(v["not_excluded_ids"])*(len(v["not_excluded_ids"])-1)//2
            for v in out["views"].values())
        if work > 1_000_000:
            out["acquisition_diagnostic"] = {
                "status": "REFUSED_PAIR_WORK_BUDGET",
                "requested_pair_checks": work, "limit": 1_000_000,
                "requested_coordinates": acquisition, "views": {},
                "exact_compatibility_retained": True, "action_taken": False,
            }
        else:
            out["acquisition_diagnostic"] = {
                "status": "AVAILABLE_CONDITIONAL_PAIR_COUNTS",
                "scope": "PAIRWISE_DISJOINT_DECLARED_PREDICTIONS_ONLY",
                "views": {vid: _s117_acquisition(vid, view["not_excluded_ids"], acquisition,
                           predictions, coordinates, obs, rows, questions)
                          for vid,view in out["views"].items()},
                "action_taken": False,
            }
    return out


def finite_inverse_cli(argv):
    parser = argparse.ArgumentParser(
        description="Opt-in finite rectangular catalog; exact conditional set compatibility, no posterior or regime certification",
        allow_abbrev=False)
    parser.add_argument("--input", required=True, help="strict JSON tlog-finite-inverse-v1")
    parser.add_argument("--output", help="new output path; never overwrites")
    args = parser.parse_args(argv)
    try:
        result = finite_inverse_catalog(_v33_json_object(args.input))
        _v33_write_json(result, args.output, args.input)
    except (ValueError, TypeError, KeyError, OSError, OverflowError) as exc:
        parser.error(str(exc))
    return 0
