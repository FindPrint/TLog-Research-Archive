#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TLog Blackbox V7.1.0-candidate — voie exploratoire autonome, S45.
Parent V7.0 S44 : 42f36bb75fa2ef17af4d9e4821538ceae53193699af184acdc8f1968e56ba13b.
S45 : rangs conservateurs aux quasi-égalités et quatre gardes des helpers directs.
Auteur de la théorie : TagPrint / Zackary Drasse-Ménard.
Sources de référence : Blackbox V6.1 (registre et estimateurs), R2 (contrat causal).
Le seuil 4 et la résultante TLog sont des hypothèses descriptives de théorie.
Nuls, qualité et p-values sont des diagnostics de tests définis, non des preuves
de chaos, de phase, d'universalité ou de causalité physique.
Les anciennes inférences non qualifiées n'ont pas été intégrées automatiquement.
Dépendances : Python 3.10+ et NumPy.
CLI : python fichier.py data.csv --control t --targets x,y --fast --json
      python fichier.py --selftest ; python fichier.py --demo --report rapport.html
"""
from __future__ import annotations
import argparse, csv, html as html_lib, json, math, os, pathlib, sys, time
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union
import numpy as np

VERSION = "7.1.0-candidate-s45"
SCHEMA = "tlog_blackbox_v7_qualified"
CRITICAL_DIM=4.0
CRIT_BAND_LOW=3.5
CRIT_BAND_HIGH=4.5
EPS=1e-12
# Tolérance de comparaison des scores standardisés NON négatifs.
# Ce n'est ni une tolérance d'unité physique ni un intervalle statistique.
RANK_TOL=1e-12
RANK_POLICY={"name":"CONSERVATIVE_RELATIVE_NEAR_TIES","tolerance":RANK_TOL,
             "scale":"max(1, observed_nonnegative_score)","resolution":"1/(B+1)",
             "comparison":"surrogate >= max(0, observed - tolerance*scale)",
             "scope":"raw, maxT and global; same statistic and same panel"}

ESTIMATOR_CLASSES_29: Dict[str, str] = {
    # C1 (7) — Géométrie de courbe & ordre séquentiel
    "Higuchi": "C1", "Katz": "C1", "Petrosian": "C1", "Sevcik": "C1",
    "BoxCounting": "C1", "DFA_Dim": "C1", "PermutationEntropy": "C1",
    # C2 (5) — Corrélation & topologie locale
    "CorrelationD2": "C2", "InformationD1": "C2", "TwoNN": "C2",
    "VisibilityGraph": "C2", "FisherInfo": "C2",
    # C3 (6) — Nuage de plongement & complexité algorithmique
    "LevinaBickel": "C3", "PCAIntrinsic95": "C3", "LocalPCA": "C3",
    "GraphDimension": "C3", "MFA_Dim": "C3", "LZ76_Witness": "C3",
    # C4 (11) — Classe Null / Contrepoids & témoins dynamiques
    "SpectralBeta": "C4", "SpectralR2": "C4", "SpectralDimension": "C4",
    "SpectralDimensionBruteInfo": "C4", "SpectralRegime": "C4",
    "Hurst": "C4", "HurstRS_Raw": "C4", "SampleEn": "C4",
    "MaxLyapunov": "C4", "MultifractalDeltaAlpha": "C4", "SingularityFmax": "C4",
}

def _safe_float(val: Any) -> Optional[float]:
    """Convertit un scalaire en float JSON-compatible (None si NaN/Inf)."""
    if val is None:
        return None
    try:
        f = float(val)
    except (TypeError, ValueError):
        return None
    return f if math.isfinite(f) else None

def _sanitize_for_json(obj: Any) -> Any:
    """Nettoie récursivement les structures NumPy / NaN / Inf pour JSON."""
    if obj is None or isinstance(obj, (bool, str, int)):
        return obj
    if isinstance(obj, float):
        return obj if math.isfinite(obj) else None
    if isinstance(obj, (np.integer,)):
        return int(obj)
    if isinstance(obj, (np.floating,)):
        f = float(obj)
        return f if math.isfinite(f) else None
    if isinstance(obj, (np.bool_,)):
        return bool(obj)
    if isinstance(obj, np.ndarray):
        return _sanitize_for_json(obj.tolist())
    if isinstance(obj, dict):
        return {str(k): _sanitize_for_json(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_sanitize_for_json(v) for v in obj]
    return str(obj)

def tlog_value(n: int, d: float) -> float:
    """Calcule T_log(n, d) = (d - 4) * log(n)."""
    if n < 2 or not np.isfinite(d):
        return float("nan")
    return float((float(d) - CRITICAL_DIM) * math.log(float(n)))

def _subsample_cloud(
    cloud: np.ndarray,
    max_points: int = 420,
) -> Tuple[np.ndarray, int]:
    n = cloud.shape[0]
    if n <= max_points:
        return cloud, 1
    stride = int(math.ceil(n / float(max_points)))
    return cloud[::stride], stride

def higuchi_fd(x: np.ndarray, k_max: Optional[int] = None) -> float:
    """Estimateur de dimension fractale de Higuchi (Classe 1, borné dans [1, 2])."""
    n = len(x)
    if n < 16 or float(np.std(x)) < EPS:
        return float("nan")
    if k_max is None:
        k_max = max(6, min(32, n // 8))
    k_max = min(k_max, n // 3)
    if k_max < 3:
        return float("nan")

    ks = np.arange(1, k_max + 1, dtype=np.int64)
    lk = np.empty(len(ks), dtype=np.float64)
    for idx, k in enumerate(ks):
        lm_sum = 0.0
        valid_m = 0
        for m in range(k):
            sub = x[m::k]
            if len(sub) < 2:
                continue
            norm = (n - 1.0) / (float(len(sub) - 1) * float(k))
            lm = float(np.sum(np.abs(np.diff(sub)))) * norm / float(k)
            if lm > 0.0:
                lm_sum += lm
                valid_m += 1
        lk[idx] = (lm_sum / valid_m) if valid_m > 0 else np.nan

    valid = np.isfinite(lk) & (lk > 0.0)
    if int(np.sum(valid)) < 3:
        return float("nan")
    log_inv_k = np.log(1.0 / ks[valid].astype(np.float64))
    log_lk = np.log(lk[valid])
    slope, _ = np.polyfit(log_inv_k, log_lk, 1)
    return float(np.clip(slope, 1.0, 2.0))

def _dfa_core(x: np.ndarray) -> Tuple[float, float]:
    """Detrended Fluctuation Analysis (ordre 1) -> (d_dfa ∈ [1, 2], alpha)."""
    n = len(x)
    if n < 32 or float(np.std(x)) < EPS:
        return float("nan"), float("nan")

    y = np.cumsum(x - np.mean(x))
    min_box = 4
    max_box = max(8, n // 4)
    if max_box <= min_box:
        return float("nan"), float("nan")

    raw_scales = np.unique(
        np.floor(np.logspace(math.log10(min_box), math.log10(max_box), 14)).astype(int)
    )
    scales = raw_scales[raw_scales >= min_box]
    if len(scales) < 4:
        return float("nan"), float("nan")

    flucts = []
    valid_scales = []
    for s in scales:
        n_seg = n // s
        if n_seg < 2:
            continue
        segs = y[: n_seg * s].reshape(n_seg, s)
        t = np.arange(s, dtype=np.float64)
        t_centered = t - 0.5 * (s - 1.0)
        denom = float(np.dot(t_centered, t_centered))
        if denom < EPS:
            continue
        seg_means = np.mean(segs, axis=1, keepdims=True)
        slopes = ((segs - seg_means) @ t_centered) / denom
        trends = seg_means + slopes[:, None] * t_centered[None, :]
        rms = float(np.sqrt(np.mean((segs - trends) ** 2)))
        if rms > EPS:
            valid_scales.append(float(s))
            flucts.append(rms)

    if len(valid_scales) < 4:
        return float("nan"), float("nan")

    alpha, _ = np.polyfit(np.log(valid_scales), np.log(flucts), 1)
    alpha = float(alpha)
    d_dfa = float(np.clip(2.0 - alpha, 1.0, 2.0)) if alpha <= 1.0 else float(np.clip(3.0 - alpha, 1.0, 2.0))
    return d_dfa, alpha

def estimate_delay_lag(x: np.ndarray, max_lag: Optional[int] = None) -> int:
    """Estime le délai de Takens τ via le premier passage sous 1/e de l'ACF."""
    n = len(x)
    if n < 16:
        return 1
    if max_lag is None:
        max_lag = max(2, min(n // 10, 24))
    y = x - np.mean(x)
    var = float(np.dot(y, y))
    if var < EPS:
        return 1
    n_fft = 1 << int(math.ceil(math.log2(2 * n)))
    f = np.fft.rfft(y, n=n_fft)
    acf = np.fft.irfft(f * np.conj(f), n=n_fft)[: max_lag + 1]
    acf /= var

    threshold = 1.0 / math.e
    for lag in range(1, max_lag + 1):
        if acf[lag] <= threshold:
            return lag
    for lag in range(2, max_lag):
        if acf[lag] < acf[lag - 1] and acf[lag] <= acf[lag + 1]:
            return lag
    return max(1, min(3, max_lag))

def information_dimension_d1(cloud: np.ndarray, theiler: int = 0) -> float:
    """Dimension d'information généralisée D1."""
    D = _pairwise_distances_with_theiler(cloud, theiler=theiler)
    n = D.shape[0]
    if n < 16:
        return float("nan")

    finite_d = D[np.isfinite(D) & (D > EPS)]
    if finite_d.size < 32:
        return float("nan")

    q_low, q_high = np.quantile(finite_d, [0.05, 0.45])
    if not np.isfinite(q_low) or not np.isfinite(q_high) or q_high <= q_low * 1.05:
        return float("nan")

    radii = np.geomspace(q_low, q_high, 10)
    log_r = []
    mean_log_p = []
    valid_counts_per_row = np.sum(np.isfinite(D), axis=1).astype(np.float64)
    valid_rows = valid_counts_per_row > 0
    if int(np.sum(valid_rows)) < 10:
        return float("nan")

    D_valid = D[valid_rows]
    denom_rows = valid_counts_per_row[valid_rows]
    for r in radii:
        counts = np.sum(D_valid <= r, axis=1).astype(np.float64)
        probs = counts / denom_rows
        pos = probs > 0.0
        if int(np.sum(pos)) >= max(6, int(0.5 * len(probs))):
            log_r.append(math.log(float(r)))
            mean_log_p.append(float(np.mean(np.log(probs[pos]))))

    if len(log_r) < 4:
        return float("nan")
    slope, _ = np.polyfit(log_r, mean_log_p, 1)
    return float(np.clip(slope, 0.1, float(cloud.shape[1]) * 1.5 + 2.0))

def pca_intrinsic_dimension(cloud: np.ndarray, variance_threshold: float = 0.95) -> Tuple[float, float]:
    """Dimension intrinsèque PCA (95 %) et Participation Ratio."""
    if cloud.ndim != 2 or cloud.shape[0] < 8 or cloud.shape[1] < 1:
        return float("nan"), float("nan")
    std = np.std(cloud, axis=0)
    valid = std > EPS
    if not np.any(valid):
        return float("nan"), float("nan")
    Z = (cloud[:, valid] - np.mean(cloud[:, valid], axis=0)) / std[valid]
    if Z.shape[1] == 1:
        return 1.0, 1.0

    _, s, _ = np.linalg.svd(Z, full_matrices=False)
    eig = s * s
    total = float(np.sum(eig))
    if total <= EPS:
        return float("nan"), float("nan")
    ratios = eig / total
    cum = np.cumsum(ratios)
    idx = int(np.searchsorted(cum, variance_threshold))
    if idx == 0:
        d95 = float(variance_threshold / max(ratios[0], EPS))
    elif idx >= len(cum):
        d95 = float(len(cum))
    else:
        prev = float(cum[idx - 1])
        step = float(ratios[idx])
        frac = (variance_threshold - prev) / max(step, EPS)
        d95 = float(idx) + float(np.clip(frac, 0.0, 1.0))

    pr = float((total * total) / max(float(np.sum(eig * eig)), EPS))
    return float(d95), pr

def spectral_beta_null(x: np.ndarray) -> Dict[str, Any]:
    """Pente spectrale β avec contrôle non-bloquant de loi de puissance (R² >= 0.50, β ∈ [1, 3])."""
    n = len(x)
    if n < 32 or float(np.std(x)) < EPS:
        return {"beta": None, "r2": None, "d_null": None, "spectral_entropy": None, "status": "INSUFFICIENT_DATA"}

    win = np.hanning(n)
    xw = (x - np.mean(x)) * win
    psd = np.abs(np.fft.rfft(xw)) ** 2
    freqs = np.fft.rfftfreq(n, d=1.0)
    mask = (freqs > 0.0) & (psd > EPS)
    freqs_v = freqs[mask]
    psd_v = psd[mask]
    if len(freqs_v) < 8:
        return {"beta": None, "r2": None, "d_null": None, "spectral_entropy": None, "status": "INSUFFICIENT_SPECTRUM"}

    p_norm = psd_v / float(np.sum(psd_v))
    spec_ent = float(-np.sum(p_norm * np.log(p_norm + EPS)) / math.log(len(p_norm)))

    lo = max(1, int(0.05 * len(freqs_v)))
    hi = max(lo + 5, int(0.85 * len(freqs_v)))
    lf = np.log(freqs_v[lo:hi])
    lp = np.log(psd_v[lo:hi])

    slope, intercept = np.polyfit(lf, lp, 1)
    pred = slope * lf + intercept
    ss_res = float(np.sum((lp - pred) ** 2))
    ss_tot = float(np.sum((lp - np.mean(lp)) ** 2))
    r2 = 1.0 - (ss_res / ss_tot) if ss_tot > EPS else 0.0
    beta = float(-slope)

    if r2 >= 0.50 and 1.0 <= beta <= 3.0:
        d_null = float(np.clip((5.0 - beta) / 2.0, 1.0, 2.0))
        status = "APPLICABLE"
    else:
        d_null = None
        status = "NON_APPLICABLE_NON_POWERLAW"

    return {"beta": beta, "r2": r2, "d_null": d_null, "spectral_entropy": spec_ent, "status": status}

def sample_entropy(x: np.ndarray, m: int = 2, r_factor: float = 0.2, max_n: int = 320) -> float:
    """Sample Entropy vectorisée (distance de Chebyshev)."""
    n = len(x)
    if n < 24:
        return float("nan")
    std = float(np.std(x))
    if std < EPS:
        return 0.0

    y = x[:: int(math.ceil(n / float(max_n)))] if n > max_n else x
    ny = len(y)
    if ny < m + 4:
        return float("nan")

    r = r_factor * float(np.std(y))
    if r <= EPS:
        return 0.0

    def _count_matches(dim: int) -> int:
        k = ny - dim
        if k < 2:
            return 0
        idx = np.arange(k)[:, None] + np.arange(dim)[None, :]
        templates = y[idx]
        diff = np.abs(templates[:, None, :] - templates[None, :, :])
        dist = np.max(diff, axis=2)
        return int(np.sum(np.triu(dist <= r, k=1)))

    b_count = _count_matches(m)
    a_count = _count_matches(m + 1)
    if b_count == 0:
        return float("nan")
    if a_count == 0:
        return float(-math.log(0.5 / float(b_count)))
    return float(-math.log(float(a_count) / float(b_count)))

def iaaft_surrogate(
    x: np.ndarray,
    rng: np.random.Generator,
    max_iter: int = 25,
) -> np.ndarray:
    """Iterative Amplitude Adjusted Fourier Transform (Schreiber & Schmitz, 1996)."""
    n = len(x)
    sorted_x = np.sort(x)
    target_amp = np.abs(np.fft.rfft(x))
    surr = rng.permutation(x)

    for _ in range(max_iter):
        fft_s = np.fft.rfft(surr)
        phases = np.angle(fft_s)
        spec_matched = np.fft.irfft(target_amp * np.exp(1j * phases), n=n)
        ranks = np.argsort(np.argsort(spec_matched))
        new_surr = sorted_x[ranks]
        if np.allclose(new_surr, surr, rtol=1e-5, atol=1e-8):
            surr = new_surr
            break
        surr = new_surr
    return surr

def _katz_fd(x: np.ndarray) -> float:
    n = len(x)
    if n < 10:
        return float("nan")
    z = _zscore_1d(x)
    L = float(np.sum(np.hypot(1.0, np.diff(z))))
    d = float(np.max(np.hypot(np.arange(1, n, dtype=np.float64), z[1:] - z[0])))
    a = L / (n - 1)
    if L <= EPS or d <= EPS or a <= EPS:
        return float("nan")
    denom = math.log10(d / a)
    if abs(denom) < 1e-12:
        return float("nan")
    return float(math.log10(n - 1) / (math.log10(n - 1) + math.log10(d / L)))

def _petrosian_fd(x: np.ndarray) -> float:
    n = len(x)
    if n < 10:
        return float("nan")
    dx = np.diff(x)
    sgn = np.sign(dx)
    sgn = sgn[sgn != 0]
    if len(sgn) < 2:
        return 1.0
    n_delta = int(np.sum(sgn[1:] != sgn[:-1]))
    denom = math.log10(n) + math.log10(n / (n + 0.4 * n_delta))
    return float(math.log10(n) / denom) if abs(denom) > 1e-12 else float("nan")

def _sevcik_fd(x: np.ndarray, *, _standardized: bool = False) -> float:
    # L'API directe qualifie et standardise; la batterie transmet son z historique.
    if not _standardized:
        x = _zscore_1d(x)
        if not np.isfinite(x).all(): return float("nan")
    n = len(x)
    if n < 10:
        return float("nan")
    xmin, xmax = float(np.min(x)), float(np.max(x))
    if xmax - xmin <= 1e-12:
        return 1.0
    yn = (x - xmin) / (xmax - xmin)
    dx = 1.0 / (n - 1)
    L = float(np.sum(np.hypot(dx, np.diff(yn))))
    if L <= EPS:
        return float("nan")
    return float(1.0 + math.log(L) / math.log(2.0 * (n - 1)))

def _box_counting_fd(x: np.ndarray, *, _standardized: bool = False) -> float:
    # L'API directe qualifie et standardise; la batterie transmet son z historique.
    if not _standardized:
        x = _zscore_1d(x)
        if not np.isfinite(x).all(): return float("nan")
    n = len(x)
    if n < 20:
        return float("nan")
    xmin, xmax = float(np.min(x)), float(np.max(x))
    if xmax - xmin <= 1e-12:
        return 1.0
    yn = (x - xmin) / (xmax - xmin)
    tn = np.linspace(0.0, 1.0, n)
    grids = np.unique(np.geomspace(4, max(8, min(64, n // 4)), 8).astype(int))
    lx, ly = [], []
    for g in grids:
        ix = np.clip((tn * g).astype(int), 0, g - 1)
        iy = np.clip((yn * g).astype(int), 0, g - 1)
        cnt = len(set(zip(ix.tolist(), iy.tolist())))
        if cnt > 0:
            lx.append(math.log(g))
            ly.append(math.log(cnt))
    if len(lx) < 3:
        return float("nan")
    return float(np.polyfit(lx, ly, 1)[0])

def _permutation_entropy(x: np.ndarray, order: int = 3, delay: int = 1) -> float:
    n = len(x)
    if n < order * delay + 5:
        return float("nan")
    counts: Dict[Tuple[int, ...], int] = {}
    m_tot = n - (order - 1) * delay
    for i in range(m_tot):
        pat = tuple(np.argsort([x[i + j * delay] for j in range(order)]).tolist())
        counts[pat] = counts.get(pat, 0) + 1
    p = np.array(list(counts.values()), dtype=np.float64) / m_tot
    h = -float(np.sum(p * np.log(p + 1e-15)))
    return float(np.clip(h / math.log(math.factorial(order)), 0.0, 1.0))

def _correlation_d2_fast(cloud: np.ndarray, theiler: int = 2) -> float:
    n = len(cloud)
    if n < 24:
        return float("nan")
    sub, _ = _subsample_cloud(cloud, max_points=min(220, n))
    D = _pairwise_distances_with_theiler(sub, theiler=theiler)
    vals = D[np.isfinite(D) & (D > 1e-10)]
    if len(vals) < 100:
        return float("nan")
    q_lo, q_hi = float(np.quantile(vals, 0.04)), float(np.quantile(vals, 0.35))
    if q_hi <= q_lo * 1.15:
        return float("nan")
    rs = np.geomspace(q_lo, q_hi, 12)
    cs = [float(np.mean(vals <= r)) for r in rs]
    mask = np.array(cs) > 1e-4
    if np.sum(mask) < 4:
        return float("nan")
    return float(np.polyfit(np.log(rs[mask]), np.log(np.array(cs)[mask]), 1)[0])

def _visibility_graph_dim(x: np.ndarray) -> float:
    n = len(x)
    if n < 20:
        return float("nan")
    if n > 180:
        idx = np.linspace(0, n - 1, 180).astype(int)
        v = x[idx]
    else:
        v = x
    m = len(v)
    deg = np.zeros(m, dtype=int)
    for i in range(m - 1):
        max_slope = -1e30
        for j in range(i + 1, m):
            sl = (v[j] - v[i]) / (j - i)
            if sl > max_slope:
                max_slope = sl
                deg[i] += 1
                deg[j] += 1
    pos = deg[deg > 0]
    u = np.unique(pos)
    if len(u) < 3:
        return float("nan")
    ccdf = np.array([float(np.mean(pos >= k)) for k in u])
    slope = -float(np.polyfit(np.log(u.astype(np.float64)), np.log(ccdf + 1e-12), 1)[0])
    return float(np.clip(slope, 0.5, 10.0))

def _fisher_info(x: np.ndarray) -> float:
    if len(x) < 20:
        return float("nan")
    z = _zscore_1d(x)
    hist, _ = np.histogram(z, bins=16)
    s = float(np.sum(hist))
    if s <= 0:
        return float("nan")
    p = hist.astype(np.float64) / s
    return float(4.0 * np.sum(np.diff(np.sqrt(p)) ** 2))

def _local_pca_dim(cloud: np.ndarray, k: int = 20) -> float:
    n = len(cloud)
    if n < max(35, k + 2):
        return float("nan")
    centers = np.linspace(0, n - 1, min(24, n)).astype(int)
    dims = []
    for c_idx in centers:
        dists = np.linalg.norm(cloud - cloud[c_idx], axis=1)
        nb = np.argsort(dists)[:min(k, n)]
        loc = cloud[nb] - np.mean(cloud[nb], axis=0)
        sv = np.linalg.svd(loc, compute_uv=False)
        en = sv * sv
        tot = float(np.sum(en))
        if tot > 1e-12:
            cum = np.cumsum(en) / tot
            dims.append(float(int(np.searchsorted(cum, 0.95)) + 1))
    return float(np.median(dims)) if dims else float("nan")

def _graph_cluster_dim(cloud: np.ndarray) -> float:
    n = len(cloud)
    if n < 30:
        return float("nan")
    sub, _ = _subsample_cloud(cloud, max_points=min(140, n))
    m = len(sub)
    diff = sub[:, None, :] - sub[None, :, :]
    D = np.linalg.norm(diff, axis=2)
    np.fill_diagonal(D, np.inf)
    k_nb = min(8, m - 1)
    rad = 1.6 * float(np.median(np.partition(D, k_nb, axis=1)[:, :k_nb]))
    if not np.isfinite(rad) or rad <= 1e-12:
        return float("nan")
    adj = [np.where(D[i] <= rad)[0].tolist() for i in range(m)]
    sources = np.linspace(0, m - 1, min(8, m)).astype(int)
    slopes = []
    for src_node in sources:
        visited = {int(src_node)}
        frontier = {int(src_node)}
        hs, sizes = [], []
        for h in range(1, 6):
            nxt = set()
            for u in frontier:
                for nb in adj[u]:
                    if nb not in visited:
                        nxt.add(nb)
            visited |= nxt
            frontier = nxt
            if len(visited) > 1:
                hs.append(math.log(h))
                sizes.append(math.log(len(visited)))
            if not frontier:
                break
        if len(hs) >= 3:
            slopes.append(float(np.polyfit(hs, sizes, 1)[0]))
    return float(np.median(slopes)) if slopes else float("nan")

def _mfa_dim(cloud: np.ndarray) -> float:
    n = len(cloud)
    if n < 45:
        return float("nan")
    zc = cloud - np.mean(cloud, axis=0)
    u, _, _ = np.linalg.svd(zc, full_matrices=False)
    pc1 = u[:, 0]
    qs = np.quantile(pc1, [0.0, 1.0 / 3.0, 2.0 / 3.0, 1.0])
    dims = []
    for g in range(3):
        if g < 2:
            mask = (pc1 >= qs[g]) & (pc1 < qs[g + 1])
        else:
            mask = (pc1 >= qs[g]) & (pc1 <= qs[g + 1])
        if int(np.sum(mask)) >= 10:
            sub = cloud[mask] - np.mean(cloud[mask], axis=0)
            sv = np.linalg.svd(sub, compute_uv=False)
            en = sv * sv
            tot = float(np.sum(en))
            if tot > 1e-12:
                dims.append(float(int(np.searchsorted(np.cumsum(en) / tot, 0.95)) + 1))
    return float(np.median(dims)) if dims else float("nan")

def _lz76_complexity(x: np.ndarray) -> float:
    n = len(x)
    if n < 16:
        return float("nan")
    med = float(np.median(x))
    s = "".join("1" if v >= med else "0" for v in x)
    i, k, l, c = 0, 1, 1, 1
    k_max = 1
    while True:
        if i + k >= n or l + k >= n:
            c += 1
            break
        if s[i + k] == s[l + k]:
            k += 1
            if l + k >= n:
                c += 1
                break
        else:
            if k > k_max:
                k_max = k
            i += 1
            if i == l:
                c += 1
                l += k_max
                if l + 1 >= n:
                    break
                i, k, k_max = 0, 1, 1
            else:
                k = 1
    return float(c * math.log2(n) / n)

def _hurst_rs_raw(x: np.ndarray, *, _standardized: bool = False) -> float:
    # L'API directe qualifie et standardise; la batterie transmet son z historique.
    if not _standardized:
        x = _zscore_1d(x)
        if not np.isfinite(x).all(): return float("nan")
    n = len(x)
    if n < 40:
        return float("nan")
    ws = np.unique(np.geomspace(8, max(16, n // 2), 9).astype(int))
    lw, lrs = [], []
    for w in ws:
        n_seg = n // w
        if n_seg < 2:
            continue
        vals = []
        for s in range(n_seg):
            seg = x[s * w:(s + 1) * w]
            sd = float(np.std(seg))
            if sd > 1e-12:
                cum = np.cumsum(seg - float(np.mean(seg)))
                vals.append((float(np.max(cum)) - float(np.min(cum))) / sd)
        if vals:
            lw.append(math.log(w))
            lrs.append(math.log(float(np.mean(vals))))
    if len(lw) < 3:
        return float("nan")
    return float(np.polyfit(lw, lrs, 1)[0])

def _max_lyapunov_rosenstein(x: np.ndarray, m: int = 5, tau: Optional[int] = None) -> float:
    n = len(x)
    if n < 70:
        return float("nan")
    z = _zscore_1d(x)
    t_lag = tau if tau is not None else max(1, min(estimate_delay_lag(z, max_lag=12), 10))
    emb, _, _ = takens_embed(z, m=m, tau=t_lag)
    v = len(emb)
    theiler = max(1, int(round(t_lag * m * 0.618)))
    limit = min(v - 12, 240)
    if limit <= theiler + 10:
        return float("nan")
    sub = emb[:limit]
    diff = sub[:, None, :] - sub[None, :, :]
    D = np.linalg.norm(diff, axis=2)
    idx_arr = np.arange(limit)
    D[np.abs(idx_arr[:, None] - idx_arr[None, :]) <= theiler] = np.inf
    nn = np.argmin(D, axis=1)
    nn_d = D[idx_arr, nn]
    valid = np.isfinite(nn_d) & (nn_d > 1e-10)
    if int(np.sum(valid)) < 15:
        return float("nan")
    src_i = idx_arr[valid]
    nbr_i = nn[valid]
    max_step = min(12, v - 1 - int(max(np.max(src_i), np.max(nbr_i))))
    if max_step < 4:
        return float("nan")
    steps, ldivs = [], []
    for k in range(1, max_step + 1):
        dk = np.linalg.norm(emb[src_i + k] - emb[nbr_i + k], axis=1)
        pos = dk[dk > 1e-10]
        if len(pos) >= 10:
            steps.append(float(k))
            ldivs.append(float(np.mean(np.log(pos))))
    if len(steps) < 4:
        return float("nan")
    return float(np.polyfit(steps, ldivs, 1)[0])

def _multifractal_mdfa(x: np.ndarray, *, _standardized: bool = False) -> Tuple[float, float]:
    # L'API directe qualifie et standardise; la batterie transmet son z historique.
    if not _standardized:
        x = _zscore_1d(x)
        if not np.isfinite(x).all(): return float("nan"), float("nan")
    n = len(x)
    if n < 64:
        return float("nan"), float("nan")
    y = np.cumsum(x - float(np.mean(x)))
    ws = np.unique(np.geomspace(8, max(16, n // 4), 8).astype(int))
    qs = [-3.0, -2.0, -1.0, 1.0, 2.0, 3.0]
    hq_list, q_ok = [], []
    for q in qs:
        lw, lfq = [], []
        for w in ws:
            ns = n // w
            if ns < 2:
                continue
            t_loc = np.arange(w, dtype=np.float64)
            vars_s = []
            for s in range(ns):
                seg = y[s * w:(s + 1) * w]
                coef = np.polyfit(t_loc, seg, 1)
                v_err = float(np.mean((seg - (coef[0] * t_loc + coef[1])) ** 2))
                if v_err > 1e-12:
                    vars_s.append(v_err)
            if len(vars_s) >= 2:
                arr = np.array(vars_s, dtype=np.float64)
                fq = float(np.mean(arr ** (q / 2.0)) ** (1.0 / q))
                if np.isfinite(fq) and fq > 1e-12:
                    lw.append(math.log(w))
                    lfq.append(math.log(fq))
        if len(lw) >= 3:
            hq_list.append(float(np.polyfit(lw, lfq, 1)[0]))
            q_ok.append(q)
    if len(q_ok) < 4:
        return float("nan"), float("nan")
    q_arr = np.array(q_ok, dtype=np.float64)
    hq_arr = np.array(hq_list, dtype=np.float64)
    tau_q = q_arr * hq_arr - 1.0
    alpha = np.gradient(tau_q, q_arr)
    f_alpha = q_arr * alpha - tau_q
    delta_alpha = float(max(0.0, float(np.max(alpha) - np.min(alpha))))
    f_max = float(np.max(f_alpha))
    return delta_alpha, f_max

def _generate_henon(n: int = 400, a: float = 1.4, b: float = 0.3) -> np.ndarray:
    x, y = 0.1, 0.1
    out = np.empty(n + 200, dtype=np.float64)
    for i in range(n + 200):
        x_next = 1.0 - a * x * x + y
        y_next = b * x
        x, y = x_next, y_next
        out[i] = x
    return out[200:]

def _generate_lorenz(n: int = 450, dt: float = 0.025) -> np.ndarray:
    """Attracteur chaotique continu de Lorenz (RK4, renvoie la matrice (n, 3))."""
    sigma, rho, beta = 10.0, 28.0, 8.0 / 3.0
    state = np.array([1.0, 1.0, 1.0], dtype=np.float64)
    burn = 600
    out = np.empty((n + burn, 3), dtype=np.float64)

    def deriv(s: np.ndarray) -> np.ndarray:
        return np.array([sigma * (s[1] - s[0]), s[0] * (rho - s[2]) - s[1], s[0] * s[1] - beta * s[2]])

    for i in range(n + burn):
        k1 = deriv(state)
        k2 = deriv(state + 0.5 * dt * k1)
        k3 = deriv(state + 0.5 * dt * k2)
        k4 = deriv(state + dt * k3)
        state = state + (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
        out[i] = state
    return out[burn:]

def _generate_ar1(n: int = 360, phi: float = 0.88, seed: int = 99) -> np.ndarray:
    rng = np.random.default_rng(seed)
    eps = rng.normal(0.0, 1.0, size=n + 100)
    x = np.zeros(n + 100, dtype=np.float64)
    for i in range(1, n + 100):
        x[i] = phi * x[i - 1] + eps[i]
    return x[100:]


# === V7: explicit observation and numerical contracts ===
def _input(x, min_len=1):
    a=np.asarray(x,dtype=float)
    if a.ndim!=1: return a,"INVALID_SHAPE"
    if len(a)<min_len: return a,"INSUFFICIENT_LENGTH"
    if not np.isfinite(a).all(): return a,"GAP_OR_NONFINITE"
    lo,hi=float(a.min()),float(a.max())
    if lo<0<hi and hi>np.finfo(float).max+lo: return a,"NONREPRESENTABLE_SPAN"
    scale=max(abs(lo),abs(hi))
    if scale==0 or (hi/scale-lo/scale)<=64*np.finfo(float).eps: return a,"UNRESOLVED_VARIATION"
    return a,"OK"

def _zscore_1d(x):
    a,status=_input(x)
    if status!="OK": return np.full(a.shape,np.nan)
    b=a/np.max(np.abs(a)); b-=np.mean(b)
    return b/np.std(b)

def dfa_hurst_and_dimension(x):
    z=_zscore_1d(x)
    if not np.isfinite(z).all(): return np.nan,np.nan
    _,alpha=_dfa_core(z)
    # Invalid scaling exponent does not yield a clipped apparent dimension.
    h=alpha if 0<alpha<1 else alpha-1 if 1<alpha<2 else np.nan
    return 2-h,alpha

def takens_embed(x,m=8,tau=None):
    z=_zscore_1d(x); n=len(z)
    t=estimate_delay_lag(z) if tau is None and np.isfinite(z).all() else int(tau or 1)
    m=int(m)
    if m<2 or t<1: raise ValueError("m>=2, tau>=1 requis")
    while m>2 and n-(m-1)*t<28:
        if t>1: t=max(1,t//2)
        else: m-=1
    pts=n-(m-1)*t
    if pts<12 or not np.isfinite(z).all(): return np.empty((0,m)),m,t
    return z[np.arange(pts)[:,None]+np.arange(m)[None,:]*t],m,t

def _pairwise_distances_with_theiler(cloud,theiler=0,max_points=420):
    a=np.asarray(cloud,dtype=float)
    if a.ndim!=2 or len(a)<6 or not np.isfinite(a).all(): return np.empty((0,0))
    sub,stride=_subsample_cloud(a,max_points)
    cols=[_zscore_1d(sub[:,i]) for i in range(sub.shape[1])]
    cols=[v for v in cols if np.isfinite(v).all()]
    if not cols:return np.empty((0,0))
    d=np.zeros((len(sub),len(sub)))
    for col in cols:d+=(col[:,None]-col[None,:])**2
    d=np.sqrt(d)
    k=np.arange(len(sub))
    d[np.abs(k[:,None]-k[None,:])*stride<=theiler]=np.inf
    return d

def twonn_dimension(cloud,theiler=2):
    D=_pairwise_distances_with_theiler(cloud,theiler)
    if len(D)<8:return np.nan
    r=np.sort(D,axis=1)[:,:2]
    ok=np.isfinite(r).all(axis=1)&(r[:,0]>0)&(r[:,1]>r[:,0])
    v=np.log(r[ok,1])-np.log(r[ok,0])
    if len(v)<max(8,math.ceil(len(D)/2)) or np.median(v)*np.asarray(cloud).shape[1]<0.05:return np.nan
    v=np.sort(v); rank=(np.arange(len(v))+0.5)/len(v)
    keep=(rank>=.1)&(rank<=.9)
    y=-np.log1p(-rank[keep]); x=v[keep]
    return float(x@y/(x@x)) if np.dot(x,x)>0 else np.nan

def levina_bickel_mle(cloud,k=10,theiler=2):
    D=_pairwise_distances_with_theiler(cloud,theiler)
    if k<3 or len(D)<=k:return np.nan
    d=np.sort(D,axis=1)[:,:k]
    ok=np.isfinite(d).all(axis=1)&(d[:,0]>0)
    d=d[ok]
    logs=np.log(d[:,-1,None])-np.log(d[:,:-1])
    sums=np.sum(logs,axis=1)
    # Reject zero information and near-equidistant neighborhoods, no synthetic floor.
    sums=sums[sums>64*np.finfo(float).eps*k]
    if len(sums)<max(8,math.ceil(len(D)/2)):return np.nan
    return float((k-1)/np.mean(sums))

def compute_29_estimators(x,m_embed=6,tau_override=None):
    a,status=_input(x,40)
    if status!="OK":return {k:None for k in ESTIMATOR_CLASSES_29}
    z=_zscore_1d(a)
    tau=int(tau_override) if tau_override is not None else max(1,min(estimate_delay_lag(z,12),10))
    c2,_,t2=takens_embed(z,max(2,min(m_embed,6)),tau)
    c3,_,t3=takens_embed(z,max(2,min(m_embed,8)),tau)
    th=max(1,min(6,t2)); th3=max(1,min(6,t3))
    d,alpha=dfa_hurst_and_dimension(z)
    beta=spectral_beta_null(z); b=beta.get("beta"); r=beta.get("r2")
    brute=(5-b)/2 if b is not None and np.isfinite(b) else np.nan
    qualified=b is not None and r is not None and 1<=b<=3 and r>=.5
    da,fmax=_multifractal_mdfa(z, _standardized=True)
    vals=[higuchi_fd(z),_katz_fd(z),_petrosian_fd(z),_sevcik_fd(z, _standardized=True),_box_counting_fd(z, _standardized=True),d,_permutation_entropy(z),
          _correlation_d2_fast(c2,theiler=th),information_dimension_d1(c2,theiler=th),twonn_dimension(c2,th),
          _visibility_graph_dim(z),_fisher_info(z),
          levina_bickel_mle(c3,k=min(10,max(4,len(c3)//10)),theiler=th3),pca_intrinsic_dimension(c3)[0],_local_pca_dim(c3),_graph_cluster_dim(c2),_mfa_dim(c2),_lz76_complexity(z),
          b,r,brute if qualified else np.nan,brute,"powerlaw_fbm" if qualified else "nonqualified_spectrum",2-d,_hurst_rs_raw(z, _standardized=True),sample_entropy(z,max_n=min(320,len(z))),_max_lyapunov_rosenstein(z,m=min(5,c3.shape[1]),tau=t3),da,fmax]
    assert len(vals)==len(ESTIMATOR_CLASSES_29)==29
    return {k:v if isinstance(v,str) else _safe_float(v) for k,v in zip(ESTIMATOR_CLASSES_29,vals)}

DIM_FIELDS={"Higuchi","Katz","Petrosian","Sevcik","BoxCounting","DFA_Dim","CorrelationD2","InformationD1","TwoNN","VisibilityGraph","LevinaBickel","PCAIntrinsic95","LocalPCA","GraphDimension","MFA_Dim","SpectralDimension"}
DEPENDENCIES={"Hurst":"2-DFA_Dim (scaling convention only)","SpectralDimensionBruteInfo":"(5-SpectralBeta)/2","SpectralDimension":"SpectralDimensionBruteInfo iff qualified spectral fit","SpectralRegime":"SpectralBeta and SpectralR2","SingularityFmax":"shared multifractal fit with MultifractalDeltaAlpha"}

def compute_29_typed(x,m_embed=6,tau_override=None):
    a,status=_input(x,40); values=compute_29_estimators(a,m_embed,tau_override)
    support={"n_brut":int(len(a)),"m_requested":int(m_embed),"tau_requested":tau_override}
    if status=="OK":
        z=_zscore_1d(a); t=int(tau_override) if tau_override is not None else min(10,estimate_delay_lag(z,12))
        for cls,m in (("C2",min(6,m_embed)),("C3",min(8,m_embed))):
            c,me,te=takens_embed(z,max(2,m),t)
            support[cls]={"m":me,"tau":te,"n_vectors":len(c),"theiler":max(1,min(6,te))}
        support["dfa_alpha"]=dfa_hurst_and_dimension(z)[1]
    fields={k:{"value":v,"class":ESTIMATOR_CLASSES_29[k],"quantity":"dimension-proxy" if k in DIM_FIELDS else "witness",
                "status":"ESTIMATE_NOT_VALIDATED" if v is not None else status if status!="OK" else "NON_ESTIMABLE",
                "dependency":DEPENDENCIES.get(k)} for k,v in values.items()}
    return _sanitize_for_json({"status":status,"support":support,"fields":fields})

def _pregate_null_regime(x):
    z=_zscore_1d(x); n=len(z)
    if not np.isfinite(z).all():return {"gate":"UNQUALIFIED","n_eff":None,"tau_int":None}
    rho=float(np.dot(z[:-1],z[1:])/np.dot(z,z))
    acf=np.correlate(z,z,"full")[n-1:]/np.dot(z,z)
    cut=np.where(acf[1:]<=0)[0]
    k=min(n//4, int(cut[0]) if len(cut) else n//4)
    ti=max(1.,float(1+2*np.sum(acf[1:1+k])))
    p=np.abs(np.fft.rfft(z))**2; p[0]=0
    frac=float(np.sum(np.sort(p)[-3:])/p.sum())
    gate="PERIODIC_CANDIDATE" if frac>.92 else "INTEGRATED_CANDIDATE" if rho>.97 else "AR_CANDIDATE" if abs(rho)>.4 else "GENERIC"
    return {"gate":gate,"n_eff":float(n/ti),"tau_int":ti,"rho1":rho,"dominant_fraction":frac,"interpretation":"descriptive model selection, never stability"}

def _adaptive_null_surrogate(x,gate,rng,max_iter=25):
    g=gate["gate"]
    if g=="PERIODIC_CANDIDATE":return np.roll(x,int(rng.integers(0,len(x))))
    if g=="INTEGRATED_CANDIDATE":
        d=iaaft_surrogate(np.diff(x),rng,max_iter); return np.r_[x[0],x[0]+np.cumsum(d)]
    if g=="AR_CANDIDATE":
        rho=gate["rho1"]
        if abs(rho)>=1:return np.full(len(x),np.nan)
        e=x[1:]-rho*x[:-1]; a=np.empty(len(x)); a[0]=x[int(rng.integers(len(x)))]
        for i in range(1,len(x)):a[i]=rho*a[i-1]+e[int(rng.integers(len(e)))]
        return a
    return iaaft_surrogate(x,rng,max_iter)

def _shape4(x,m=5,tau=None):
    z=_zscore_1d(x)
    if not np.isfinite(z).all():return {k:np.nan for k in ("Higuchi","TwoNN","LevinaBickel","SampleEn")}
    c,_,t=takens_embed(z,m,tau)
    return {"Higuchi":higuchi_fd(z),"TwoNN":twonn_dimension(c,max(1,t)),"LevinaBickel":levina_bickel_mle(c,k=min(8,max(4,len(c)//10)),theiler=max(1,t)),"SampleEn":sample_entropy(z,max_n=min(200,len(z)))}

def detection_scores(x):
    z=_zscore_1d(x); n=len(z)
    names=("level","variance","dynamic","anchor_shear")
    if not np.isfinite(z).all() or n<96:return {k:np.nan for k in names}
    cuts=range(max(48,n//4),min(n-47,3*n//4+1),max(1,n//16))
    records=[]
    for c in cuts:
        a,b=z[:c],z[c:]
        r=lambda q:float(np.dot(q[:-1]-q.mean(),q[1:]-q.mean())/np.sum((q-q.mean())**2)) if np.std(q)>0 else np.nan
        if min(np.std(a),np.std(b))<=64*np.finfo(float).eps: v=np.nan
        else:v=abs(math.log(np.std(a)/np.std(b)))
        a4,b4=_shape4(a),_shape4(b)
        shear=abs((a4["LevinaBickel"]-a4["Higuchi"])-(b4["LevinaBickel"]-b4["Higuchi"]))
        records.append([abs(a.mean()-b.mean()),v,abs(r(a)-r(b)),shear])
    mat=np.array(records)
    return {k:float(np.max(mat[:,i])) if np.isfinite(mat[:,i]).all() else np.nan for i,k in enumerate(names)}

# === V7: joint calibration; all tested dimensions share a draw ===
def _feature_row(x,m):
    raw=compute_29_estimators(x,m); row={"field:"+k:float(v) if isinstance(v,(float,int)) else np.nan for k,v in raw.items() if k!="SpectralRegime"}
    for w in sorted(set([max(48,len(x)//5),max(80,len(x)//2),len(x)])):
        for k,v in _shape4(x[-w:]).items():row[f"card:{w}:{k}"]=v
    row.update({"scan:"+k:v for k,v in detection_scores(x).items()})
    return row

def _rank(scores,target=None):
    """Rang conservateur sur les scores adimensionnels, sans extrapolation.
    
    target omis : score observé scores[0]. Pour maxT local, scores est la
    distribution des maxima et target est le score observé de la statistique.
    L'observé compte toujours une fois. Egalité exacte ou numérique incluse.
    Le seuil monotone assure p_maxT >= p_raw pour le même panel.
    """
    a=np.asarray(scores,dtype=float)
    if a.ndim!=1 or len(a)==0 or not np.isfinite(a).all() or np.any(a<0):
        raise ValueError("scores non négatifs, finis, vecteur non vide requis")
    t=float(a[0]) if target is None else float(target)
    if not np.isfinite(t) or t<0:
        raise ValueError("score observé non négatif fini requis")
    threshold=max(0.,t-RANK_TOL*max(1.,t))
    return float((1+np.count_nonzero(a[1:]>=threshold))/len(a))

def _fit_joint(rows):
    names=list(rows[0]); mat=np.array([[r[k] for k in names] for r in rows])
    valid=np.isfinite(mat).all(axis=0)
    # Scale invariant, no floor. Exclude exactly constant statistics.
    for j in np.flatnonzero(valid):
        if np.max(mat[:,j])==np.min(mat[:,j]):valid[j]=False
    zz={}; centers={}
    for j in np.flatnonzero(valid):
        col=mat[:,j]; scale=np.max(np.abs(col)); v=col/scale
        sd=np.std(v)
        if sd<=64*np.finfo(float).eps:continue
        c=np.median(v); zz[names[j]]=(v-c)/sd
        centers[names[j]]=float(c*scale)
    independent_fields=[k for k in zz if k.startswith("field:") and k[6:] not in DEPENDENCIES]
    stats=dict(zz)
    for j,k in enumerate(independent_fields):
        for h in independent_fields[j+1:]:stats[f"pair:{k[6:]}:{h[6:]}"]=zz[k]-zz[h]
    cls={}
    for c in ("C1","C2","C3","C4"):
        keys=[k for k in independent_fields if ESTIMATOR_CLASSES_29[k[6:]]==c]
        if keys:cls[c]=np.mean([zz[k] for k in keys],axis=0)
    for j,c in enumerate(cls):
        for h in list(cls)[j+1:]:stats[f"class:{c}:{h}"]=cls[c]-cls[h]
    scores={k:abs(v-np.median(v)) for k,v in stats.items() if np.ptp(v)>64*np.finfo(float).eps}
    if not scores:return {},None,centers
    maximum=np.max(list(scores.values()),axis=0)
    out={}
    for k,s in scores.items():
        out[k]={"p_raw":_rank(s),"p_maxT":_rank(maximum,target=s[0]),
                "signed_z":float(stats[k][0]),"null_reference_symmetric":centers.get(k)}
    return out,_rank(maximum),centers

def _joint(x,n_null,m_embed,alpha,seed):
    a,status=_input(x,96)
    if status!="OK":return {"status":status,"models":{},"fields":{},"pairs":[],"classes":[],"cells":[]}
    if n_null<0 or not 0<alpha<1:raise ValueError("n_null>=0, 0<alpha<1")
    z=_zscore_1d(a); gate=_pregate_null_regime(z); rng=np.random.default_rng(seed)
    observed=_feature_row(z,m_embed); models={}
    for model in ("permutation","iaaft","adaptive"):
        rows=[observed]; errors=[]
        amp=abs(np.fft.rfft(z))
        for _ in range(n_null):
            if model=="permutation":s=rng.permutation(z)
            elif model=="iaaft":
                s=iaaft_surrogate(z,rng,40); errors.append(float(np.linalg.norm(abs(np.fft.rfft(s))-amp)/np.linalg.norm(amp)))
            else:s=_adaptive_null_surrogate(z,gate,rng)
            rows.append(_feature_row(s,m_embed))
        if n_null==0:res,p={},None
        else:res,p,_=_fit_joint(rows)
        status="NO_NULL_DRAWS" if n_null==0 else "UNQUALIFIED_SPECTRAL_NULL" if errors and max(errors)>.25 else "INSUFFICIENT_P_RESOLUTION" if 1/(n_null+1)>alpha else "NO_ESTIMABLE_STATISTIC" if p is None else "QUALIFIED_CONDITIONAL"
        models[model]={"status":status,"p_global":p,"n_null":n_null,"p_min":1/(n_null+1),"spectral_error_max":max(errors) if errors else None,"tests":res}
    def combine(key):
        tests={model:m["tests"].get(key) for model,m in models.items()}
        ok=all(models[m]["status"]=="QUALIFIED_CONDITIONAL" and t is not None for m,t in tests.items())
        p=max(t["p_maxT"] for t in tests.values()) if ok else None
        return {"p_robust_maxT":p,"reject":bool(p is not None and p<=alpha),"models":tests,
                "status":"CONDITIONAL_REJECTION" if p is not None and p<=alpha else "CONDITIONAL_NONREJECTION" if ok else "UNQUALIFIED"}
    keys=set(observed)
    for m in models.values():keys.update(m["tests"])
    fields={k[6:]:{"value":observed[k],**combine(k)} for k in observed if k.startswith("field:")}
    fields["SpectralRegime"]={"value":compute_29_estimators(z,m_embed)["SpectralRegime"],"status":"CATEGORICAL_DESCRIPTIVE"}
    pairs=[]; classes=[]
    # All numerical orientations remain visible, including unqualified/derived pairs.
    fn=[k for k in ESTIMATOR_CLASSES_29 if k!="SpectralRegime"]
    for j,i in enumerate(fn):
        for h in fn[j+1:]:
            keys.add(f"pair:{i}:{h}")
    for k in sorted(keys):
        if k.startswith(("pair:","class:")):
            _,i,j=k.split(":"); v=combine(k)
            pairs_or_cls=classes if k.startswith("class:") else pairs
            pairs_or_cls.append({"control":i,"target":j,"test_key":k,"raw_difference_descriptive_only":None if k.startswith("class:") or not np.isfinite(observed.get("field:"+i,np.nan)) or not np.isfinite(observed.get("field:"+j,np.nan)) else observed["field:"+i]-observed["field:"+j],**v})
            inverse={**v,"models":{m:None if t is None else {**t,"signed_z":-t["signed_z"]} for m,t in v["models"].items()}}
            pairs_or_cls.append({"control":j,"target":i,"test_key":k,"inverse":True,"raw_difference_descriptive_only":None if pairs_or_cls[-1]["raw_difference_descriptive_only"] is None else -pairs_or_cls[-1]["raw_difference_descriptive_only"],**inverse})
    cells=[]
    for k,v in observed.items():
        if not k.startswith("card:"):continue
        _,w,e=k.split(":"); w=int(w); ne=_pregate_null_regime(z[-w:])["n_eff"]
        c={"w":w,"n_brut":w,"n_eff":ne,"n_embedding_vectors":len(takens_embed(z[-w:],5)[0]),"weight":None,
           "estimator":e,"d_obs":v,"dc_theory":4. if e in DIM_FIELDS else None}
        c["tlog_hyp_d4_n_eff"]=(v-4)*math.log(ne) if e in DIM_FIELDS and ne and np.isfinite(v) else None
        cells.append({**c,**combine(k)})
    model_p=[m["p_global"] for m in models.values()]
    ok=all(m["status"]=="QUALIFIED_CONDITIONAL" for m in models.values())
    p=max(model_p) if ok else None
    scans={k[5:]:{"score":observed[k],**combine(k)} for k in observed if k.startswith("scan:")}
    # Compact model summaries; rows and scores available via individual records.
    for m in models.values():m["n_statistics"]=len(m.pop("tests"))
    return _sanitize_for_json({"status":"CONDITIONAL_REJECTION" if p is not None and p<=alpha else "CONDITIONAL_NONREJECTION" if ok else "UNQUALIFIED_NULL_FAMILY",
        "p_global_robust":p,"n_null":n_null,"models":models,"fields":fields,"pairs":pairs,"classes":classes,"cells":cells,
        "scans":scans,
        "pregate":gate,"rank_policy":dict(RANK_POLICY),"disclaimer":"approximate nulls; conditional result, not physical phase or stability"})

def calibrated_29_matrix(x,n_surrogates=20,m_embed=6,alpha=.05,seed=0):
    return _joint(x,n_surrogates,m_embed,alpha,seed)

def map_tdcnw_card(x,n_null=20,alpha=.05,seed=0):
    v=_joint(x,n_null,6,alpha,seed)
    return {"status":v["status"],"cells":v["cells"],"models":v["models"],"n_cells_tested":len(v["cells"]),"p_global_robust":v.get("p_global_robust")}

def diagnose_mtw_sensitivity(x,seed=0,m_grid=(3,6,8,12),tau_grid=(1,2,4),**kwargs):
    a,st=_input(x,96)
    if st!="OK":return {"status":st,"cells":[]}
    cells=[]
    for w in sorted(set([max(48,len(a)//5),max(80,len(a)//2),len(a)])):
        for m in m_grid:
            for t in tau_grid:
                _,m_eff,t_eff=takens_embed(a[-w:],m,t)
                for k,v in _shape4(a[-w:],m,t).items():
                    cells.append({"w":w,"n":w,"m_requested":m,"m_effective":m_eff,"tau_requested":t,"tau_effective":t_eff,"estimator":k,"value":v,"qualification":"DESCRIPTIVE_ONLY"})
    return _sanitize_for_json({"status":"DESCRIPTIVE_INSTRUMENT_SENSITIVITY","cells":cells})

def compute_holographic_state(x,cloud=None):
    v=compute_29_estimators(x); d=[v.get(k) for k in ("Higuchi","TwoNN","LevinaBickel")]
    return {"state":"DESCRIPTIVE_ONLY","anchors":{"d_sat":d[0],"d_crit":d[1],"d_div":d[2]},
            "tlog_historical":[(a-4)*math.log(len(x)) if a is not None else None for a in d],"qualification":"NO_PHYSICAL_REGIME_ASSIGNED"}

# === strictly chronological exploratory scores ===
def causal_early_warning(x,control=None,cloud=None,window=None,step=None,z_thresh=3.,baseline_windows=8):
    x=np.asarray(x,dtype=float); w=64 if window is None else int(window); st=8 if step is None else int(step)
    if x.ndim!=1 or w<32 or st<1 or baseline_windows<4:raise ValueError("invalid causal configuration")
    ctrl=np.arange(len(x)) if control is None else np.asarray(control,dtype=float)
    if ctrl.shape!=x.shape:return {"status":"INVALID_CONTROL","trajectory":[]}
    if cloud is not None:
        cloud=np.asarray(cloud,dtype=float)
        if cloud.ndim!=2 or len(cloud)!=len(x):return {"status":"INVALID_CLOUD","trajectory":[]}
    invalid=np.flatnonzero(~np.isfinite(x)|~np.isfinite(ctrl)|np.r_[False, np.diff(ctrl)<=0])
    if cloud is not None:invalid=np.union1d(invalid,np.flatnonzero(~np.isfinite(cloud).all(axis=1)))
    stop=int(invalid[0]) if len(invalid) else len(x)
    ends=list(range(w,stop+1,st)); traj=[]
    ret={"status":"INSUFFICIENT_LENGTH","verdict":"NO_QUALIFIED_ALERT","trajectory":traj,"t_surface_alert":None,"t_holographic_alert":None,"valid_prefix":stop,"window":w,"step":st}
    if len(ends)<baseline_windows:return ret
    reference,quality=_input(x[:w],32)
    if quality!="OK":ret["status"]="UNQUALIFIED_INITIAL_REFERENCE";return ret
    scale=np.max(np.abs(reference)); base=reference/scale; center=base.mean(); s=base.std()
    for end in ends:
        seg=x[end-w:end]; z=_zscore_1d(seg)
        if np.isfinite(z).all():
            sat=higuchi_fd(z)
            c,_,tau=takens_embed(z,4,min(4,estimate_delay_lag(z,6))) if cloud is None else (cloud[end-w:end],cloud.shape[1],1)
            div=levina_bickel_mle(c,k=min(8,max(3,len(c)//10)),theiler=max(2,tau*2))
        else:sat=div=np.nan
        with np.errstate(over="ignore",invalid="ignore"):
            v=(seg/scale-center)/s
            mean,std=(float(np.mean(v)),float(np.std(v))) if np.isfinite(v).all() else (np.nan,np.nan)
        traj.append({"end_index":end-1,"control":ctrl[end-1],"mean":mean,"std":std,"d_sat":sat,"d_div":div,"shear":div-sat})
    def rz(key):
        a=np.array([r[key] for r in traj]); b=a[:baseline_windows]
        if not np.isfinite(b).all():return np.full(len(a),np.nan)
        med=np.median(b); sd=max(np.median(abs(b-med))*1.4826,np.std(b)*.75)
        return abs(a-med)/sd if sd>64*np.finfo(float).eps else np.full(len(a),np.nan)
    surf=np.fmax(rz("mean"),rz("std")); deep=np.fmax(rz("shear"),rz("d_div"))
    for i,r in enumerate(traj):
        r["z_surface"]=surf[i] if i>=baseline_windows else None
        r["z_holographic"]=deep[i] if i>=baseline_windows else None
    for key,score in (("surface",surf),("holographic",deep)):
        for i in range(baseline_windows,len(ends)-1):
            if score[i]>z_thresh and score[i+1]>z_thresh:
                ret[f"t_{key}_onset"]=ends[i]-1;ret[f"t_{key}_alert"]=ends[i+1]-1
                break
    ret["status"]="DESCRIPTIVE_PREFIX_SCORES_TRUNCATED" if stop<len(x) else "DESCRIPTIVE_PREFIX_SCORES"
    ret["verdict"]="EXPLORATORY_ALERT_NOT_CALIBRATED" if ret["t_surface_alert"] is not None or ret["t_holographic_alert"] is not None else "NO_EXPLORATORY_ALERT_NOT_STABILITY"
    if ret["t_surface_alert"] is not None and ret["t_holographic_alert"] is not None:ret["lead_steps"]=ret["t_surface_alert"]-ret["t_holographic_alert"]
    return _sanitize_for_json(ret)

def analyze(data,control=None,col_names=None,fast=False,seed=0,sep_threshold=2.,null_alpha=.05,n_null=None):
    a=np.asarray(data,dtype=float)
    if a.ndim==1:a=a[:,None]
    if a.ndim!=2 or a.shape[1]==0:raise ValueError("data must have shape (n,) or (n,channels)")
    if control is not None and np.asarray(control).shape!=(len(a),):raise ValueError("control length mismatch")
    names=[str(v) for v in col_names] if col_names is not None else [f"series_{i}" for i in range(a.shape[1])]
    if len(names)!=a.shape[1] or len(set(names))!=len(names):raise ValueError("invalid names")
    B=int(n_null) if n_null is not None else 5 if fast else 39
    channels={}
    for i,name in enumerate(names):
        x=a[:,i]; typed=compute_29_typed(x); mat=_joint(x,B,6,null_alpha,seed+i)
        p=mat.get("p_global_robust"); p_adj=min(1.,p*a.shape[1]) if p is not None else None
        channels[name]={"typed":typed,"calibrated_29_matrix":mat,"diagnose_mtw_sensitivity":diagnose_mtw_sensitivity(x),"map_tdcnw_card":{"cells":mat["cells"],"status":mat["status"],"models":mat["models"]},
            "holographic_state":compute_holographic_state(x),"causal_early_warning":causal_early_warning(x,control=control),"p_channels_bonferroni":p_adj,
            "conditional_rejection_global":bool(p_adj is not None and p_adj<=null_alpha)}
    for channel in channels.values():
        mat=channel["calibrated_29_matrix"]
        for records in (list(mat["fields"].values()),mat["pairs"],mat["classes"],mat["cells"],list(mat.get("scans",{}).values())):
            for record in records:
                p=record.get("p_robust_maxT")
                record["p_global_channels_bonferroni"]=min(1.,p*a.shape[1]) if p is not None else None
                record["reject_global_channels"]=bool(p is not None and p*a.shape[1]<=null_alpha)
    first=channels[names[0]]
    return {"schema":SCHEMA,"version":VERSION,"status":"EXPLORATORY_ONLY","channels":channels,**first,
       "verdict":{"holographic_state":"DESCRIPTIVE_ONLY","transition_verdict":"NO_PHYSICAL_REGIME_ASSIGNED","summary_fr":"Non-rejet et absence de qualification ne signifient pas stabilité."},
       "inactive_historical_engines":["openworld_novelty","cross_system_contagion","ghost_predictability","variable_attribution","multiscale_pyramid","map_universality","information_chaos_decomposition"],
       "limitations":"No cross-channel causal inference; nulls conditional/approximate; historical engines retained only in archived sources."}

def load_csv_file(path,control=None,targets=None):
    with open(path,newline="",encoding="utf-8-sig") as f:r=list(csv.reader(f))
    if not r or len(set(r[0]))!=len(r[0]):raise ValueError("invalid header")
    header=r[0]; indices=[header.index(k) for k in targets] if targets else [i for i,n in enumerate(header) if n!=control]
    if not indices or control in [header[i] for i in indices]:raise ValueError("invalid target/control")
    def cell(row,i):
        if i>=len(row) or not row[i].strip():return np.nan
        try:return float(row[i])
        except ValueError:raise ValueError("non-numeric cell")
    a=np.array([[cell(row,i) for i in indices] for row in r[1:]])
    c=None if control is None else np.array([cell(row,header.index(control)) for row in r[1:]])
    return a,c,[header[i] for i in indices]

def run_selftest(verbose=True):
    rng=np.random.default_rng(43); x=rng.normal(size=256)
    checks={"registry":len(compute_29_estimators(x))==29,"gap":all(v is None for v in compute_29_estimators(np.r_[x,np.nan]).values()),
       "constant":all(v is None for v in compute_29_estimators(np.ones(128)).values()),"resolution":not np.isfinite(twonn_dimension(np.arange(128.)[:,None],theiler=0)),
       "units":np.allclose(_zscore_1d(x),_zscore_1d(x*1e-9)),"dfa_order":np.isclose(compute_29_estimators(x)["DFA_Dim"],dfa_hurst_and_dimension(x)[0])}
    a=causal_early_warning(x); b=causal_early_warning(np.r_[x,rng.normal(size=128)])
    checks["prefix"]=a["trajectory"]==b["trajectory"][:len(a["trajectory"])]
    m=calibrated_29_matrix(x,n_surrogates=2)
    checks["p_resolution"]=all(v["status"]=="INSUFFICIENT_P_RESOLUTION" for v in m["models"].values())
    checks["matrix"]=len(m["fields"])==29 and len(m["cells"])>0
    for k,v in checks.items():
        if verbose:print(f"{k}: {'PASS' if v else 'FAIL'}")
    return all(checks.values())

def main(argv=None):
    p=argparse.ArgumentParser(description="TLog Blackbox 7.1.0 candidate S45")
    p.add_argument("input",nargs="?");p.add_argument("--control");p.add_argument("--targets")
    p.add_argument("--fast",action="store_true");p.add_argument("--json",action="store_true");p.add_argument("--n-null",type=int)
    p.add_argument("--seed",type=int,default=0);p.add_argument("--report");p.add_argument("--demo",action="store_true");p.add_argument("--selftest",action="store_true")
    p.add_argument("--compare",nargs="+");p.add_argument("--clusters",type=int,default=3);p.add_argument("--version",action="version",version=VERSION)
    q=p.parse_args(argv)
    if q.compare:p.error("--compare historique non porté: distances/clusters d’universalité non validés; utiliser les sources archivées")
    if q.selftest:return 0 if run_selftest() else 1
    if q.demo:a=_generate_henon(256);c=None;names=["henon_demo"]
    elif q.input:a,c,names=load_csv_file(q.input,q.control,q.targets.split(",") if q.targets else None)
    else:p.error("input or --demo required")
    res=_sanitize_for_json(analyze(a,c,names,fast=q.fast,n_null=q.n_null,seed=q.seed))
    payload=json.dumps(res,ensure_ascii=False,allow_nan=False,indent=2)
    if q.report:pathlib.Path(q.report).write_text("<html><meta charset='utf-8'><title>TLog V7.1</title><pre>"+html_lib.escape(payload)+"</pre></html>",encoding="utf-8")
    print(payload if q.json else json.dumps({"version":VERSION,"status":res["status"],"verdict":res["verdict"]},ensure_ascii=False))
    return 0

if __name__=="__main__":sys.exit(main())
