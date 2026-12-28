# === BEGIN TLOG 20 S80_NUAGE_NON_ORDONNE ===
# Opt-in technical geometry; no campaign fit, regime, or physical verdict.
S80_CLOUD_MAX_POINTS = 2048


def _s80_received_float64(cloud):
    """Refuse demonstrably lossy conversion of provided real coordinates.

    Binary64-valued inputs are not claims about unobserved precision. CSV
    ingestion already supplies parsed binary64 values; the source decimal
    precision is not reconstructed.
    """
    raw = np.asarray(cloud)
    if raw.dtype.kind not in "iuf" or raw.ndim != 2 or raw.shape[1] == 0:
        raise ValueError("Rectangular real numeric 2-D cloud required")
    with np.errstate(over="ignore", invalid="ignore", under="ignore"):
        a = raw.astype(np.float64, copy=True)
    if raw.dtype.kind in "iu":
        # Python integer comparison is exact even at int64/uint64 endpoints,
        # whereas casting rounded binary64 back to integer can overflow.
        far = raw > 2**53
        if raw.dtype.kind == "i":
            far |= raw < -(2**53)
        if any(int(v) != int(w) for v, w in zip(raw[far], a[far])):
            raise ValueError("Lossy integer to float64 coordinate conversion refused")
    elif raw.dtype.itemsize > np.dtype(np.float64).itemsize:
        finite = np.isfinite(raw)
        if not np.array_equal(raw[finite], a[finite].astype(raw.dtype)):
            raise ValueError("Lossy extended precision to float64 coordinate conversion refused")
    if not isinstance(cloud, np.ndarray):
        # A mixed Python sequence may have been upcast by np.asarray itself.
        # Check exact integers/extended scalars before this coercion as well.
        objs = np.asarray(cloud, dtype=object)
        for v, w in zip(objs.ravel(), a.ravel()):
            if isinstance(v, (bool, np.bool_)):
                raise ValueError("Boolean coordinate refused")
            if isinstance(v, (int, np.integer)) and int(v) != int(w):
                raise ValueError("Lossy sequence integer to float64 conversion refused")
            if isinstance(v, np.floating) and v.dtype.itemsize > 8 and np.isfinite(v):
                if v != v.dtype.type(w):
                    raise ValueError("Lossy sequence extended precision conversion refused")
    return a


def s80_f3_cloud_detail(cloud, *, order, max_points=420, seed=0, k=10, theiler=0):
    """Qualified direct geometry of an explicitly *unordered* received cloud.

    A canonical lexicographic multiset of finite float64 rows (signed zeros
    normalized, multiplicities preserved) precedes PCG64 sampling without
    replacement. Coordinates, not original row numbers, determine the selected
    multiset. Column order/units, density, sample budget and seed remain part of
    the measurement. No IID assumption, time exclusion, physical size or
    calibrated dimension/regime is inferred. Legacy chronological F3 is unchanged.
    """
    if order != "unordered":
        raise ValueError("Explicit unordered declaration required; use historical temporal F3 for time series")
    s55_int(theiler, "theiler", 0, 0)
    budget = s55_int(max_points, "max_points", 6, S80_CLOUD_MAX_POINTS)
    seed = s55_int(seed, "seed", 0, 2**63 - 1)
    k = s55_int(k, "k", 3, S80_CLOUD_MAX_POINTS)
    a = _s80_received_float64(cloud)
    n, ambient = map(int, a.shape)
    result = {
        "status": "NON_ESTIMABLE_INPUT",
        "order": "unordered",
        "order_declared_by_caller": True,
        "n_nominal": n,
        "n_retained": 0,
        "n_effective": None,
        "n_effective_reason": "NOT_ESTABLISHED",
        "physical_size": None,
        "max_points": budget,
        "sampling_seed": seed,
        "sampling_policy": "CANONICAL_MULTISET_PCG64_WITHOUT_REPLACEMENT",
        "stride_raw_slots": None,
        "theiler": 0,
        "ambient_input_dimension": ambient,
        "metric": "COLUMN_STANDARDIZED_ON_RETAINED_ACTIVE_COLUMNS",
        "duplicate_rows_preserved": True,
        "columns": [],
        "selected_multiset_sha256": None,
        "TwoNN": {"value": None, "status": "NON_ESTIMABLE_INPUT"},
        "LevinaBickel": {"value": None, "status": "NON_ESTIMABLE_INPUT"},
        "physical_qualification": "NOT_ESTABLISHED",
        "model_validation": "NOT_ESTABLISHED",
        "calibration": "NONE",
        "received_coordinate_dtype": "float64",
        "source_decimal_precision": "NOT_ESTABLISHED",
        "exchangeability": "NOT_ASSERTED",
    }

    def refuse(status):
        result["status"] = status
        for name in ("TwoNN", "LevinaBickel"):
            result[name]["status"] = status
        return result

    if n < 6:
        return refuse("NON_ESTIMABLE_INSUFFICIENT_ROWS")
    if not np.isfinite(a).all():
        return refuse("NON_ESTIMABLE_NONFINITE_OR_GAP")
    a[a == 0.0] = 0.0
    canonical = a[np.lexsort(a[:, ::-1].T)]
    if n > budget:
        rng = np.random.Generator(np.random.PCG64(seed))
        idx = np.sort(rng.choice(n, size=budget, replace=False))
        sub = canonical[idx]
        result["subsampled"] = True
    else:
        sub = canonical
        result["subsampled"] = False
    result["n_retained"] = len(sub)
    result["selected_multiset_sha256"] = hashlib.sha256(
        np.ascontiguousarray(sub, dtype="<f8").tobytes(order="C")
    ).hexdigest()
    result["selected_multiset_shape"] = [len(sub), ambient]
    result["retained_duplicate_rows"] = int(len(sub) - len(np.unique(sub, axis=0)))
    active = []
    issues = []
    for j in range(ambient):
        col, chosen = canonical[:, j], sub[:, j]
        if np.all(col == col[0]):
            st = "EXACT_CONSTANT_COLUMN_EXCLUDED"
        elif f3_input(col)[1] != "OK":
            st = "NON_ESTIMABLE_FULL_COLUMN_" + f3_input(col)[1]
            issues.append(st)
        elif np.all(chosen == chosen[0]):
            st = "NON_ESTIMABLE_SUBSAMPLE_LOST_VARIATION"
            issues.append(st)
        elif f3_input(chosen)[1] != "OK":
            st = "NON_ESTIMABLE_RETAINED_COLUMN_" + f3_input(chosen)[1]
            issues.append(st)
        else:
            st = "AVAILABLE_DESCRIPTIVE"
            active.append(j)
        result["columns"].append({"index": j, "status": st})
    result["active_columns"] = active
    result["metric_dimension"] = len(active)
    if issues:
        return refuse("NON_ESTIMABLE_COLUMN_SUPPORT")
    if not active:
        return refuse("NON_ESTIMABLE_CONSTANT_CLOUD")
    # Legacy engine receives the canonical retained cloud; cap exactly matches
    # its rows so no second stride decimation occurs. No temporal exclusion.
    u = sub[:, active]
    with np.errstate(all="ignore"):
        t = _finite(f3_twonn_dimension(u, theiler=0, max_points=len(u)))
        lb = s47_f3_levina_bickel_detail(
            u, k=k, theiler=0, max_points=len(u)
        )
    # Do not expose a nonfinite or nonpositive dimension as available.
    t = t if t is not None and t > 0 else None
    result["TwoNN"] = {
        "value": t,
        "status": "AVAILABLE_DESCRIPTIVE" if t is not None else "NON_ESTIMABLE_SUPPORT",
    }
    result["LevinaBickel"] = lb
    count = int(t is not None) + int(lb["value"] is not None)
    result["status"] = (
        "AVAILABLE_DESCRIPTIVE" if count == 2
        else "PARTIAL_DESCRIPTIVE" if count else "NON_ESTIMABLE_SUPPORT"
    )
    return result


def s80_f3_cloud_cli(argv):
    p = argparse.ArgumentParser(
        description=f"TLog {VERSION}: direct unordered geometry, descriptive only",
        allow_abbrev=False,
    )
    p.add_argument("--input", required=True, help="CSV or numeric NPY")
    p.add_argument("--columns", required=True, type=s46_name_list,
                   help="Explicit numeric coordinate names (NPY: x1,x2,...)")
    p.add_argument("--order", required=True, choices=("unordered",))
    p.add_argument("--max-points", type=int, default=420)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--k", type=int, default=10)
    p.add_argument("--theiler", type=int, default=0)
    p.add_argument("--output")
    q = p.parse_args(argv)
    try:
        s46_protect_paths(p, [q.input], [q.output])
        if pathlib.Path(q.input).suffix.lower() == ".npy":
            # Inspect original NPY dtype before the ordinary float64 loader.
            data = np.load(q.input, allow_pickle=False)
            if data.ndim == 1:
                data = data[:, None]
            if data.ndim != 2 or not data.shape[0] or not data.shape[1]:
                raise ValueError("A nonempty vector or 2D cloud is required")
            labels = ["x%d" % (j + 1) for j in range(data.shape[1])]
            if any(c not in labels for c in q.columns):
                raise ValueError("Invalid selected NPY columns")
            names = list(q.columns)
            data = data[:, [labels.index(c) for c in names]]
            ingestion = {
                "source_format": "npy",
                "rows": int(len(data)),
                "source_coordinate_dtype": str(data.dtype),
                "conversion_policy": "LOSSY_RECEIVED_NUMERIC_CONVERSION_REFUSED",
            }
        else:
            data, names, _, _, _, ingestion = s46_input_table(q.input, columns=q.columns)
            ingestion["conversion_policy"] = "CSV_PARSED_BINARY64_SOURCE_DECIMAL_PRECISION_NOT_ESTABLISHED"
        out = s80_f3_cloud_detail(
            data, order=q.order, max_points=q.max_points,
            seed=q.seed, k=q.k, theiler=q.theiler
        )
        out["selected_columns"] = names
        out["ingestion"] = ingestion
        s46_write_json(out, q.output, q.input)
        return 0
    except (ValueError, TypeError, RuntimeError, OSError, OverflowError) as exc:
        p.error(str(exc))


def s80_unordered_geometry_selftest():
    """Software contracts only; no evidence of estimator accuracy."""
    rng = np.random.default_rng(80803)
    checks = {}
    def estimate(a, **kw):
        return s80_f3_cloud_detail(a, order="unordered", **kw)

    x = rng.normal(size=(768, 4))
    for n in (419, 420, 421, 422, 768):
        a = x[:n]
        r = estimate(a)
        checks[f"permutation_{n}"] = (
            r == estimate(a[::-1]) == estimate(a[rng.permutation(n)])
            and r["n_nominal"] == n and r["n_retained"] == min(n, 420)
            and r["stride_raw_slots"] is None
            and r["physical_qualification"] == "NOT_ESTABLISHED"
        )
    d = np.vstack([x[:768], x[:20]])
    a = estimate(d, max_points=1000)
    checks["duplicates_preserved"] = (
        a == estimate(d[::-1], max_points=1000)
        and a["retained_duplicate_rows"] == 20
    )
    checks["constant_refused"] = estimate(np.ones((768, 3)))["status"] == "NON_ESTIMABLE_CONSTANT_CLOUD"
    checks["gap_not_compacted"] = estimate(np.r_[x[:-1], [[np.nan] * 4]])["status"] == "NON_ESTIMABLE_NONFINITE_OR_GAP"
    try:
        estimate(np.array([[2**53 + 1, j] for j in range(8)], dtype=np.int64))
    except ValueError:
        checks["lossy_int_refused"] = True
    else:
        checks["lossy_int_refused"] = False
    for label, kw in (
        ("temporal_refused", {"order": "ordered_time"}),
        ("theiler_refused", {"order": "unordered", "theiler": 2}),
    ):
        try:
            s80_f3_cloud_detail(x, **kw)
        except ValueError:
            checks[label] = True
        else:
            checks[label] = False
    z = rng.normal(size=64)
    try:
        f3_compute_holographic_state(z, cloud=x)
    except ValueError:
        checks["holographic_cloud_not_ignored"] = True
    else:
        checks["holographic_cloud_not_ignored"] = False
    checks["holographic_legacy_x"] = f3_compute_holographic_state(z)["qualification"] == "NO_PHYSICAL_REGIME_ASSIGNED"
    return {"tests": checks, "passed": sum(checks.values()), "total": len(checks),
            "all_passed": all(checks.values()), "scope": "software_contracts_only"}


V30_ROUTES["--s80-f3-cloud"] = s80_f3_cloud_cli
V30_EXTENSION_SELFTESTS["S80_unordered_geometry"] = s80_unordered_geometry_selftest
# === END TLOG 20 S80_NUAGE_NON_ORDONNE ===
