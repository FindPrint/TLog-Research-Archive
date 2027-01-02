def _s117_decode_bound(packet, kind):
    """Decode one qualified finite closed set, without rounding or tolerance."""
    bound_key = "bounds" if kind == "numeric" else "categories"
    wrong_key = "categories" if kind == "numeric" else "bounds"
    if wrong_key in packet:
        raise ValueError("inverse packet: bound incompatible with quantity kind")
    if bound_key not in packet:
        raise ValueError("inverse packet: missing declared bound")
    if kind == "numeric":
        pair = packet[bound_key]
        if type(pair) is not list or len(pair) != 2:
            raise ValueError("inverse packet: two closed endpoints required")
        lo, hi = (_h8_c8_exact_scalar(value) for value in pair)
        if lo > hi:
            raise ValueError("inverse packet: inverted endpoints")
        return (lo, hi), [_h8_c8_ratio(v) for v in (lo, hi)]
    categories = _s117_unique_labels(packet[bound_key], "categories", 1, 64)
    return frozenset(categories), categories


def _s117_packet(packet, kind, *, observed, cutoff, certified=False):
    """Decode only a qualified available closed set; unknown is not empty.

    Fidelity is exclusively a declaration by an opt-in caller. An outer
    envelope is not an exact witness. Legacy callers retain legacy semantics.
    """
    required = {"status", "provenance"}
    allowed = {"bounds", "categories"}
    if observed:
        required |= {"available_at_exclusive", "resolution_declared", "independence_declared"}
    if certified:
        if observed:
            raise ValueError("inverse fidelity applies only to predictions")
        required.add("fidelity")
        allowed.add("outer_envelope")
    _h8_keys(packet, required, allowed, "inverse packet")
    status = packet["status"]
    if status not in ("declared_bound", "not_established"):
        raise ValueError("inverse packet: unknown bound status")
    meta = {"declared_status": status,
            "provenance": _s117_text(packet["provenance"], "packet provenance"),
            "status": "NOT_ESTABLISHED", "bound": None}
    if certified:
        fidelity = packet["fidelity"]
        expected = ("unexamined",) if status == "not_established" else ("robust_exact", "fast_outer_envelope")
        if type(fidelity) is not str or fidelity not in expected:
            raise ValueError("inverse prediction: fidelity incompatible with bound status")
        if "outer_envelope" in packet and fidelity != "robust_exact":
            raise ValueError("inverse prediction: additional outer envelope requires robust_exact")
        meta["fidelity"] = fidelity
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
    bound, serialized = _s117_decode_bound(packet, kind)
    meta["bound"] = serialized
    if certified and "outer_envelope" in packet:
        envelope = packet["outer_envelope"]
        _h8_keys(envelope, {"provenance", bound_key}, set(), "inverse outer envelope")
        provenance = _s117_text(envelope["provenance"], "outer envelope provenance")
        outer, encoded = _s117_decode_bound(envelope, kind)
        contains = (outer[0] <= bound[0] <= bound[1] <= outer[1] if kind == "numeric"
                    else bound <= outer)
        if not contains:
            raise ValueError("inverse outer envelope does not contain supplied robust bound")
        meta["outer_envelope"] = {"bound": encoded, "provenance": provenance,
                                  "contains_supplied_robust_bound": True,
                                  "validity_independently_verified": False}
    # A declaration does not establish calibrated uncertainty or independence.
    meta["status"] = "DECLARED_BOUND_CONDITIONAL"
    return meta, bound
