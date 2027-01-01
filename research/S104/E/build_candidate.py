from pathlib import Path
import hashlib,re
base=Path(__file__).resolve().parent
parent=base.parent/'frozen'/'TLog_V3_4_5_Universel_Candidate.py'
raw=parent.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='45a3bcef40910374855a9bab8c056e0fe4353e393354a05bf5f39878288d8880'
src=raw.decode()
def replace_once(old,new):
    global src
    assert src.count(old)==1,repr(old)
    src=src.replace(old,new,1)

replace_once('TLog V3.4.5-candidate-s103-svg','TLog V3.4.6-candidate-s104-scale-metrology')
replace_once('S103 : --figures-dir dossier_neuf sur H8, export SVG descriptif sans recalcul.',
'''S103 : --figures-dir dossier_neuf sur H8, export SVG descriptif sans recalcul.
S104 : déclaration scalaire sans conversion entière/étendue silencieuse ;
tension H8 par logarithmes stables de rapports décodés exacts.
Une étendue d'axe arrondie ne certifie pas l'égalité exacte à b.''')
replace_once('VERSION = "3.4.5-candidate-s103-svg"','''VERSION = "3.4.6-candidate-s104-scale-metrology"
S104_PARENT_SHA256 = "45a3bcef40910374855a9bab8c056e0fe4353e393354a05bf5f39878288d8880"''')
replace_once('"distribution": "universal_h8_S103_svg_candidate",','"distribution": "universal_h8_S104_scale_metrology_candidate",')
replace_once('"parent_sha256": S103_PARENT_SHA256,','"parent_sha256": S104_PARENT_SHA256,\n        "s103_previous_parent_sha256": S103_PARENT_SHA256,')
replace_once('''    span = _s90_axis_metadata(max(coordinates)-min(coordinates), reasons,
                              "AXIS_SUPPORT_NONREPRESENTABLE")''',
'''    exact_span = max(coordinates) - min(coordinates)
    span = _s90_axis_metadata(exact_span, reasons,
                              "AXIS_SUPPORT_NONREPRESENTABLE")
    # The ordinary report span is rounded binary64 metadata. Expose when
    # this cannot be used as an exact equality witness for external b.
    span_inexact = span is not None and _s90_axis_exact(span, "axis span") != exact_span''')
replace_once('''            "axis_kind": axis_kind, "order": order}


def _h8_representation''',
'''            "axis_kind": axis_kind, "order": order,
            **({"duration_binary64_exact": False} if span_inexact else {})}


def _h8_representation''')
replace_once('''        if definition["scale_relation"] == "observed_axis_span" and b != item["observed_axis_span"]:
            reasons.append(point["window"] + ":DECLARED_B_DIFFERS_FROM_AXIS_SPAN")''',
'''        if definition["scale_relation"] == "observed_axis_span":
            support = window_map[point["window"]]["support"]
            if not support.get("duration_binary64_exact", True):
                reasons.append(point["window"] + ":AXIS_SPAN_NOT_EXACT_BINARY64")
            elif b != item["observed_axis_span"]:
                reasons.append(point["window"] + ":DECLARED_B_DIFFERS_FROM_AXIS_SPAN")''')
replace_once('''    log_b = np.log(b)
    widths = np.diff(log_b)
    if not np.all(np.isfinite(widths) & (widths > 0)):
        reasons.append("LOG_SCALE_RESOLUTION_COLLAPSE")
        return out
    with np.errstate(over="ignore", under="ignore", invalid="ignore"):''',
'''    # Work with exact decoded rationals, not absolute logarithm subtraction.
    # log1p preserves small differences near unity, including those below
    # an ulp of the absolute logarithms. Outside that neighbourhood, use a
    # representable ordinary ratio or separate logs for extreme magnitudes.
    def log_ratio_exact(ratio):
        if Fraction(1, 2) <= ratio <= 2:
            return math.log1p(float(ratio - 1))
        try:
            value = float(ratio)
        except OverflowError:
            value = math.inf
        if sys.float_info.min <= value < math.inf:
            return math.log(value)
        return math.log(ratio.numerator) - math.log(ratio.denominator)

    exact_b = [Fraction.from_float(float(x)) for x in b]
    widths = np.asarray([log_ratio_exact(y / x) for x, y in zip(exact_b, exact_b[1:])])
    if not np.all(np.isfinite(widths) & (widths > 0)):
        reasons.append("LOG_SCALE_RESOLUTION_COLLAPSE")
        return out
    with np.errstate(over="ignore", under="ignore", invalid="ignore"):''')
replace_once('''    # Reuse the historical scale_tension primitive and fail closed if
    # binary64 subtraction destroys the sign of any known exact decoded
    # ratio contrast. Real physical precision is a different uncertainty.
    historical = scale_tension(b,q,r)
    raw_ratios = historical["log_ratio"]
    exact_ratios = [Fraction.from_float(float(x))/Fraction.from_float(float(y))
                    for x,y in zip(q,r)]
    # Identical decoded rational ratios are exactly ties. Use the first
    # primitive log value for each equality class, eliminating spurious
    # local signs from log(q)-log(reference) rounding on exact ties only.
    canonical = {}
    ratios = [canonical.setdefault(e, v) for e,v in zip(exact_ratios,raw_ratios)]
    changed_ties = sum(x != y for x,y in zip(ratios,raw_ratios))
    changes = np.diff(ratios)
    slopes = (changes/widths).tolist() if changed_ties else historical["local"]
    net = float(ratios[-1] - ratios[0])''',
'''    # Keep the historical scale_tension route unchanged. Here each point,
    # segment and net is evaluated directly from its own rational ratio.
    # A segment is not the subtraction of two rounded point logarithms.
    exact_ratios = [Fraction.from_float(float(x))/Fraction.from_float(float(y))
                    for x, y in zip(q, r)]
    ratios = [log_ratio_exact(e) for e in exact_ratios]
    changes = np.asarray([log_ratio_exact(y / x)
                          for x, y in zip(exact_ratios, exact_ratios[1:])])
    with np.errstate(over="ignore", under="ignore", invalid="ignore"):
        slopes = (changes / widths).tolist()
    net = log_ratio_exact(exact_ratios[-1] / exact_ratios[0])
    # Retain the historic diagnostic count of spurious tie differences
    # from absolute-log subtraction; it no longer affects the calculation.
    raw_ratios = np.log(q) - np.log(r)
    canonical = {}
    changed_ties = sum(bool(canonical.setdefault(e, v) != v)
                       for e, v in zip(exact_ratios, raw_ratios))''')
replace_once('''            or sign(net) != sign(exact_ratios[-1]-exact_ratios[0])):''',
'''            or sign(net) != sign(exact_ratios[-1]-exact_ratios[0])
            or any(sign(slope) != sign(change) for slope, change in zip(slopes, changes))):''')
replace_once('''    out["exact_decoded_ratio_ties_canonicalized"] = changed_ties''','''    out["exact_decoded_ratio_ties_canonicalized"] = changed_ties
    out["numerical_method"] = "EXACT_DECODED_RATIONAL_RATIOS_STABLE_LOG_NOT_PHYSICAL_PRECISION"''')
replace_once('''    if not math.isfinite(result):
        raise ValueError(name + ": finite real number required")
    if (lo is not None and result < lo) or (hi is not None and result > hi):''',
'''    if not math.isfinite(result):
        raise ValueError(name + ": finite real number required")
    # Match the qualified vector decoder: never silently round an integer
    # declaration or discard precision from a finite extended scalar.
    if isinstance(value, (int, np.integer)) and int(result) != int(value):
        raise ValueError(name + ": lossy integer conversion refused")
    if (isinstance(value, np.floating) and value.dtype.itemsize > 8
            and value.dtype.type(result) != value):
        raise ValueError(name + ": lossy extended precision refused")
    if (lo is not None and result < lo) or (hi is not None and result > hi):''')
replace_once('''    checks["exact_equal_ratios_zero_variation"] = tie["status"].startswith("AVAILABLE") and tie["absolute_variation"] == 0
    return {"tests": checks''',
'''    checks["exact_equal_ratios_zero_variation"] = tie["status"].startswith("AVAILABLE") and tie["absolute_variation"] == 0
    # S104 software-only: absolute logarithms can retain a sign while
    # severely distorting a small representable scale contrast.
    close = copy.deepcopy(definition)
    for i, p in enumerate(close["points"]):
        p.update(b=10**16 + 100*i, observed=10**16 + 100*i, reference=10**16)
    precise = run_def(close)
    wanted = math.log1p(100 / 10**16)
    checks["s104_stable_close_scale_ratio"] = (
        precise["status"].startswith("AVAILABLE")
        and math.isclose(precise["segments"][0]["delta_log_b"], wanted, rel_tol=1e-15)
        and math.isclose(precise["segments"][0]["delta_log_ratio"], wanted, rel_tol=1e-15))
    try:
        _v33_real(2**53+1, "expected_step")
        refused = False
    except ValueError:
        refused = True
    checks["s104_lossy_scalar_declaration_refused"] = refused
    # Decimal coordinates are exact; the rounded span is not an exact b.
    support = _h8_axis_support(["0.0", "0.1"], "time", "ordered", .1, 1e-6)
    report_rounded = copy.deepcopy(report)
    report_rounded["windows"][0]["support"]["duration_binary64_exact"] = support["duration_binary64_exact"]
    span["points"][0]["b"] = 63
    checks["s104_rounded_axis_span_refused"] = (
        support["status"] == "DECLARED_NUMERICAL_SUPPORT"
        and "micro:AXIS_SPAN_NOT_EXACT_BINARY64" in run_def(span, report_rounded)["reasons"])
    return {"tests": checks''')
# Add explicit capability qualification.
replace_once('''                "scope": "declared external Q/reference, nested common-end past windows, signed logarithmic segments",
                "no_automatic_dimension_or_reference": True,''',
'''                "scope": "declared external Q/reference, nested common-end past windows, signed logarithmic segments",
                "numerics": "stable logs of exact decoded ratios; rounded axis spans cannot witness exact equality",
                "no_automatic_dimension_or_reference": True,''')
# Reseal each section and complete file deterministically.
for match in list(re.finditer(r"(?m)^# === BEGIN TLOG ([^\n]+) ===\n",src)):
    label=match[1]
    body=src[match.end():src.index(f'# === END TLOG {label} ===\n',match.end())]
    digest=hashlib.sha256(body.encode()).hexdigest()
    old=re.search(r"(?m)^    '"+re.escape(label)+r"': '([0-9a-f]{64})',",src)
    assert old
    src=src[:old.start(1)]+digest+src[old.end(1):]
seal=re.search(r"(?m)^_TLOG_SOURCE_SEAL_SHA256 = '([0-9a-f]{64})'\n",src); assert seal
canonical=src[:seal.start(1)]+'0'*64+src[seal.end(1):]
src=src[:seal.start(1)]+hashlib.sha256(canonical.encode()).hexdigest()+src[seal.end(1):]
out=base/'TLog_V3_4_6_Universel_Candidate.py'
out.write_bytes(src.encode())
print(out, len(src.encode()),hashlib.sha256(src.encode()).hexdigest())
