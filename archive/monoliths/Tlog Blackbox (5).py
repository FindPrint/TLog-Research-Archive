#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tlog_blackbox.py — Moteur Autonome TLog (Voie 2 Holographique + Extraction Hors du Chaos)
========================================================================================

Auteur de la théorie TLog : TagPrint / Zackary Drasse-Ménard
Version                   : 6.0.0-calibrated-matrix
Schéma de sortie          : tlog_blackbox_v2
Dépendances               : Bibliothèque standard Python + NumPy uniquement.

Rôle dans l'architecture à deux monolithes
------------------------------------------
- Monolithe 1 (`TLog_V2_5_4_Pipeline_Universel.py`) : laboratoire complet, scellé
  et exhaustif (incluant la compatibilité v6.2 / section 07B).
- Monolithe 2 (`tlog_blackbox.py`, ce fichier) : moteur autonome rapide, fidèle
  aux axiomes de `TLog.txt`, conçu pour *sortir l'information du chaos et de la
  complexité* sans jamais moyenner les ancres dimensionnelles.

Axiomes TLog respectés strictement
----------------------------------
1. Loi fondamentale : T_log(n, d) = (d - 4) * log(n)
   - Saturation  : d < 4  (T_log < 0)
   - Criticité   : d ≈ 4  (T_log ≈ 0)
   - Divergence  : d > 4  (T_log > 0)
2. Non-convergence comme signal : les trois ancres (Saturation, Criticité,
   Divergence) ne sont JAMAIS moyennées. Leur écart spectral Δ = d_div - d_sat
   et leur résultante vectorielle portent l'information.
3. Contrepoids nul (Classe 4) : pente spectrale β (avec contrôle d'applicabilité
   non bloquant R² / β ∈ [1, 3]) et substituts IAAFT / permutation.
4. Hygiène de continuité : aucun compactage silencieux des NaN/Inf ; la continuité
   est mesurée explicitement avant extraction.

Quatre piliers d'extraction hors du chaos
-----------------------------------------
1. Tomographie d'échelle : balayage multi-échelles de log(n) pour identifier
   l'échelle optimale n* où la structure émerge du bruit.
2. Décomposition Information / Chaos : contraste entre signal réel, substituts
   spectraux IAAFT (corrélations linéaires) et permutations (bruit pur) pour
   quantifier la part d'information non-linéaire cachée dans le chaos.
3. Cisaillement inter-ancres & transition sur axe de contrôle :
   - suivi du déphasage entre d_div(t) et d_sat(t) (alerte pré-rupture) ;
   - scan vectorisé de rupture de niveau (nul lisse sans faux positif sur
     tendance monotone) ET détecteur de rupture dynamique silencieuse (à
     moyenne et variance constantes : volatilité locale & rugosité fractale)
     avec correction FDR Benjamini-Hochberg.
4. Attribution par variable : ablation rapide sur matrice multivariée pour
   classer chaque flux en Porteuse d'information, Moteur de divergence ou
   Socle saturé.

Sortie visuelle autonome (optionnelle)
--------------------------------------
`--report rapport.html` génère une page HTML/SVG autonome (zéro dépendance
externe) synthétisant les ancres, la tomographie, la décomposition
Information/Chaos, le cisaillement Δ(t) et l'attribution des variables.

Utilisation CLI
---------------
    python3 tlog_blackbox.py data.csv
    python3 tlog_blackbox.py data.csv --control time --targets x,y,z --report rapport.html
    python3 tlog_blackbox.py data.csv --fast --json
    python3 tlog_blackbox.py --selftest
    python3 tlog_blackbox.py --demo --report demo_henon.html
"""

from __future__ import annotations

import argparse
import csv
import html as html_lib
import json
import math
import os
import sys
import time
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

import numpy as np


# =============================================================================
# 0. CONSTANTES, MÉTADONNÉES ET FORMULE FONDAMENTALE TLOG
# =============================================================================

VERSION = "6.0.0-calibrated-matrix"
SCHEMA = "tlog_blackbox_v6"
CRITICAL_DIM = 4.0
CRIT_BAND_LOW = 3.5
CRIT_BAND_HIGH = 4.5
EPS = 1e-12


def tlog_value(n: int, d: float) -> float:
    """Calcule T_log(n, d) = (d - 4) * log(n)."""
    if n < 2 or not np.isfinite(d):
        return float("nan")
    return float((float(d) - CRITICAL_DIM) * math.log(float(n)))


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


# =============================================================================
# 1. HYGIÈNE DE CONTINUITÉ ET PRÉPARATION DES DONNÉES
# =============================================================================

@dataclass
class ContinuityReport:
    n_total: int
    n_finite: int
    n_non_finite: int
    continuity_ratio: float
    gap_count: int
    longest_run_start: int
    longest_run_end: int
    longest_run_len: int
    fragmented: bool
    sufficient: bool
    warnings: List[str]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "n_total": self.n_total,
            "n_finite": self.n_finite,
            "n_non_finite": self.n_non_finite,
            "continuity_ratio": round(self.continuity_ratio, 6),
            "gap_count": self.gap_count,
            "longest_run_start": self.longest_run_start,
            "longest_run_end": self.longest_run_end,
            "longest_run_len": self.longest_run_len,
            "fragmented": self.fragmented,
            "sufficient": self.sufficient,
            "warnings": list(self.warnings),
        }


def prepare_series_with_continuity(
    series: Sequence[float],
    min_len: int = 32,
) -> Tuple[np.ndarray, ContinuityReport]:
    """
    Prépare une série 1D SANS compacter silencieusement les NaN/Inf.
    Extrait le plus long segment continu fini et documente les lacunes.
    """
    arr = np.asarray(series, dtype=np.float64).ravel()
    n_total = int(arr.size)
    if n_total == 0:
        rep = ContinuityReport(
            n_total=0, n_finite=0, n_non_finite=0, continuity_ratio=0.0,
            gap_count=0, longest_run_start=0, longest_run_end=0, longest_run_len=0,
            fragmented=False, sufficient=False, warnings=["Série vide."],
        )
        return np.empty(0, dtype=np.float64), rep

    finite_mask = np.isfinite(arr)
    n_finite = int(np.sum(finite_mask))
    n_non_finite = n_total - n_finite
    continuity_ratio = float(n_finite) / float(n_total)
    warnings: List[str] = []

    if n_finite == 0:
        rep = ContinuityReport(
            n_total=n_total, n_finite=0, n_non_finite=n_non_finite, continuity_ratio=0.0,
            gap_count=1, longest_run_start=0, longest_run_end=0, longest_run_len=0,
            fragmented=True, sufficient=False, warnings=["Aucune valeur finie dans la série."],
        )
        return np.empty(0, dtype=np.float64), rep

    padded = np.concatenate(([False], finite_mask, [False]))
    diffs = np.diff(padded.astype(np.int8))
    starts = np.where(diffs == 1)[0]
    ends = np.where(diffs == -1)[0]
    lengths = ends - starts
    best_idx = int(np.argmax(lengths))
    best_start = int(starts[best_idx])
    best_end = int(ends[best_idx])
    best_len = int(lengths[best_idx])

    inv_padded = np.concatenate(([False], ~finite_mask, [False]))
    gap_count = int(np.sum(np.diff(inv_padded.astype(np.int8)) == 1))
    fragmented = n_non_finite > 0

    if fragmented:
        warnings.append(
            f"{n_non_finite} valeur(s) non-finie(s) répartie(s) sur {gap_count} lacune(s) : "
            f"aucun compactage silencieux effectué ; analyse portée sur le plus long segment "
            f"continu [{best_start}:{best_end}] (n={best_len})."
        )

    segment = arr[best_start:best_end].copy()
    sufficient = best_len >= min_len
    if not sufficient:
        warnings.append(
            f"Segment continu trop court (n={best_len} < {min_len}) pour une triangulation fiable."
        )
    elif float(np.std(segment)) < EPS:
        warnings.append("Série quasi constante (variance nulle) : signal dégénéré.")

    rep = ContinuityReport(
        n_total=n_total, n_finite=n_finite, n_non_finite=n_non_finite,
        continuity_ratio=continuity_ratio, gap_count=gap_count,
        longest_run_start=best_start, longest_run_end=best_end, longest_run_len=best_len,
        fragmented=fragmented, sufficient=sufficient, warnings=warnings,
    )
    return segment, rep


def prepare_matrix_with_continuity(
    matrix: np.ndarray,
    col_names: Optional[Sequence[str]] = None,
    min_len: int = 32,
) -> Tuple[np.ndarray, List[str], ContinuityReport, Dict[str, Any]]:
    """
    Prépare une matrice 2D (N, M) sans compactage silencieux et déduplique les
    colonnes exactement identiques (ou affines) et les colonnes constantes.
    """
    arr = np.asarray(matrix, dtype=np.float64)
    if arr.ndim == 1:
        arr = arr[:, None]
    n_total, n_cols = arr.shape
    names = (
        [str(c) for c in col_names]
        if col_names is not None and len(col_names) == n_cols
        else [f"var_{i}" for i in range(n_cols)]
    )

    row_finite = np.all(np.isfinite(arr), axis=1)
    n_finite = int(np.sum(row_finite))
    n_non_finite = n_total - n_finite
    continuity_ratio = float(n_finite) / float(n_total) if n_total > 0 else 0.0
    warnings: List[str] = []

    if n_finite == 0:
        rep = ContinuityReport(
            n_total=n_total, n_finite=0, n_non_finite=n_non_finite, continuity_ratio=0.0,
            gap_count=1 if n_total > 0 else 0, longest_run_start=0, longest_run_end=0,
            longest_run_len=0, fragmented=n_total > 0, sufficient=False,
            warnings=["Aucune ligne entièrement finie dans la matrice."],
        )
        return np.empty((0, 0), dtype=np.float64), [], rep, {
            "original_columns": names,
            "kept_columns": [],
            "kept_indices": [],
            "duplicate_groups": [],
            "constant_columns": [],
        }

    padded = np.concatenate(([False], row_finite, [False]))
    diffs = np.diff(padded.astype(np.int8))
    starts = np.where(diffs == 1)[0]
    ends = np.where(diffs == -1)[0]
    lengths = ends - starts
    best_idx = int(np.argmax(lengths))
    best_start = int(starts[best_idx])
    best_end = int(ends[best_idx])
    best_len = int(lengths[best_idx])

    inv_padded = np.concatenate(([False], ~row_finite, [False]))
    gap_count = int(np.sum(np.diff(inv_padded.astype(np.int8)) == 1))
    fragmented = n_non_finite > 0

    if fragmented:
        warnings.append(
            f"{n_non_finite} ligne(s) contenant des NaN/Inf sur {gap_count} lacune(s) : "
            f"analyse portée sur le plus long bloc continu [{best_start}:{best_end}] (n={best_len})."
        )

    clean = arr[best_start:best_end, :].copy()

    kept_indices: List[int] = []
    kept_names: List[str] = []
    constant_cols: List[str] = []
    duplicate_groups: List[Dict[str, Any]] = []
    sig_to_rep: Dict[bytes, str] = {}

    for j in range(n_cols):
        col = clean[:, j]
        std = float(np.std(col))
        if std < EPS:
            constant_cols.append(names[j])
            continue
        z = (col - float(np.mean(col))) / std
        sig_pos = np.round(z, 8).tobytes()
        sig_neg = np.round(-z, 8).tobytes()
        if sig_pos in sig_to_rep:
            duplicate_groups.append({"duplicate": names[j], "representative": sig_to_rep[sig_pos]})
            continue
        if sig_neg in sig_to_rep:
            duplicate_groups.append(
                {"duplicate": names[j], "representative": sig_to_rep[sig_neg], "inverted": True}
            )
            continue
        sig_to_rep[sig_pos] = names[j]
        kept_indices.append(j)
        kept_names.append(names[j])

    if constant_cols:
        warnings.append(f"Colonne(s) constante(s) écartée(s) : {', '.join(constant_cols)}.")
    if duplicate_groups:
        warnings.append(
            f"{len(duplicate_groups)} colonne(s) redondante(s) exacte(s) dédupliquée(s)."
        )

    dedup_matrix = clean[:, kept_indices] if kept_indices else np.empty((best_len, 0), dtype=np.float64)
    sufficient = best_len >= min_len and len(kept_indices) >= 1

    rep = ContinuityReport(
        n_total=n_total, n_finite=n_finite, n_non_finite=n_non_finite,
        continuity_ratio=continuity_ratio, gap_count=gap_count,
        longest_run_start=best_start, longest_run_end=best_end, longest_run_len=best_len,
        fragmented=fragmented, sufficient=sufficient, warnings=warnings,
    )
    dedup_info = {
        "original_columns": names,
        "kept_columns": kept_names,
        "kept_indices": kept_indices,
        "duplicate_groups": duplicate_groups,
        "constant_columns": constant_cols,
    }
    return dedup_matrix, kept_names, rep, dedup_info


# =============================================================================
# 2. PLONGEMENT DE TAKENS ET FENÊTRE DE THEILER
# =============================================================================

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


def takens_embed(
    x: np.ndarray,
    m: int = 8,
    tau: Optional[int] = None,
) -> Tuple[np.ndarray, int, int]:
    """Construit le nuage de phase de Takens dans R^m à partir d'une série 1D."""
    n = len(x)
    if tau is None:
        tau = estimate_delay_lag(x)
    m_eff = int(m)
    tau_eff = int(max(1, tau))
    while m_eff > 3 and (n - (m_eff - 1) * tau_eff) < 28:
        if tau_eff > 1:
            tau_eff = max(1, tau_eff // 2)
        else:
            m_eff -= 1
    n_pts = n - (m_eff - 1) * tau_eff
    if n_pts < 12:
        m_eff = max(2, min(3, n // 4))
        tau_eff = 1
        n_pts = max(0, n - (m_eff - 1) * tau_eff)
    if n_pts < 8:
        return np.empty((0, m_eff), dtype=np.float64), m_eff, tau_eff

    std = float(np.std(x))
    z = (x - float(np.mean(x))) / (std if std > EPS else 1.0)
    idx = np.arange(n_pts)[:, None] + np.arange(m_eff)[None, :] * tau_eff
    return z[idx], m_eff, tau_eff


def _subsample_cloud(
    cloud: np.ndarray,
    max_points: int = 420,
) -> Tuple[np.ndarray, int]:
    n = cloud.shape[0]
    if n <= max_points:
        return cloud, 1
    stride = int(math.ceil(n / float(max_points)))
    return cloud[::stride], stride


def _pairwise_distances_with_theiler(
    cloud: np.ndarray,
    theiler: int = 0,
    max_points: int = 420,
) -> np.ndarray:
    """Matrice de distances euclidiennes avec exclusion de la bande de Theiler."""
    sub, stride = _subsample_cloud(cloud, max_points=max_points)
    n = sub.shape[0]
    if n < 6:
        return np.empty((0, 0), dtype=np.float64)

    std = np.std(sub, axis=0)
    valid_cols = std > EPS
    if not np.any(valid_cols):
        return np.empty((0, 0), dtype=np.float64)
    Z = (sub[:, valid_cols] - np.mean(sub[:, valid_cols], axis=0)) / std[valid_cols]

    sq_norms = np.sum(Z * Z, axis=1)
    d2 = sq_norms[:, None] + sq_norms[None, :] - 2.0 * (Z @ Z.T)
    np.maximum(d2, 0.0, out=d2)
    D = np.sqrt(d2)

    theiler_eff = max(0, int(math.ceil(theiler / float(stride)))) if theiler > 0 else 0
    idx = np.arange(n)
    mask = np.abs(idx[:, None] - idx[None, :]) <= theiler_eff
    D[mask] = np.inf
    return D


# =============================================================================
# 3. LES 4 CLASSES D'ESTIMATEURS DE TLOG.TXT
# =============================================================================

# --- CLASSE 1 : SATURATION (d < 4, surface / sol du système) ---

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


def dfa_hurst_and_dimension(x: np.ndarray) -> Tuple[float, float]:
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


# --- CLASSE 2 : CRITICITÉ (d ≈ 4, transition & information) ---

def twonn_dimension(cloud: np.ndarray, theiler: int = 0) -> float:
    """Estimateur TwoNN (Facco et al., 2017) avec protection de Theiler."""
    D = _pairwise_distances_with_theiler(cloud, theiler=theiler)
    n = D.shape[0]
    if n < 12:
        return float("nan")

    part = np.partition(D, kth=min(2, n - 1), axis=1)[:, :2]
    r1 = np.minimum(part[:, 0], part[:, 1])
    r2 = np.maximum(part[:, 0], part[:, 1])
    valid = np.isfinite(r1) & np.isfinite(r2) & (r1 > EPS) & (r2 > r1)
    if int(np.sum(valid)) < 8:
        return float("nan")

    mu = np.sort(r2[valid] / r1[valid])
    m = len(mu)
    cut = max(6, int(math.floor(0.9 * m)))
    mu_trim = mu[:cut]
    f_emp = np.arange(1, cut + 1, dtype=np.float64) / float(m + 1)
    x_reg = np.log(mu_trim)
    y_reg = -np.log(1.0 - f_emp)
    denom = float(np.dot(x_reg, x_reg))
    if denom < EPS:
        return float("nan")
    d_est = float(np.dot(x_reg, y_reg) / denom)
    return float(np.clip(d_est, 0.1, float(cloud.shape[1]) * 1.5 + 2.0))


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


# --- CLASSE 3 : DIVERGENCE (d > 4, volume profond / degrés de liberté) ---

def levina_bickel_mle(cloud: np.ndarray, k: int = 10, theiler: int = 0) -> float:
    """Estimateur MLE de Levina-Bickel (MacKay-Ghahramani) avec fenêtre de Theiler."""
    D = _pairwise_distances_with_theiler(cloud, theiler=theiler)
    n = D.shape[0]
    if n < 16:
        return float("nan")

    finite_per_row = np.sum(np.isfinite(D), axis=1)
    k_eff = min(int(k), int(np.min(finite_per_row)) - 1)
    if k_eff < 4:
        k_eff = min(int(k), int(np.median(finite_per_row)) - 1)
    if k_eff < 4:
        return float("nan")

    part = np.partition(D, kth=k_eff, axis=1)[:, :k_eff]
    part.sort(axis=1)
    rk = part[:, -1]
    r_inner = part[:, :-1]

    valid = np.isfinite(rk) & (rk > EPS) & np.all(r_inner > EPS, axis=1)
    if int(np.sum(valid)) < 8:
        return float("nan")

    ratios = rk[valid, None] / r_inner[valid, :]
    log_ratios = np.log(np.maximum(ratios, 1.0 + 1e-12))
    inv_d_local = np.mean(log_ratios, axis=1)
    mean_inv_d = float(np.mean(inv_d_local))
    if mean_inv_d <= EPS:
        return float("nan")
    d_est = 1.0 / mean_inv_d
    return float(np.clip(d_est, 0.1, float(cloud.shape[1]) * 1.5 + 2.0))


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


# --- CLASSE 4 : NULL / CONTREPOIDS SPECTRAL (d_null & complexité) ---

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


# =============================================================================
# 4. PHASE HOLOGRAPHIQUE (VOIE 2 — TRIANGULATION VECTORIELLE SANS MOYENNE)
# =============================================================================

def _build_reference_cloud(
    x_1d: np.ndarray,
    cloud: Optional[np.ndarray] = None,
    embed_m: int = 8,
) -> Tuple[np.ndarray, int, str]:
    if cloud is not None and cloud.ndim == 2 and cloud.shape[1] >= 2 and cloud.shape[0] >= 24:
        tau = estimate_delay_lag(x_1d)
        theiler = max(1, min(tau, cloud.shape[0] // 20))
        return cloud, theiler, f"native_multivariate_D{cloud.shape[1]}"
    emb, m_eff, tau_eff = takens_embed(x_1d, m=embed_m)
    theiler = max(1, min(tau_eff * 2, emb.shape[0] // 15)) if emb.shape[0] > 20 else 1
    return emb, theiler, f"takens_m{m_eff}_tau{tau_eff}"


def compute_holographic_state(
    x_1d: np.ndarray,
    cloud: Optional[np.ndarray] = None,
    embed_m: int = 8,
) -> Dict[str, Any]:
    """Triangulation holographique Voie 2 : 3 ancres jamais moyennées + contrepoids nul."""
    n = len(x_1d)
    ref_cloud, theiler, cloud_mode = _build_reference_cloud(x_1d, cloud=cloud, embed_m=embed_m)

    d_higuchi = higuchi_fd(x_1d)
    d_dfa, alpha_dfa = dfa_hurst_and_dimension(x_1d)
    d_sat = d_higuchi if np.isfinite(d_higuchi) else d_dfa

    d_twonn = twonn_dimension(ref_cloud, theiler=theiler) if ref_cloud.shape[0] >= 12 else float("nan")
    d_info = information_dimension_d1(ref_cloud, theiler=theiler) if ref_cloud.shape[0] >= 16 else float("nan")
    d_crit = d_twonn if np.isfinite(d_twonn) else d_info

    d_lb = levina_bickel_mle(ref_cloud, k=10, theiler=theiler) if ref_cloud.shape[0] >= 16 else float("nan")
    d_pca95, pca_pr = pca_intrinsic_dimension(ref_cloud) if ref_cloud.shape[0] >= 8 else (float("nan"), float("nan"))
    d_div = d_lb if np.isfinite(d_lb) else d_pca95

    spec = spectral_beta_null(x_1d)
    samp_en = sample_entropy(x_1d)

    tlog_sat = tlog_value(n, d_sat)
    tlog_crit = tlog_value(n, d_crit)
    tlog_div = tlog_value(n, d_div)
    tlog_null = tlog_value(n, spec["d_null"]) if spec["d_null"] is not None else float("nan")

    spectral_gap = float(d_div - d_sat) if (np.isfinite(d_div) and np.isfinite(d_sat)) else float("nan")

    angles = (-math.pi / 3.0, 0.0, math.pi / 3.0)
    forces = (tlog_sat, tlog_crit, tlog_div)
    rx, ry, sum_abs = 0.0, 0.0, 0.0
    valid_forces: List[float] = []
    for ang, f in zip(angles, forces):
        if np.isfinite(f):
            rx += f * math.cos(ang)
            ry += f * math.sin(ang)
            sum_abs += abs(f)
            valid_forces.append(f)

    resultant_norm = math.hypot(rx, ry) if valid_forces else float("nan")
    resultant_angle_deg = math.degrees(math.atan2(ry, rx)) if valid_forces else float("nan")
    directional_coherence = (abs(sum(valid_forces)) / sum_abs) if (valid_forces and sum_abs > EPS) else float("nan")

    contradictory = bool(
        np.isfinite(d_sat) and np.isfinite(d_div) and (d_sat < CRIT_BAND_LOW) and (d_div > CRIT_BAND_HIGH)
    )

    if contradictory:
        voie1_blind_risk = "HIGH"
    elif np.isfinite(d_sat) and np.isfinite(d_div) and d_sat < 2.2 and (
        d_div >= CRIT_BAND_LOW or (np.isfinite(d_crit) and d_crit >= CRIT_BAND_LOW)
    ):
        voie1_blind_risk = "MODERATE"
    else:
        voie1_blind_risk = "LOW"

    if not (np.isfinite(d_sat) and np.isfinite(d_div)):
        state = "INDETERMINATE"
    elif contradictory:
        state = "CONTRADICTORY_TENSION"
    elif d_div > CRIT_BAND_HIGH and (not np.isfinite(d_crit) or d_crit > CRIT_BAND_LOW):
        state = "DIVERGENCE"
    elif (np.isfinite(d_crit) and CRIT_BAND_LOW <= d_crit <= CRIT_BAND_HIGH) or (
        CRIT_BAND_LOW <= d_div <= CRIT_BAND_HIGH
    ):
        state = "CRITICALITY"
    elif d_sat < CRIT_BAND_LOW and d_div < CRIT_BAND_LOW:
        state = "SATURATION"
    else:
        state = "CRITICALITY"

    return {
        "n": n,
        "cloud_mode": cloud_mode,
        "theiler_window": theiler,
        "state": state,
        "voie1_blind_risk": voie1_blind_risk,
        "anchors": {
            "saturation": {
                "primary": _safe_float(d_sat),
                "higuchi": _safe_float(d_higuchi),
                "dfa": _safe_float(d_dfa),
                "dfa_alpha": _safe_float(alpha_dfa),
                "tlog": _safe_float(tlog_sat),
            },
            "criticality": {
                "primary": _safe_float(d_crit),
                "twonn": _safe_float(d_twonn),
                "information_d1": _safe_float(d_info),
                "tlog": _safe_float(tlog_crit),
            },
            "divergence": {
                "primary": _safe_float(d_div),
                "levina_bickel": _safe_float(d_lb),
                "pca95": _safe_float(d_pca95),
                "participation_ratio": _safe_float(pca_pr),
                "tlog": _safe_float(tlog_div),
            },
            "null_counterweight": {
                "beta": _safe_float(spec["beta"]),
                "r2": _safe_float(spec["r2"]),
                "d_null": _safe_float(spec["d_null"]),
                "tlog": _safe_float(tlog_null),
                "spectral_entropy": _safe_float(spec["spectral_entropy"]),
                "sample_entropy": _safe_float(samp_en),
                "status": spec["status"],
            },
        },
        "non_convergence": {
            "spectral_gap_delta": _safe_float(spectral_gap),
            "contradictory_tension": contradictory,
            "directional_coherence": _safe_float(directional_coherence),
            "resultant_norm": _safe_float(resultant_norm),
            "resultant_angle_deg": _safe_float(resultant_angle_deg),
        },
    }


# =============================================================================
# 5. PILIER 1 : TOMOGRAPHIE D'ÉCHELLE — BALAYAGE DE log(n)
# =============================================================================

def scale_tomography(
    x_1d: np.ndarray,
    cloud: Optional[np.ndarray] = None,
    n_scales: int = 5,
    embed_m: int = 8,
) -> Dict[str, Any]:
    """Balaie T_log(n, d) sur une pyramide d'échelles emboîtées n_1 < ... < n_K."""
    n = len(x_1d)
    min_scale = max(48, int(0.15 * n))
    if n < 72 or min_scale >= n:
        return {
            "status": "INSUFFICIENT_LENGTH",
            "optimal_scale_n": n,
            "scale_regime": "SINGLE_SCALE_ONLY",
            "profiles": [],
            "gradients": {},
        }

    raw_scales = np.unique(
        np.round(np.geomspace(min_scale, n, num=max(3, n_scales))).astype(int)
    )
    scales = [int(s) for s in raw_scales if s >= 40]
    if len(scales) < 3:
        scales = sorted({max(40, n // 3), max(48, (2 * n) // 3), n})

    profiles: List[Dict[str, Any]] = []
    for s in scales:
        if s >= n:
            starts = [0]
        else:
            n_blocks = min(3, max(1, n // s))
            starts = [0] if n_blocks == 1 else np.linspace(0, n - s, n_blocks).astype(int).tolist()

        sats, crits, divs, gaps = [], [], [], []
        for st in starts:
            seg_x = x_1d[st : st + s]
            seg_c = cloud[st : st + s] if (cloud is not None and cloud.shape[0] == n) else None
            ref_c, th, _ = _build_reference_cloud(seg_x, cloud=seg_c, embed_m=embed_m)
            ds = higuchi_fd(seg_x)
            dc = twonn_dimension(ref_c, theiler=th) if ref_c.shape[0] >= 12 else float("nan")
            dd = levina_bickel_mle(ref_c, k=8, theiler=th) if ref_c.shape[0] >= 16 else float("nan")
            if np.isfinite(ds):
                sats.append(ds)
            if np.isfinite(dc):
                crits.append(dc)
            if np.isfinite(dd):
                divs.append(dd)
            if np.isfinite(ds) and np.isfinite(dd):
                gaps.append(dd - ds)

        med_sat = float(np.median(sats)) if sats else float("nan")
        med_crit = float(np.median(crits)) if crits else float("nan")
        med_div = float(np.median(divs)) if divs else float("nan")
        med_gap = float(np.median(gaps)) if gaps else float("nan")
        if np.isfinite(med_div) and np.isfinite(med_sat):
            crit_prox = 1.0 / (1.0 + abs((med_crit if np.isfinite(med_crit) else med_div) - CRITICAL_DIM))
            readability = float(crit_prox * math.log(float(s)))
        else:
            readability = float("nan")

        profiles.append(
            {
                "n": s,
                "log_n": round(math.log(float(s)), 4),
                "d_sat": _safe_float(med_sat),
                "d_crit": _safe_float(med_crit),
                "d_div": _safe_float(med_div),
                "spectral_gap_delta": _safe_float(med_gap),
                "tlog_sat": _safe_float(tlog_value(s, med_sat)),
                "tlog_crit": _safe_float(tlog_value(s, med_crit)),
                "tlog_div": _safe_float(tlog_value(s, med_div)),
                "readability_score": _safe_float(readability),
            }
        )

    def _slope_over_log_n(key: str) -> Optional[float]:
        xs = [p["log_n"] for p in profiles if p[key] is not None]
        ys = [p[key] for p in profiles if p[key] is not None]
        if len(xs) < 2:
            return None
        sl, _ = np.polyfit(xs, ys, 1)
        return _safe_float(sl)

    grad_sat = _slope_over_log_n("tlog_sat")
    grad_crit = _slope_over_log_n("tlog_crit")
    grad_div = _slope_over_log_n("tlog_div")
    grad_delta = _slope_over_log_n("spectral_gap_delta")

    valid_prof = [p for p in profiles if p["readability_score"] is not None]
    optimal_n = int(max(valid_prof, key=lambda p: p["readability_score"])["n"]) if valid_prof else n

    if grad_delta is None:
        scale_regime = "INDETERMINATE"
    elif grad_delta > 0.35:
        scale_regime = "DIVERGING_WITH_SCALE"
    elif grad_delta < -0.25:
        scale_regime = "CONVERGING_STRUCTURE"
    elif grad_div is not None and abs(grad_div) < 0.4 and abs(grad_delta) <= 0.35:
        scale_regime = "SCALE_INVARIANT"
    else:
        scale_regime = "EMERGENT_STRUCTURE"

    return {
        "status": "OK",
        "optimal_scale_n": optimal_n,
        "scale_regime": scale_regime,
        "gradients": {
            "dTlog_sat_dlogn": grad_sat,
            "dTlog_crit_dlogn": grad_crit,
            "dTlog_div_dlogn": grad_div,
            "dDelta_dlogn": grad_delta,
        },
        "profiles": profiles,
    }


# =============================================================================
# 6. PILIER 2 : DÉCOMPOSITION INFORMATION / CHAOS (IAAFT + SHUFFLE)
# =============================================================================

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


def _quick_chaos_signature(x: np.ndarray, embed_m: int = 6) -> np.ndarray:
    ds = higuchi_fd(x)
    emb, _, tau = takens_embed(x, m=embed_m)
    th = max(1, min(tau * 2, emb.shape[0] // 15)) if emb.shape[0] > 20 else 1
    dd = levina_bickel_mle(emb, k=8, theiler=th) if emb.shape[0] >= 16 else float("nan")
    delta = (dd - ds) if (np.isfinite(dd) and np.isfinite(ds)) else float("nan")
    se = sample_entropy(x, m=2, r_factor=0.2, max_n=240)
    return np.array([ds, dd, delta, se], dtype=np.float64)


def information_chaos_decomposition(
    x_1d: np.ndarray,
    n_surrogates: int = 12,
    seed: int = 0,
    embed_m: int = 6,
) -> Dict[str, Any]:
    """Décompose la complexité en information non-linéaire, mémoire linéaire et bruit irréductible."""
    n = len(x_1d)
    if n < 48 or float(np.std(x_1d)) < EPS:
        return {
            "status": "INSUFFICIENT_DATA",
            "information_regime": "INDETERMINATE",
            "nonlinear_information_ratio": None,
            "linear_structure_ratio": None,
            "irreducible_noise_ratio": None,
            "z_nonlinear": None,
            "p_nonlinear": None,
            "z_linear": None,
        }

    rng = np.random.default_rng(seed)
    sig_real = _quick_chaos_signature(x_1d, embed_m=embed_m)

    n_surr = max(6, int(n_surrogates))
    iaaft_sigs = np.empty((n_surr, 4), dtype=np.float64)
    shuf_sigs = np.empty((n_surr, 4), dtype=np.float64)
    for b in range(n_surr):
        s_iaaft = iaaft_surrogate(x_1d, rng, max_iter=20)
        s_shuf = rng.permutation(x_1d)
        iaaft_sigs[b] = _quick_chaos_signature(s_iaaft, embed_m=embed_m)
        shuf_sigs[b] = _quick_chaos_signature(s_shuf, embed_m=embed_m)

    valid_cols = (
        np.isfinite(sig_real)
        & np.all(np.isfinite(iaaft_sigs), axis=0)
        & np.all(np.isfinite(shuf_sigs), axis=0)
    )
    if not np.any(valid_cols):
        return {
            "status": "ESTIMATION_FAILED",
            "information_regime": "INDETERMINATE",
            "nonlinear_information_ratio": None,
            "linear_structure_ratio": None,
            "irreducible_noise_ratio": None,
            "z_nonlinear": None,
            "p_nonlinear": None,
            "z_linear": None,
        }

    r_vec = sig_real[valid_cols]
    i_mat = iaaft_sigs[:, valid_cols]
    s_mat = shuf_sigs[:, valid_cols]

    i_mean = np.mean(i_mat, axis=0)
    i_std = np.maximum(np.std(i_mat, axis=0), 0.05)
    s_mean = np.mean(s_mat, axis=0)
    s_std = np.maximum(np.std(s_mat, axis=0), 0.05)

    z_real_vs_iaaft = float(np.sqrt(np.mean(((r_vec - i_mean) / i_std) ** 2)))
    null_iaaft_dists = np.sqrt(np.mean(((i_mat - i_mean[None, :]) / i_std[None, :]) ** 2, axis=1))
    p_nonlinear = float((1 + np.sum(null_iaaft_dists >= z_real_vs_iaaft)) / float(n_surr + 1))

    z_iaaft_vs_shuf = float(np.sqrt(np.mean(((i_mean - s_mean) / s_std) ** 2)))
    z_real_vs_shuf = float(np.sqrt(np.mean(((r_vec - s_mean) / s_std) ** 2)))

    e_nonlin = max(0.0, z_real_vs_iaaft - 1.35)
    e_lin = max(0.0, z_iaaft_vs_shuf - 1.35)
    e_noise = 2.0

    total_energy = e_nonlin + e_lin + e_noise
    nonlin_ratio = float(e_nonlin / total_energy)
    lin_ratio = float(e_lin / total_energy)
    noise_ratio = float(e_noise / total_energy)

    if z_real_vs_iaaft >= 2.2 and p_nonlinear <= 0.15:
        info_regime = "MIXED_COMPLEXITY" if z_iaaft_vs_shuf >= 2.0 else "NONLINEAR_INFORMATION"
    elif z_iaaft_vs_shuf >= 2.2 or z_real_vs_shuf >= 2.5:
        info_regime = "LINEAR_MEMORY"
    else:
        info_regime = "PURE_NOISE"

    comp_names = ["d_sat", "d_div", "delta", "sample_entropy"]
    kept_comp = [c for c, ok in zip(comp_names, valid_cols) if ok]

    return {
        "status": "OK",
        "n_surrogates": n_surr,
        "information_regime": info_regime,
        "nonlinear_information_ratio": round(nonlin_ratio, 4),
        "linear_structure_ratio": round(lin_ratio, 4),
        "irreducible_noise_ratio": round(noise_ratio, 4),
        "z_nonlinear": _safe_float(z_real_vs_iaaft),
        "p_nonlinear": _safe_float(p_nonlinear),
        "z_linear": _safe_float(z_iaaft_vs_shuf),
        "z_total_vs_noise": _safe_float(z_real_vs_shuf),
        "signature_comparison": {
            name: {
                "real": _safe_float(r_vec[i]),
                "iaaft_mean": _safe_float(i_mean[i]),
                "shuffle_mean": _safe_float(s_mean[i]),
            }
            for i, name in enumerate(kept_comp)
        },
    }


# =============================================================================
# 7. PILIER 3 : CISAILLEMENT INTER-ANCRES & TRANSITIONS (NIVEAU + SILENCIEUSE)
# =============================================================================

def inter_anchor_shear(
    x_1d: np.ndarray,
    cloud: Optional[np.ndarray] = None,
    n_windows: int = 8,
    embed_m: int = 6,
) -> Dict[str, Any]:
    """Suit l'évolution temporelle de d_sat(t), d_crit(t), d_div(t) et Δ(t)."""
    n = len(x_1d)
    win = max(48, min(140, n // 3))
    if n < 96 or win >= n:
        return {
            "status": "INSUFFICIENT_LENGTH",
            "early_warning": "INSUFFICIENT_LENGTH",
            "shear_slope": None,
            "deep_leads_surface": False,
            "trajectory": [],
        }

    starts = np.unique(np.linspace(0, n - win, max(4, n_windows)).astype(int))
    trajectory: List[Dict[str, Any]] = []
    for st in starts:
        seg_x = x_1d[st : st + win]
        seg_c = cloud[st : st + win] if (cloud is not None and cloud.shape[0] == n) else None
        ref_c, th, _ = _build_reference_cloud(seg_x, cloud=seg_c, embed_m=embed_m)
        ds = higuchi_fd(seg_x)
        dc = twonn_dimension(ref_c, theiler=th) if ref_c.shape[0] >= 12 else float("nan")
        dd = levina_bickel_mle(ref_c, k=8, theiler=th) if ref_c.shape[0] >= 16 else float("nan")
        delta = (dd - ds) if (np.isfinite(dd) and np.isfinite(ds)) else float("nan")
        trajectory.append(
            {
                "center_index": int(st + win // 2),
                "d_sat": _safe_float(ds),
                "d_crit": _safe_float(dc),
                "d_div": _safe_float(dd),
                "delta": _safe_float(delta),
            }
        )

    deltas = np.array([t["delta"] if t["delta"] is not None else np.nan for t in trajectory], dtype=np.float64)
    dsats = np.array([t["d_sat"] if t["d_sat"] is not None else np.nan for t in trajectory], dtype=np.float64)
    ddivs = np.array([t["d_div"] if t["d_div"] is not None else np.nan for t in trajectory], dtype=np.float64)

    valid = np.isfinite(deltas)
    if int(np.sum(valid)) < 4:
        return {
            "status": "INSUFFICIENT_VALID_WINDOWS",
            "early_warning": "INSUFFICIENT_LENGTH",
            "shear_slope": None,
            "deep_leads_surface": False,
            "trajectory": trajectory,
        }

    t_norm = np.linspace(0.0, 1.0, len(deltas))[valid]
    shear_slope = float(np.polyfit(t_norm, deltas[valid], 1)[0])
    delta_jump = float(np.max(deltas[valid]) - np.min(deltas[valid]))
    sat_jump = float(np.nanmax(dsats) - np.nanmin(dsats)) if np.any(np.isfinite(dsats)) else 0.0
    div_jump = float(np.nanmax(ddivs) - np.nanmin(ddivs)) if np.any(np.isfinite(ddivs)) else 0.0

    deep_leads_surface = bool(div_jump >= 0.65 and sat_jump <= 0.25)

    lead_corr_diff = None
    both_ok = np.isfinite(dsats) & np.isfinite(ddivs)
    if int(np.sum(both_ok)) >= 5:
        a = ddivs[both_ok]
        b = dsats[both_ok]
        if np.std(a[:-1]) > EPS and np.std(b[1:]) > EPS and np.std(a[1:]) > EPS and np.std(b[:-1]) > EPS:
            c_lead = float(np.corrcoef(a[:-1], b[1:])[0, 1])
            c_lag = float(np.corrcoef(a[1:], b[:-1])[0, 1])
            lead_corr_diff = c_lead - c_lag
            if lead_corr_diff > 0.25 and div_jump >= 0.45:
                deep_leads_surface = True

    # Calibration contre substituts IAAFT (corrige les 27/30 faux positifs sur bruit blanc/marche aléatoire)
    rng_sh = np.random.default_rng(1771 + len(x_1d))
    null_slopes: List[float] = []
    null_jumps: List[float] = []
    if len(x_1d) >= 96 and len(starts) >= 4:
        for _ in range(10):
            xs = iaaft_surrogate(x_1d, rng=rng_sh, max_iter=20)
            dn_list = []
            for st in starts:
                seg_n = xs[st:st + win]
                d1n = higuchi_fd(seg_n)
                tau_n = max(1, min(estimate_delay_lag(seg_n, max_lag=4), 4))
                c_n, _, _ = takens_embed(seg_n, m=embed_m, tau=tau_n)
                d3n = levina_bickel_mle(c_n, k=min(8, max(3, len(c_n) // 8)), theiler=2) if len(c_n) >= 16 else d1n
                if np.isfinite(d1n) and np.isfinite(d3n):
                    dn_list.append(abs(d3n - d1n))
            if len(dn_list) >= 4:
                tn = np.linspace(0.0, 1.0, len(dn_list))
                null_slopes.append(float(np.polyfit(tn, dn_list, 1)[0]))
                null_jumps.append(float(np.max(dn_list) - np.min(dn_list)))
    if len(null_slopes) >= 5:
        sl_mu, sl_sd = float(np.mean(null_slopes)), max(float(np.std(null_slopes)), 0.15)
        jp_mu, jp_sd = float(np.mean(null_jumps)), max(float(np.std(null_jumps)), 0.20)
        z_slope = (shear_slope - sl_mu) / sl_sd
        z_jump = (delta_jump - jp_mu) / jp_sd
    else:
        z_slope, z_jump = 0.0, 0.0

    if (z_slope >= 2.8 and z_jump >= 2.4) or (deep_leads_surface and z_jump >= 2.8):
        warning = "PRE_RUPTURE_SHEAR"
    elif z_jump >= 2.6 or sat_jump >= 0.45:
        warning = "ACTIVE_TRANSITION"
    else:
        warning = "STABLE"

    return {
        "status": "OK",
        "window_size": win,
        "early_warning": warning,
        "shear_slope": _safe_float(shear_slope),
        "delta_range": _safe_float(delta_jump),
        "surface_range": _safe_float(sat_jump),
        "deep_range": _safe_float(div_jump),
        "deep_leads_surface": deep_leads_surface,
        "lead_corr_diff": _safe_float(lead_corr_diff),
        "trajectory": trajectory,
    }


def _max_cohen_d_tie_safe(
    y_sorted: np.ndarray,
    c_sorted: np.ndarray,
    min_frac: float = 0.12,
) -> Tuple[float, int, float]:
    """Scan vectorisé O(N) par sommes cumulées du maximum de |d de Cohen|, tie-safe."""
    n = len(y_sorted)
    min_n = max(6, int(math.floor(min_frac * n)))
    if n < 2 * min_n:
        return 0.0, -1, float("nan")

    csum = np.cumsum(y_sorted)
    csum2 = np.cumsum(y_sorted * y_sorted)
    total_sum = csum[-1]
    total_sum2 = csum2[-1]

    ks = np.arange(min_n, n - min_n + 1)
    tie_ok = c_sorted[ks - 1] < c_sorted[ks]
    ks = ks[tie_ok]
    if ks.size == 0:
        return 0.0, -1, float("nan")

    n_l = ks.astype(np.float64)
    n_r = (n - ks).astype(np.float64)

    sum_l = csum[ks - 1]
    sum2_l = csum2[ks - 1]
    sum_r = total_sum - sum_l
    sum2_r = total_sum2 - sum2_l

    mean_l = sum_l / n_l
    mean_r = sum_r / n_r

    var_l = np.maximum(0.0, (sum2_l - n_l * mean_l * mean_l) / np.maximum(n_l - 1.0, 1.0))
    var_r = np.maximum(0.0, (sum2_r - n_r * mean_r * mean_r) / np.maximum(n_r - 1.0, 1.0))

    pooled_var = ((n_l - 1.0) * var_l + (n_r - 1.0) * var_r) / np.maximum(n_l + n_r - 2.0, 1.0)
    pooled_sd = np.sqrt(np.maximum(pooled_var, EPS))
    d_vals = np.abs(mean_r - mean_l) / pooled_sd

    best_pos = int(np.argmax(d_vals))
    best_k = int(ks[best_pos])
    best_d = float(d_vals[best_pos])
    thresh = 0.5 * float(c_sorted[best_k - 1] + c_sorted[best_k])
    return best_d, best_k, thresh


def _piecewise_step_vs_smooth_stat(
    y_sorted: np.ndarray,
    c_sorted: np.ndarray,
    min_frac: float = 0.12,
) -> Tuple[float, int, float, float]:
    """Compare un modèle lisse continu (degré 2) à une rupture en deux régimes."""
    raw_d, best_k, thresh = _max_cohen_d_tie_safe(y_sorted, c_sorted, min_frac=min_frac)
    if best_k < 0:
        return 0.0, -1, float("nan"), 0.0

    c_span = float(c_sorted[-1] - c_sorted[0])
    c_norm = 2.0 * (c_sorted - c_sorted[0]) / max(c_span, EPS) - 1.0

    coef_smooth = np.polyfit(c_norm, y_sorted, deg=2)
    resid_smooth = y_sorted - np.polyval(coef_smooth, c_norm)
    sse_smooth = float(np.dot(resid_smooth, resid_smooth))

    y_l = y_sorted[:best_k]
    y_r = y_sorted[best_k:]
    sse_step = float(np.sum((y_l - np.mean(y_l)) ** 2) + np.sum((y_r - np.mean(y_r)) ** 2))

    step_gain = (sse_smooth - sse_step) / max(sse_smooth, EPS)
    return raw_d, best_k, thresh, float(step_gain)


def _dynamical_shift_stat(
    resid: np.ndarray,
    c_sorted: np.ndarray,
    min_frac: float = 0.12,
) -> Tuple[float, int, float, str]:
    """
    Détecteur de rupture dynamique « silencieuse » (à moyenne constante, voire
    à variance constante) via deux observables locales en fenêtres glissantes :
    1. log-volatilité locale (saut d'amplitude / turbulence) ;
    2. rugosité normalisée log(mean(|Δr|) / std(r)) (bascule ordre -> chaos
       même à moyenne ET variance rigoureusement identiques).
    """
    n = len(resid)
    w = max(8, min(20, n // 14))
    n_win = n - w + 1
    if n_win < 24:
        return 0.0, -1, float("nan"), "NONE"

    # Fenêtres glissantes vectorisées
    idx = np.arange(n_win)[:, None] + np.arange(w)[None, :]
    win_mat = resid[idx]
    local_std = np.std(win_mat, axis=1)
    local_diff = np.mean(np.abs(np.diff(win_mat, axis=1)), axis=1)

    feat_vol = np.log(local_std + 1e-6)
    feat_rough = np.log((local_diff / np.maximum(local_std, 1e-6)) + 1e-6)
    c_mid = c_sorted[w // 2 : w // 2 + n_win]

    d_vol, k_vol, th_vol = _max_cohen_d_tie_safe(feat_vol, c_mid, min_frac=min_frac)
    d_rough, k_rough, th_rough = _max_cohen_d_tie_safe(feat_rough, c_mid, min_frac=min_frac)

    if d_rough >= d_vol:
        return d_rough, (k_rough + w // 2 if k_rough >= 0 else -1), th_rough, "ROUGHNESS_SHIFT"
    return d_vol, (k_vol + w // 2 if k_vol >= 0 else -1), th_vol, "VOLATILITY_SHIFT"


def _benjamini_hochberg(p_values: Sequence[float]) -> List[float]:
    """Ajustement FDR Benjamini-Hochberg."""
    m = len(p_values)
    if m == 0:
        return []
    order = np.argsort(p_values)
    adj = np.empty(m, dtype=np.float64)
    prev = 1.0
    for rank_rev in range(m - 1, -1, -1):
        idx = int(order[rank_rev])
        rank = rank_rev + 1
        val = min(prev, float(p_values[idx]) * float(m) / float(rank))
        adj[idx] = val
        prev = val
    return [float(np.clip(v, 0.0, 1.0)) for v in adj]


def scan_control_transition(
    control: Sequence[float],
    targets: np.ndarray,
    target_names: Sequence[str],
    n_null: int = 120,
    sep_threshold: float = 2.0,
    dyn_threshold: float = 2.2,
    null_alpha: float = 0.05,
    min_frac: float = 0.12,
    seed: int = 0,
) -> Dict[str, Any]:
    """
    Scan de rupture sur un axe de contrôle combinant :
    - Rupture de niveau (step vs modèle lisse quadratique + nul IAAFT) ;
    - Rupture dynamique silencieuse (volatilité locale & rugosité fractale
      à moyenne/variance constantes + nul stationnaire IAAFT) ;
    - Correction FDR Benjamini-Hochberg multi-cibles ;
    - Comparaison holographique pré-t0 vs post-t0.
    """
    ctrl = np.asarray(control, dtype=np.float64).ravel()
    mat = np.asarray(targets, dtype=np.float64)
    if mat.ndim == 1:
        mat = mat[:, None]
    if len(ctrl) != mat.shape[0]:
        return {"status": "LENGTH_MISMATCH", "verdict": "INCONCLUSIVE"}

    finite_rows = np.isfinite(ctrl) & np.all(np.isfinite(mat), axis=1)
    ctrl_f = ctrl[finite_rows]
    mat_f = mat[finite_rows]
    n = len(ctrl_f)
    if n < 24:
        return {"status": "INSUFFICIENT_DATA", "verdict": "INCONCLUSIVE", "n_used": n}

    diffs_raw = np.diff(ctrl_f)
    mono_inc = bool(np.all(diffs_raw >= 0))
    mono_dec = bool(np.all(diffs_raw <= 0))
    monotonicity = "INCREASING" if mono_inc else ("DECREASING" if mono_dec else "NON_MONOTONIC_SORTED")

    order = np.argsort(ctrl_f, kind="mergesort")
    c_sorted = ctrl_f[order]
    m_sorted = mat_f[order]

    m_work, kept_names, _, dedup_info = prepare_matrix_with_continuity(
        m_sorted, col_names=target_names, min_len=20
    )
    if not kept_names or m_work.shape[1] == 0:
        return {"status": "NO_VALID_TARGETS", "verdict": "INCONCLUSIVE", "n_used": n}

    c_span = float(c_sorted[-1] - c_sorted[0])
    if c_span <= EPS:
        return {"status": "CONSTANT_CONTROL", "verdict": "INCONCLUSIVE", "n_used": n}
    c_norm = 2.0 * (c_sorted - c_sorted[0]) / c_span - 1.0

    rng = np.random.default_rng(seed)
    n_null_eff = max(30, int(n_null))
    per_target: List[Dict[str, Any]] = []
    raw_pvals_level: List[float] = []
    raw_pvals_dyn: List[float] = []

    for j, name in enumerate(kept_names):
        y = m_work[:, j]
        raw_d, best_k, thresh, step_gain = _piecewise_step_vs_smooth_stat(
            y, c_sorted, min_frac=min_frac
        )

        coef_q = np.polyfit(c_norm, y, deg=2)
        trend_q = np.polyval(coef_q, c_norm)
        resid_q = y - trend_q

        dyn_d, dyn_k, dyn_thresh, dyn_kind = _dynamical_shift_stat(
            resid_q, c_sorted, min_frac=min_frac
        )

        if float(np.std(resid_q)) < 1e-6 * max(float(np.std(y)), EPS):
            p_level = 1.0
            p_dyn = 1.0
            null_gain_95 = 0.0
            null_dyn_95 = 0.0
        else:
            null_gains = np.empty(n_null_eff, dtype=np.float64)
            null_dyns = np.empty(n_null_eff, dtype=np.float64)
            for b in range(n_null_eff):
                r_surr = iaaft_surrogate(resid_q, rng, max_iter=15)
                y_surr = trend_q + r_surr
                _, _, _, g_surr = _piecewise_step_vs_smooth_stat(
                    y_surr, c_sorted, min_frac=min_frac
                )
                dd_surr, _, _, _ = _dynamical_shift_stat(r_surr, c_sorted, min_frac=min_frac)
                null_gains[b] = g_surr
                null_dyns[b] = dd_surr
            p_level = float((1 + np.sum(null_gains >= step_gain)) / float(n_null_eff + 1))
            p_dyn = float((1 + np.sum(null_dyns >= dyn_d)) / float(n_null_eff + 1))
            null_gain_95 = float(np.quantile(null_gains, 0.95))
            null_dyn_95 = float(np.quantile(null_dyns, 0.95))

        raw_pvals_level.append(p_level)
        raw_pvals_dyn.append(p_dyn)
        per_target.append(
            {
                "target": name,
                "cohen_d_raw": _safe_float(raw_d),
                "step_gain_over_smooth": _safe_float(step_gain),
                "null_gain_p95": _safe_float(null_gain_95),
                "split_index": best_k,
                "threshold_control": _safe_float(thresh),
                "p_level": _safe_float(p_level),
                "dynamical_d": _safe_float(dyn_d),
                "dynamical_kind": dyn_kind,
                "null_dyn_p95": _safe_float(null_dyn_95),
                "dynamical_split_index": dyn_k,
                "dynamical_threshold_control": _safe_float(dyn_thresh),
                "p_dynamical": _safe_float(p_dyn),
            }
        )

    fdr_level = _benjamini_hochberg(raw_pvals_level)
    fdr_dyn = _benjamini_hochberg(raw_pvals_dyn)

    for item, ql, qd in zip(per_target, fdr_level, fdr_dyn):
        item["p_fdr_level"] = _safe_float(ql)
        item["p_fdr_dynamical"] = _safe_float(qd)
        sig_lvl = bool(
            (item["cohen_d_raw"] or 0.0) >= sep_threshold
            and (item["step_gain_over_smooth"] or -1.0) > 0.15
            and ql <= null_alpha
        )
        sig_dyn = bool(
            (item["dynamical_d"] or 0.0) >= dyn_threshold
            and qd <= null_alpha
        )
        item["significant_level"] = sig_lvl
        item["significant_dynamical"] = sig_dyn
        item["significant"] = sig_lvl or sig_dyn
        if sig_lvl and sig_dyn:
            item["transition_type"] = "COMBINED_SHIFT"
        elif sig_lvl:
            item["transition_type"] = "LEVEL_SHIFT"
        elif sig_dyn:
            item["transition_type"] = "DYNAMICAL_SILENT"
        else:
            item["transition_type"] = "NONE"

    sig_targets = [t for t in per_target if t["significant"]]
    best_pos = max(
        range(len(per_target)),
        key=lambda i: (
            1 if per_target[i]["significant"] else 0,
            max(
                per_target[i]["step_gain_over_smooth"] or -9.0,
                (per_target[i]["dynamical_d"] or 0.0) / 4.0,
            ),
            per_target[i]["cohen_d_raw"] or 0.0,
        ),
    )
    best_target = per_target[best_pos]
    verdict = "REGIME_CHANGE" if sig_targets else "NO_EVIDENCE"
    transition_type = best_target["transition_type"] if sig_targets else "NONE"

    # Choisir l'indice de coupure pertinent (niveau ou dynamique silencieux)
    if best_target["transition_type"] == "DYNAMICAL_SILENT":
        best_k = int(best_target["dynamical_split_index"])
        best_th = best_target["dynamical_threshold_control"]
    else:
        best_k = int(best_target["split_index"])
        best_th = best_target["threshold_control"]

    pre_post_holographic = None
    if best_k >= 48 and (n - best_k) >= 48:
        y_best = m_work[:, best_pos]
        pre_state = compute_holographic_state(y_best[:best_k])
        post_state = compute_holographic_state(y_best[best_k:])
        pre_post_holographic = {
            "target": best_target["target"],
            "transition_type": transition_type,
            "threshold_control": best_th,
            "pre_n": best_k,
            "post_n": n - best_k,
            "pre_state": pre_state["state"],
            "post_state": post_state["state"],
            "pre_delta": pre_state["non_convergence"]["spectral_gap_delta"],
            "post_delta": post_state["non_convergence"]["spectral_gap_delta"],
            "regime_state_shifted": pre_state["state"] != post_state["state"],
        }

    return {
        "status": "OK",
        "verdict": verdict,
        "transition_type": transition_type,
        "n_used": n,
        "control_monotonicity": monotonicity,
        "n_targets_tested": len(per_target),
        "n_targets_significant": len(sig_targets),
        "deduplication": dedup_info,
        "best_target": best_target,
        "targets": per_target,
        "pre_post_holographic": pre_post_holographic,
    }


# =============================================================================
# 8. PILIER 4 : ATTRIBUTION PAR VARIABLE (EXTRACTION DE SOUS-ESPACES)
# =============================================================================

def variable_attribution(
    matrix: np.ndarray,
    col_names: Sequence[str],
    max_cols: int = 20,
    seed: int = 0,
) -> Dict[str, Any]:
    """Attribue à chaque variable son rôle : INFORMATION_CARRIER, DIVERGENCE_DRIVER ou SATURATED_BASE."""
    n, m = matrix.shape
    if m < 2 or n < 32:
        return {
            "status": "NOT_APPLICABLE_UNIVARIATE" if m < 2 else "INSUFFICIENT_LENGTH",
            "variables": [],
        }

    m_eval = min(m, max_cols)
    work = matrix[:, :m_eval]
    names = list(col_names[:m_eval])

    std = np.std(work, axis=0)
    Z = (work - np.mean(work, axis=0)) / np.maximum(std, EPS)
    u, _, _ = np.linalg.svd(Z, full_matrices=False)
    pilot = u[:, 0]

    base_state = compute_holographic_state(pilot, cloud=work)
    base_div = base_state["anchors"]["divergence"]["primary"] or float("nan")
    base_crit = base_state["anchors"]["criticality"]["primary"] or float("nan")
    base_pr = base_state["anchors"]["divergence"]["participation_ratio"] or float("nan")

    rng = np.random.default_rng(seed)
    results: List[Dict[str, Any]] = []
    for j in range(m_eval):
        col = work[:, j]
        d_sat_j = higuchi_fd(col)
        info_j = information_chaos_decomposition(col, n_surrogates=6, seed=int(rng.integers(0, 100000)))
        nonlin_j = info_j.get("nonlinear_information_ratio") or 0.0
        z_nl_j = info_j.get("z_nonlinear") or 0.0
        spec_j = spectral_beta_null(col)
        spec_ent_j = spec_j.get("spectral_entropy")

        if m_eval >= 3:
            sub_mat = np.delete(work, j, axis=1)
            th = max(1, min(estimate_delay_lag(pilot), n // 20))
            div_without = levina_bickel_mle(sub_mat, k=10, theiler=th)
            _, pr_without = pca_intrinsic_dimension(sub_mat)
            marginal_div = (
                float(base_div - div_without)
                if (np.isfinite(base_div) and np.isfinite(div_without))
                else 0.0
            )
            marginal_pr = (
                float(base_pr - pr_without)
                if (np.isfinite(base_pr) and np.isfinite(pr_without))
                else 0.0
            )
        else:
            marginal_div = 0.0
            marginal_pr = 0.0

        if z_nl_j >= 2.2 or nonlin_j >= 0.28:
            role = "INFORMATION_CARRIER"
        elif (marginal_div >= 0.35 or marginal_pr >= 0.65) and (
            spec_ent_j is not None and spec_ent_j >= 0.85
        ):
            role = "DIVERGENCE_DRIVER"
        elif np.isfinite(d_sat_j) and d_sat_j <= 1.55:
            role = "SATURATED_BASE"
        elif spec_ent_j is not None and spec_ent_j >= 0.90:
            role = "DIVERGENCE_DRIVER"
        else:
            role = "SATURATED_BASE"

        results.append(
            {
                "name": names[j],
                "role": role,
                "d_sat_individual": _safe_float(d_sat_j),
                "spectral_entropy": _safe_float(spec_ent_j),
                "nonlinear_information_ratio": _safe_float(nonlin_j),
                "z_nonlinear": _safe_float(z_nl_j),
                "marginal_d_div": _safe_float(marginal_div),
                "marginal_participation_ratio": _safe_float(marginal_pr),
            }
        )

    results.sort(key=lambda r: (r["z_nonlinear"] or 0.0), reverse=True)
    return {
        "status": "OK",
        "n_variables_evaluated": m_eval,
        "baseline_d_div": _safe_float(base_div),
        "baseline_d_crit": _safe_float(base_crit),
        "baseline_participation_ratio": _safe_float(base_pr),
        "carriers": [r["name"] for r in results if r["role"] == "INFORMATION_CARRIER"],
        "divergence_drivers": [r["name"] for r in results if r["role"] == "DIVERGENCE_DRIVER"],
        "saturated_base": [r["name"] for r in results if r["role"] == "SATURATED_BASE"],
        "variables": results,
    }


# =============================================================================
# 9. AUDIT DE ROBUSTESSE INTÉGRÉ (BRUIT 5 % + SOUS-FENÊTRE 80 %)
# =============================================================================

def robustness_audit(
    x_1d: np.ndarray,
    base_holographic: Dict[str, Any],
    cloud: Optional[np.ndarray] = None,
    noise_level: float = 0.05,
    seed: int = 0,
) -> Dict[str, Any]:
    """Vérifie la stabilité de l'état holographique sous bruit 5 % et sous-fenêtre 80 %."""
    n = len(x_1d)
    if n < 48 or float(np.std(x_1d)) < EPS:
        return {"status": "INSUFFICIENT_DATA", "verdict": "FRAGILE"}

    rng = np.random.default_rng(seed + 1337)
    x_noisy = x_1d + rng.normal(0.0, noise_level * float(np.std(x_1d)), size=n)
    c_noisy = None
    if cloud is not None and cloud.shape[0] == n:
        c_std = np.std(cloud, axis=0, keepdims=True)
        c_noisy = cloud + rng.normal(0.0, noise_level, size=cloud.shape) * np.maximum(c_std, EPS)

    state_noise = compute_holographic_state(x_noisy, cloud=c_noisy)

    cut = int(0.8 * n)
    c_sub = cloud[:cut] if (cloud is not None and cloud.shape[0] == n) else None
    state_sub = compute_holographic_state(x_1d[:cut], cloud=c_sub)

    def _rel_drift(a: Optional[float], b: Optional[float]) -> Optional[float]:
        if a is None or b is None:
            return None
        return abs(a - b) / max(abs(a), 0.5)

    d_base = base_holographic["anchors"]
    d_noi = state_noise["anchors"]
    d_sub = state_sub["anchors"]

    drifts = [
        _rel_drift(d_base["saturation"]["primary"], d_noi["saturation"]["primary"]),
        _rel_drift(d_base["divergence"]["primary"], d_noi["divergence"]["primary"]),
        _rel_drift(d_base["saturation"]["primary"], d_sub["saturation"]["primary"]),
        _rel_drift(d_base["divergence"]["primary"], d_sub["divergence"]["primary"]),
    ]
    valid_drifts = [d for d in drifts if d is not None]
    max_drift = float(max(valid_drifts)) if valid_drifts else 1.0
    state_preserved_noise = state_noise["state"] == base_holographic["state"]
    state_preserved_sub = state_sub["state"] == base_holographic["state"]

    if state_preserved_noise and state_preserved_sub and max_drift <= 0.25:
        verdict = "ROBUST"
    elif (state_preserved_noise or state_preserved_sub) and max_drift <= 0.45:
        verdict = "MODERATE"
    else:
        verdict = "FRAGILE"

    return {
        "status": "OK",
        "verdict": verdict,
        "noise_level": noise_level,
        "max_relative_drift": round(max_drift, 4),
        "state_under_noise": state_noise["state"],
        "state_under_subwindow_80": state_sub["state"],
        "state_preserved_noise": state_preserved_noise,
        "state_preserved_subwindow": state_preserved_sub,
    }


# =============================================================================
# 10. ORCHESTRATEUR PRINCIPAL & SYNTHÈSE DE VERDICT
# =============================================================================


# =============================================================================
# 10B. MOTEURS DE DÉCOUVERTE TLOG (V3.0) :
#      1) Extraction d'Observable Fantôme (hors chaos / au-delà du linéaire)
#      2) Temps d'Avance Holographique Causal (zéro fuite du futur)
#      3) Empreinte & Cartographie d'Universalité Inter-Domaines
# =============================================================================

def _takens_ar_vs_geom_predict(
    x: np.ndarray,
    embed_m: int = 4,
    tau: int = 1,
    k_neighbors: int = 8,
    theiler: int = 8,
    ridge: float = 1e-2,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, float, float]:
    """Compare un prédicteur linéaire AR(m) ridge et un prédicteur géométrique
    local k-NN dans l'espace des phases de Takens (avec exclusion de Theiler stricte).
    Retourne (y_true, y_pred_lin, y_pred_geom, r2_lin, r2_geom).
    """
    x = np.asarray(x, dtype=np.float64)
    n = len(x)
    # Standardize
    mu = float(np.mean(x))
    sd = float(np.std(x))
    if sd < EPS:
        z = np.zeros(0, dtype=np.float64)
        return z, z, z, 0.0, 0.0
    xs = (x - mu) / sd

    span = (embed_m - 1) * tau + 1
    m_pts = n - span
    if m_pts < 40:
        z = np.zeros(0, dtype=np.float64)
        return z, z, z, 0.0, 0.0

    # Cap points for speed while keeping chronological order
    step = max(1, m_pts // 320)
    idx_list = np.arange(0, m_pts, step)
    n_eff = len(idx_list)

    X = np.empty((n_eff, embed_m), dtype=np.float64)
    y_true = np.empty(n_eff, dtype=np.float64)
    for j in range(embed_m):
        X[:, j] = xs[idx_list + j * tau]
    y_true[:] = xs[idx_list + (embed_m - 1) * tau + 1]

    # 1) Linear AR(m) predictor via leave-one-block-out (respecting Theiler window)
    # Fast global ridge fit + exact block-out proxy via 5-fold chronological CV
    n_folds = 5
    fold_size = max(1, n_eff // n_folds)
    y_pred_lin = np.empty(n_eff, dtype=np.float64)
    Xb = np.column_stack([X, np.ones(n_eff, dtype=np.float64)])
    reg = np.eye(embed_m + 1, dtype=np.float64) * ridge
    reg[-1, -1] = 0.0
    for f in range(n_folds):
        lo = f * fold_size
        hi = n_eff if f == n_folds - 1 else min(n_eff, (f + 1) * fold_size)
        mask = np.ones(n_eff, dtype=bool)
        mask[max(0, lo - 2):min(n_eff, hi + 2)] = False
        if int(np.sum(mask)) < embed_m + 4:
            y_pred_lin[lo:hi] = 0.0
            continue
        A = Xb[mask]
        b = y_true[mask]
        w = np.linalg.solve(A.T @ A + reg, A.T @ b)
        y_pred_lin[lo:hi] = Xb[lo:hi] @ w

    # 2) Geometric local k-NN predictor in Takens space (strict Theiler exclusion)
    diff = X[:, None, :] - X[None, :, :]
    dist2 = np.sum(diff * diff, axis=2)
    idx_orig = idx_list
    theiler_mask = np.abs(idx_orig[:, None] - idx_orig[None, :]) <= theiler
    dist2[theiler_mask] = np.inf

    k_eff = max(3, min(k_neighbors, n_eff - 2 * theiler - 2))
    if k_eff < 3:
        return y_true, y_pred_lin, y_pred_lin.copy(), 0.0, 0.0

    nn_idx = np.argpartition(dist2, kth=k_eff - 1, axis=1)[:, :k_eff]
    rows = np.arange(n_eff)[:, None]
    nn_d = np.sqrt(np.maximum(dist2[rows, nn_idx], 1e-12))
    # Inverse-distance Gaussian kernel weights
    med_d = np.median(nn_d, axis=1, keepdims=True)
    weights = np.exp(-0.5 * (nn_d / np.maximum(med_d, 1e-6)) ** 2)
    weights = weights / np.maximum(np.sum(weights, axis=1, keepdims=True), 1e-12)
    y_pred_geom = np.sum(weights * y_true[nn_idx], axis=1)

    ss_tot = float(np.sum((y_true - np.mean(y_true)) ** 2))
    if ss_tot < EPS:
        return y_true, y_pred_lin, y_pred_geom, 0.0, 0.0
    r2_lin = float(1.0 - np.sum((y_true - y_pred_lin) ** 2) / ss_tot)
    r2_geom = float(1.0 - np.sum((y_true - y_pred_geom) ** 2) / ss_tot)
    return y_true, y_pred_lin, y_pred_geom, r2_lin, r2_geom


def extract_phantom_observable(
    x: np.ndarray,
    embed_m: int = 4,
    n_surrogates: int = 10,
    seed: int = 0,
) -> Dict[str, Any]:
    """Moteur Découverte 1 : Extrait une nouvelle observable ('observable fantôme')
    correspondant à l'information géométrique non-linéaire pure au-delà de toute
    structure linéaire (AR / spectre de puissance), validée contre surrogats IAAFT.
    """
    x = np.asarray(x, dtype=np.float64)
    n = len(x)
    if n < 80 or float(np.std(x)) < EPS:
        return {"status": "INSUFFICIENT_LENGTH", "verdict": "NO_PHANTOM_SIGNAL"}

    tau = max(1, min(estimate_delay_lag(x, max_lag=max(2, n // 20)), 8))
    theiler = max(4, min(tau * 3, n // 15))

    y_true, y_lin, y_geom, r2_lin, r2_geom = _takens_ar_vs_geom_predict(
        x, embed_m=embed_m, tau=tau, k_neighbors=8, theiler=theiler
    )
    if len(y_true) < 30:
        return {"status": "INSUFFICIENT_LENGTH", "verdict": "NO_PHANTOM_SIGNAL"}

    gain_real = r2_geom - r2_lin
    phantom_series = y_geom - y_lin
    phantom_energy = float(np.var(phantom_series) / max(float(np.var(y_true)), EPS))

    # Validate against IAAFT surrogates (exact linear spectrum + amplitude distribution)
    rng = np.random.default_rng(seed + 7103)
    null_gains: List[float] = []
    for _ in range(max(6, n_surrogates)):
        surr = iaaft_surrogate(x, rng=rng, max_iter=18)
        _, _, _, r2_l_s, r2_g_s = _takens_ar_vs_geom_predict(
            surr, embed_m=embed_m, tau=tau, k_neighbors=8, theiler=theiler
        )
        null_gains.append(r2_g_s - r2_l_s)

    null_arr = np.asarray(null_gains, dtype=np.float64)
    null_mean = float(np.mean(null_arr))
    null_std = float(np.std(null_arr))
    z_phantom = float((gain_real - null_mean) / max(null_std, 1e-4))
    p_phantom = float((1 + int(np.sum(null_arr >= gain_real))) / (len(null_arr) + 1))

    # Local nonlinear predictability envelope (rolling window of 15 points)
    w_loc = min(15, max(5, len(y_true) // 10))
    err_lin = (y_true - y_lin) ** 2
    err_geom = (y_true - y_geom) ** 2
    kernel = np.ones(w_loc, dtype=np.float64) / w_loc
    loc_gain = np.convolve(err_lin - err_geom, kernel, mode="same")

    extracted = bool(gain_real > 0.03 and z_phantom >= 2.0 and p_phantom <= 0.12)
    verdict = "PHANTOM_EXTRACTED" if extracted else "NO_PHANTOM_SIGNAL"

    return {
        "status": "OK",
        "verdict": verdict,
        "tau": int(tau),
        "embed_m": int(embed_m),
        "r2_linear": round(r2_lin, 4),
        "r2_geometric": round(r2_geom, 4),
        "nonlinear_predictability_gain": round(gain_real, 4),
        "null_iaaft_gain_mean": round(null_mean, 4),
        "z_phantom": round(z_phantom, 3),
        "p_phantom": round(p_phantom, 4),
        "phantom_energy_ratio": round(phantom_energy, 4),
        "n_extracted_points": int(len(phantom_series)),
        "phantom_series": [round(float(v), 5) for v in phantom_series],
        "local_info_envelope": [round(float(v), 5) for v in loc_gain],
    }


def causal_early_warning(
    x: np.ndarray,
    control: Optional[np.ndarray] = None,
    cloud: Optional[np.ndarray] = None,
    window: Optional[int] = None,
    step: Optional[int] = None,
    z_thresh: float = 3.0,
) -> Dict[str, Any]:
    """Moteur Découverte 2 : Mesure le 'temps d'avance holographique' de manière
    STRICTEMENT CAUSALE (à chaque instant t, n'utilise que [t - W + 1 .. t], zéro fuite
    du futur). Compare l'instant d'alerte de la géométrie profonde (cisaillement Δ et
    ancre profonde) à l'instant d'alerte de surface classique (moyenne / écart-type).
    """
    x = np.asarray(x, dtype=np.float64)
    n = len(x)
    if n < 120:
        return {"status": "INSUFFICIENT_LENGTH", "verdict": "NO_CAUSAL_ALERT"}

    ctrl_arr: Optional[np.ndarray] = None
    if control is not None and len(control) == n:
        c = np.asarray(control, dtype=np.float64)
        order = np.argsort(c, kind="mergesort")
        x = x[order]
        ctrl_arr = c[order]
        if cloud is not None and cloud.shape[0] == n:
            cloud = cloud[order]

    w = window if window is not None else max(48, min(110, n // 5))
    st = step if step is not None else max(4, (n - w) // 36)
    end_indices = list(range(w, n + 1, st))
    if len(end_indices) < 10:
        return {"status": "INSUFFICIENT_LENGTH", "verdict": "NO_CAUSAL_ALERT"}

    means = np.empty(len(end_indices), dtype=np.float64)
    stds = np.empty(len(end_indices), dtype=np.float64)
    deltas = np.empty(len(end_indices), dtype=np.float64)
    d_divs = np.empty(len(end_indices), dtype=np.float64)
    d_sats = np.empty(len(end_indices), dtype=np.float64)

    for idx_w, end_i in enumerate(end_indices):
        seg = x[end_i - w:end_i]
        means[idx_w] = float(np.mean(seg))
        stds[idx_w] = float(np.std(seg))
        d_sat = higuchi_fd(seg)
        if not np.isfinite(d_sat):
            d_sat = 1.5
        if cloud is not None and cloud.shape[0] == n and cloud.shape[1] >= 2:
            seg_cloud = cloud[end_i - w:end_i]
            d_div = levina_bickel_mle(seg_cloud, k=min(8, max(3, w // 12)), theiler=2)
        else:
            tau = max(1, min(estimate_delay_lag(seg, max_lag=max(2, w // 12)), 4))
            emb = takens_embed(seg, m=4, tau=tau)
            d_div = levina_bickel_mle(emb, k=min(8, max(3, len(emb) // 10)), theiler=max(2, tau * 2)) if len(emb) >= 20 else d_sat
        if not np.isfinite(d_div):
            d_div = d_sat
        d_sats[idx_w] = d_sat
        d_divs[idx_w] = d_div
        deltas[idx_w] = d_div - d_sat

    # Strictly causal baseline = first 30% of windows (minimum 4 windows)
    n_base = max(4, int(0.30 * len(end_indices)))
    def _robust_z(arr: np.ndarray) -> np.ndarray:
        base = arr[:n_base]
        med = float(np.median(base))
        mad = float(np.median(np.abs(base - med))) * 1.4826
        sd = float(np.std(base))
        scale = max(mad, sd * 0.75, 1e-4)
        return np.abs(arr - med) / scale

    z_mean = _robust_z(means)
    z_std = _robust_z(stds)
    z_surface = np.maximum(z_mean, z_std)
    z_holo = np.maximum(_robust_z(deltas), _robust_z(d_divs))

    # Sustained alert = 2 consecutive windows > z_thresh after baseline
    def _first_sustained(z_arr: np.ndarray) -> Optional[int]:
        for k in range(n_base, len(z_arr) - 1):
            if z_arr[k] > z_thresh and z_arr[k + 1] > z_thresh:
                return k
        return None

    k_surf = _first_sustained(z_surface)
    k_holo = _first_sustained(z_holo)

    t_surf = int(end_indices[k_surf] - 1) if k_surf is not None else None
    t_holo = int(end_indices[k_holo] - 1) if k_holo is not None else None
    c_surf = float(ctrl_arr[t_surf]) if (ctrl_arr is not None and t_surf is not None) else None
    c_holo = float(ctrl_arr[t_holo]) if (ctrl_arr is not None and t_holo is not None) else None

    lead_steps: Optional[int] = None
    lead_control: Optional[float] = None
    if t_holo is not None and t_surf is not None:
        lead_steps = t_surf - t_holo
        if c_surf is not None and c_holo is not None:
            lead_control = c_surf - c_holo
        if lead_steps > 0:
            verdict = "HOLOGRAPHIC_LEAD_CONFIRMED"
        elif lead_steps == 0:
            verdict = "SIMULTANEOUS_ALERT"
        else:
            verdict = "SURFACE_FIRST"
    elif t_holo is not None and t_surf is None:
        verdict = "HOLOGRAPHIC_ONLY_ALERT"
    elif t_surf is not None and t_holo is None:
        verdict = "SURFACE_ONLY_ALERT"
    else:
        verdict = "NO_CAUSAL_ALERT"

    return {
        "status": "OK",
        "verdict": verdict,
        "window_size": int(w),
        "step": int(st),
        "n_windows": int(len(end_indices)),
        "baseline_windows": int(n_base),
        "z_threshold": float(z_thresh),
        "t_holographic_alert": t_holo,
        "t_surface_alert": t_surf,
        "control_holographic_alert": round(c_holo, 5) if c_holo is not None else None,
        "control_surface_alert": round(c_surf, 5) if c_surf is not None else None,
        "lead_steps": lead_steps,
        "lead_control": round(lead_control, 5) if lead_control is not None else None,
        "max_z_holographic": round(float(np.max(z_holo[n_base:])), 3),
        "max_z_surface": round(float(np.max(z_surface[n_base:])), 3),
    }



# =============================================================================
# 10C. SPECTRE DE TRANSITIONS MULTI-ORDRES (5 ORDRES : k = 0, 1, 2, 3, 4)
#      AVANT / APRÈS + MULTI-RUPTURES + AUTOPSIE DES FAUX POSITIFS / NÉGATIFS
# =============================================================================

def _local_poly_derivatives(
    c: np.ndarray,
    y: np.ndarray,
    split_idx: int,
    half_win: int,
    deg: int = 4,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Estime hiérarchiquement les 5 ordres (k=0..4 : valeur, pente, courbure,
    secousse/jerk, snap) à gauche (avant) et à droite (après) de `split_idx`.
    L'estimation hiérarchique (degré k pour l'ordre k, avec k=0 évalué par degré 1)
    évite que les termes d'ordre élevé (u^3, u^4) ne déstabilisent la pente (O1) ou
    le niveau (O0) sur des fenêtres courtes.
    """
    n = len(y)
    lo = max(0, split_idx - half_win)
    hi = min(n, split_idx + half_win)
    c0 = 0.5 * (c[split_idx - 1] + c[split_idx])
    span = max(float(c[hi - 1] - c[lo]) * 0.5, EPS)
    u_l = (c[lo:split_idx] - c0) / span
    u_r = (c[split_idx:hi] - c0) / span
    y_l = y[lo:split_idx]
    y_r = y[split_idx:hi]

    d_left = np.zeros(5, dtype=np.float64)
    d_right = np.zeros(5, dtype=np.float64)
    z_jump = np.zeros(5, dtype=np.float64)
    facts = [1.0, 1.0, 2.0, 6.0, 24.0]
    order_scale = [1.0, 1.5, 4.0, 12.0, 36.0]

    for k in range(5):
        dk = min(max(1, k), deg, max(1, min(len(u_l), len(u_r)) - 2))
        Vl = np.vander(u_l, N=dk + 1, increasing=True)
        Vr = np.vander(u_r, N=dk + 1, increasing=True)
        reg = np.diag([1e-5 * (5.0 ** j) for j in range(dk + 1)])
        cl = np.linalg.solve(Vl.T @ Vl + reg, Vl.T @ y_l)
        cr = np.linalg.solve(Vr.T @ Vr + reg, Vr.T @ y_r)
        rl = y_l - Vl @ cl
        rr = y_r - Vr @ cr
        sp_err = math.sqrt(0.5 * (float(np.mean(rl * rl)) + float(np.mean(rr * rr)))) + 1e-4
        val_l = float(cl[k] * facts[k]) if k <= dk else 0.0
        val_r = float(cr[k] * facts[k]) if k <= dk else 0.0
        d_left[k] = val_l
        d_right[k] = val_r
        z_jump[k] = abs(val_r - val_l) / (sp_err * order_scale[k])
    return d_left, d_right, z_jump


def _multiorder_profile(
    c: np.ndarray,
    y: np.ndarray,
    half_win: int,
    step: int,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    n = len(y)
    margin = max(half_win, int(0.08 * n))
    idxs = np.arange(margin, n - margin, step, dtype=int)
    if len(idxs) == 0:
        return idxs, np.zeros((0, 5)), np.zeros((0, 5)), np.zeros((0, 5))
    z_mat = np.zeros((len(idxs), 5), dtype=np.float64)
    dl_mat = np.zeros((len(idxs), 5), dtype=np.float64)
    dr_mat = np.zeros((len(idxs), 5), dtype=np.float64)
    for i, sp in enumerate(idxs):
        dl, dr, zj = _local_poly_derivatives(c, y, int(sp), half_win=half_win, deg=4)
        dl_mat[i] = dl
        dr_mat[i] = dr
        z_mat[i] = zj
    return idxs, z_mat, dl_mat, dr_mat


def _estimate_robust_ar1_phi(y: np.ndarray) -> Tuple[float, float]:
    """Estime de façon robuste l'autocorrélation locale AR(1) phi_1 et l'écart-type
    d'innovation sigma_innov sans être biaisé par un coude (kink) ou un saut isolé.
    Utilise l'identité exacte AR(1) : Var(Δ²e) / Var(Δe) = 3 - phi_1.
    """
    n = len(y)
    if n < 16:
        return 0.0, max(float(np.std(y)) * 0.5, 1e-4)
    dy = np.diff(y)
    # Centrage par quartile pour annuler les pentes constantes par morceaux (kinks)
    q = max(4, len(dy) // 4)
    dy_c = np.empty_like(dy)
    for start in range(0, len(dy), q):
        seg = dy[start:start + q]
        dy_c[start:start + q] = seg - float(np.median(seg))
    d2 = np.diff(y, n=2)
    mad_d1 = float(np.median(np.abs(dy_c))) * 1.4826
    mad_d2 = float(np.median(np.abs(d2 - float(np.median(d2))))) * 1.4826
    if mad_d1 < 1e-8:
        return 0.0, 1e-4
    ratio = (mad_d2 / mad_d1) ** 2
    phi_hat = float(np.clip(3.0 - ratio, 0.0, 0.93))
    sigma_innov = max(mad_d1 * math.sqrt((1.0 + phi_hat) / 2.0), 1e-4)
    return phi_hat, sigma_innov


def _smooth_plus_ar1_null(
    c: np.ndarray,
    y: np.ndarray,
    rng: np.random.Generator,
    phi_hat: float,
    sigma_innov: float,
) -> np.ndarray:
    """Substitut nul lisse (polynôme degré 2 global) + bruit AR(1) calibré sur
    (phi_hat, sigma_innov) pour éliminer les faux positifs sur séries autocorrélées
    tout en préservant la sensibilité maximale aux coudes et transitions continues.
    """
    u = (c - float(np.mean(c))) / max(float(np.std(c)), EPS)
    V = np.vander(u, N=3, increasing=True)
    coef, _, _, _ = np.linalg.lstsq(V, y, rcond=None)
    trend = V @ coef
    n = len(y)
    if phi_hat < 0.05:
        noise = rng.normal(0.0, sigma_innov, size=n)
    else:
        burn = 40
        eps = rng.normal(0.0, sigma_innov, size=n + burn)
        ar = np.empty(n + burn, dtype=np.float64)
        ar[0] = eps[0] / math.sqrt(max(1.0 - phi_hat * phi_hat, 0.05))
        for i in range(1, n + burn):
            ar[i] = phi_hat * ar[i - 1] + eps[i]
        noise = ar[burn:]
    return trend + noise


def _smooth_plus_iaaft_null(c: np.ndarray, y: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Alias rétro-compatible redirigeant vers le nul AR(1) calibré."""
    phi_hat, sigma_innov = _estimate_robust_ar1_phi(y)
    return _smooth_plus_ar1_null(c, y, rng, phi_hat, sigma_innov)


def scan_multiorder_transitions(
    control: Sequence[float],
    y: Sequence[float],
    max_ruptures: int = 4,
    n_null: int = 35,
    alpha: float = 0.05,
    seed: int = 0,
    half_win_override: Optional[int] = None,
) -> Dict[str, Any]:
    """Détecteur multi-ordres (5 ordres k=0..4 avant/après) et multi-ruptures sur
    un axe de contrôle, calibré sur nul AR(1) local avec autopsie épistémique.
    """
    c_raw = np.asarray(control, dtype=np.float64).ravel()
    y_raw = np.asarray(y, dtype=np.float64).ravel()
    mask = np.isfinite(c_raw) & np.isfinite(y_raw)
    c = c_raw[mask]
    yv = y_raw[mask]
    n = len(yv)
    if n < 36 or float(np.std(yv)) < EPS or float(np.std(c)) < EPS:
        return {"status": "INSUFFICIENT_LENGTH", "verdict": "NO_EVIDENCE", "ruptures": [], "significant_ruptures": []}

    order = np.argsort(c, kind="mergesort")
    c = c[order]
    yv = (yv[order] - float(np.mean(yv))) / max(float(np.std(yv)), EPS)

    if half_win_override is not None:
        half_win = int(max(6, min(half_win_override, n // 3 - 2)))
    else:
        half_win = max(12, min(40, n // 8))
    step = max(1, (n - 2 * half_win) // 85)
    idxs, z_real, dl_real, dr_real = _multiorder_profile(c, yv, half_win=half_win, step=step)
    if len(idxs) < 5:
        return {"status": "INSUFFICIENT_LENGTH", "verdict": "NO_EVIDENCE", "ruptures": [], "significant_ruptures": []}

    phi_hat, sigma_innov = _estimate_robust_ar1_phi(yv)
    rng = np.random.default_rng(seed + 9127)
    null_max = np.zeros((n_null, 5), dtype=np.float64)
    for b in range(n_null):
        yn = _smooth_plus_ar1_null(c, yv, rng, phi_hat, sigma_innov)
        _, zn, _, _ = _multiorder_profile(c, yn, half_win=half_win, step=step)
        null_max[b] = np.max(zn, axis=0)

    null_p95 = np.percentile(null_max, 95, axis=0)
    null_med = np.median(null_max, axis=0)
    null_std = np.maximum(np.std(null_max, axis=0), 1e-4)

    excess_mat = (z_real - null_p95[None, :]) / np.maximum(null_std[None, :], 0.25)
    composite = np.max(excess_mat, axis=1)

    min_sep_pts = max(3, int(round(half_win * 1.1 / max(step, 1))))
    order_peaks = np.argsort(composite)[::-1]
    selected_pos: List[int] = []
    for pos in order_peaks:
        if len(selected_pos) >= max_ruptures:
            break
        if all(abs(int(pos) - p) >= min_sep_pts for p in selected_pos):
            selected_pos.append(int(pos))
    selected_pos.sort()

    order_names = [
        "O0_niveau",
        "O1_pente_2e_ordre",
        "O2_courbure",
        "O3_secousse_jerk",
        "O4_snap_regularite",
    ]

    ruptures: List[Dict[str, Any]] = []
    for pos in selected_pos:
        sp = int(idxs[pos])
        z_vec = z_real[pos]
        p_vec = [
            float((1 + int(np.sum(null_max[:, k] >= z_vec[k]))) / (n_null + 1))
            for k in range(5)
        ]
        sig_orders = [
            k for k in range(5)
            if p_vec[k] <= alpha and z_vec[k] > max(float(null_p95[k]) * 1.15, float(null_med[k]) + 2.5 * float(null_std[k]))
        ]
        dom_k = int(np.argmax(excess_mat[pos]))
        is_sig = len(sig_orders) > 0

        o0_sig = 0 in sig_orders
        higher_sig = any(k >= 1 for k in sig_orders)
        if is_sig and o0_sig and higher_sig:
            epistemic_class = "RUPTURE_MULTI_ORDRE_CONFIRMEE"
        elif is_sig and o0_sig:
            epistemic_class = "RUPTURE_ORDRE_0_DISCONTINUE"
        elif is_sig and higher_sig:
            epistemic_class = "MASQUAGE_D_ORDRE_TRANSITION_CONTINUE"
        elif any(p_vec[k] <= 0.15 and z_vec[k] > float(null_med[k]) + 1.5 * float(null_std[k]) for k in range(5)):
            epistemic_class = "CANDIDAT_AMBIGU_INFORMATION_LATENTE_POSSIBLE"
        else:
            epistemic_class = "ARTEFACT_STOCHASTIQUE_REJETE"

        ruptures.append({
            "split_index": sp,
            "control_value": round(float(0.5 * (c[sp - 1] + c[sp])), 5),
            "significant": is_sig,
            "dominant_order": dom_k,
            "dominant_order_name": order_names[dom_k],
            "significant_orders": sig_orders,
            "epistemic_classification": epistemic_class,
            "orders_before": [round(float(v), 4) for v in dl_real[pos]],
            "orders_after": [round(float(v), 4) for v in dr_real[pos]],
            "z_jump_by_order": [round(float(v), 3) for v in z_vec],
            "p_value_by_order": [round(float(v), 4) for v in p_vec],
            "null_p95_by_order": [round(float(v), 3) for v in null_p95],
        })

    sig_ruptures = [r for r in ruptures if r["significant"]]
    verdict = "MULTI_ORDER_RUPTURES_DETECTED" if sig_ruptures else "NO_EVIDENCE"

    return {
        "status": "OK",
        "verdict": verdict,
        "n_used": n,
        "half_window": int(half_win),
        "estimated_null_phi1": round(float(phi_hat), 4),
        "n_significant_ruptures": len(sig_ruptures),
        "order_names": order_names,
        "ruptures": ruptures,
        "significant_ruptures": sig_ruptures,
    }


def scan_multiorder_per_estimator(
    control: Sequence[float],
    x: Sequence[float],
    cloud: Optional[np.ndarray] = None,
    n_windows: int = 64,
    n_null: int = 24,
    seed: int = 0,
) -> Dict[str, Any]:
    """Applique le spectre multi-ordres (5 ordres k=0..4 avant/après) NON SEULEMENT
    sur le signal brut, mais aussi sur la trajectoire glissante de CHAQUE estimateur
    TLog (Higuchi/d_sat, TwoNN/d_crit, Levina-Bickel/d_div, cisaillement Δ) ET sur
    le contrepoids nul spectral (SpectralBeta, SampleEn).
    """
    c_raw = np.asarray(control, dtype=np.float64).ravel()
    x_raw = np.asarray(x, dtype=np.float64).ravel()
    mask = np.isfinite(c_raw) & np.isfinite(x_raw)
    c = c_raw[mask]
    xv = x_raw[mask]
    n = len(xv)
    if n < 120:
        return {"status": "INSUFFICIENT_LENGTH", "estimators": {}}

    order = np.argsort(c, kind="mergesort")
    c = c[order]
    xv = xv[order]
    cld = cloud[mask][order] if (cloud is not None and cloud.shape[0] == len(x_raw)) else None

    w = max(44, min(110, n // 4))
    n_win = min(n_windows, max(54, (n - w) // 2))
    starts = np.linspace(0, n - w, n_win).astype(int)
    starts = np.unique(starts)
    if len(starts) < 52:
        return {"status": "INSUFFICIENT_LENGTH", "estimators": {}}

    c_mid = np.empty(len(starts), dtype=np.float64)
    traj = {
        "d_sat_higuchi": np.empty(len(starts), dtype=np.float64),
        "d_crit_twonn": np.empty(len(starts), dtype=np.float64),
        "d_div_lb": np.empty(len(starts), dtype=np.float64),
        "delta_shear": np.empty(len(starts), dtype=np.float64),
        "null_spectral_beta": np.empty(len(starts), dtype=np.float64),
        "null_sample_entropy": np.empty(len(starts), dtype=np.float64),
    }

    for i, st in enumerate(starts):
        seg = xv[st:st + w]
        c_mid[i] = float(np.median(c[st:st + w]))
        d_sat = higuchi_fd(seg)
        if not np.isfinite(d_sat):
            d_sat = 1.5
        if cld is not None and cld.shape[1] >= 2:
            sub_c = cld[st:st + w]
        else:
            tau = max(1, min(estimate_delay_lag(seg, max_lag=4), 4))
            sub_c = takens_embed(seg, m=4, tau=tau)
        d_crit = twonn_dimension(sub_c, theiler=2) if len(sub_c) >= 16 else d_sat
        d_div = levina_bickel_mle(sub_c, k=min(8, max(3, len(sub_c) // 8)), theiler=2) if len(sub_c) >= 16 else d_sat
        if not np.isfinite(d_crit):
            d_crit = d_sat
        if not np.isfinite(d_div):
            d_div = d_sat
        nb = spectral_beta_null(seg)
        beta_v = nb.get("beta")
        se_v = sample_entropy(seg, max_n=min(120, len(seg)))
        traj["d_sat_higuchi"][i] = d_sat
        traj["d_crit_twonn"][i] = min(d_crit, 12.0)
        traj["d_div_lb"][i] = min(d_div, 12.0)
        traj["delta_shear"][i] = min(d_div, 12.0) - d_sat
        traj["null_spectral_beta"][i] = float(beta_v) if (beta_v is not None and np.isfinite(beta_v)) else 0.0
        traj["null_sample_entropy"][i] = float(se_v) if np.isfinite(se_v) else 0.0

    per_est: Dict[str, Any] = {}
    for k_name, series in traj.items():
        res_k = scan_multiorder_transitions(c_mid, series, max_ruptures=3, n_null=n_null, seed=seed + 31)
        per_est[k_name] = {
            "verdict": res_k.get("verdict"),
            "n_significant_ruptures": res_k.get("n_significant_ruptures", 0),
            "significant_ruptures": res_k.get("significant_ruptures", []),
        }

    # Cross-estimator consensus vs null counterweight
    est_sigs = [k for k in ("d_sat_higuchi", "d_crit_twonn", "d_div_lb", "delta_shear") if per_est[k]["n_significant_ruptures"] > 0]
    null_sigs = [k for k in ("null_spectral_beta", "null_sample_entropy") if per_est[k]["n_significant_ruptures"] > 0]
    if est_sigs and not null_sigs:
        cross_verdict = "STRUCTURAL_TRANSITION_NULL_INVARIANT"
    elif est_sigs and null_sigs:
        cross_verdict = "FULL_SPECTRUM_AND_GEOMETRY_TRANSITION"
    elif (not est_sigs) and null_sigs:
        cross_verdict = "SPECTRAL_NULL_SHIFT_ONLY"
    else:
        cross_verdict = "NO_ESTIMATOR_RUPTURE"

    return {
        "status": "OK",
        "window_size": int(w),
        "n_windows": int(len(starts)),
        "cross_estimator_verdict": cross_verdict,
        "estimators_with_rupture": est_sigs,
        "null_counterweights_with_rupture": null_sigs,
        "estimators": per_est,
    }


def audit_ambiguity(
    res: Dict[str, Any],
    expected_rupture: Optional[bool] = None,
) -> Dict[str, Any]:
    """Autopsie épistémique TLog : analyse les désaccords entre surface,
    profondeur holographique, ordre 0 et ordres supérieurs (1..4) pour distinguer
    un véritable artefact stochastique d'une information latente non étiquetée
    ou d'un masquage d'ordre.
    """
    v = res.get("verdict") or {}
    ic = res.get("information_chaos") or {}
    mo = res.get("multiorder_transitions") or {}
    ph = res.get("phantom_observable") or {}
    ew = res.get("causal_early_warning") or {}
    holo = res.get("holographic") or {}

    o0_alert = v.get("transition_verdict") == "REGIME_CHANGE"
    mo_sigs = mo.get("significant_ruptures") or []
    higher_only = any((0 not in r.get("significant_orders", [])) for r in mo_sigs)
    nl_ratio = float(ic.get("nonlinear_information_ratio") or 0.0)
    z_nl = float(ic.get("z_nonlinear") or 0.0)
    has_phantom = ph.get("verdict") == "PHANTOM_EXTRACTED"
    delta = float((holo.get("non_convergence") or {}).get("spectral_gap_delta") or 0.0)

    findings: List[str] = []
    reclassification = "COHERENT"

    if (not o0_alert) and len(mo_sigs) > 0:
        reclassification = "FAUX_NEGATIF_ORDRE_0_MASQUAGE_ORDRE_SUPERIEUR"
        findings.append(
            f"Le détecteur d'ordre 0 conclut NO_EVIDENCE mais {len(mo_sigs)} rupture(s) "
            f"significative(s) apparaissent aux ordres 1..4 (transition continue / coude)."
        )
    elif o0_alert and expected_rupture is False:
        if has_phantom or z_nl >= 2.5 or delta > 3.5:
            reclassification = "FAUX_POSITIF_REQUALIFIE_EN_INFORMATION_LATENTE"
            findings.append(
                "Alerte sur cas supposé négatif mais soutenue par une structure non-linéaire "
                f"ou une tension holographique forte (z_NL={z_nl:.2f}, Δ={delta:.2f})."
            )
        else:
            reclassification = "ARTEFACT_STOCHASTIQUE_CONFIRME"
            findings.append(
                "Alerte non soutenue par une observable fantôme ni par un excès non-linéaire IAAFT."
            )
    elif ew.get("verdict") == "SURFACE_ONLY_ALERT" and (ew.get("max_z_holographic") or 0.0) < 3.0 and nl_ratio < 0.10:
        reclassification = "FAUX_POSITIF_SURFACE_FILTRE_PAR_HOLOGRAPHIE"
        findings.append(
            "La surface (μ/σ) a déclenché une alerte mais la géométrie profonde et le test IAAFT "
            "confirment l'absence de changement de dynamique interne."
        )
    elif has_phantom and not o0_alert:
        reclassification = "INFORMATION_NON_LINEAIRE_SANS_RUPTURE_DE_NIVEAU"
        findings.append(
            f"Aucune marche de niveau, mais une observable fantôme réelle a été extraite (ΔR²_NL={ph.get('nonlinear_predictability_gain')})."
        )
    else:
        findings.append("Accord cohérent entre la géométrie de surface, les ordres supérieurs et le nul IAAFT.")

    return {
        "status": "OK",
        "reclassification": reclassification,
        "o0_alert": o0_alert,
        "n_multiorder_ruptures": len(mo_sigs),
        "higher_order_only_present": higher_only,
        "phantom_extracted": has_phantom,
        "findings": findings,
    }


# =============================================================================
# 9G. MOTEUR DÉCOUVERTE 5 (v5.0) : PYRAMIDE MULTI-ÉCHELLES MICRO <-> MACRO
#     + PERCOLATION ASCENDANTE DES RUPTURES SILENCIEUSES
# =============================================================================

def scan_multiscale_pyramid(
    control: Sequence[float],
    y: Sequence[float],
    n_null: int = 24,
    alpha: float = 0.05,
    seed: int = 0,
) -> Dict[str, Any]:
    """Balaye la série sur une pyramide de 3 échelles emboîtées (MICRO, MESO, MACRO)
    avec le spectre 5 ordres calibré AR(1) et détecte :
      - les micro-fractures isolées (MICRO_ISOLATED_FRACTURE),
      - les cascades de percolation ascendante (MICRO_PRECURSOR_CASCADE -> MESO/MACRO),
      - les basculements tectoniques silencieux (MACRO_SILENT_TECTONIC, invisibles en micro O0).
    """
    c_raw = np.asarray(control, dtype=np.float64).ravel()
    y_raw = np.asarray(y, dtype=np.float64).ravel()
    mask = np.isfinite(c_raw) & np.isfinite(y_raw)
    c = c_raw[mask]
    yv = y_raw[mask]
    n = len(yv)
    if n < 80 or float(np.std(yv)) < EPS or float(np.std(c)) < EPS:
        return {"status": "INSUFFICIENT_LENGTH", "scales": {}, "percolation_cascades": [], "silent_macro_ruptures": []}

    order = np.argsort(c, kind="mergesort")
    c = c[order]
    yv = yv[order]
    c_span = max(float(c[-1] - c[0]), EPS)

    # 3 échelles adaptatives bien séparées
    w_micro = max(7, min(14, n // 22))
    w_meso = max(w_micro + 6, min(36, n // 9))
    w_macro = max(w_meso + 10, min(88, n // 4))

    scale_specs = [
        ("MICRO", w_micro, 8),
        ("MESO", w_meso, 5),
        ("MACRO", w_macro, 3),
    ]
    scales_out: Dict[str, Any] = {}
    for s_idx, (sname, hw, max_r) in enumerate(scale_specs):
        if n < 3 * hw + 10:
            scales_out[sname] = {"status": "SKIPPED_TOO_SHORT", "half_window": hw, "significant_ruptures": []}
            continue
        res_s = scan_multiorder_transitions(
            c, yv, max_ruptures=max_r, n_null=n_null, alpha=alpha,
            seed=seed + 131 * (s_idx + 1), half_win_override=hw,
        )
        scales_out[sname] = {
            "status": res_s.get("status", "OK"),
            "half_window": int(hw),
            "estimated_null_phi1": res_s.get("estimated_null_phi1"),
            "n_significant": res_s.get("n_significant_ruptures", 0),
            "significant_ruptures": res_s.get("significant_ruptures", []),
        }

    micro_r = scales_out.get("MICRO", {}).get("significant_ruptures", [])
    meso_r = scales_out.get("MESO", {}).get("significant_ruptures", [])
    macro_r = scales_out.get("MACRO", {}).get("significant_ruptures", [])

    lead_window = 0.14 * c_span
    near_window = 0.06 * c_span

    cascades: List[Dict[str, Any]] = []
    precursor_micro_vals = set()
    for target_scale, target_list in (("MESO", meso_r), ("MACRO", macro_r)):
        for tr in target_list:
            tc = float(tr["control_value"])
            precursors = [
                mr for mr in micro_r
                if (tc - lead_window) <= float(mr["control_value"]) <= (tc + 0.02 * c_span)
            ]
            if precursors:
                earliest = min(float(mr["control_value"]) for mr in precursors)
                for mr in precursors:
                    precursor_micro_vals.add(mr["control_value"])
                cascades.append({
                    "target_scale": target_scale,
                    "target_control": round(tc, 5),
                    "target_dominant_order": tr["dominant_order_name"],
                    "n_micro_precursors": len(precursors),
                    "earliest_micro_control": round(earliest, 5),
                    "causal_lead_span": round(max(0.0, tc - earliest), 5),
                    "precursor_controls": [mr["control_value"] for mr in precursors],
                })

    # Macro-ruptures silencieuses : visibles en MACRO mais absentes des sauts O0 en MICRO
    micro_o0_vals = [float(mr["control_value"]) for mr in micro_r if 0 in mr.get("significant_orders", [])]
    silent_macro: List[Dict[str, Any]] = []
    for mr in macro_r:
        mc = float(mr["control_value"])
        has_micro_o0 = any(abs(mc - uc) <= near_window for uc in micro_o0_vals)
        if not has_micro_o0:
            silent_macro.append({
                "control_value": mr["control_value"],
                "dominant_order": mr["dominant_order_name"],
                "significant_orders": mr["significant_orders"],
                "scale_role": "MACRO_SILENT_TECTONIC",
            })

    isolated_micro = [
        {
            "control_value": mr["control_value"],
            "dominant_order": mr["dominant_order_name"],
            "significant_orders": mr["significant_orders"],
            "scale_role": "MICRO_ISOLATED_FRACTURE",
        }
        for mr in micro_r
        if mr["control_value"] not in precursor_micro_vals
    ]

    # Densité de micro-ruptures dans le dernier quart (indicateur de fracturation prospective)
    c_split75 = float(c[0] + 0.75 * c_span)
    micro_tail = sum(1 for mr in micro_r if float(mr["control_value"]) >= c_split75)
    micro_early = max(1, len(micro_r) - micro_tail)
    tail_density_ratio = round(float((micro_tail / 0.25) / (micro_early / 0.75)), 3) if micro_r else 0.0

    if cascades and silent_macro:
        verdict = "MULTISCALE_PERCOLATION_AND_SILENT_MACRO"
    elif cascades:
        verdict = "MICRO_TO_MACRO_PERCOLATION_DETECTED"
    elif silent_macro:
        verdict = "MACRO_SILENT_TECTONIC_DETECTED"
    elif micro_r or meso_r or macro_r:
        verdict = "LOCALIZED_SCALE_RUPTURES"
    else:
        verdict = "NO_MULTISCALE_RUPTURE"

    return {
        "status": "OK",
        "verdict": verdict,
        "scales": scales_out,
        "counts": {
            "micro": len(micro_r),
            "meso": len(meso_r),
            "macro": len(macro_r),
            "percolation_cascades": len(cascades),
            "silent_macro": len(silent_macro),
            "isolated_micro": len(isolated_micro),
        },
        "percolation_cascades": cascades,
        "silent_macro_ruptures": silent_macro,
        "isolated_micro_fractures": isolated_micro,
        "tail_micro_density_ratio": tail_density_ratio,
    }


# =============================================================================
# 9H. MOTEUR DÉCOUVERTE 6 (v5.0) : DÉTECTEUR CAUSAL D'INCONNU OUVERT (OPEN-WORLD)
#     ENVELOPPE GÉOMÉTRIQUE + RUPTURE DE LOI INTER-ANCRES + HORIZON PROSPECTIF
# =============================================================================

def detect_openworld_novelty(
    control: Sequence[float],
    x: Sequence[float],
    cloud: Optional[np.ndarray] = None,
    n_windows: int = 72,
    seed: int = 0,
) -> Dict[str, Any]:
    """Détecteur strictement causal (zéro fuite du futur) d'événements et de
    ruptures structurelles INÉDITES hors taxonomie :
      1. Enveloppe géométrique causale D_env(t) dans l'espace non-moyenné des 4 ancres
         + 2 contrepoids nuls + énergie non-linéaire locale.
      2. Rupture de Méta-Loi D_law(t) : distance de Frobenius ||R_recent - R_hist||_F
         sur la matrice de couplage entre les 6 estimateurs (ancres + nuls).
      3. Verdict ouvert RUPTURE_INEDITE_HORS_TAXONOMIE quand la géométrie ou la loi
         inter-ancres quitte tout l'historique connu alors que la surface semble calme.
      4. Horizon prospectif (fin de série) : PERCOLATION_PRE_RUPTURE_INCONNUE.
    """
    c_raw = np.asarray(control, dtype=np.float64).ravel()
    x_raw = np.asarray(x, dtype=np.float64).ravel()
    mask = np.isfinite(c_raw) & np.isfinite(x_raw)
    c = c_raw[mask]
    xv = x_raw[mask]
    n = len(xv)
    if n < 120 or float(np.std(xv)) < EPS:
        return {"status": "INSUFFICIENT_LENGTH", "verdict": "INSUFFICIENT_LENGTH", "novel_events": []}

    order = np.argsort(c, kind="mergesort")
    c = c[order]
    xv = xv[order]
    cld = cloud[mask][order] if (cloud is not None and cloud.shape[0] == len(x_raw)) else None

    w = max(36, min(96, n // 5))
    n_win = min(n_windows, max(42, (n - w) // 2))
    starts = np.unique(np.linspace(0, n - w, n_win).astype(int))
    if len(starts) < 30:
        return {"status": "INSUFFICIENT_LENGTH", "verdict": "INSUFFICIENT_LENGTH", "novel_events": []}

    axis_names = [
        "d_sat_higuchi",
        "d_crit_twonn",
        "d_div_lb",
        "delta_shear",
        "null_spectral_beta",
        "null_sample_entropy",
        "local_nl_energy",
    ]
    n_axes = len(axis_names)
    m_pts = len(starts)
    c_end = np.empty(m_pts, dtype=np.float64)
    Z = np.full((m_pts, n_axes), np.nan, dtype=np.float64)
    win_means = np.empty(m_pts, dtype=np.float64)

    for i, s in enumerate(starts):
        e = int(s + w)
        seg = xv[s:e]
        sub_cld = cld[s:e] if cld is not None else None
        # STRICTEMENT CAUSAL : on attribue l'état à la borne DROITE c[e - 1]
        c_end[i] = float(c[e - 1])
        win_means[i] = float(np.mean(seg))

        d_sat = higuchi_fd(seg)
        if not np.isfinite(d_sat):
            d_sat = np.nan
        if sub_cld is not None and sub_cld.shape[1] >= 2:
            sub_c = sub_cld
        else:
            tau = max(1, min(estimate_delay_lag(seg, max_lag=4), 4))
            sub_c = takens_embed(seg, m=4, tau=tau)
        d_crit = twonn_dimension(sub_c, theiler=2) if len(sub_c) >= 16 else np.nan
        d_div = levina_bickel_mle(sub_c, k=min(8, max(3, len(sub_c) // 8)), theiler=2) if len(sub_c) >= 16 else np.nan
        delta_sh = abs(d_div - d_sat) if (np.isfinite(d_div) and np.isfinite(d_sat)) else np.nan
        beta_info = spectral_beta_null(seg)
        se_val = sample_entropy(seg, max_n=min(120, len(seg)))

        # Énergie résiduelle non-linéaire locale (au-delà d'une tendance quadratique locale)
        u_loc = np.linspace(-1.0, 1.0, len(seg))
        V_loc = np.vander(u_loc, N=3, increasing=True)
        coef_loc, _, _, _ = np.linalg.lstsq(V_loc, seg, rcond=None)
        res_loc = seg - V_loc @ coef_loc
        nl_energy = float(np.var(res_loc) / max(float(np.var(seg)), EPS))

        Z[i, 0] = d_sat
        Z[i, 1] = d_crit if np.isfinite(d_crit) else np.nan
        Z[i, 2] = d_div if np.isfinite(d_div) else np.nan
        Z[i, 3] = delta_sh
        Z[i, 4] = beta_info.get("beta", np.nan) if beta_info.get("beta") is not None else np.nan
        Z[i, 5] = se_val if np.isfinite(se_val) else np.nan
        Z[i, 6] = nl_energy

    # Remplissage causal uniquement (forward-fill) des rares NaN ponctuels sans fuite du futur
    for j in range(n_axes):
        col = Z[:, j]
        last_valid = float(np.nanmedian(col[:max(10, m_pts // 4)])) if np.any(np.isfinite(col[:max(10, m_pts // 4)])) else 0.0
        for i in range(m_pts):
            if np.isfinite(col[i]):
                last_valid = float(col[i])
            else:
                col[i] = last_valid

    warmup = max(14, m_pts // 4)
    law_win = max(10, m_pts // 6)

    d_env_raw = np.zeros(m_pts, dtype=np.float64)
    z_env = np.zeros(m_pts, dtype=np.float64)
    d_law_raw = np.zeros(m_pts, dtype=np.float64)
    z_law = np.zeros(m_pts, dtype=np.float64)
    z_surf = np.zeros(m_pts, dtype=np.float64)
    top_axis_per_step: List[str] = [""] * m_pts
    top_law_pair_per_step: List[str] = [""] * m_pts

    def _safe_corr_mat(mat: np.ndarray) -> np.ndarray:
        std = np.std(mat, axis=0)
        std = np.where(std < 1e-8, 1.0, std)
        norm = (mat - np.mean(mat, axis=0)) / std
        R = (norm.T @ norm) / max(len(mat) - 1, 1)
        return np.clip(R, -1.0, 1.0)

    for i in range(warmup, m_pts):
        hist = Z[:i]
        med = np.median(hist, axis=0)
        mad = np.median(np.abs(hist - med), axis=0) * 1.4826
        scale = np.maximum(mad, np.maximum(np.std(hist, axis=0) * 0.5, 1e-4))
        zh = (hist - med) / scale
        zi = (Z[i] - med) / scale

        # Distance de Mahalanobis régularisée dans l'espace historique causal
        cov = (zh.T @ zh) / max(len(zh) - 1, 1) + 0.35 * np.eye(n_axes)
        try:
            inv_cov = np.linalg.inv(cov)
            d_val = float(math.sqrt(max(0.0, float(zi @ inv_cov @ zi))))
        except np.linalg.LinAlgError:
            d_val = float(np.linalg.norm(zi))
        d_env_raw[i] = d_val
        top_axis_per_step[i] = axis_names[int(np.argmax(np.abs(zi)))]

        if i >= warmup + 5:
            past_d = d_env_raw[warmup:i]
            dm = float(np.median(past_d))
            ds = max(float(np.median(np.abs(past_d - dm))) * 1.4826, float(np.std(past_d)) * 0.5, 0.35)
            z_env[i] = (d_val - dm) / ds

        # Rupture de Méta-Loi : mutation de la matrice de couplage entre les 6 ancres+nuls
        if i >= warmup + law_win:
            R_rec = _safe_corr_mat(Z[i - law_win + 1:i + 1, :6])
            R_his = _safe_corr_mat(Z[:i - law_win + 1, :6])
            diff_R = R_rec - R_his
            np.fill_diagonal(diff_R, 0.0)
            frob = float(np.linalg.norm(diff_R, ord="fro")) / math.sqrt(30.0)
            d_law_raw[i] = frob
            # Paire d'estimateurs dont le couplage a le plus muté
            flat_idx = int(np.argmax(np.abs(diff_R)))
            pa, pb = divmod(flat_idx, 6)
            top_law_pair_per_step[i] = f"{axis_names[pa]}<->{axis_names[pb]} (Δr={diff_R[pa, pb]:+.2f})"
            if i >= warmup + law_win + 5:
                past_l = d_law_raw[warmup + law_win:i]
                lm = float(np.median(past_l))
                ls = max(float(np.median(np.abs(past_l - lm))) * 1.4826, float(np.std(past_l)) * 0.5, 0.06)
                z_law[i] = (frob - lm) / ls

        # Saut de surface causal (moyenne locale vs historique)
        past_m = win_means[:i]
        mm = float(np.median(past_m))
        ms = max(float(np.median(np.abs(past_m - mm))) * 1.4826, float(np.std(past_m)) * 0.5, 1e-4)
        z_surf[i] = abs(win_means[i] - mm) / ms

    # Sélection des événements inédits bien séparés
    score_comb = np.maximum(z_env, z_law)
    min_sep = max(3, m_pts // 12)
    cand_order = np.argsort(score_comb)[::-1]
    selected: List[int] = []
    for idx in cand_order:
        if idx < warmup + 5:
            continue
        if score_comb[idx] < 3.0:
            break
        if all(abs(int(idx) - p) >= min_sep for p in selected):
            selected.append(int(idx))
        if len(selected) >= 6:
            break
    selected.sort()

    novel_events: List[Dict[str, Any]] = []
    for idx in selected:
        ze = float(z_env[idx])
        zl = float(z_law[idx])
        zs = float(z_surf[idx])
        if zs < 2.2:
            open_class = "RUPTURE_INEDITE_HORS_TAXONOMIE"
        else:
            open_class = "RUPTURE_SURFACE_ET_GEOMETRIE_INEDITES"
        mechanism = (
            "RUPTURE_DE_META_LOI_INTER_ANCRES"
            if zl >= ze and zl >= 3.0
            else "SORTIE_ENVELOPPE_GEOMETRIQUE_CAUSALE"
        )
        novel_events.append({
            "window_index": idx,
            "control_value": round(float(c_end[idx]), 5),
            "openworld_class": open_class,
            "mechanism": mechanism,
            "z_envelope": round(ze, 3),
            "z_metalaw": round(zl, 3),
            "z_surface": round(zs, 3),
            "trigger_axis": top_axis_per_step[idx],
            "broken_coupling_pair": top_law_pair_per_step[idx] or None,
        })

    # Horizon prospectif (fin de série : une rupture inconnue est-elle en train de naître ?)
    tail_len = max(4, m_pts // 7)
    tail_env = z_env[-tail_len:]
    tail_law = z_law[-tail_len:]
    tail_max_z = float(max(np.max(tail_env), np.max(tail_law)))
    tail_slope = float(np.polyfit(np.arange(tail_len), np.maximum(tail_env, tail_law), 1)[0]) if tail_len >= 3 else 0.0
    if tail_max_z >= 2.6 and tail_slope > 0.05:
        prospective_status = "PERCOLATION_PRE_RUPTURE_INCONNUE"
    elif tail_max_z >= 3.2:
        prospective_status = "REGIME_INEDIT_ACTIF_EN_FIN_DE_SERIE"
    else:
        prospective_status = "ENVELOPPE_CONNUE_STABLE"

    n_unseen = sum(1 for ev in novel_events if ev["openworld_class"] == "RUPTURE_INEDITE_HORS_TAXONOMIE")
    if n_unseen > 0:
        verdict = "RUPTURE_INEDITE_HORS_TAXONOMIE"
    elif novel_events:
        verdict = "RUPTURE_SURFACE_ET_GEOMETRIE_INEDITES"
    elif prospective_status != "ENVELOPPE_CONNUE_STABLE":
        verdict = prospective_status
    else:
        verdict = "ENVELOPPE_HISTORIQUE_RESPECTEE"

    return {
        "status": "OK",
        "verdict": verdict,
        "n_windows": int(m_pts),
        "window_width": int(w),
        "n_novel_events": len(novel_events),
        "n_unseen_silent_novel": int(n_unseen),
        "max_z_envelope": round(float(np.max(z_env)), 3),
        "max_z_metalaw": round(float(np.max(z_law)), 3),
        "prospective_horizon": {
            "status": prospective_status,
            "tail_max_z": round(tail_max_z, 3),
            "tail_slope": round(tail_slope, 4),
            "last_control_value": round(float(c_end[-1]), 5),
        },
        "novel_events": novel_events,
        "causal_profile": {
            "control_end": [round(float(v), 5) for v in c_end],
            "z_envelope": [round(float(v), 3) for v in z_env],
            "z_metalaw": [round(float(v), 3) for v in z_law],
            "z_surface": [round(float(v), 3) for v in z_surf],
        },
    }


# =============================================================================
# 9I. MOTEUR DÉCOUVERTE 7 (v5.1) : CONTAGION HOLOGRAPHIQUE INTER-SYSTÈMES
#     PROPAGATION CAUSALE DE STRESS GÉOMÉTRIQUE & RUPTURES DE MÉTA-LOI (A <-> B)
# =============================================================================

def detect_cross_system_contagion(
    control_a: Sequence[float],
    x_a: Sequence[float],
    control_b: Sequence[float],
    x_b: Sequence[float],
    name_a: str = "System_A",
    name_b: str = "System_B",
    n_grid: int = 240,
    max_lag_steps: int = 8,
    n_surrogates: int = 120,
    seed: int = 0,
) -> Dict[str, Any]:
    """Mesure la propagation causale (contagion holographique) entre deux systèmes
    distincts A et B sur leur domaine de contrôle commun :
      1. Aligne A et B sur une grille commune sans extrapolation hors recouvrement.
      2. Extrait les trajectoires causales de stress holographique S_A(t), S_B(t)
         = max(z_env, z_law) + changements locaux d'ancres (sans fuite du futur).
      3. Calcule la corrélation croisée directionnelle sur les incréments de stress
         (lag > 0 : A précède B ; lag < 0 : B précède A) calibrée par permutations
         circulaires de blocs (préservant l'autocorrélation interne de chaque série).
      4. Recense les couples d'événements inédits où une rupture dans A précède
         causalement une rupture dans B (ou inversement).
    """
    ca = np.asarray(control_a, dtype=np.float64).ravel()
    xa = np.asarray(x_a, dtype=np.float64).ravel()
    cb = np.asarray(control_b, dtype=np.float64).ravel()
    xb = np.asarray(x_b, dtype=np.float64).ravel()

    ma = np.isfinite(ca) & np.isfinite(xa)
    mb = np.isfinite(cb) & np.isfinite(xb)
    ca, xa = ca[ma], xa[ma]
    cb, xb = cb[mb], xb[mb]
    if len(ca) < 80 or len(cb) < 80:
        return {"status": "INSUFFICIENT_LENGTH", "verdict": "INSUFFICIENT_LENGTH"}

    oa = np.argsort(ca, kind="mergesort")
    ob = np.argsort(cb, kind="mergesort")
    ca, xa = ca[oa], xa[oa]
    cb, xb = cb[ob], xb[ob]

    c_min = max(float(ca[0]), float(cb[0]))
    c_max = min(float(ca[-1]), float(cb[-1]))
    if c_max <= c_min:
        return {"status": "NO_OVERLAP", "verdict": "NO_OVERLAP"}

    n_eff = int(max(140, min(n_grid, len(ca), len(cb))))
    grid = np.linspace(c_min, c_max, n_eff)
    ya = np.interp(grid, ca, xa)
    yb = np.interp(grid, cb, xb)

    if float(np.std(ya)) < EPS or float(np.std(yb)) < EPS:
        return {"status": "CONSTANT_SIGNAL", "verdict": "SYSTEMES_INDEPENDANTS"}

    ow_a = detect_openworld_novelty(grid, ya, n_windows=min(64, max(36, n_eff // 4)), seed=seed + 11)
    ow_b = detect_openworld_novelty(grid, yb, n_windows=min(64, max(36, n_eff // 4)), seed=seed + 29)
    if ow_a.get("status") != "OK" or ow_b.get("status") != "OK":
        return {"status": "INSUFFICIENT_OVERLAP", "verdict": "INSUFFICIENT_LENGTH"}

    pa = ow_a["causal_profile"]
    pb = ow_b["causal_profile"]
    c_end = np.asarray(pa["control_end"], dtype=np.float64)
    sa = np.maximum(np.asarray(pa["z_envelope"], dtype=np.float64), np.asarray(pa["z_metalaw"], dtype=np.float64))
    sb = np.maximum(np.asarray(pb["z_envelope"], dtype=np.float64), np.asarray(pb["z_metalaw"], dtype=np.float64))

    # Align on post-warmup active zone
    m = min(len(sa), len(sb))
    sa, sb, c_end = sa[:m], sb[:m], c_end[:m]
    active = np.where((np.abs(sa) > 0) | (np.abs(sb) > 0))[0]
    if len(active) < 16:
        return {"status": "INSUFFICIENT_ACTIVE", "verdict": "SYSTEMES_INDEPENDANTS"}
    i0 = int(active[0])
    sa_act = sa[i0:]
    sb_act = sb[i0:]
    # Also compute direct standardized signal innovation coupling on the same grid
    ya_std = (ya - float(np.mean(ya))) / max(float(np.std(ya)), EPS)
    yb_std = (yb - float(np.mean(yb))) / max(float(np.std(yb)), EPS)
    # Local volatility/activity envelope on windows matching c_end
    dt_step = float(c_end[1] - c_end[0]) if len(c_end) > 1 else 1.0

    # Combine holographic stress + clipped positive novelty energy
    ua = np.maximum(0.0, sa_act)
    ub = np.maximum(0.0, sb_act)
    if float(np.std(ua)) < 1e-6 or float(np.std(ub)) < 1e-6:
        return {"status": "OK", "verdict": "SYSTEMES_INDEPENDANTS", "overlap_span": [round(c_min, 3), round(c_max, 3)]}

    max_l = min(max_lag_steps, max(2, len(ua) // 5))
    lags = list(range(-max_l, max_l + 1))

    def _xcorr_at_lag(a_vec: np.ndarray, b_vec: np.ndarray, lag: int) -> float:
        # lag > 0 means a_vec(t) correlates with b_vec(t + lag) => A leads B
        if lag > 0:
            x1, x2 = a_vec[:-lag], b_vec[lag:]
        elif lag < 0:
            x1, x2 = a_vec[-lag:], b_vec[:lag]
        else:
            x1, x2 = a_vec, b_vec
        if len(x1) < 8 or float(np.std(x1)) < 1e-8 or float(np.std(x2)) < 1e-8:
            return 0.0
        return float(np.corrcoef(x1, x2)[0, 1])

    obs_corr = {l: _xcorr_at_lag(ua, ub, l) for l in lags}

    # Best A -> B (lag > 0), B -> A (lag < 0), Sync (lag == 0)
    pos_lags = [l for l in lags if l > 0]
    neg_lags = [l for l in lags if l < 0]
    best_ab_lag = max(pos_lags, key=lambda l: obs_corr[l]) if pos_lags else 1
    best_ba_lag = max(neg_lags, key=lambda l: obs_corr[l]) if neg_lags else -1
    r_ab = obs_corr[best_ab_lag]
    r_ba = obs_corr[best_ba_lag]
    r_sync = obs_corr[0]

    # Surrogate calibration by circular shifts (preserves internal autocorrelation of both stress curves)
    rng = np.random.default_rng(seed + 7717)
    null_ab = np.zeros(n_surrogates, dtype=np.float64)
    null_ba = np.zeros(n_surrogates, dtype=np.float64)
    null_sync = np.zeros(n_surrogates, dtype=np.float64)
    n_u = len(ua)
    min_shift = max(3, n_u // 6)
    for s_i in range(n_surrogates):
        sh = int(rng.integers(min_shift, max(min_shift + 1, n_u - min_shift)))
        ub_sh = np.roll(ub, sh)
        null_ab[s_i] = max(_xcorr_at_lag(ua, ub_sh, l) for l in pos_lags)
        null_ba[s_i] = max(_xcorr_at_lag(ua, ub_sh, l) for l in neg_lags)
        null_sync[s_i] = _xcorr_at_lag(ua, ub_sh, 0)

    p_ab = float((1 + int(np.sum(null_ab >= r_ab))) / (n_surrogates + 1))
    p_ba = float((1 + int(np.sum(null_ba >= r_ba))) / (n_surrogates + 1))
    p_sync = float((1 + int(np.sum(null_sync >= r_sync))) / (n_surrogates + 1))
    z_ab = float((r_ab - float(np.mean(null_ab))) / max(float(np.std(null_ab)), 0.05))
    z_ba = float((r_ba - float(np.mean(null_ba))) / max(float(np.std(null_ba)), 0.05))
    z_sync = float((r_sync - float(np.mean(null_sync))) / max(float(np.std(null_sync)), 0.05))

    # Match discrete novel events (A precedes B or B precedes A within max_l * dt_step)
    max_lead_c = max_l * dt_step * 1.25
    ev_a = ow_a.get("novel_events", [])
    ev_b = ow_b.get("novel_events", [])
    matched_links: List[Dict[str, Any]] = []
    for ea in ev_a:
        for eb in ev_b:
            delta = float(eb["control_value"]) - float(ea["control_value"])
            if 0.0 < delta <= max_lead_c:
                matched_links.append({
                    "direction": f"{name_a} -> {name_b}",
                    "source_control": ea["control_value"],
                    "target_control": eb["control_value"],
                    "lead_span": round(delta, 4),
                    "source_mechanism": ea["mechanism"],
                    "target_mechanism": eb["mechanism"],
                })
            elif 0.0 < -delta <= max_lead_c:
                matched_links.append({
                    "direction": f"{name_b} -> {name_a}",
                    "source_control": eb["control_value"],
                    "target_control": ea["control_value"],
                    "lead_span": round(-delta, 4),
                    "source_mechanism": eb["mechanism"],
                    "target_mechanism": ea["mechanism"],
                })

    ab_sig = (p_ab <= 0.05 and z_ab >= 2.0 and r_ab >= 0.25)
    ba_sig = (p_ba <= 0.05 and z_ba >= 2.0 and r_ba >= 0.25)
    sync_sig = (p_sync <= 0.05 and z_sync >= 2.0 and r_sync >= 0.28)

    if ab_sig and not ba_sig and r_ab >= r_sync - 0.03:
        verdict = "CONTAGION_A_VERS_B_CONFIRMEE"
    elif ba_sig and not ab_sig and r_ba >= r_sync - 0.03:
        verdict = "CONTAGION_B_VERS_A_CONFIRMEE"
    elif ab_sig and ba_sig:
        verdict = "CONTAGION_A_VERS_B_CONFIRMEE" if (r_ab > r_ba + 0.08) else (
            "CONTAGION_B_VERS_A_CONFIRMEE" if (r_ba > r_ab + 0.08) else "COUPLAGE_SYNCHRONE_BIDIRECTIONNEL"
        )
    elif sync_sig:
        verdict = "COUPLAGE_SYNCHRONE_BIDIRECTIONNEL"
    else:
        verdict = "SYSTEMES_INDEPENDANTS"

    return {
        "status": "OK",
        "verdict": verdict,
        "name_a": name_a,
        "name_b": name_b,
        "overlap_span": [round(c_min, 4), round(c_max, 4)],
        "n_grid": n_eff,
        "a_leads_b": {
            "best_lag_windows": int(best_ab_lag),
            "lead_control_span": round(float(best_ab_lag * dt_step), 4),
            "r": round(r_ab, 3),
            "z": round(z_ab, 3),
            "p_value": round(p_ab, 4),
        },
        "b_leads_a": {
            "best_lag_windows": int(abs(best_ba_lag)),
            "lead_control_span": round(float(abs(best_ba_lag) * dt_step), 4),
            "r": round(r_ba, 3),
            "z": round(z_ba, 3),
            "p_value": round(p_ba, 4),
        },
        "synchronous": {
            "r": round(r_sync, 3),
            "z": round(z_sync, 3),
            "p_value": round(p_sync, 4),
        },
        "matched_event_links": matched_links,
    }


# =============================================================================
# 9J. BATTERIE COMPLÈTE DES 29 ESTIMATEURS (4 CLASSES C1/C2/C3/C4)
#     & MOTEUR 8 (v6.0) : MATRICE CALIBRÉE PAR NULS + INTERACTIONS C1..C4
# =============================================================================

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

# Redondances algébriques documentées dans V2.5.4 : exclues du double comptage FDR
ALGEBRAIC_REDUNDANCIES: List[Tuple[str, str, str]] = [
    ("Hurst", "DFA_Dim", "Hurst = 2 - DFA_Dim quand DFA est valide"),
    ("SpectralDimension", "SpectralBeta", "d_spec = (5 - beta) / 2 conditionnel"),
    ("SpectralDimensionBruteInfo", "SpectralBeta", "d_spec_brute = (5 - beta) / 2 exact"),
    ("SingularityFmax", "MultifractalDeltaAlpha", "Même spectre MFDFA"),
]
_REDUNDANT_SECONDARIES = {a for a, _, _ in ALGEBRAIC_REDUNDANCIES} | {"SpectralRegime"}


def _zscore_1d(x: np.ndarray) -> np.ndarray:
    s = float(np.std(x))
    return (x - float(np.mean(x))) / s if s > EPS else np.zeros_like(x)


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


def _sevcik_fd(x: np.ndarray) -> float:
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


def _box_counting_fd(x: np.ndarray) -> float:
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


def _hurst_rs_raw(x: np.ndarray) -> float:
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


def _multifractal_mdfa(x: np.ndarray) -> Tuple[float, float]:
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


def compute_29_estimators(
    x: np.ndarray,
    m_embed: int = 6,
    tau_override: Optional[int] = None,
) -> Dict[str, Any]:
    """Calcule la batterie complète des 29 estimateurs (4 classes C1/C2/C3/C4)
    fidèle au registre V2.5.4, sans moyennage inter-estimateurs.
    """
    xv = np.asarray(x, dtype=np.float64).ravel()
    xv = xv[np.isfinite(xv)]
    n = len(xv)
    if n < 40 or float(np.std(xv)) < EPS:
        return {k: None for k in ESTIMATOR_CLASSES_29}

    z = _zscore_1d(xv)
    tau = tau_override if tau_override is not None else max(1, min(estimate_delay_lag(z, max_lag=12), 10))
    m_c2 = max(2, min(m_embed, 6))
    m_c3 = max(2, min(m_embed, 8))
    cld_c2, _, _ = takens_embed(z, m=m_c2, tau=tau)
    cld_c3, _, _ = takens_embed(z, m=m_c3, tau=tau)
    theiler = max(1, min(6, tau))

    # C1 (7)
    d_hig = higuchi_fd(z)
    d_katz = _katz_fd(z)
    d_pet = _petrosian_fd(xv)
    d_sev = _sevcik_fd(xv)
    d_box = _box_counting_fd(xv)
    h_dfa, d_dfa = dfa_hurst_and_dimension(xv)
    pe = _permutation_entropy(xv)

    # C2 (5)
    d2 = _correlation_d2_fast(cld_c2, theiler=theiler)
    d1 = information_dimension_d1(cld_c2, theiler=theiler) if len(cld_c2) >= 24 else float("nan")
    d_twonn = twonn_dimension(cld_c2, theiler=theiler) if len(cld_c2) >= 20 else float("nan")
    d_vg = _visibility_graph_dim(xv)
    fish = _fisher_info(z)

    # C3 (6)
    d_lb = levina_bickel_mle(cld_c3, k=min(10, max(4, len(cld_c3) // 10)), theiler=theiler) if len(cld_c3) >= 20 else float("nan")
    pca95, _ = pca_intrinsic_dimension(cld_c3) if len(cld_c3) >= 16 else (float("nan"), float("nan"))
    lpca = _local_pca_dim(cld_c3)
    gdim = _graph_cluster_dim(cld_c2)
    mfa = _mfa_dim(cld_c2)
    lz76 = _lz76_complexity(xv)

    # C4 (11 — Null / Witnesses)
    sp = spectral_beta_null(z)
    beta = sp.get("beta")
    r2_sp = sp.get("r2")
    d_spec_brute = (5.0 - float(beta)) / 2.0 if (beta is not None and np.isfinite(beta)) else float("nan")
    d_spec_cond = d_spec_brute if (beta is not None and r2_sp is not None and 1.0 <= float(beta) <= 3.0 and float(r2_sp) >= 0.5) else float("nan")
    if beta is None or not np.isfinite(beta):
        spec_reg = "non_estimable"
    elif float(beta) < 0.35:
        spec_reg = "bruit_plat"
    elif r2_sp is not None and float(r2_sp) >= 0.5 and 1.0 <= float(beta) <= 3.0:
        spec_reg = "powerlaw_fbm"
    elif float(beta) > 3.0:
        spec_reg = "lisse_exponentiel_ou_periodique"
    else:
        spec_reg = "stationnaire_ou_bruit_colore_faible"
    h_rs = _hurst_rs_raw(xv)
    h_out = h_dfa if np.isfinite(h_dfa) else h_rs
    se = sample_entropy(z, max_n=min(320, n))
    lyap = _max_lyapunov_rosenstein(z, m=min(5, m_c3), tau=tau)
    mf_da, mf_fmax = _multifractal_mdfa(xv)

    raw_map = {
        "Higuchi": d_hig, "Katz": d_katz, "Petrosian": d_pet, "Sevcik": d_sev,
        "BoxCounting": d_box, "DFA_Dim": d_dfa, "PermutationEntropy": pe,
        "CorrelationD2": d2, "InformationD1": d1, "TwoNN": d_twonn,
        "VisibilityGraph": d_vg, "FisherInfo": fish,
        "LevinaBickel": d_lb, "PCAIntrinsic95": pca95, "LocalPCA": lpca,
        "GraphDimension": gdim, "MFA_Dim": mfa, "LZ76_Witness": lz76,
        "SpectralBeta": beta, "SpectralR2": r2_sp, "SpectralDimension": d_spec_cond,
        "SpectralDimensionBruteInfo": d_spec_brute, "SpectralRegime": spec_reg,
        "Hurst": h_out, "HurstRS_Raw": h_rs, "SampleEn": se,
        "MaxLyapunov": lyap, "MultifractalDeltaAlpha": mf_da, "SingularityFmax": mf_fmax,
    }
    return {k: (v if isinstance(v, str) else _safe_float(v)) for k, v in raw_map.items()}


def calibrated_29_matrix(
    x: Sequence[float],
    n_surrogates: int = 20,
    m_embed: int = 6,
    alpha: float = 0.05,
    seed: int = 0,
) -> Dict[str, Any]:
    """Moteur 8 (v6.0) : Calibre CHACUN des 29 estimateurs (4 classes C1/C2/C3/C4)
    contre SES PROPRES nuls (IAAFT + Permutation), applique une correction FDR globale
    sur les estimateurs non redondants, et mesure la matrice de non-convergence
    inter-classes calibrée (comparée à son propre nul IAAFT).
    """
    xv = np.asarray(x, dtype=np.float64).ravel()
    xv = xv[np.isfinite(xv)]
    n = len(xv)
    if n < 64 or float(np.std(xv)) < EPS:
        return {"status": "INSUFFICIENT_LENGTH", "verdict": "INDETERMINE"}

    obs = compute_29_estimators(xv, m_embed=m_embed)
    rng = np.random.default_rng(seed + 6001)
    num_keys = [k for k in ESTIMATOR_CLASSES_29 if k != "SpectralRegime"]
    iaaft_mat: Dict[str, List[float]] = {k: [] for k in num_keys}
    perm_mat: Dict[str, List[float]] = {k: [] for k in num_keys}

    for _ in range(n_surrogates):
        xi = iaaft_surrogate(xv, rng=rng, max_iter=25)
        bi = compute_29_estimators(xi, m_embed=m_embed)
        xp = rng.permutation(xv)
        bp = compute_29_estimators(xp, m_embed=m_embed)
        for k in num_keys:
            if bi[k] is not None:
                iaaft_mat[k].append(float(bi[k]))
            if bp[k] is not None:
                perm_mat[k].append(float(bp[k]))

    per_estimator: Dict[str, Any] = {}
    indep_keys: List[str] = []
    indep_p_iaaft: List[float] = []
    indep_p_perm: List[float] = []

    for k in num_keys:
        val = obs[k]
        ia = np.array(iaaft_mat[k], dtype=np.float64)
        pm = np.array(perm_mat[k], dtype=np.float64)
        if val is None or len(ia) < 5:
            per_estimator[k] = {"class": ESTIMATOR_CLASSES_29[k], "value": val, "status": "NA"}
            continue
        mu_i, sd_i = float(np.mean(ia)), max(float(np.std(ia)), 1e-4)
        z_i = (float(val) - mu_i) / sd_i
        exc_i = int(np.sum(np.abs(ia - mu_i) >= abs(float(val) - mu_i)))
        p_i = float((1 + exc_i) / (len(ia) + 1))
        if exc_i == 0 and abs(z_i) >= 3.5:
            p_i = min(p_i, max(math.erfc(abs(z_i) / math.sqrt(2.0)), 1e-4))

        if len(pm) >= 5:
            mu_p, sd_p = float(np.mean(pm)), max(float(np.std(pm)), 1e-4)
            z_p = (float(val) - mu_p) / sd_p
            exc_p = int(np.sum(np.abs(pm - mu_p) >= abs(float(val) - mu_p)))
            p_p = float((1 + exc_p) / (len(pm) + 1))
            if exc_p == 0 and abs(z_p) >= 3.5:
                p_p = min(p_p, max(math.erfc(abs(z_p) / math.sqrt(2.0)), 1e-4))
        else:
            mu_p, z_p, p_p = None, None, 1.0

        is_redundant = k in _REDUNDANT_SECONDARIES
        per_estimator[k] = {
            "class": ESTIMATOR_CLASSES_29[k],
            "redundant_algebraic": is_redundant,
            "value": round(float(val), 4),
            "iaaft_null_mean": round(mu_i, 4),
            "iaaft_null_sd": round(sd_i, 4),
            "z_iaaft": round(z_i, 3),
            "p_iaaft": round(p_i, 4),
            "z_perm": round(z_p, 3) if z_p is not None else None,
            "p_perm": round(p_p, 4),
        }
        if not is_redundant:
            indep_keys.append(k)
            indep_p_iaaft.append(p_i)
            indep_p_perm.append(p_p)

    # Correction FDR globale (Benjamini-Hochberg) sur tous les estimateurs indépendants
    q_iaaft = _benjamini_hochberg(indep_p_iaaft)
    q_perm = _benjamini_hochberg(indep_p_perm)
    sig_iaaft_keys: List[str] = []
    sig_perm_keys: List[str] = []
    for k, qi, qp in zip(indep_keys, q_iaaft, q_perm):
        per_estimator[k]["q_fdr_iaaft"] = round(float(qi), 4)
        per_estimator[k]["q_fdr_perm"] = round(float(qp), 4)
        if qi <= alpha and abs(per_estimator[k]["z_iaaft"]) >= 2.5:
            sig_iaaft_keys.append(k)
        if qp <= alpha and per_estimator[k]["z_perm"] is not None and abs(per_estimator[k]["z_perm"]) >= 2.5:
            sig_perm_keys.append(k)

    # Synthèse par classe (C1, C2, C3, C4) et matrice de non-convergence calibrée
    classes = ["C1", "C2", "C3", "C4"]
    class_summary: Dict[str, Any] = {}
    class_obs_absz: Dict[str, float] = {}
    class_null_absz: Dict[str, np.ndarray] = {}

    for cl in classes:
        cl_keys = [k for k in indep_keys if ESTIMATOR_CLASSES_29[k] == cl]
        obs_zs = [abs(per_estimator[k]["z_iaaft"]) for k in cl_keys]
        class_obs_absz[cl] = float(np.median(obs_zs)) if obs_zs else 0.0
        # Distribution nulle de l'écart absolu médian de la classe sur les substituts IAAFT
        null_vals = []
        for b in range(n_surrogates):
            zs_b = []
            for k in cl_keys:
                if b < len(iaaft_mat[k]):
                    mu_i = per_estimator[k]["iaaft_null_mean"]
                    sd_i = max(per_estimator[k]["iaaft_null_sd"], 1e-4)
                    zs_b.append(abs((iaaft_mat[k][b] - mu_i) / sd_i))
            if zs_b:
                null_vals.append(float(np.median(zs_b)))
        class_null_absz[cl] = np.array(null_vals, dtype=np.float64) if null_vals else np.zeros(5)
        sig_in_cl = [k for k in sig_iaaft_keys if ESTIMATOR_CLASSES_29[k] == cl]
        class_summary[cl] = {
            "n_independent": len(cl_keys),
            "n_fdr_iaaft_sig": len(sig_in_cl),
            "sig_estimators": sig_in_cl,
            "median_abs_z_iaaft": round(class_obs_absz[cl], 3),
        }

    # Matrice d'interactions inter-classes calibrée : Δ_ab = |Z_a - Z_b| vs son propre nul IAAFT
    inter_class_interactions: List[Dict[str, Any]] = []
    sig_nonconv_pairs: List[str] = []
    for i_a in range(len(classes)):
        for i_b in range(i_a + 1, len(classes)):
            ca, cb = classes[i_a], classes[i_b]
            delta_obs = abs(class_obs_absz[ca] - class_obs_absz[cb])
            m_len = min(len(class_null_absz[ca]), len(class_null_absz[cb]))
            delta_null = np.abs(class_null_absz[ca][:m_len] - class_null_absz[cb][:m_len])
            mu_dn = float(np.mean(delta_null))
            sd_dn = max(float(np.std(delta_null)), 0.15)
            z_dn = (delta_obs - mu_dn) / sd_dn
            p_dn = float((1 + int(np.sum(delta_null >= delta_obs))) / (m_len + 1))
            is_sig = p_dn <= alpha and z_dn >= 2.5
            if is_sig:
                sig_nonconv_pairs.append(f"{ca}<->{cb}")
            inter_class_interactions.append({
                "pair": f"{ca}<->{cb}",
                "delta_calibrated": round(delta_obs, 3),
                "null_mean": round(mu_dn, 3),
                "z_nonconvergence": round(z_dn, 3),
                "p_value": round(p_dn, 4),
                "significant": is_sig,
            })

    # Verdict sobre et falsifiable (zéro tautologie sur bruit blanc / AR1 / marche aléatoire)
    n_indep_iaaft = len(sig_iaaft_keys)
    n_indep_perm = len(sig_perm_keys)
    if n_indep_iaaft >= 2 and sig_nonconv_pairs:
        verdict = "NON_CONVERGENCE_INTER_CLASSES_CALIBREE"
    elif n_indep_iaaft >= 2:
        verdict = "STRUCTURE_NON_LINEAIRE_CALIBREE"
    elif n_indep_perm >= 2:
        verdict = "MEMOIRE_LINEAIRE_COMPATIBLE_IAAFT"
    else:
        verdict = "COMPATIBLE_AVEC_BRUIT_BLANC"

    return {
        "status": "OK",
        "verdict": verdict,
        "spectral_regime": obs.get("SpectralRegime"),
        "n_estimators_total": 29,
        "n_independent_tested": len(indep_keys),
        "algebraic_redundancies_factored": [f"{a} <-> {b} ({r})" for a, b, r in ALGEBRAIC_REDUNDANCIES],
        "fdr_iaaft_significant": sig_iaaft_keys,
        "fdr_perm_significant": sig_perm_keys,
        "class_summary": class_summary,
        "inter_class_interactions": inter_class_interactions,
        "per_estimator": per_estimator,
    }


# =============================================================================
# 9K. MOTEUR 9 (v6.0) : DIAGNOSTIC EXPLICATIF DE SENSIBILITÉ (m, tau, w)
#     COMPRENDRE POURQUOI UN ESTIMATEUR VARIE AU LIEU DE DIRE "INSTABLE"
# =============================================================================

def diagnose_mtw_sensitivity(
    x: Sequence[float],
    m_grid: Sequence[int] = (3, 5, 8),
    n_null: int = 8,
    seed: int = 0,
) -> Dict[str, Any]:
    """Explore systématiquement la réponse des estimateurs clés en fonction de :
      - m (dimension de plongement),
      - tau (retard temporel),
      - w (taille de fenêtre),
    en comparant la trajectoire RÉELLE à la trajectoire NULLE IAAFT pour diagnostiquer
    le mécanisme exact (remplissage stochastique d'espace, plateau d'attracteur fini,
    redondance d'autocorrélation, biais de taille finie, ou vraie non-stationnarité).
    """
    xv = np.asarray(x, dtype=np.float64).ravel()
    xv = xv[np.isfinite(xv)]
    n = len(xv)
    if n < 120 or float(np.std(xv)) < EPS:
        return {"status": "INSUFFICIENT_LENGTH"}

    z = _zscore_1d(xv)
    rng = np.random.default_rng(seed + 6101)
    nulls = [iaaft_surrogate(z, rng=rng, max_iter=20) for _ in range(n_null)]
    tau_ami = max(1, min(estimate_delay_lag(z, max_lag=12), 10))

    # --- 1. Diagnostic selon m (dimension de plongement) ---
    m_vals = list(m_grid)
    real_lb_m, null_lb_m = [], []
    for m in m_vals:
        emb, _, _ = takens_embed(z, m=m, tau=tau_ami)
        real_lb_m.append(float(levina_bickel_mle(emb, k=min(10, max(4, len(emb) // 10)), theiler=max(1, tau_ami))))
        n_vals = []
        for xn in nulls:
            en, _, _ = takens_embed(xn, m=m, tau=tau_ami)
            v = levina_bickel_mle(en, k=min(10, max(4, len(en) // 10)), theiler=max(1, tau_ami))
            if np.isfinite(v):
                n_vals.append(float(v))
        null_lb_m.append(float(np.mean(n_vals)) if n_vals else float("nan"))

    slope_real_m = float(np.polyfit(m_vals, real_lb_m, 1)[0]) if all(np.isfinite(real_lb_m)) else 0.0
    slope_null_m = float(np.polyfit(m_vals, null_lb_m, 1)[0]) if all(np.isfinite(null_lb_m)) else 0.0
    gap_top_m = (null_lb_m[-1] - real_lb_m[-1]) if (np.isfinite(null_lb_m[-1]) and np.isfinite(real_lb_m[-1])) else 0.0

    if slope_real_m < 0.35 and slope_null_m > 0.55 and gap_top_m > 1.0:
        diag_m = "PLATEAU_GEOMETRIQUE_FINI"
        expl_m = (
            f"Levina-Bickel sature en m (pente={slope_real_m:.2f}, d={real_lb_m[-1]:.2f} à m={m_vals[-1]}) "
            f"alors que le nul IAAFT continue de croître (pente={slope_null_m:.2f}, d_nul={null_lb_m[-1]:.2f}) : "
            "signature d'un attracteur ou d'une structure de basse dimension."
        )
    elif slope_real_m >= 0.55 and abs(slope_real_m - slope_null_m) < 0.28:
        diag_m = "ESPACE_REMPLI_STOCHASTIQUE"
        expl_m = (
            f"Levina-Bickel croît avec m (pente={slope_real_m:.2f}) en suivant le nul IAAFT (pente={slope_null_m:.2f}) : "
            "le signal remplit l'espace de plongement comme un processus stochastique (pas d'attracteur basse dimension)."
        )
    elif abs(slope_real_m) < 0.20:
        diag_m = "INVARIANT_M"
        expl_m = f"Estimation stable en m (pente={slope_real_m:.2f})."
    else:
        diag_m = "REGIME_INTERMEDIAIRE_OU_SOUS_ECHANTILLONNE"
        expl_m = f"Croissance partielle en m (pente réelle={slope_real_m:.2f} vs nul={slope_null_m:.2f}) : structure partielle ou effet de taille finie."

    # --- 2. Diagnostic selon tau (retard temporel) ---
    tau_grid = sorted(list({1, tau_ami, min(16, max(2, 2 * tau_ami))}))
    real_lb_tau = []
    for t_l in tau_grid:
        emb, _, _ = takens_embed(z, m=5, tau=t_l)
        real_lb_tau.append(float(levina_bickel_mle(emb, k=min(10, max(4, len(emb) // 10)), theiler=max(1, t_l))))
    span_tau = float(np.nanmax(real_lb_tau) - np.nanmin(real_lb_tau)) if any(np.isfinite(real_lb_tau)) else 0.0
    if span_tau >= 0.75 and tau_ami > 1:
        diag_tau = "REDONDANCE_AUTOCORRELATION_TAU"
        expl_tau = f"Écart de {span_tau:.2f} entre tau=1 et tau_AMI={tau_ami} : forte autocorrélation/sur-échantillonnage local."
    else:
        diag_tau = "DECORRELATION_RAPIDE_OU_INVARIANT_TAU"
        expl_tau = f"Faible sensibilité à tau (écart={span_tau:.2f}) : dynamique déjà décorrélée à courte portée."

    # --- 3. Diagnostic selon w (taille de fenêtre) ---
    w_grid = sorted(list({max(48, n // 6), max(80, n // 3), n}))
    real_hig_w, null_hig_w = [], []
    for w in w_grid:
        # Moyenne sur segments non recouvrants de taille w
        segs = [z[i:i + w] for i in range(0, n - w + 1, max(1, w // 2))]
        real_hig_w.append(float(np.nanmean([higuchi_fd(sg) for sg in segs])))
        nv = []
        for xn in nulls[:5]:
            segs_n = [xn[i:i + w] for i in range(0, n - w + 1, max(1, w // 2))]
            nv.append(float(np.nanmean([higuchi_fd(sg) for sg in segs_n])))
        null_hig_w.append(float(np.nanmean(nv)))

    drift_real_w = float(real_hig_w[-1] - real_hig_w[0])
    drift_null_w = float(null_hig_w[-1] - null_hig_w[0])
    if abs(drift_real_w - drift_null_w) >= 0.12:
        diag_w = "NON_STATIONNARITE_OU_MULTIECHELLE_W"
        expl_w = (
            f"La rugosité évolue avec w (Δréel={drift_real_w:+.3f}) différemment du nul IAAFT (Δnul={drift_null_w:+.3f}) : "
            "changement d'échelle physique ou non-stationnarité."
        )
    elif abs(drift_real_w) >= 0.08 and abs(drift_real_w - drift_null_w) < 0.08:
        diag_w = "BIAIS_TAILLE_FINIE_W"
        expl_w = f"Dérive identique au nul IAAFT (Δréel={drift_real_w:+.3f} vs Δnul={drift_null_w:+.3f}) : pur biais de taille finie."
    else:
        diag_w = "STATIONNAIRE_ECHELLE_W"
        expl_w = f"Stable à travers les fenêtres w={w_grid} (Δréel={drift_real_w:+.3f})."

    return {
        "status": "OK",
        "axis_m": {
            "grid": m_vals,
            "real_levina_bickel": [round(v, 3) for v in real_lb_m],
            "iaaft_null_levina_bickel": [round(v, 3) for v in null_lb_m],
            "slope_real": round(slope_real_m, 3),
            "slope_null": round(slope_null_m, 3),
            "diagnosis": diag_m,
            "explanation": expl_m,
        },
        "axis_tau": {
            "grid": tau_grid,
            "tau_ami": int(tau_ami),
            "real_levina_bickel": [round(v, 3) for v in real_lb_tau],
            "span": round(span_tau, 3),
            "diagnosis": diag_tau,
            "explanation": expl_tau,
        },
        "axis_w": {
            "grid": w_grid,
            "real_higuchi": [round(v, 3) for v in real_hig_w],
            "iaaft_null_higuchi": [round(v, 3) for v in null_hig_w],
            "drift_real": round(drift_real_w, 3),
            "drift_null": round(drift_null_w, 3),
            "diagnosis": diag_w,
            "explanation": expl_w,
        },
    }


# =============================================================================
# 9L. MOTEUR 10 (v6.0) : CARTE VOIE 2 MULTI-DIMENSIONS T(d, d_c, n, w)
#     AVEC DISTINCTION n_brut / n_eff ET CONTRÔLE FDR GLOBAL SUR TOUTE LA CARTE
# =============================================================================

def map_tdcnw_card(
    x: Sequence[float],
    n_null: int = 16,
    alpha: float = 0.05,
    seed: int = 0,
) -> Dict[str, Any]:
    """Construit la carte sans moyennage T(d, d_c, n, w) :
      - d : représentants non redondants des 4 classes (Higuchi C1, TwoNN C2, LevinaBickel C3, SampleEn C4)
      - d_c : (a) seuil nul IAAFT propre à chaque (d, w), et (b) 4.0 étiqueté HYPOTHESE_D4
      - n : n_brut (taille de fenêtre w) vs n_eff (points indépendants corrigés de tau_int)
      - w : 3 échelles (courte, moyenne, longue)
    Applique une correction FDR globale sur TOUTES les cases (d, w) simultanément.
    """
    xv = np.asarray(x, dtype=np.float64).ravel()
    xv = xv[np.isfinite(xv)]
    n = len(xv)
    if n < 96 or float(np.std(xv)) < EPS:
        return {"status": "INSUFFICIENT_LENGTH"}

    # Temps d'autocorrélation intégré tau_int -> n_eff
    z = _zscore_1d(xv)
    max_k = min(40, n // 4)
    acf_sum = 0.0
    for k in range(1, max_k + 1):
        rk = float(np.dot(z[:-k], z[k:]) / (n - k))
        if rk <= 0.05:
            break
        acf_sum += rk
    tau_int = max(1.0, 1.0 + 2.0 * acf_sum)
    n_eff_global = max(2.0, n / tau_int)

    w_grid = sorted(list({max(48, n // 5), max(80, n // 2), n}))
    est_names = ["Higuchi", "TwoNN", "LevinaBickel", "SampleEn"]
    rng = np.random.default_rng(seed + 6201)

    def _eval_4(seg: np.ndarray) -> Dict[str, float]:
        zs = _zscore_1d(seg)
        tau_s = max(1, min(estimate_delay_lag(zs, max_lag=6), 6))
        cld, _, _ = takens_embed(zs, m=5, tau=tau_s)
        return {
            "Higuchi": float(higuchi_fd(zs)),
            "TwoNN": float(twonn_dimension(cld, theiler=max(1, tau_s))) if len(cld) >= 20 else float("nan"),
            "LevinaBickel": float(levina_bickel_mle(cld, k=min(8, max(4, len(cld) // 10)), theiler=max(1, tau_s))) if len(cld) >= 20 else float("nan"),
            "SampleEn": float(sample_entropy(zs, max_n=min(200, len(zs)))),
        }

    cells: List[Dict[str, Any]] = []
    p_all: List[float] = []
    for w in w_grid:
        seg = xv[-w:]
        obs_w = _eval_4(seg)
        null_samps: Dict[str, List[float]] = {e: [] for e in est_names}
        for _ in range(n_null):
            xs = iaaft_surrogate(seg, rng=rng, max_iter=20)
            ew = _eval_4(xs)
            for e in est_names:
                if np.isfinite(ew[e]):
                    null_samps[e].append(ew[e])
        n_eff_w = max(2.0, w / tau_int)
        for e in est_names:
            val = obs_w[e]
            ns = np.array(null_samps[e], dtype=np.float64)
            if not np.isfinite(val) or len(ns) < 5:
                continue
            mu_n = float(np.mean(ns))
            sd_n = max(float(np.std(ns)), 1e-4)
            z_cal = (val - mu_n) / sd_n
            exc_w = int(np.sum(np.abs(ns - mu_n) >= abs(val - mu_n)))
            p_val = float((1 + exc_w) / (len(ns) + 1))
            if exc_w == 0 and abs(z_cal) >= 3.5:
                p_val = min(p_val, max(math.erfc(abs(z_cal) / math.sqrt(2.0)), 1e-4))
            p_all.append(p_val)
            cells.append({
                "estimator": e,
                "class": ESTIMATOR_CLASSES_29[e],
                "w": int(w),
                "n_brut": int(w),
                "n_eff": round(n_eff_w, 1),
                "d_obs": round(val, 4),
                "dc_null_iaaft": round(mu_n, 4),
                "z_vs_null": round(z_cal, 3),
                "p_raw": round(p_val, 4),
                "tlog_hyp_d4_n_eff": round((val - 4.0) * math.log(n_eff_w), 3) if e != "SampleEn" else None,
            })

    q_all = _benjamini_hochberg(p_all)
    n_sig_global = 0
    for cell, qv in zip(cells, q_all):
        cell["q_fdr_global"] = round(float(qv), 4)
        cell["significant_global"] = bool(qv <= alpha and abs(cell["z_vs_null"]) >= 2.5)
        if cell["significant_global"]:
            n_sig_global += 1

    return {
        "status": "OK",
        "n_brut_total": int(n),
        "tau_int": round(tau_int, 2),
        "n_eff_total": round(n_eff_global, 1),
        "n_cells_tested": len(cells),
        "n_cells_fdr_significant": int(n_sig_global),
        "verdict": "MOTIF_CARTE_TDCNW_SIGNIFICATIF" if n_sig_global >= 2 else "CARTE_COMPATIBLE_AVEC_NUL",
        "cells": cells,
    }


def universal_fingerprint(res: Dict[str, Any]) -> Dict[str, Any]:
    """Moteur Découverte 3a : Extrait l'empreinte holographique sans unités (7D)
    d'un résultat TLog BlackBox pour projection inter-domaines.
    """
    holo = res.get("holographic") or {}
    anc = holo.get("anchors") or {}
    ic = res.get("information_chaos") or {}
    tomo = res.get("scale_tomography") or {}
    ph = res.get("phantom_observable") or {}

    def _val(v: Any, default: float, cap: Optional[float] = None) -> float:
        if v is None or not np.isfinite(float(v)):
            return default
        fv = float(v)
        return min(fv, cap) if cap is not None else fv

    d_sat = _val((anc.get("saturation") or {}).get("primary"), 1.5, 2.5)
    d_crit = _val((anc.get("criticality") or {}).get("primary"), d_sat, 10.0)
    d_div = _val((anc.get("divergence") or {}).get("primary"), d_sat, 10.0)
    delta = _val((holo.get("non_convergence") or {}).get("spectral_gap_delta"), abs(d_div - d_sat), 8.0)
    nl_ratio = _val(ic.get("nonlinear_information_ratio"), 0.0, 1.0)
    lin_ratio = _val(ic.get("linear_structure_ratio"), 0.0, 1.0)
    phantom_gain = _val(ph.get("nonlinear_predictability_gain"), 0.0, 1.0)
    tomo_slope = _val(tomo.get("delta_slope_vs_log_n"), 0.0, 5.0)

    nc_anc = anc.get("null_counterweight") or {}
    spec_ent = _val(nc_anc.get("spectral_entropy"), 0.5, 1.0)
    samp_ent = _val(nc_anc.get("sample_entropy"), 1.0, 3.0)
    vec = [
        round(d_sat, 4),
        round(d_crit, 4),
        round(d_div, 4),
        round(delta, 4),
        round(nl_ratio, 4),
        round(lin_ratio, 4),
        round(max(0.0, phantom_gain), 4),
        round(tomo_slope, 4),
        round(spec_ent, 4),
        round(samp_ent, 4),
    ]
    return {
        "axes": ["d_sat", "d_crit", "d_div", "delta", "nl_ratio", "lin_ratio", "phantom_gain", "tomo_slope", "spectral_entropy", "sample_entropy"],
        "vector": vec,
        "holographic_state": (res.get("verdict") or {}).get("holographic_state"),
        "information_regime": (res.get("verdict") or {}).get("information_regime"),
    }


def map_universality(
    named_results: Dict[str, Dict[str, Any]],
    domain_map: Optional[Dict[str, str]] = None,
    n_clusters: int = 3,
) -> Dict[str, Any]:
    """Moteur Découverte 3b : Projette K systèmes de domaines variés dans l'espace
    holographique TLog, identifie des classes d'universalité (clustering agglomératif
    pur NumPy) et détecte les isomorphismes inter-domaines les plus proches.
    """
    names = list(named_results.keys())
    k = len(names)
    if k < 2:
        return {"status": "INSUFFICIENT_SYSTEMS", "n_systems": k}

    fps = [universal_fingerprint(named_results[nm]) for nm in names]
    V = np.array([fp["vector"] for fp in fps], dtype=np.float64)
    mu = np.mean(V, axis=0)
    sd = np.std(V, axis=0)
    Z = (V - mu) / np.maximum(sd, 1e-6)

    # Pairwise Euclidean distances in standardized holographic space
    diff = Z[:, None, :] - Z[None, :, :]
    D = np.sqrt(np.sum(diff * diff, axis=2))

    # Agglomerative average-linkage clustering in pure NumPy
    target_c = max(1, min(n_clusters, k))
    clusters: List[List[int]] = [[i] for i in range(k)]
    while len(clusters) > target_c:
        best_pair = (0, 1)
        best_dist = float("inf")
        for a in range(len(clusters)):
            for b in range(a + 1, len(clusters)):
                d_ab = float(np.mean(D[np.ix_(clusters[a], clusters[b])]))
                if d_ab < best_dist:
                    best_dist = d_ab
                    best_pair = (a, b)
        a, b = best_pair
        clusters[a] = clusters[a] + clusters[b]
        clusters.pop(b)

    # Identify cross-domain isomorphisms (closest pairs from different domains)
    pairs: List[Dict[str, Any]] = []
    for i in range(k):
        for j in range(i + 1, k):
            dom_i = (domain_map or {}).get(names[i], "unknown")
            dom_j = (domain_map or {}).get(names[j], "unknown")
            pairs.append({
                "system_a": names[i],
                "domain_a": dom_i,
                "system_b": names[j],
                "domain_b": dom_j,
                "cross_domain": bool(domain_map is None or dom_i != dom_j),
                "holographic_distance": round(float(D[i, j]), 4),
            })
    pairs.sort(key=lambda r: r["holographic_distance"])
    cross_pairs = [p for p in pairs if p["cross_domain"]][:5]

    classes = []
    for ci, members in enumerate(clusters, start=1):
        m_names = [names[m] for m in members]
        m_doms = sorted({(domain_map or {}).get(names[m], "unknown") for m in members})
        centroid = np.mean(V[members], axis=0)
        classes.append({
            "class_id": f"U{ci}",
            "members": m_names,
            "domains_spanned": m_doms,
            "is_cross_domain": len(m_doms) >= 2,
            "centroid": {ax: round(float(val), 3) for ax, val in zip(fps[0]["axes"], centroid)},
        })

    return {
        "status": "OK",
        "n_systems": k,
        "axes": fps[0]["axes"],
        "universality_classes": classes,
        "top_cross_domain_isomorphisms": cross_pairs,
        "fingerprints": {names[i]: fps[i]["vector"] for i in range(k)},
    }


def _build_french_summary(
    holo: Dict[str, Any],
    info_chaos: Dict[str, Any],
    tomo: Dict[str, Any],
    shear: Dict[str, Any],
    ctrl: Optional[Dict[str, Any]],
    attr: Optional[Dict[str, Any]],
    rob: Dict[str, Any],
) -> str:
    parts: List[str] = []
    state = holo["state"]
    delta = holo["non_convergence"]["spectral_gap_delta"]
    delta_txt = f"{delta:.2f}" if delta is not None else "n/d"
    parts.append(
        f"État holographique : {state} (écart spectral Δ={delta_txt}, "
        f"risque aveuglement Voie 1 : {holo['voie1_blind_risk']})."
    )

    reg = info_chaos.get("information_regime", "INDETERMINATE")
    nl = info_chaos.get("nonlinear_information_ratio")
    lin = info_chaos.get("linear_structure_ratio")
    if nl is not None and lin is not None:
        parts.append(
            f"Extraction chaos/information : {reg} "
            f"(information non-linéaire {nl * 100:.0f} %, structure linéaire {lin * 100:.0f} %)."
        )

    if tomo.get("status") == "OK":
        parts.append(
            f"Tomographie d'échelle : {tomo['scale_regime']} (échelle optimale n*={tomo['optimal_scale_n']})."
        )

    if shear.get("status") == "OK":
        parts.append(f"Cisaillement inter-ancres : {shear['early_warning']}.")

    if ctrl is not None and ctrl.get("status") == "OK":
        t_type = ctrl.get("transition_type", "NONE")
        extra = f", type={t_type}" if t_type != "NONE" else ""
        parts.append(
            f"Transition sur axe de contrôle : {ctrl['verdict']}{extra} "
            f"({ctrl['n_targets_significant']}/{ctrl['n_targets_tested']} cible(s) significative(s))."
        )

    if attr is not None and attr.get("status") == "OK":
        carriers = attr.get("carriers", [])
        if carriers:
            parts.append(f"Variables porteuses d'information : {', '.join(carriers[:5])}.")

    parts.append(f"Robustesse : {rob.get('verdict', 'INDETERMINATE')}.")
    return " ".join(parts)


def analyze(
    data: Union[Sequence[float], np.ndarray],
    control: Optional[Sequence[float]] = None,
    col_names: Optional[Sequence[str]] = None,
    fast: bool = False,
    seed: int = 0,
    sep_threshold: float = 2.0,
    null_alpha: float = 0.05,
) -> Dict[str, Any]:
    """Point d'entrée unifié de la Black Box TLog (1D ou 2D, avec ou sans contrôle)."""
    t0 = time.perf_counter()
    arr = np.asarray(data, dtype=np.float64)

    is_multivariate = arr.ndim == 2 and arr.shape[1] >= 2
    cloud: Optional[np.ndarray] = None
    dedup_info: Optional[Dict[str, Any]] = None

    if is_multivariate:
        mat_clean, kept_names, hygiene, dedup_info = prepare_matrix_with_continuity(
            arr, col_names=col_names, min_len=32
        )
        if not hygiene.sufficient or mat_clean.shape[1] == 0:
            return _sanitize_for_json(
                {
                    "schema": SCHEMA,
                    "version": VERSION,
                    "verdict": {
                        "holographic_state": "INDETERMINATE",
                        "information_regime": "INDETERMINATE",
                        "transition_verdict": "INCONCLUSIVE" if control is not None else "NOT_APPLICABLE",
                        "transition_type": "NONE",
                        "early_warning": "INSUFFICIENT_LENGTH",
                        "voie1_blind_risk": "LOW",
                        "robustness": "FRAGILE",
                        "optimal_scale_n": None,
                        "summary_fr": "Données insuffisantes ou trop fragmentées pour une triangulation holographique fiable.",
                    },
                    "hygiene": hygiene.to_dict(),
                    "deduplication": dedup_info,
                    "elapsed_ms": round((time.perf_counter() - t0) * 1000.0, 2),
                }
            )
        cloud = mat_clean
        std = np.std(mat_clean, axis=0)
        Z = (mat_clean - np.mean(mat_clean, axis=0)) / np.maximum(std, EPS)
        u, _, _ = np.linalg.svd(Z, full_matrices=False)
        x_1d = u[:, 0]
        names_for_attr = kept_names
    else:
        x_1d, hygiene = prepare_series_with_continuity(arr.ravel(), min_len=32)
        names_for_attr = [col_names[0]] if (col_names and len(col_names) >= 1) else ["series"]
        if not hygiene.sufficient or float(np.std(x_1d)) < EPS:
            return _sanitize_for_json(
                {
                    "schema": SCHEMA,
                    "version": VERSION,
                    "verdict": {
                        "holographic_state": "INDETERMINATE",
                        "information_regime": "INDETERMINATE",
                        "transition_verdict": "INCONCLUSIVE" if control is not None else "NOT_APPLICABLE",
                        "transition_type": "NONE",
                        "early_warning": "INSUFFICIENT_LENGTH",
                        "voie1_blind_risk": "LOW",
                        "robustness": "FRAGILE",
                        "optimal_scale_n": None,
                        "summary_fr": "Série trop courte, constante ou trop fragmentée pour une triangulation holographique fiable.",
                    },
                    "hygiene": hygiene.to_dict(),
                    "elapsed_ms": round((time.perf_counter() - t0) * 1000.0, 2),
                }
            )

    holo = compute_holographic_state(x_1d, cloud=cloud)
    tomo = scale_tomography(x_1d, cloud=cloud, n_scales=4 if fast else 5)
    info_chaos = information_chaos_decomposition(x_1d, n_surrogates=8 if fast else 14, seed=seed)
    shear = inter_anchor_shear(x_1d, cloud=cloud, n_windows=6 if fast else 8)

    ctrl_res: Optional[Dict[str, Any]] = None
    if control is not None:
        raw_mat = arr if arr.ndim == 2 else arr[:, None]
        raw_names = (
            [str(c) for c in col_names]
            if (col_names is not None and len(col_names) == raw_mat.shape[1])
            else [f"var_{i}" for i in range(raw_mat.shape[1])]
        )
        ctrl_res = scan_control_transition(
            control=control,
            targets=raw_mat,
            target_names=raw_names,
            n_null=60 if fast else 120,
            sep_threshold=sep_threshold,
            null_alpha=null_alpha,
            seed=seed,
        )

    attr_res: Optional[Dict[str, Any]] = None
    if is_multivariate and cloud is not None and cloud.shape[1] >= 2:
        attr_res = variable_attribution(cloud, names_for_attr, seed=seed)

    rob = robustness_audit(x_1d, holo, cloud=cloud, seed=seed)
    phantom = extract_phantom_observable(x_1d, n_surrogates=9 if fast else 15, seed=seed)
    ctrl_for_causal = (
        np.asarray(control, dtype=np.float64)
        if (control is not None and len(control) == len(x_1d))
        else None
    )
    causal_ew = causal_early_warning(x_1d, control=ctrl_for_causal, cloud=cloud)
    mo_res: Optional[Dict[str, Any]] = None
    if ctrl_for_causal is not None:
        mo_res = scan_multiorder_transitions(
            control=ctrl_for_causal,
            y=x_1d,
            max_ruptures=4,
            n_null=24 if fast else 36,
            alpha=null_alpha,
            seed=seed,
        )
    summary_fr = _build_french_summary(holo, info_chaos, tomo, shear, ctrl_res, attr_res, rob)
    if phantom.get("verdict") == "PHANTOM_EXTRACTED":
        summary_fr += (
            f" Observable fantôme extraite (gain ΔR²_NL={phantom['nonlinear_predictability_gain']:+.3f}, "
            f"z={phantom['z_phantom']:.2f})."
        )
    if causal_ew.get("verdict") == "HOLOGRAPHIC_LEAD_CONFIRMED":
        summary_fr += f" Avance holographique causale confirmée (+{causal_ew['lead_steps']} pas avant la surface)."

    out: Dict[str, Any] = {
        "schema": SCHEMA,
        "version": VERSION,
        "verdict": {
            "holographic_state": holo["state"],
            "information_regime": info_chaos.get("information_regime", "INDETERMINATE"),
            "transition_verdict": ctrl_res["verdict"] if ctrl_res is not None else "NOT_APPLICABLE",
            "transition_type": ctrl_res.get("transition_type", "NONE") if ctrl_res is not None else "NONE",
            "early_warning": shear.get("early_warning", "INSUFFICIENT_LENGTH"),
            "causal_early_warning": causal_ew.get("verdict", "NO_CAUSAL_ALERT"),
            "phantom_observable": phantom.get("verdict", "NO_PHANTOM_SIGNAL"),
            "voie1_blind_risk": holo["voie1_blind_risk"],
            "robustness": rob.get("verdict", "FRAGILE"),
            "optimal_scale_n": tomo.get("optimal_scale_n"),
            "summary_fr": summary_fr,
        },
        "hygiene": hygiene.to_dict(),
        "holographic": holo,
        "scale_tomography": tomo,
        "information_chaos": info_chaos,
        "inter_anchor_shear": shear,
        "control_transition": ctrl_res,
        "variable_attribution": attr_res,
        "phantom_observable": phantom,
        "causal_early_warning": causal_ew,
        "multiorder_transitions": mo_res,
        "robustness_audit": rob,
        "elapsed_ms": round((time.perf_counter() - t0) * 1000.0, 2),
    }
    ctrl_axis_v5 = ctrl_for_causal if ctrl_for_causal is not None else np.arange(len(x_1d), dtype=np.float64)
    ms_res: Optional[Dict[str, Any]] = None
    ow_res: Optional[Dict[str, Any]] = None
    if len(x_1d) >= 120:
        ms_res = scan_multiscale_pyramid(
            control=ctrl_axis_v5, y=x_1d, n_null=18 if fast else 24, alpha=null_alpha, seed=seed
        )
        ow_res = detect_openworld_novelty(
            control=ctrl_axis_v5, x=x_1d, cloud=cloud, n_windows=44 if fast else 72, seed=seed
        )
    out["multiscale_pyramid"] = ms_res
    out["openworld_novelty"] = ow_res
    out["epistemic_autopsy"] = audit_ambiguity(out)
    out["verdict"]["multiorder_ruptures"] = mo_res.get("n_significant_ruptures", 0) if mo_res else 0
    out["verdict"]["epistemic_status"] = out["epistemic_autopsy"]["reclassification"]
    out["verdict"]["multiscale_verdict"] = ms_res["verdict"] if ms_res else "INSUFFICIENT_LENGTH"
    out["verdict"]["openworld_verdict"] = ow_res["verdict"] if ow_res else "INSUFFICIENT_LENGTH"
    out["verdict"]["prospective_horizon"] = (
        ow_res["prospective_horizon"]["status"]
        if (ow_res and ow_res.get("status") == "OK")
        else "INSUFFICIENT_LENGTH"
    )
    out["universal_fingerprint"] = universal_fingerprint(out)
    if dedup_info is not None:
        out["deduplication"] = dedup_info
    return _sanitize_for_json(out)


# =============================================================================
# 11. EXPORT DE RAPPORT VISUEL HTML/SVG AUTONOME (--report)
# =============================================================================

def _svg_polyline_chart(
    series_list: List[Tuple[str, str, List[Tuple[float, float]]]],
    width: int = 560,
    height: int = 210,
    y_zero_line: bool = False,
    x_label: str = "",
    y_label: str = "",
) -> str:
    """Génère un graphique SVG léger sans aucune dépendance externe."""
    pad_l, pad_r, pad_t, pad_b = 52, 18, 18, 34
    all_pts = [pt for _, _, pts in series_list for pt in pts]
    if not all_pts:
        return '<div class="empty">Données insuffisantes pour tracer cette courbe.</div>'

    xs = [p[0] for p in all_pts]
    ys = [p[1] for p in all_pts]
    if y_zero_line:
        ys.append(0.0)
    xmin, xmax = min(xs), max(xs)
    ymin, ymax = min(ys), max(ys)
    if xmax <= xmin:
        xmax = xmin + 1.0
    if ymax <= ymin:
        ymax = ymin + 1.0
    ymargin = 0.08 * (ymax - ymin)
    ymin -= ymargin
    ymax += ymargin

    pw = width - pad_l - pad_r
    ph = height - pad_t - pad_b

    def sx(v: float) -> float:
        return pad_l + (v - xmin) / (xmax - xmin) * pw

    def sy(v: float) -> float:
        return pad_t + (1.0 - (v - ymin) / (ymax - ymin)) * ph

    elems = [
        f'<svg viewBox="0 0 {width} {height}" width="100%" style="max-width:{width}px;display:block;">',
        f'<rect x="{pad_l}" y="{pad_t}" width="{pw}" height="{ph}" fill="#0f172a" stroke="#334155" rx="4"/>',
    ]
    # Grille horizontale (4 lignes)
    for k in range(5):
        yv = ymin + k * (ymax - ymin) / 4.0
        yp = sy(yv)
        elems.append(f'<line x1="{pad_l}" y1="{yp:.1f}" x2="{pad_l+pw}" y2="{yp:.1f}" stroke="#1e293b" stroke-width="1"/>')
        elems.append(
            f'<text x="{pad_l-6}" y="{yp+4:.1f}" fill="#94a3b8" font-size="10" text-anchor="end">{yv:.1f}</text>'
        )
    if y_zero_line and ymin <= 0.0 <= ymax:
        y0 = sy(0.0)
        elems.append(
            f'<line x1="{pad_l}" y1="{y0:.1f}" x2="{pad_l+pw}" y2="{y0:.1f}" '
            f'stroke="#f59e0b" stroke-dasharray="5,4" stroke-width="1.3"/>'
        )
    for label, color, pts in series_list:
        if len(pts) < 2:
            continue
        pstr = " ".join(f"{sx(x):.1f},{sy(y):.1f}" for x, y in pts)
        elems.append(f'<polyline fill="none" stroke="{color}" stroke-width="2.2" points="{pstr}"/>')
        for x, y in pts:
            elems.append(f'<circle cx="{sx(x):.1f}" cy="{sy(y):.1f}" r="3" fill="{color}"/>')

    if x_label:
        elems.append(
            f'<text x="{pad_l + pw/2:.1f}" y="{height-6}" fill="#cbd5e1" font-size="11" text-anchor="middle">{html_lib.escape(x_label)}</text>'
        )
    if y_label:
        elems.append(
            f'<text x="14" y="{pad_t + ph/2:.1f}" fill="#cbd5e1" font-size="11" text-anchor="middle" '
            f'transform="rotate(-90 14 {pad_t + ph/2:.1f})">{html_lib.escape(y_label)}</text>'
        )
    elems.append("</svg>")
    legend = " ".join(
        f'<span style="margin-right:14px;font-size:12px;"><span style="display:inline-block;width:10px;height:10px;background:{c};border-radius:2px;margin-right:5px;"></span>{html_lib.escape(lbl)}</span>'
        for lbl, c, _ in series_list
    )
    return "\n".join(elems) + f'<div style="margin-top:6px;color:#cbd5e1;">{legend}</div>'


def export_html_report(res: Dict[str, Any], out_path: str, title: str = "Rapport TLog BlackBox") -> str:
    """Écrit un rapport HTML/SVG autonome et retourne le chemin généré."""
    v = res.get("verdict", {})
    holo = res.get("holographic") or {}
    anc = holo.get("anchors") or {}
    nc = holo.get("non_convergence") or {}
    tomo = res.get("scale_tomography") or {}
    ic = res.get("information_chaos") or {}
    shear = res.get("inter_anchor_shear") or {}
    attr = res.get("variable_attribution") or {}
    ctrl = res.get("control_transition") or {}

    def fmt(val: Any, nd: int = 2) -> str:
        return f"{val:.{nd}f}" if isinstance(val, (int, float)) else "n/d"

    # SVG 1 : Tomographie d'échelle
    tomo_series: List[Tuple[str, str, List[Tuple[float, float]]]] = []
    if tomo.get("profiles"):
        for key, lbl, col in [
            ("tlog_sat", "T_log Saturation", "#38bdf8"),
            ("tlog_crit", "T_log Criticité", "#f59e0b"),
            ("tlog_div", "T_log Divergence", "#f43f5e"),
        ]:
            pts = [(p["log_n"], p[key]) for p in tomo["profiles"] if p.get(key) is not None]
            if pts:
                tomo_series.append((lbl, col, pts))
    svg_tomo = _svg_polyline_chart(
        tomo_series, y_zero_line=True, x_label="log(n)", y_label="T_log(n, d)"
    )

    # SVG 2 : Cisaillement inter-ancres
    shear_series: List[Tuple[str, str, List[Tuple[float, float]]]] = []
    if shear.get("trajectory"):
        for key, lbl, col in [
            ("d_sat", "d_sat (surface)", "#38bdf8"),
            ("d_div", "d_div (profondeur)", "#f43f5e"),
            ("delta", "Écart Δ = d_div - d_sat", "#a78bfa"),
        ]:
            pts = [(float(p["center_index"]), p[key]) for p in shear["trajectory"] if p.get(key) is not None]
            if pts:
                shear_series.append((lbl, col, pts))
    svg_shear = _svg_polyline_chart(
        shear_series, y_zero_line=False, x_label="Index fenêtre", y_label="Dimension / Δ"
    )

    # Barre Information / Chaos
    nl = (ic.get("nonlinear_information_ratio") or 0.0) * 100.0
    li = (ic.get("linear_structure_ratio") or 0.0) * 100.0
    no = (ic.get("irreducible_noise_ratio") or 0.0) * 100.0

    # Table d'attribution multivariée
    attr_html = ""
    if attr.get("status") == "OK" and attr.get("variables"):
        rows_html = []
        for row in attr["variables"]:
            rows_html.append(
                f"<tr><td>{html_lib.escape(str(row['name']))}</td>"
                f"<td><span class='badge'>{html_lib.escape(str(row['role']))}</span></td>"
                f"<td>{fmt(row.get('z_nonlinear'))}</td>"
                f"<td>{fmt(row.get('d_sat_individual'))}</td>"
                f"<td>{fmt(row.get('marginal_d_div'))}</td></tr>"
            )
        attr_html = (
            "<section class='card'><h2>Pilier 4 — Attribution par variable</h2>"
            "<table><thead><tr><th>Variable</th><th>Rôle</th><th>z non-linéaire</th>"
            "<th>d_sat</th><th>Δd_div marginal</th></tr></thead>"
            f"<tbody>{''.join(rows_html)}</tbody></table></section>"
        )

    # Table de transition sur axe de contrôle
    ctrl_html = ""
    if ctrl.get("status") == "OK" and ctrl.get("targets"):
        rows_c = []
        for t in ctrl["targets"]:
            rows_c.append(
                f"<tr><td>{html_lib.escape(str(t['target']))}</td>"
                f"<td><span class='badge'>{html_lib.escape(str(t['transition_type']))}</span></td>"
                f"<td>{fmt(t.get('cohen_d_raw'))}</td>"
                f"<td>{fmt(t.get('step_gain_over_smooth'))}</td>"
                f"<td>{fmt(t.get('dynamical_d'))}</td>"
                f"<td>{fmt(t.get('p_fdr_level'), 3)} / {fmt(t.get('p_fdr_dynamical'), 3)}</td></tr>"
            )
        ctrl_html = (
            "<section class='card'><h2>Transition sur axe de contrôle</h2>"
            "<table><thead><tr><th>Cible</th><th>Type</th><th>Cohen-d niveau</th>"
            "<th>Gain vs lisse</th><th>d dynamique</th><th>p_FDR (niv / dyn)</th></tr></thead>"
            f"<tbody>{''.join(rows_c)}</tbody></table></section>"
        )

    # Moteurs Découverte v3.1 (Observable fantôme + Alerte causale)
    ph = res.get("phantom_observable") or {}
    ew = res.get("causal_early_warning") or {}
    disc_cards = ""
    if ph.get("status") == "OK":
        p_series = ph.get("phantom_series") or []
        p_pts = [(float(i), float(val)) for i, val in enumerate(p_series[:240])]
        svg_ph = _svg_polyline_chart(
            [("Observable fantôme y_NL(t)", "#22c55e", p_pts)],
            x_label="Index temporel",
            y_label="y_fantôme",
        ) if len(p_pts) >= 4 else "<p class='sub'>Série trop courte.</p>"
        disc_cards += (
            f"<section class='card'><h2>Découverte 1 — Observable Fantôme ({html_lib.escape(str(ph.get('verdict')))})</h2>"
            f"<div class='sub'>R² linéaire = <b>{fmt(ph.get('r2_linear'), 3)}</b> &rarr; R² géométrique = <b>{fmt(ph.get('r2_geometric'), 3)}</b> &bull; "
            f"Gain ΔR²_NL = <b>{fmt(ph.get('nonlinear_predictability_gain'), 4)}</b> &bull; z = <b>{fmt(ph.get('z_phantom'), 2)}</b> (p = {fmt(ph.get('p_phantom'), 3)})</div>"
            f"{svg_ph}</section>"
        )
    if ew.get("status") == "OK":
        lead_txt = f"+{ew.get('lead_steps')} pas" if ew.get("lead_steps") is not None else "n/d"
        if ew.get("lead_control") is not None:
            lead_txt += f" (Δc = {fmt(ew.get('lead_control'), 4)})"
        disc_cards += (
            f"<section class='card'><h2>Découverte 2 — Alerte Causale Pré-Rupture ({html_lib.escape(str(ew.get('verdict')))})</h2>"
            f"<div class='grid' style='margin-bottom:0;'>"
            f"<div><div class='lbl'>Alerte Holographique</div><div class='kpi'>{ew.get('control_holographic_alert') if ew.get('control_holographic_alert') is not None else (ew.get('t_holographic_alert') if ew.get('t_holographic_alert') is not None else 'Aucune')}</div><div class='sub'>max z_holo = {fmt(ew.get('max_z_holographic'), 2)}</div></div>"
            f"<div><div class='lbl'>Alerte Surface (μ / σ)</div><div class='kpi'>{ew.get('control_surface_alert') if ew.get('control_surface_alert') is not None else (ew.get('t_surface_alert') if ew.get('t_surface_alert') is not None else 'Aucune')}</div><div class='sub'>max z_surf = {fmt(ew.get('max_z_surface'), 2)}</div></div>"
            f"<div><div class='lbl'>Temps d'Avance</div><div class='kpi'>{html_lib.escape(lead_txt)}</div><div class='sub'>Fenêtre causale W = {ew.get('window_size')}</div></div>"
            f"</div></section>"
        )

    doc = f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8"/>
<title>{html_lib.escape(title)}</title>
<style>
  body {{ font-family: system-ui, -apple-system, sans-serif; background:#020617; color:#e2e8f0; margin:0; padding:28px; line-height:1.5; }}
  .wrap {{ max-width:1100px; margin:0 auto; }}
  h1 {{ margin:0 0 6px; font-size:24px; color:#f8fafc; }}
  h2 {{ margin:0 0 12px; font-size:16px; color:#93c5fd; text-transform:uppercase; letter-spacing:0.04em; }}
  .sub {{ color:#94a3b8; font-size:13px; margin-bottom:20px; }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fit, minmax(220px, 1fr)); gap:14px; margin-bottom:18px; }}
  .two {{ display:grid; grid-template-columns:repeat(auto-fit, minmax(420px, 1fr)); gap:16px; margin-bottom:18px; }}
  .card {{ background:#0f172a; border:1px solid #1e293b; border-radius:10px; padding:16px; margin-bottom:16px; }}
  .kpi {{ font-size:20px; font-weight:700; color:#f8fafc; margin-top:4px; }}
  .lbl {{ font-size:11px; color:#94a3b8; text-transform:uppercase; letter-spacing:0.05em; }}
  .badge {{ display:inline-block; padding:2px 8px; border-radius:999px; background:#1e293b; color:#38bdf8; font-size:11px; font-weight:600; }}
  .bar {{ display:flex; height:22px; border-radius:6px; overflow:hidden; background:#1e293b; margin:10px 0; }}
  table {{ width:100%; border-collapse:collapse; font-size:13px; }}
  th, td {{ text-align:left; padding:8px 10px; border-bottom:1px solid #1e293b; }}
  th {{ color:#94a3b8; font-weight:600; }}
  .summary {{ background:#111c33; border-left:4px solid #38bdf8; padding:12px 16px; border-radius:6px; margin-bottom:18px; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>{html_lib.escape(title)}</h1>
  <div class="sub">Version {html_lib.escape(str(res.get('version')))} &bull; Schéma {html_lib.escape(str(res.get('schema')))} &bull; Calculé en {res.get('elapsed_ms')} ms</div>

  <div class="summary">{html_lib.escape(str(v.get('summary_fr', '')))}</div>

  <div class="grid">
    <div class="card"><div class="lbl">État holographique</div><div class="kpi">{html_lib.escape(str(v.get('holographic_state')))}</div></div>
    <div class="card"><div class="lbl">Régime d'information</div><div class="kpi">{html_lib.escape(str(v.get('information_regime')))}</div></div>
    <div class="card"><div class="lbl">Transition contrôle</div><div class="kpi">{html_lib.escape(str(v.get('transition_verdict')))}</div></div>
    <div class="card"><div class="lbl">Alerte pré-rupture</div><div class="kpi">{html_lib.escape(str(v.get('early_warning')))}</div></div>
    <div class="card"><div class="lbl">Risque aveugl. Voie 1</div><div class="kpi">{html_lib.escape(str(v.get('voie1_blind_risk')))}</div></div>
    <div class="card"><div class="lbl">Robustesse</div><div class="kpi">{html_lib.escape(str(v.get('robustness')))}</div></div>
  </div>

  <section class="card">
    <h2>Ancres Voie 2 (jamais moyennées)</h2>
    <div class="grid" style="margin-bottom:0;">
      <div><div class="lbl">Classe 1 — Saturation</div><div class="kpi">d = {fmt((anc.get('saturation') or {}).get('primary'))}</div><div class="sub">T_log = {fmt((anc.get('saturation') or {}).get('tlog'))}</div></div>
      <div><div class="lbl">Classe 2 — Criticité</div><div class="kpi">d = {fmt((anc.get('criticality') or {}).get('primary'))}</div><div class="sub">T_log = {fmt((anc.get('criticality') or {}).get('tlog'))}</div></div>
      <div><div class="lbl">Classe 3 — Divergence</div><div class="kpi">d = {fmt((anc.get('divergence') or {}).get('primary'))}</div><div class="sub">T_log = {fmt((anc.get('divergence') or {}).get('tlog'))}</div></div>
      <div><div class="lbl">Écart spectral Δ &amp; Contrepoids β</div><div class="kpi">Δ = {fmt(nc.get('spectral_gap_delta'))}</div><div class="sub">β = {fmt((anc.get('null_counterweight') or {}).get('beta'))} ({html_lib.escape(str((anc.get('null_counterweight') or {}).get('status')))})</div></div>
    </div>
  </section>

  <section class="card">
    <h2>Pilier 2 — Décomposition Information / Chaos</h2>
    <div class="bar">
      <div style="width:{nl:.1f}%;background:#22c55e;" title="Information non-linéaire"></div>
      <div style="width:{li:.1f}%;background:#38bdf8;" title="Structure linéaire"></div>
      <div style="width:{no:.1f}%;background:#475569;" title="Bruit irréductible"></div>
    </div>
    <div class="sub" style="margin:0;">
      Information non-linéaire : <b>{nl:.1f} %</b> (z = {fmt(ic.get('z_nonlinear'))}, p = {fmt(ic.get('p_nonlinear'), 3)}) &bull;
      Mémoire linéaire : <b>{li:.1f} %</b> &bull;
      Bruit irréductible : <b>{no:.1f} %</b>
    </div>
  </section>

  <div class="two">
    <section class="card"><h2>Pilier 1 — Tomographie d'échelle (n* = {v.get('optimal_scale_n')})</h2>{svg_tomo}</section>
    <section class="card"><h2>Pilier 3 — Cisaillement inter-ancres</h2>{svg_shear}</section>
  </div>

  {ctrl_html}
  {attr_html}
  {disc_cards}
</div>
</body>
</html>
"""
    parent = os.path.dirname(os.path.abspath(out_path))
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(doc)
    return out_path


# =============================================================================


def export_universality_html_report(
    umap: Dict[str, Any],
    out_path: str,
    title: str = "Atlas d'Universalité Inter-Domaines — TLog BlackBox",
) -> str:
    """Exporte un rapport HTML/SVG autonome avec projection PCA 2D des empreintes
    holographiques 8D, classes d'universalité et isomorphismes inter-domaines.
    """
    fps_map = umap.get("fingerprints") or {}
    classes = umap.get("universality_classes") or []
    isos = umap.get("top_cross_domain_isomorphisms") or []
    names = list(fps_map.keys())

    palette = ["#38bdf8", "#22c55e", "#f59e0b", "#f43f5e", "#a855f7", "#14b8a6"]
    member_class: Dict[str, Tuple[str, str]] = {}
    for ci, cl in enumerate(classes):
        col = palette[ci % len(palette)]
        for m in cl.get("members", []):
            member_class[m] = (cl["class_id"], col)

    svg_map = "<p class='sub'>Nombre de systèmes insuffisant.</p>"
    if len(names) >= 3:
        V = np.array([fps_map[nm] for nm in names], dtype=np.float64)
        mu = np.mean(V, axis=0)
        sd = np.maximum(np.std(V, axis=0), 1e-6)
        Z = (V - mu) / sd
        _, svals, vt = np.linalg.svd(Z, full_matrices=False)
        coords = Z @ vt[:2].T
        var_exp = (svals[:2] ** 2) / max(float(np.sum(svals ** 2)), 1e-9) * 100.0

        w, h = 760, 380
        pad_l, pad_r, pad_t, pad_b = 58, 130, 34, 42
        pw, ph = w - pad_l - pad_r, h - pad_t - pad_b
        xmin, xmax = float(np.min(coords[:, 0])), float(np.max(coords[:, 0]))
        ymin, ymax = float(np.min(coords[:, 1])), float(np.max(coords[:, 1]))
        dx = max(xmax - xmin, 1e-6) * 0.14
        dy = max(ymax - ymin, 1e-6) * 0.18
        xmin -= dx; xmax += dx; ymin -= dy; ymax += dy

        def sx(val: float) -> float:
            return pad_l + (val - xmin) / (xmax - xmin) * pw

        def sy(val: float) -> float:
            return pad_t + ph - (val - ymin) / (ymax - ymin) * ph

        elems = [
            f"<rect x='0' y='0' width='{w}' height='{h}' rx='10' fill='#0f172a'/>",
            f"<line x1='{pad_l}' y1='{sy(0.0):.1f}' x2='{w - pad_r}' y2='{sy(0.0):.1f}' stroke='#1e293b' stroke-dasharray='4,4'/>",
            f"<line x1='{sx(0.0):.1f}' y1='{pad_t}' x2='{sx(0.0):.1f}' y2='{h - pad_b}' stroke='#1e293b' stroke-dasharray='4,4'/>",
            f"<text x='{w // 2 - 30}' y='{h - 10}' fill='#94a3b8' font-size='11' text-anchor='middle'>PC1 holographique ({var_exp[0]:.1f} % variance)</text>",
            f"<text x='16' y='{h // 2}' fill='#94a3b8' font-size='11' text-anchor='middle' transform='rotate(-90 16 {h // 2})'>PC2 holographique ({var_exp[1]:.1f} % variance)</text>",
        ]
        # Draw links for top 3 cross-domain isomorphisms
        name_to_idx = {nm: i for i, nm in enumerate(names)}
        for iso in isos[:3]:
            ia = name_to_idx.get(iso["system_a"])
            ib = name_to_idx.get(iso["system_b"])
            if ia is not None and ib is not None:
                elems.append(
                    f"<line x1='{sx(coords[ia,0]):.1f}' y1='{sy(coords[ia,1]):.1f}' "
                    f"x2='{sx(coords[ib,0]):.1f}' y2='{sy(coords[ib,1]):.1f}' "
                    f"stroke='#64748b' stroke-width='1.2' stroke-dasharray='3,3' opacity='0.7'/>"
                )
        for i, nm in enumerate(names):
            cid, col = member_class.get(nm, ("U?", "#cbd5e1"))
            px, py = sx(coords[i, 0]), sy(coords[i, 1])
            dy_lbl = -9 if (i % 2 == 0) else 15
            elems.append(f"<circle cx='{px:.1f}' cy='{py:.1f}' r='6.5' fill='{col}' stroke='#0b1220' stroke-width='1.5'/>")
            elems.append(
                f"<text x='{px + 9:.1f}' y='{py + dy_lbl * 0.45:.1f}' fill='#e2e8f0' font-size='10.5'>{html_lib.escape(nm)} ({cid})</text>"
            )
        # Legend
        for ci, cl in enumerate(classes):
            col = palette[ci % len(palette)]
            ly = pad_t + 16 + ci * 20
            elems.append(f"<circle cx='{w - pad_r + 18}' cy='{ly}' r='5' fill='{col}'/>")
            elems.append(f"<text x='{w - pad_r + 29}' y='{ly + 4}' fill='#cbd5e1' font-size='11'>{html_lib.escape(cl['class_id'])} ({len(cl['members'])})</text>")
        svg_map = f"<svg viewBox='0 0 {w} {h}' style='width:100%;height:auto;display:block;'>" + "".join(elems) + "</svg>"

    cls_rows = "".join(
        f"<tr><td><b>{html_lib.escape(cl['class_id'])}</b></td>"
        f"<td>{html_lib.escape(', '.join(cl.get('domains_spanned', [])))}</td>"
        f"<td>{html_lib.escape(', '.join(cl.get('members', [])))}</td>"
        f"<td>Δ={cl['centroid'].get('delta', 0):.2f} · NL={cl['centroid'].get('nl_ratio', 0)*100:.0f}% · Lin={cl['centroid'].get('lin_ratio', 0)*100:.0f}%</td></tr>"
        for cl in classes
    )
    iso_rows = "".join(
        f"<tr><td><b>{html_lib.escape(p['system_a'])}</b> ({html_lib.escape(p['domain_a'])})</td>"
        f"<td><b>{html_lib.escape(p['system_b'])}</b> ({html_lib.escape(p['domain_b'])})</td>"
        f"<td><b>{p['holographic_distance']:.3f}</b></td></tr>"
        for p in isos
    )

    doc = f"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><title>{html_lib.escape(title)}</title>
<style>
  body {{ margin:0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background:#0b1220; color:#e2e8f0; line-height:1.5; }}
  .wrap {{ max-width:980px; margin:0 auto; padding:28px 20px 44px; }}
  h1 {{ margin:0 0 6px; font-size:23px; color:#f8fafc; }}
  .sub {{ color:#94a3b8; font-size:13px; margin-bottom:18px; }}
  .card {{ background:#111c32; border:1px solid #1e293b; border-radius:12px; padding:18px; margin-bottom:18px; }}
  .card h2 {{ margin:0 0 12px; font-size:15px; color:#cbd5e1; text-transform:uppercase; letter-spacing:0.05em; }}
  table {{ width:100%; border-collapse:collapse; font-size:13px; }}
  th, td {{ text-align:left; padding:8px 10px; border-bottom:1px solid #1e293b; }}
  th {{ color:#94a3b8; font-weight:600; }}
</style></head><body>
<div class="wrap">
  <h1>{html_lib.escape(title)}</h1>
  <div class="sub">TLog BlackBox {html_lib.escape(VERSION)} &bull; {umap.get('n_systems', 0)} systèmes projetés dans l'espace holographique 8D sans unités</div>
  <section class="card"><h2>Projection PCA 2D de l'Espace d'Universalité TLog</h2>{svg_map}</section>
  <section class="card"><h2>Classes d'Universalité Émergentes</h2>
    <table><thead><tr><th>Classe</th><th>Domaines couverts</th><th>Systèmes membres</th><th>Signature centroïde</th></tr></thead><tbody>{cls_rows}</tbody></table>
  </section>
  <section class="card"><h2>Isomorphismes Inter-Domaines les Plus Proches</h2>
    <table><thead><tr><th>Système A</th><th>Système B</th><th>Distance holographique</th></tr></thead><tbody>{iso_rows}</tbody></table>
  </section>
</div></body></html>"""
    parent = os.path.dirname(os.path.abspath(out_path))
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(doc)
    return out_path


# =============================================================================
# 12. LECTURE CSV ET INTERFACE EN LIGNE DE COMMANDE
# =============================================================================

def load_csv_file(
    path: str,
    control_col: Optional[str] = None,
    target_cols: Optional[Sequence[str]] = None,
) -> Tuple[np.ndarray, List[str], Optional[np.ndarray]]:
    """Charge un fichier CSV numérique (détection automatique du délimiteur)."""
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        sample = f.read(4096)
        f.seek(0)
        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=",;\t ")
        except csv.Error:
            dialect = csv.excel
        reader = csv.DictReader(f, dialect=dialect)
        if not reader.fieldnames:
            raise ValueError("Fichier CSV sans en-tête.")
        headers = [h.strip() for h in reader.fieldnames if h is not None]
        rows = list(reader)

    if not rows:
        raise ValueError("Fichier CSV vide.")

    def _parse_col(col_name: str) -> Optional[np.ndarray]:
        vals = []
        valid_count = 0
        for r in rows:
            raw = (r.get(col_name) or "").strip()
            if raw == "" or raw.lower() in {"na", "nan", "null", "none"}:
                vals.append(float("nan"))
            else:
                try:
                    vals.append(float(raw.replace(",", ".")))
                    valid_count += 1
                except ValueError:
                    return None
        return np.array(vals, dtype=np.float64) if valid_count > 0 else None

    ctrl_arr: Optional[np.ndarray] = None
    if control_col is not None:
        if control_col not in headers:
            raise ValueError(f"Colonne de contrôle introuvable : '{control_col}'. Colonnes : {headers}")
        ctrl_arr = _parse_col(control_col)
        if ctrl_arr is None:
            raise ValueError(f"Colonne de contrôle non numérique : '{control_col}'.")

    chosen = list(target_cols) if target_cols else [h for h in headers if h != control_col]
    cols_data: List[np.ndarray] = []
    cols_names: List[str] = []
    for name in chosen:
        if name not in headers:
            raise ValueError(f"Colonne cible introuvable : '{name}'.")
        parsed = _parse_col(name)
        if parsed is not None:
            cols_data.append(parsed)
            cols_names.append(name)

    if not cols_data:
        raise ValueError("Aucune colonne cible numérique exploitable dans le CSV.")

    return np.column_stack(cols_data), cols_names, ctrl_arr


def _print_human_report(res: Dict[str, Any]) -> None:
    v = res["verdict"]
    print("=" * 72)
    print(f"  TLOG BLACKBOX ({res['version']})")
    print("=" * 72)
    print(f"  État holographique  : {v['holographic_state']}")
    print(f"  Régime d'information: {v['information_regime']}")
    print(f"  Transition contrôle : {v['transition_verdict']} ({v.get('transition_type', 'NONE')})")
    print(f"  Alerte pré-rupture  : {v['early_warning']}")
    print(f"  Risque aveugl. V1   : {v['voie1_blind_risk']}")
    print(f"  Échelle optimale n* : {v['optimal_scale_n']}")
    print(f"  Robustesse          : {v['robustness']}")
    print("-" * 72)

    holo = res.get("holographic")
    if holo:
        anc = holo["anchors"]
        nc = holo["non_convergence"]
        print("  Ancres Voie 2 (jamais moyennées) :")
        print(f"    Classe 1 Saturation  : d={anc['saturation']['primary']}  (T_log={anc['saturation']['tlog']})")
        print(f"    Classe 2 Criticité   : d={anc['criticality']['primary']}  (T_log={anc['criticality']['tlog']})")
        print(f"    Classe 3 Divergence  : d={anc['divergence']['primary']}  (T_log={anc['divergence']['tlog']})")
        print(f"    Classe 4 Null (β)    : β={anc['null_counterweight']['beta']}  [{anc['null_counterweight']['status']}]")
        print(f"    Écart spectral Δ     : {nc['spectral_gap_delta']}  (cohérence={nc['directional_coherence']})")

    ic = res.get("information_chaos")
    if ic and ic.get("status") == "OK":
        print("  Décomposition Information / Chaos :")
        print(
            f"    Non-linéaire={ic['nonlinear_information_ratio']*100:.1f}% | "
            f"Linéaire={ic['linear_structure_ratio']*100:.1f}% | "
            f"Bruit={ic['irreducible_noise_ratio']*100:.1f}% "
            f"(z_nl={ic['z_nonlinear']:.2f}, p={ic['p_nonlinear']:.3f})"
        )

    attr = res.get("variable_attribution")
    if attr and attr.get("status") == "OK":
        print("  Attribution par variable :")
        print(f"    Porteuses d'info     : {attr['carriers']}")
        print(f"    Moteurs divergence   : {attr['divergence_drivers']}")
        print(f"    Socle saturé         : {attr['saturated_base']}")

    print("-" * 72)
    print(f"  Synthèse : {v['summary_fr']}")
    print(f"  Temps    : {res['elapsed_ms']} ms")
    print("=" * 72)


# =============================================================================
# 13. AUTO-TESTS & BENCHMARKS ADVERSARIAUX (--selftest / --demo)
# =============================================================================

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


def run_selftest(verbose: bool = True) -> bool:
    """Suite de 10 tests de validation couvrant tous les piliers et cas pièges."""
    rng = np.random.default_rng(42)
    checks: List[Tuple[str, bool, str]] = []

    # 1. Bruit blanc 1D
    wn = rng.normal(0.0, 1.0, size=360)
    r_wn = analyze(wn, fast=True, seed=1)
    checks.append(("1. Bruit blanc -> PURE_NOISE", r_wn["verdict"]["information_regime"] == "PURE_NOISE", str(r_wn["verdict"]["information_regime"])))

    # 2. Mémoire linéaire AR(1)
    ar1 = _generate_ar1(360, phi=0.88, seed=99)
    r_ar = analyze(ar1, fast=True, seed=2)
    checks.append(("2. Processus AR(1) -> LINEAR_MEMORY", r_ar["verdict"]["information_regime"] == "LINEAR_MEMORY", f"{r_ar['verdict']['information_regime']} (z_lin={r_ar['information_chaos']['z_linear']})"))

    # 3. Chaos déterministe de Hénon
    henon = _generate_henon(380)
    r_he = analyze(henon, fast=True, seed=3)
    checks.append(("3. Chaos de Hénon -> information non-linéaire", r_he["verdict"]["information_regime"] in {"NONLINEAR_INFORMATION", "MIXED_COMPLEXITY"}, f"{r_he['verdict']['information_regime']} (z_nl={r_he['information_chaos']['z_nonlinear']})"))

    # 4. Nuage D=7 -> franchit d > 4.0
    high_d = rng.normal(0.0, 1.0, size=(320, 7))
    r_hd = analyze(high_d, fast=True, seed=4)
    d_div_hd = r_hd["holographic"]["anchors"]["divergence"]["primary"]
    checks.append(("4. Nuage D=7 -> franchit d > 4.0", d_div_hd is not None and d_div_hd > 4.0 and r_hd["verdict"]["holographic_state"] in {"DIVERGENCE", "CONTRADICTORY_TENSION"}, f"state={r_hd['verdict']['holographic_state']}, d_div={d_div_hd}"))

    # 5. Tendance monotone lisse -> NO_EVIDENCE
    t = np.linspace(0.0, 10.0, 240)
    smooth_y = 2.5 * t + 0.3 * (t ** 2) + rng.normal(0.0, 0.25, size=240)
    r_sm = analyze(smooth_y, control=t, fast=True, seed=5)
    checks.append(("5. Tendance lisse -> NO_EVIDENCE (zéro faux positif)", r_sm["verdict"]["transition_verdict"] == "NO_EVIDENCE", str(r_sm["verdict"]["transition_verdict"])))

    # 6. Rupture de niveau (step shift) -> REGIME_CHANGE (LEVEL_SHIFT)
    step_y = np.where(t >= 5.0, 4.0, 0.0) + rng.normal(0.0, 0.35, size=240)
    r_st = analyze(step_y, control=t, fast=True, seed=6)
    checks.append(("6. Rupture de niveau -> REGIME_CHANGE", r_st["verdict"]["transition_verdict"] == "REGIME_CHANGE", f"{r_st['verdict']['transition_verdict']} ({r_st['verdict']['transition_type']})"))

    # 7. Rupture dynamique silencieuse (moyenne=0 ET variance=1 constantes : sinusoïde -> chaos)
    t_sil = np.linspace(0.0, 10.0, 320)
    left_s = np.sin(np.linspace(0.0, 10.0 * math.pi, 160))
    left_s = (left_s - np.mean(left_s)) / np.std(left_s)
    right_s = _generate_henon(160)
    right_s = (right_s - np.mean(right_s)) / np.std(right_s)
    silent_y = np.concatenate([left_s, right_s])
    r_sil = analyze(silent_y, control=t_sil, fast=True, seed=7)
    checks.append(("7. Rupture silencieuse (moyenne & variance constantes)", r_sil["verdict"]["transition_verdict"] == "REGIME_CHANGE" and r_sil["verdict"]["transition_type"] == "DYNAMICAL_SILENT", f"{r_sil['verdict']['transition_verdict']} ({r_sil['verdict']['transition_type']})"))

    # 8. Hygiène NaN sans compactage silencieux
    gapped = henon.copy()
    gapped[100:115] = np.nan
    r_gap = analyze(gapped, fast=True, seed=8)
    checks.append(("8. Continuité NaN (aucun compactage silencieux)", r_gap["hygiene"]["fragmented"] is True and r_gap["hygiene"]["longest_run_len"] == 265, f"longest_run={r_gap['hygiene']['longest_run_len']}"))

    # 9. Attracteur continu de Lorenz 3D
    lorenz = _generate_lorenz(420)
    r_lo = analyze(lorenz, col_names=["L_x", "L_y", "L_z"], fast=True, seed=9)
    d_crit_lo = r_lo["holographic"]["anchors"]["criticality"]["primary"]
    checks.append(("9. Attracteur de Lorenz 3D -> structure détectée", d_crit_lo is not None and 1.2 <= d_crit_lo <= 3.0 and r_lo["verdict"]["information_regime"] != "PURE_NOISE", f"d_crit={d_crit_lo}, regime={r_lo['verdict']['information_regime']}"))

    # 10. Attribution multivariée + déduplication affine
    n_m = 300
    c_henon = _generate_henon(n_m)
    c_sine = np.sin(np.linspace(0.0, 6.0 * math.pi, n_m))
    mat = np.column_stack([c_henon, c_sine, rng.normal(0, 1, n_m), rng.normal(0, 1, n_m), rng.normal(0, 1, n_m), c_henon * 2.0 + 5.0])
    r_mv = analyze(mat, col_names=["henon_chaos", "onde_calme", "bruit_1", "bruit_2", "bruit_3", "copie_henon"], fast=True, seed=10)
    carriers = r_mv["variable_attribution"]["carriers"]
    dups = r_mv["deduplication"]["duplicate_groups"]
    checks.append(("10. Attribution multivariée + déduplication", ("henon_chaos" in carriers) and (len(dups) == 1), f"carriers={carriers}, dups={len(dups)}"))

    # 11. Moteur Découverte 1 : Extraction d'Observable Fantôme (Hénon extrait vs AR(1) rejeté)
    ph_he = r_he["phantom_observable"]
    ph_ar = r_ar["phantom_observable"]
    checks.append(("11. Observable fantôme (Hénon extrait / AR1 rejeté)", ph_he["verdict"] == "PHANTOM_EXTRACTED" and ph_ar["verdict"] == "NO_PHANTOM_SIGNAL", f"henon={ph_he['verdict']} (ΔR²={ph_he.get('nonlinear_predictability_gain')}), ar1={ph_ar['verdict']}"))

    # 12. Moteur Découverte 2 : Temps d'avance holographique causal (dynamique change avant la moyenne)
    t_ew = np.linspace(0.0, 1.0, 360)
    pre_seg = np.sin(np.linspace(0.0, 14.0 * math.pi, 180))
    pre_seg = (pre_seg - np.mean(pre_seg)) / np.std(pre_seg)
    mid_seg = _generate_henon(90)
    mid_seg = (mid_seg - np.mean(mid_seg)) / np.std(mid_seg)
    post_seg = _generate_henon(90)
    post_seg = (post_seg - np.mean(post_seg)) / np.std(post_seg) + 4.0
    ew_sig = np.concatenate([pre_seg, mid_seg, post_seg])
    ew_res = causal_early_warning(ew_sig, control=t_ew)
    checks.append(("12. Alerte causale pré-rupture (avance holographique)", ew_res["verdict"] == "HOLOGRAPHIC_LEAD_CONFIRMED" and (ew_res["lead_steps"] or 0) > 0, f"{ew_res['verdict']} (lead={ew_res['lead_steps']} pas)"))

    # 13. Moteur Découverte 3 : Cartographie d'universalité inter-domaines
    umap = map_universality({"henon": r_he, "ar1": r_ar, "white": r_wn, "lorenz": r_lo}, domain_map={"henon": "chaos_discret", "ar1": "stochastique", "white": "bruit", "lorenz": "chaos_continu"}, n_clusters=2)
    checks.append(("13. Cartographie d'universalité inter-domaines", umap["status"] == "OK" and len(umap["top_cross_domain_isomorphisms"]) >= 1, f"top_iso={umap['top_cross_domain_isomorphisms'][0]['system_a']}<->{umap['top_cross_domain_isomorphisms'][0]['system_b']} (d={umap['top_cross_domain_isomorphisms'][0]['holographic_distance']})"))

    # 14. Spectre multi-ordres (5 ordres k=0..4) sur transition continue du 2e ordre (coude de pente)
    g_kink = np.linspace(0.0, 2.0, 180)
    y_kink = np.where(g_kink < 1.0, 1.0 - 0.15 * g_kink, 0.85 - 1.4 * (g_kink - 1.0)) + rng.normal(0.0, 0.012, size=180)
    mo_kink = scan_multiorder_transitions(g_kink, y_kink, max_ruptures=3, n_null=24, seed=14)
    kink_ok = mo_kink["n_significant_ruptures"] >= 1 and any(abs(r["control_value"] - 1.0) < 0.12 for r in mo_kink["significant_ruptures"])
    checks.append(("14. Multi-ordres (5 ordres) : coude continu 2e ordre", kink_ok, f"n_sig={mo_kink['n_significant_ruptures']}, c*={[r['control_value'] for r in mo_kink['significant_ruptures']]}"))

    # 15. Autopsie épistémique (requalification faux négatif d'ordre 0 / faux positif surface)
    r_kink = analyze(y_kink, control=g_kink, fast=True, seed=15)
    aut_kink = r_kink["epistemic_autopsy"]
    checks.append(("15. Autopsie épistémique des désaccords d'ordre", aut_kink["status"] == "OK" and aut_kink["n_multiorder_ruptures"] >= 1, f"class={aut_kink['reclassification']}"))

    # 16. Calibration AR(1) v5.0 : processus AR(1) stationnaire (phi=0.85) -> 0 faux positif multi-ordres
    ar_ctrl = np.linspace(0.0, 10.0, 260)
    ar_stat = _generate_ar1(260, phi=0.85, seed=1616)
    mo_ar = scan_multiorder_transitions(ar_ctrl, ar_stat, max_ruptures=4, n_null=30, seed=16)
    checks.append(("16. Calibration AR(1) v5.0 (0 faux positif sur AR1 phi=0.85)", mo_ar["n_significant_ruptures"] == 0 and (mo_ar.get("estimated_null_phi1") or 0.0) > 0.55, f"n_sig={mo_ar['n_significant_ruptures']}, phi_hat={mo_ar.get('estimated_null_phi1')}"))

    # 17. Pyramide Multi-Échelles (Micro <-> Méso <-> Macro) sur coude macro + micro-fractures
    t_ms = np.linspace(0.0, 10.0, 320)
    y_ms = np.where(t_ms < 6.0, 0.2 * t_ms, 1.2 + 2.2 * (t_ms - 6.0)) + rng.normal(0.0, 0.04, size=320)
    # Micro-impulsion précurseur avant t=6.0
    y_ms[170:178] += 0.35
    ms_test = scan_multiscale_pyramid(t_ms, y_ms, n_null=20, seed=17)
    ms_ok = ms_test["status"] == "OK" and (ms_test["counts"]["macro"] >= 1 or ms_test["counts"]["meso"] >= 1) and ms_test["counts"]["micro"] >= 1
    checks.append(("17. Pyramide Multi-Échelles Micro/Méso/Macro", ms_ok, f"verdict={ms_test['verdict']}, counts={ms_test['counts']}"))

    # 18. Détecteur causal d'Inconnu Ouvert (Rupture de Méta-Loi / Hors-Taxonomie)
    t_ow = np.linspace(0.0, 10.0, 340)
    # Moyenne=0 et variance=1 partout : 200 pas sinusoïdaux calmes -> 140 pas chaos de Hénon
    ow_left = np.sin(np.linspace(0.0, 12.0 * math.pi, 200))
    ow_left = (ow_left - np.mean(ow_left)) / np.std(ow_left)
    ow_right = _generate_henon(140)
    ow_right = (ow_right - np.mean(ow_right)) / np.std(ow_right)
    ow_sig = np.concatenate([ow_left, ow_right])
    ow_test = detect_openworld_novelty(t_ow, ow_sig, n_windows=52, seed=18)
    ow_ok = ow_test["status"] == "OK" and ow_test["verdict"] == "RUPTURE_INEDITE_HORS_TAXONOMIE" and ow_test["n_unseen_silent_novel"] >= 1
    checks.append(("18. Détecteur causal d'Inconnu Ouvert (hors taxonomie)", ow_ok, f"verdict={ow_test['verdict']}, n_unseen={ow_test['n_unseen_silent_novel']}, max_z_env={ow_test['max_z_envelope']}, max_z_law={ow_test['max_z_metalaw']}"))

    # 19. Moteur Découverte 7 (v5.1) : Contagion holographique causale A -> B
    t_cg = np.linspace(0.0, 20.0, 320)
    # Système A bascule de sinusoïde à chaos à t=10.0 ; Système B bascule 2.0 unités plus tard (t=12.0)
    a_sig = np.concatenate([
        np.sin(np.linspace(0.0, 10.0 * math.pi, 160)),
        (_generate_henon(160) - 0.2) * 1.2,
    ])
    b_sig = np.concatenate([
        np.sin(np.linspace(0.5, 12.5 * math.pi, 192)),
        (_generate_henon(128) - 0.2) * 1.2,
    ])
    cg_ab = detect_cross_system_contagion(t_cg, a_sig, t_cg, b_sig, name_a="SysA", name_b="SysB", seed=19)
    checks.append(("19. Contagion holographique causale A -> B (v5.1)", cg_ab["verdict"] == "CONTAGION_A_VERS_B_CONFIRMEE", f"{cg_ab['verdict']} (r_AB={cg_ab['a_leads_b']['r']}, p={cg_ab['a_leads_b']['p_value']}, lag={cg_ab['a_leads_b']['best_lag_windows']})"))

    # 20. Contagion nulle : deux AR(1) indépendants -> SYSTEMES_INDEPENDANTS
    ind_a = _generate_ar1(260, phi=0.75, seed=201)
    ind_b = _generate_ar1(260, phi=0.75, seed=202)
    t_ind = np.linspace(0.0, 10.0, 260)
    cg_ind = detect_cross_system_contagion(t_ind, ind_a, t_ind, ind_b, name_a="IndA", name_b="IndB", seed=20)
    checks.append(("20. Contagion nulle (2 AR1 indépendants -> rejet)", cg_ind["verdict"] == "SYSTEMES_INDEPENDANTS", f"{cg_ind['verdict']} (p_AB={cg_ind['a_leads_b']['p_value']}, p_BA={cg_ind['b_leads_a']['p_value']})"))

    # 21. Moteur 8 (v6.0) : 29 estimateurs calibrés par nul — bruit blanc rejeté, Hénon confirmé
    m29_wn = calibrated_29_matrix(wn, n_surrogates=20, seed=21)
    m29_he = calibrated_29_matrix(henon, n_surrogates=20, seed=21)
    m29_ok = (m29_wn["verdict"] == "COMPATIBLE_AVEC_BRUIT_BLANC" and m29_he["verdict"] in {"STRUCTURE_NON_LINEAIRE_CALIBREE", "NON_CONVERGENCE_INTER_CLASSES_CALIBREE"})
    checks.append(("21. Matrice 29 estimateurs calibrée par nul (v6.0)", m29_ok, f"wn={m29_wn['verdict']}, henon={m29_he['verdict']} ({len(m29_he['fdr_iaaft_significant'])} sig)"))

    # 22. Moteur 9 (v6.0) : Diagnostic explicatif (m, tau, w) — bruit=ESPACE_REMPLI vs Hénon=PLATEAU_GEOMETRIQUE
    mtw_wn = diagnose_mtw_sensitivity(wn, n_null=6, seed=22)
    mtw_he = diagnose_mtw_sensitivity(henon, n_null=6, seed=22)
    mtw_ok = (mtw_wn["axis_m"]["diagnosis"] == "ESPACE_REMPLI_STOCHASTIQUE" and mtw_he["axis_m"]["diagnosis"] == "PLATEAU_GEOMETRIQUE_FINI")
    checks.append(("22. Diagnostic explicatif (m, tau, w) (v6.0)", mtw_ok, f"wn={mtw_wn['axis_m']['diagnosis']}, henon={mtw_he['axis_m']['diagnosis']}"))

    # 23. Moteur 10 (v6.0) : Carte T(d, d_c, n, w) avec FDR global — bruit=COMPATIBLE vs Hénon=SIGNIFICATIF
    card_wn = map_tdcnw_card(wn, n_null=20, seed=23)
    card_he = map_tdcnw_card(henon, n_null=20, seed=23)
    card_ok = (card_wn["verdict"] == "CARTE_COMPATIBLE_AVEC_NUL" and card_he["verdict"] == "MOTIF_CARTE_TDCNW_SIGNIFICATIF")
    checks.append(("23. Carte Voie 2 T(d, d_c, n, w) FDR global (v6.0)", card_ok, f"wn={card_wn['verdict']} (n_eff={card_wn['n_eff_total']}), henon={card_he['verdict']} ({card_he['n_cells_fdr_significant']} cases)"))

    all_ok = all(ok for _, ok, _ in checks)
    if verbose:
        print("=" * 72)
        print(f"  SELFTEST TLOG BLACKBOX ({VERSION})")
        print("=" * 72)
        for label, ok, detail in checks:
            print(f"  [{'PASS' if ok else 'FAIL'}] {label} :: {detail}")
        print("-" * 72)
        print(f"  RÉSULTAT GLOBAL : {'SUCCÈS (' + str(len(checks)) + '/' + str(len(checks)) + ')' if all_ok else 'ÉCHEC'}")
        print("=" * 72)
    return all_ok


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="TLog BlackBox v4.0 — Triangulation holographique Voie 2 et extraction hors du chaos."
    )
    parser.add_argument("input", nargs="?", help="Chemin vers un fichier CSV numérique.")
    parser.add_argument("--control", default=None, help="Nom de la colonne d'axe de contrôle (CSV).")
    parser.add_argument("--targets", default=None, help="Colonnes cibles séparées par des virgules.")
    parser.add_argument("--fast", action="store_true", help="Mode rapide (moins de substituts).")
    parser.add_argument("--seed", type=int, default=0, help="Graine aléatoire déterministe.")
    parser.add_argument("--json", action="store_true", help="Affiche la sortie complète en JSON.")
    parser.add_argument("--report", default=None, help="Chemin de sortie pour un rapport visuel HTML/SVG autonome.")
    parser.add_argument("--compare", nargs="+", default=None, help="Compare 2+ fichiers CSV dans l'espace d'universalité TLog.")
    parser.add_argument("--clusters", type=int, default=3, help="Nombre de classes d'universalité pour --compare.")
    parser.add_argument("--selftest", action="store_true", help="Exécute la suite de 15 tests de validation.")
    parser.add_argument("--demo", action="store_true", help="Exécute une démonstration sur l'attracteur de Hénon.")

    args = parser.parse_args(argv)

    if args.selftest:
        return 0 if run_selftest(verbose=True) else 1

    if args.compare:
        if len(args.compare) < 2:
            print("Erreur : --compare nécessite au moins 2 fichiers CSV.", file=sys.stderr)
            return 2
        named_res: Dict[str, Dict[str, Any]] = {}
        for fpath in args.compare:
            label = os.path.splitext(os.path.basename(fpath))[0]
            mat_c, cols_c, ctrl_c = load_csv_file(fpath)
            named_res[label] = analyze(mat_c, control=ctrl_c, col_names=cols_c, fast=args.fast, seed=args.seed)
        umap = map_universality(named_res, n_clusters=args.clusters)
        if args.report:
            export_universality_html_report(umap, args.report)
            print(f"Atlas d'universalité généré : {args.report}")
        if args.json:
            print(json.dumps(umap, ensure_ascii=False, indent=2))
        else:
            print(f"=== ATLAS D'UNIVERSALITÉ TLOG ({len(named_res)} systèmes) ===")
            for cl in umap.get("universality_classes", []):
                print(f"  [{cl['class_id']}] membres={cl['members']} | centroïde={cl['centroid']}")
            print("  Top isomorphismes :")
            for p in umap.get("top_cross_domain_isomorphisms", []):
                print(f"    {p['system_a']} <-> {p['system_b']} :: d_holo={p['holographic_distance']}")
        return 0

    if args.demo:
        res = analyze(_generate_henon(400), fast=args.fast, seed=args.seed)
        if args.report:
            export_html_report(res, args.report, title="TLog BlackBox — Démo Attracteur de Hénon")
            print(f"Rapport visuel généré : {args.report}")
        if args.json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            _print_human_report(res)
        return 0

    if not args.input:
        parser.print_help()
        return 2

    target_list = [c.strip() for c in args.targets.split(",") if c.strip()] if args.targets else None
    mat, col_names, ctrl = load_csv_file(args.input, control_col=args.control, target_cols=target_list)
    res = analyze(mat, control=ctrl, col_names=col_names, fast=args.fast, seed=args.seed)
    if args.report:
        export_html_report(res, args.report, title=f"TLog BlackBox — {args.input}")
        print(f"Rapport visuel généré : {args.report}")
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        _print_human_report(res)
    return 0


if __name__ == "__main__":
    sys.exit(main())