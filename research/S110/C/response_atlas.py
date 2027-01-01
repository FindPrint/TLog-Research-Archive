def _h8_response_atlas(report, request):
    """Reorganize H8's signed numerical profiles without fitting or inferring a regime.

    A role, a window, a representation, and a named estimand form a key.
    The original endpoint qualifications and units survive this reorganization.
    A change across windows is not a time delay, even for an ordered time axis.
    """
    import copy

    _h8_keys(request, {"schema"}, {"complementary_pairs"}, "response atlas")
    if request["schema"] != "tlog-h8-response-atlas-v1":
        raise ValueError("response atlas requires schema tlog-h8-response-atlas-v1")
    joint = report["schema"] == "tlog-h8-multiflux-result-v1"
    if not joint and report["schema"] != "tlog-h8-result-v1":
        raise ValueError("response atlas requires an H8 result")
    registry = report["registry"]["fields"]
    if set(registry) != set(V25_BATTERY_NAMES) or len(registry) != 29:
        raise ValueError("response atlas requires the historical 29-field registry")
    if joint:
        declared = report["roles"]
        declared_names = [declared["axis"], declared["target"],
                          *declared["controls"], *declared["fluxes"]]
        inputs = [(name, item["role"], item["analysis"])
                  for name, item in report["role_reports"].items()]
    else:
        declared_names = ["single"]
        inputs = [("single", "observation", report)]
    if len(declared_names) > 8 or len(inputs) > 8:
        raise ValueError("response atlas role limit")

    pairs = request.get("complementary_pairs", [])
    if not isinstance(pairs, list) or len(pairs) > 28:
        raise ValueError("at most 28 explicitly declared complementary pairs")
    seen, complementary = set(), []
    for pair in pairs:
        _h8_keys(pair, {"roles", "basis"}, set(), "complementary pair")
        endpoints = pair["roles"]
        if (not joint or not isinstance(endpoints, list) or len(endpoints) != 2
                or any(not isinstance(name, str) or name not in declared_names
                       for name in endpoints) or endpoints[0] == endpoints[1]):
            raise ValueError("complementary pair requires two distinct declared joint roles")
        key = frozenset(endpoints)
        if key in seen:
            raise ValueError("duplicate unoriented complementary pair")
        seen.add(key)
        alias = next((item for item in report["alias_indicators"]
                      if {item["left_role"], item["right_role"]} == key), None)
        complementary.append({
            "roles": endpoints.copy(),
            "basis": _v33_text(pair["basis"], "complementary basis"),
            "alias_indicator": copy.deepcopy(alias),
            "status": "DECLARED_COMPLEMENTARITY_NOT_VERIFIED",
            "independence_verified": False,
            "incremental_information_verified": False,
        })
    out = {
        "schema": "tlog-h8-response-atlas-result-v1",
        "status": ("REFUSED_JOINT_SUPPORT" if joint and report["status"].startswith("REFUSED")
                   else "AVAILABLE_DESCRIPTIVE_ONLY"),
        "registry_fields": copy.deepcopy(registry),
        "reference_4_unchanged": True,
        "roles": [],
        "profiles": [],
        "cross_field_profiles": [],
        "complementary_pairs": complementary,
        "source_reasons": copy.deepcopy(report.get("reasons", [])),
        "role_orientation_profiles": ("SEE_UNCHANGED_H8_ORIENTATION_PROFILES"
                                      if joint else "NOT_APPLICABLE_SINGLE_ROLE"),
        "role_sign_vectors": ("SEE_UNCHANGED_H8_ALL_ROLE_SIGN_VECTORS"
                              if joint else "NOT_APPLICABLE_SINGLE_ROLE"),
        "class_aggregation": "NONE",
        "pair_null_calibrated": False,
        "temporal_lead_estimated": False,
        "delay_estimated": False,
        "chronology_inferred": False,
        "causal_inference": "NOT_ESTABLISHED",
        "physical_qualification": "NOT_ESTABLISHED",
        "independent_information": "NOT_ESTABLISHED",
        "prediction_validated": False,
    }
    if out["status"] == "REFUSED_JOINT_SUPPORT":
        return out

    # Index the already calculated endpoints. Keep the actual typed contract
    # of this backend: the historical registry alone cannot qualify F3/native
    # equivalence. No numeric field is replaced by a flag or by zero.
    index = {}
    field_names = list(V25_BATTERY_NAMES)
    for name, role, single in inputs:
        observation = single["observation_contract"]
        role_view = {
            "role_name": name, "role": role, "backend": single["backend"],
            "axis_kind": observation["axis_kind"], "order": observation["order"],
            "axis_unit": observation["axis_unit"],
            "clock_provenance": observation["clock_provenance"],
            "expected_step": observation["expected_step"],
            "time_axis_declared": (observation["axis_kind"] == "time"
                                   and observation["order"] == "ordered"),
            "time_axis_verified": False,
            "windows": [],
        }
        if len(single["windows"]) > 3:
            raise ValueError("response atlas window limit")
        for window in single["windows"]:
            if len(window["representations"]) > 3:
                raise ValueError("response atlas representation limit")
            for rep_name, rep in window["representations"].items():
                classes = rep["classes"]
                if set(rep["fields"]) != set(field_names):
                    raise ValueError("response atlas requires all 29 fields at every endpoint")
                entry = {
                    "window": window["name"],
                    "representation": rep_name,
                    "source_window": copy.deepcopy(window["source_window"]),
                    "source_slice": copy.deepcopy(rep["source_slice"]),
                    "support": copy.deepcopy(window["support"]),
                    "representation_status": rep["status"],
                    "C1": copy.deepcopy(classes["C1"]),
                    "C4": copy.deepcopy(classes["C4"]),
                    "C7_status": classes["C7"]["status"],
                    "C8": copy.deepcopy(classes["C8"]),
                    "fields": {},
                }
                for field in field_names:
                    q = rep["fields"][field]
                    nulls = []
                    for family in classes["C7"]["families"]:
                        record = family["fields"][field]
                        nulls.append({
                            "model": family["model"],
                            "hypothesis": family["declared_hypothesis"],
                            "family_status": family["status"],
                            "p_value_meaning": family["p_value_meaning"],
                            "field_status": record["status"],
                            "p_rank": record["p_rank"],
                            "p_holm": record["p_holm"],
                            "p_holm_joint": record.get("p_holm_joint"),
                        })
                    field_record = {
                        "field": field,
                        "value": q["value"], "field_status": q["status"],
                        "kind": q["kind"], "unit": q["unit"],
                        "h8_class": q["h8_class"],
                        "historical_class": q["historical_class"],
                        "typed_contract": copy.deepcopy(q["typed_contract"]),
                        "temporal_qualification": q["temporal_qualification"],
                        "support_qualification": q.get("support_qualification"),
                        "axis_support_qualified": q["axis_support_qualified"],
                        "uncertainty_status": q["uncertainty_status"],
                        "C7": {"status": classes["C7"]["status"], "families": nulls},
                        "C8": {
                            "status": classes["C8"]["status"],
                            "axis_status": classes["C8"]["axis_status"],
                            "full_declared_slice": rep["source_slice"] == window["source_window"],
                            "effective_independent_sample_count": None,
                        },
                        "physical_qualification": "NOT_ESTABLISHED",
                    }
                    entry["fields"][field] = field_record
                    key = (name, window["name"], rep_name, field)
                    if key in index:
                        raise ValueError("duplicate response atlas endpoint")
                    index[key] = field_record
                role_view["windows"].append(entry)
        out["roles"].append(role_view)

    if joint:
        profiles = report["signed_profiles"]
        cross_fields = report["explicit_cross_field_profiles"]
    else:
        # Reuse the same signed profile constructor on a single role; this
        # only subtracts existing within-field values. It fits nothing and
        # does not modify the original single report or its window records.
        single_view = {
            "role_reports": {"single": {"analysis": report}},
            "signed_profiles": [], "all_role_sign_vectors": [],
            "orientation_profiles": [], "explicit_cross_field_profiles": [],
        }
        _h8_joint_signed_profiles(single_view, ["single"], [])
        profiles = single_view["signed_profiles"]
        cross_fields = []
    if len(profiles) > 8 * 29 * 9 or len(cross_fields) > 128 * 9:
        raise ValueError("response atlas profile work limit")
    lookup = {}
    for profile in profiles:
        role = profile["role_name"]
        left, right = profile["from_window"], profile["to_window"]
        rep, field = profile["representation"], profile["field"]
        ends = [index[(role, window, rep, field)] for window in (left, right)]
        key = (role, left, right, rep, field)
        if key in lookup:
            raise ValueError("duplicate response atlas signed profile")
        typed_contract = ends[0]["typed_contract"]
        same_typed_contract = all(item["typed_contract"] == typed_contract
                                  for item in ends)
        role_view = next(item for item in out["roles"]
                         if item["role_name"] == role)
        # The native delta is retained, never normalized across fields. If a
        # named field changes its contract, do not endorse a comparison.
        comparable = (role_view["order"] != "unordered" and
                      same_typed_contract and profile["status"] ==
                      "DESCRIPTIVE_SIGN_NOT_CALIBRATED" and
                      all(item["axis_support_qualified"] and
                          item["C8"]["full_declared_slice"] for item in ends))
        # Even an available numeric witness derived from unordered rows
        # cannot certify intrinsic geometry or time. The historical value
        # and descriptive sign remain visible, not converted to zero.
        out_profile = {
            **copy.deepcopy(profile),
            "shared_source": typed_contract["shared_source"],
            "algebraic_dependence": copy.deepcopy(typed_contract["algebraic_dependence"]),
            "quantity_type": typed_contract["quantity_type"],
            "same_typed_contract": same_typed_contract,
            "magnitude_scope": ("NATIVE_FIELD_DIFFERENCE_ONLY_NOT_CALIBRATED"
                                if comparable else "NOT_QUALIFIED"),
            "qualified_native_delta": profile["delta"] if comparable else None,
            "window_axis": role_view["axis_kind"],
            "axis_order": role_view["order"],
            "direction_meaning": "DECLARED_WINDOW_ORDER_ONLY_NOT_LEAD_OR_CAUSALITY",
            "temporal_lead_estimated": False,
            "pair_null_calibrated": False,
            "independence_established": False,
            "endpoints": [{
                "window": w,
                "field_status": item["field_status"],
                "temporal_qualification": item["temporal_qualification"],
                "support_qualification": item["support_qualification"],
                "C7": copy.deepcopy(item["C7"]),
                "C8": copy.deepcopy(item["C8"]),
            } for w, item in zip((left, right), ends)],
        }
        lookup[key] = out_profile
        out["profiles"].append(out_profile)

    # Classify only prespecified cross-field pairs, on the same role where a
    # declared algebraic relation applies. Different role measurements cannot
    # be identified simply by sharing a field name or a calculation family.
    for pair in cross_fields:
        a, b = pair["from_role"], pair["to_role"]
        f, g = pair["from_field"], pair["to_field"]
        left, right, rep = pair["from_window"], pair["to_window"], pair["representation"]
        pa = lookup.get((a, left, right, rep, f))
        pb = lookup.get((b, left, right, rep, g))
        both = (pa is not None and pb is not None and
                all(p["status"] == "DESCRIPTIVE_SIGN_NOT_CALIBRATED"
                    for p in (pa, pb)))
        named_pair = frozenset((f, g))
        if not pa or not pb:
            relation = "NON_ESTIMABLE_OR_UNDECLARED_PROFILE"
        elif a != b:
            relation = ("SAME_NAMED_FIELD_DIFFERENT_ROLES" if f == g
                        else "CROSS_ROLE_RELATION_NOT_IDENTIFIED")
        elif named_pair == {"DFA_Dim", "Hurst"}:
            relation = ("NAMED_ALGEBRAIC_REDUNDANCY_BOTH_WINDOWS" if both
                        else "NAMED_ALGEBRAIC_DEPENDENCE_CONDITIONAL")
        elif named_pair == {"Hurst", "HurstRS_Raw"}:
            role_view = next(item for item in out["roles"] if item["role_name"] == a)
            if role_view["backend"] == "native":
                dfa_missing = all(not index[(a, w, rep, "DFA_Dim")]["field_status"].startswith("AVAILABLE")
                                  for w in (left, right))
                relation = ("NAMED_RS_FALLBACK_BOTH_WINDOWS" if dfa_missing and both
                            else "NAMED_RS_FALLBACK_CONDITIONAL")
            else:
                relation = "DISTINCT_RS_WITNESS_F3_NOT_FALLBACK"
        elif (f != g and named_pair <=
              {"SpectralBeta", "SpectralDimension", "SpectralDimensionBruteInfo"}):
            relation = ("NAMED_ALGEBRAIC_REDUNDANCY_BOTH_WINDOWS" if both
                        else "NAMED_ALGEBRAIC_DEPENDENCE_CONDITIONAL")
        elif pa["shared_source"] == pb["shared_source"]:
            relation = "SHARED_CALCULATION_SOURCE_NOT_INDEPENDENT_EVIDENCE"
        else:
            relation = "DISTINCT_ESTIMANDS_RELATION_NOT_IDENTIFIED"
        signs = pair["signs"]
        pattern = ("NON_ESTIMABLE_OR_CATEGORICAL" if any(s is None for s in signs)
                   else "SAME_SIGN" if signs[0] == signs[1] != 0
                   else "OPPOSITE_SIGNS" if signs[0] * signs[1] < 0
                   else "BOTH_ZERO" if signs[0] == signs[1] == 0
                   else "ONE_ZERO")
        out["cross_field_profiles"].append({
            **copy.deepcopy(pair), "sign_pattern": pattern,
            "relation": relation, "independence_established": False,
            "temporal_lead_estimated": False,
        })
    return out


def _h8_observability_svg(report):
    """Render the optional C8 outputs; exact numbers are labels, not float axes.

    A shaded interval/sign badge reports an already computed conditional sign.
    It does not create a calibrated uncertainty band or a prediction. Every
    truncated label has a full XML-escaped title. No external files/scripts.
    """
    import html
    import unicodedata

    contract = report.get("observability")
    if not contract:
        return {}
    pages = {}
    width = 1540

    def escape(value):
        s = str(value)
        if any(not (c in "\t\n\r" or 32 <= ord(c) <= 0xD7FF
                    or 0xE000 <= ord(c) <= 0xFFFD
                    or 0x10000 <= ord(c) <= 0x10FFFF) for c in s):
            raise ValueError("SVG label contains a character forbidden by XML 1.0")
        return html.escape(s, quote=True)

    def text(x, y, value, *, chars=100, bold=False, size=14):
        full = str(value)
        visible = "".join(c if unicodedata.category(c) not in ("Cc", "Cf") else " "
                          for c in full)
        if len(visible) > chars:
            visible = visible[:chars - 1] + "…"
        return (f'<text x="{x}" y="{y}" font-size="{size}" '
                f'font-weight="{"bold" if bold else "normal"}">'
                f'<title>{escape(full)}</title>{escape(visible)}</text>')

    def ratio(value):
        if value is None:
            return "n/d"
        if isinstance(value, dict) and {"numerator", "denominator"} <= set(value):
            n, d = value["numerator"], value["denominator"]
            return str(n) if d == "1" else f"{n}/{d}"
        return str(value)

    def interval(values):
        return "n/d" if values is None else f"[{ratio(values[0])}, {ratio(values[1])}]"

    def palette(status):
        # Only explicit result states, never a color mapped from guessed
        # numeric significance, error direction or a physical regime.
        if status in ("STRICTLY_POSITIVE", "POSITIVE", "STRICTLY_NEGATIVE",
                      "NEGATIVE", "EXACT_ZERO", "ZERO"):
            return "#d2e8df"
        if status in ("AMBIGUOUS", "INDETERMINATE"):
            return "#f2deab"
        if status.startswith("REFUSED") or status.startswith("NON_ESTIMABLE"):
            return "#d7dce3"
        return "#e6ecf3"

    def page(kind, heading, subtitle, rows):
        if len(pages) >= 24 or len(rows) > 430:
            raise ValueError("observability SVG page limit")
        height = 155 + 31 * len(rows)
        body = [f'<rect width="{width}" height="{height}" fill="#fbfcfe"/>',
                text(25, 36, heading, chars=96, bold=True, size=24),
                text(25, 63, subtitle, chars=152, size=13),
                text(730, 94, "Statut de la déclaration", chars=31, bold=True),
                text(25, 94, "Échelle / champ / rôle", chars=30, bold=True),
                text(1005, 94, "Détail", chars=37, bold=True)]
        for i, (label, detail, status) in enumerate(rows):
            y = 104 + 31 * i
            status = str(status)
            body.extend([
                f'<rect x="20" y="{y}" width="1498" height="29" rx="4" fill="{palette(status)}">'
                f'<title>{escape(status)}</title></rect>',
                text(29, y + 20, label, chars=50, size=13),
                text(733, y + 20, status, chars=26, size=11, bold=True),
                text(1006, y + 20, detail, chars=40, size=12),
            ])
        body.append(text(25, height - 16,
                         "Conditionnel/descriptif ; aucune preuve physique, causalité, prédiction ni indépendance certifiée.",
                         chars=145, size=13))
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
               f'viewBox="0 0 {width} {height}" role="img" aria-label="{escape(heading)}">'
               f'<title>{escape(heading)}</title><desc>{escape(subtitle)}</desc>'
               '<g font-family="DejaVu Sans,Arial,sans-serif" fill="#17344c">'
               + "".join(body) + "</g></svg>\n")
        name = f"observabilite-{len(pages) + 1:03d}-{kind}.svg"
        pages[name] = svg.encode("utf-8")

    envelope = contract.get("envelope")
    if envelope is not None:
        rows = [
            ("C8 enveloppe : statut", "Bornes externes déclarées, non vérifiées",
             envelope["status"]),
            ("Variation observée minimale", ratio(envelope["minimum_variation"]), "EXACT_DECLARED"),
            ("Budget V / borne de Lipschitz L",
             f'{ratio(envelope["declared_variation_bound"])} / {ratio(envelope["declared_lipschitz_bound"])}',
             "DECLARED_ONLY"),
        ]
        for reason in envelope["reasons"]:
            rows.append(("Motif de refus", reason, "REFUSED"))
        for node in envelope["points"]:
            rows.append((f'Nœud t = {ratio(node["t"])}',
                         f'X = {ratio(node["x"])}', "EXACT_DECLARED_KNOT"))
        for q in envelope["queries"]:
            rows.append((f'Requête t = {ratio(q["t"])} ; seuil = {ratio(q["threshold"])}',
                         "X dans " + interval(q["bounds"]), q["threshold_sign"]))
            rows.append(("  Tension du premier nœud → requête",
                         interval(q["from_first"]["bounds"]), q["from_first"]["sign"]))
            rows.append(("  Tension de la requête → dernier nœud",
                         interval(q["to_last"]["bounds"]), q["to_last"]["sign"]))
            local = q.get("local_tensions")
            if local:
                rows.extend([
                    ("  Tension locale gauche → requête",
                     interval(local["left_to_query"]["bounds"]), local["left_to_query"]["sign"]),
                    ("  Tension locale requête → droite",
                     interval(local["query_to_right"]["bounds"]), local["query_to_right"]["sign"]),
                ])
        net = envelope.get("net_tension")
        if net is not None:
            rows.append(("Tension nette aux nœuds extrêmes", ratio(net["value"]), net["sign"]))
        # Exact marginal feasibility for each query, not simultaneous bounds.
        for i in range(0, len(rows), 220):
            page("enveloppe", f"Enveloppes C8 à échelles finies · {i // 220 + 1}",
                 "Bornes rationnelles exactes ; vert = signe tranché sous hypothèses ; ambre = ambigu. Requêtes marginales.", rows[i:i + 220])

    reference = contract.get("reference")
    if reference is not None:
        alias = reference["alias"]
        rows = [
            ("Comparaison de références", "Référence historique 4 non substituée", reference["status"]),
            ("Alias du modèle déclaré", alias.get("identity", alias.get("scope", "")),
             alias["status"]),
        ]
        for reason in reference["reasons"]:
            rows.append(("Motif de refus", reason, "REFUSED"))
        for item in reference["fixed_reference_comparisons"]:
            sign = item.get("sign_if_log_scale_positive", item["status"])
            rows.append((f'Ref fixe {item["reference"]} · Δ pente pour ln b/b₀ > 0',
                         interval(item.get("slope_interval")), sign))
        cal = reference["independent_calibration"]
        rows.append(("Ancre indépendante déclarée : statut", str(cal.get("reasons", "")),
                     cal["status"]))
        if "slope_interval" in cal:
            rows.extend([
                ("Signe de T avec ancre ; ln b/b₀ > 0", "Δ pente : " + interval(cal["slope_interval"]),
                 cal["sign_if_log_scale_positive"]),
                ("Signe de T inverse ; ln b/b₀ < 0", "Δ pente inchangée : " + interval(cal["slope_interval"]),
                 cal["sign_if_log_scale_negative"]),
                ("Ancre et références candidates compatibles", f'{interval(cal.get("anchor_interval"))} ; {cal.get("candidate_intersections")}',
                 cal.get("candidate_intersection_status", "DECLARED_ONLY")),
            ])
        page("references", "C8 · Identifiabilité des références",
             "Alias algébrique selon structure déclarée ; signes de différence relative uniquement. Aucun choix automatique d'un seuil.", rows)

    atlas = contract.get("atlas")
    if atlas is not None:
        rows = [("Statut atlas", "Aucune avance temporelle ou cascade déduite",
                 atlas["status"])]
        for reason in atlas["source_reasons"]:
            rows.append(("Motif de refus", reason, "REFUSED"))
        for role in atlas["roles"]:
            for w in role["windows"]:
                rows.append((f'{role["role_name"]} — {w["window"]}/{w["representation"]}',
                             f'axe {role["axis_kind"]}, ordre {role["order"]} ; 29 champs ; C7 {w["C7_status"]}',
                             w["C8"]["status"]))
        for declaration in atlas["complementary_pairs"]:
            rows.append(("Complémentarité : " + " / ".join(declaration["roles"]),
                         declaration["basis"], declaration["status"]))
        page("atlas", "Atlas de réponses C1–C8 · qualification",
             "Les estimands demeurent séparés ; une paire de rôles déclarée complémentaire n'est pas une preuve d'information indépendante.", rows)
        groups = {}
        for profile in atlas["profiles"]:
            key = (profile["from_window"], profile["to_window"], profile["representation"])
            groups.setdefault(key, []).append(profile)
        label_for_sign = {-1: "−", 0: "0", 1: "+", None: "?"}
        for (left, right, rep), profiles in groups.items():
            rows = []
            for p in profiles:
                sign = label_for_sign[p["sign"]]
                if p["status"] == "CATEGORY_CHANGE":
                    sign = "≠"
                elif p["status"] == "CATEGORY_UNCHANGED":
                    sign = "="
                label = f'{p["role_name"]} | {p["h8_class"]} | {p["field"]} | {sign}'
                details = (f'natif Δ={p["delta"]} {p["unit"]} ; '
                           f'source {p["shared_source"]} ; '
                           f'conditions {p["algebraic_dependence"]} ; '
                           f'masques {p["endpoints"]}')
                rows.append((label, details, p["status"]))
            page("reponses", f"Atlas · {left} → {right} · {rep}",
                 "+/−/0 = signe descriptif d'une même mesure ; =/≠ catégories ; ? absence/refus. Ordre des fenêtres ≠ délai.", rows)
        cross_rows = [
            (f'{p["from_role"]}:{p["from_field"]} → {p["to_role"]}:{p["to_field"]}',
             f'{p["from_window"]}→{p["to_window"]}/{p["representation"]} ; {p["signs"]} ; {p["sign_pattern"]}',
             p["relation"])
            for p in atlas["cross_field_profiles"]
        ]
        for i in range(0, len(cross_rows), 220):
            page("dependances", f"Atlas · dépendances explicites · {i // 220 + 1}",
                 "Des relations algébriques peuvent expliquer les oppositions. Des estimands différents ne sont pas déclarés indépendants.",
                 cross_rows[i:i + 220])
    if sum(map(len, pages.values())) > 16 * 1024 * 1024:
        raise ValueError("observability SVG total output budget exceeded (16 MiB)")
    return pages
