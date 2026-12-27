#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tlog_blackbox.py — Moteur Autonome TLog (Voie 2 Holographique + Extraction Hors du Chaos)
========================================================================================

Auteur de la théorie TLog : TagPrint / Zackary Drasse-Ménard
CANDIDAT S40 : prototype descriptif/chronologique, non validé opérationnellement.
Les catégories historiques sont des conventions d'estimation, non une preuve
de régime physique. C1 (géométrie du graphe) et C3 (dimension du nuage) ont
des estimands différents. Les scores de non-convergence ne les rendent pas
commensurables. Analyse de contrôle et tomographie rétrospectives.
Les tests nuls sont exploratoires avec diagnostic de convergence. Les ratios
historiques sont des scores heuristiques, jamais des fractions physiques
d'information, de chaos ou d'entropie.
Version                   : 3.1.1-s40-candidate-r2
Schéma de sortie          : tlog_blackbox_v3_1_candidate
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
   - suivi descriptif du déphasage entre d_div(t) et d_sat(t) ;
   - scan vectorisé de rupture de niveau (nul lisse, fausses alertes possibles) ET détecteur de rupture dynamique silencieuse (à
     moyenne et variance constantes : volatilité locale & rugosité fractale)
     avec correction conservatrice de Bonferroni sur les deux familles.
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

VERSION = "3.1.1-s40-candidate-r2"
SCHEMA = "tlog_blackbox_v3_1_candidate"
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
        "state_qualification": "DESCRIPTIVE_HEURISTIC_NOT_PHYSICAL_REGIME",
        "anchor_estimands": {"saturation": "graph_dimension", "criticality": "cloud_dimension", "divergence": "cloud_dimension", "null_counterweight": "spectral_powerlaw_if_qualified"},
        "historical_divergence_branch": "DIVERGENCE_WITH_FINITE_C1_MAY_BE_PREEMPTED_BY_CONTRADICTION",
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
            "comparison_status": "HETEROGENEOUS_ESTIMANDS_DESCRIPTIVE_ONLY",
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
    x: np.ndarray, rng: np.random.Generator, max_iter: int = 25,
) -> np.ndarray:
    """IAAFT approximatif : rangs exacts, spectre approché. Diagnostic séparé."""
    x = np.asarray(x, dtype=float).ravel()
    if not len(x) or not np.all(np.isfinite(x)):
        raise ValueError("IAAFT requires finite contiguous data")
    n = len(x)
    sorted_x = np.sort(x)
    center = float(x[0])
    scale = float(np.max(np.abs(x-center)))
    if scale == 0:
        return x.copy()
    z = (x-center)/scale
    target_amp = np.abs(np.fft.rfft(z-z.mean()))
    surr = rng.permutation(x)
    best = surr.copy()
    best_err = float("inf")
    for _ in range(max_iter+1):
        zs = (surr-center)/scale
        fft_s = np.fft.rfft(zs-zs.mean())
        err = float(np.linalg.norm(np.abs(fft_s)-target_amp))
        if err < best_err:
            best_err, best = err, surr.copy()
        spec_matched = np.fft.irfft(target_amp * np.exp(1j * np.angle(fft_s)), n=n)
        ranks = np.argsort(np.argsort(spec_matched, kind="stable"), kind="stable")
        new_surr = sorted_x[ranks]
        if np.array_equal(new_surr, surr):
            break
        surr = new_surr
    return best


def iaaft_quality(real: np.ndarray, surrogate: np.ndarray) -> float:
    """Relative centered-spectrum mismatch; zero if exact; not p-value calibration."""
    a = real-real[0]
    b = surrogate-surrogate[0]
    a -= a.mean()
    b -= b.mean()
    target = np.abs(np.fft.rfft(a))
    return float(np.linalg.norm(np.abs(np.fft.rfft(b))-target)/max(np.linalg.norm(target), EPS))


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
    null_errors: List[float] = []
    iaaft_sigs = np.empty((n_surr, 4), dtype=np.float64)
    shuf_sigs = np.empty((n_surr, 4), dtype=np.float64)
    for b in range(n_surr):
        s_iaaft = iaaft_surrogate(x_1d, rng, max_iter=40)
        null_errors.append(iaaft_quality(x_1d, s_iaaft))
        s_shuf = rng.permutation(x_1d)
        iaaft_sigs[b] = _quick_chaos_signature(s_iaaft, embed_m=embed_m)
        shuf_sigs[b] = _quick_chaos_signature(s_shuf, embed_m=embed_m)

    valid_cols = (
        np.isfinite(sig_real)
        & np.all(np.isfinite(iaaft_sigs), axis=0)
        & np.all(np.isfinite(shuf_sigs), axis=0)
    )
    # Δ is algebraically determined by d_sat and d_div; do not count twice.
    if valid_cols[0] and valid_cols[1]:
        valid_cols[2] = False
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
    # Symmetric leave-one-out ranking, conditional on approximate IAAFT null.
    all_vectors = np.vstack((r_vec, i_mat))
    loo = []
    for k in range(len(all_vectors)):
        ref = np.delete(all_vectors, k, axis=0)
        loo.append(float(np.sqrt(np.mean(((all_vectors[k]-ref.mean(0))/np.maximum(ref.std(0),.05))**2))))
    p_nonlinear = float(np.mean(np.asarray(loo) >= loo[0]))
    null_qualified = max(null_errors) <= 0.10

    z_iaaft_vs_shuf = float(np.sqrt(np.mean(((i_mean - s_mean) / s_std) ** 2)))
    z_real_vs_shuf = float(np.sqrt(np.mean(((r_vec - s_mean) / s_std) ** 2)))

    e_nonlin = max(0.0, z_real_vs_iaaft - 1.35)
    e_lin = max(0.0, z_iaaft_vs_shuf - 1.35)
    e_noise = 2.0

    total_energy = e_nonlin + e_lin + e_noise
    nonlin_ratio = float(e_nonlin / total_energy)
    lin_ratio = float(e_lin / total_energy)
    noise_ratio = float(e_noise / total_energy)

    if not null_qualified:
        info_regime = "INDETERMINATE_NULL_SPECTRUM"
    elif z_real_vs_iaaft >= 2.2 and p_nonlinear <= 0.15:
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
        "null_qualification": "APPROXIMATE_WITHIN_DIAGNOSTIC_TOLERANCE" if null_qualified else "FAILED_SPECTRAL_TOLERANCE",
        "null_max_relative_spectrum_error": max(null_errors),
        "null_spectral_tolerance": 0.10,
        "p_minimum": 1.0/(n_surr+1),
        "p_rank_exploratory": True,
        "ratio_semantics": "HEURISTIC_SCORES_NOT_INFORMATION_FRACTIONS",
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

    if (shear_slope >= 0.55 and delta_jump >= 0.6) or deep_leads_surface:
        warning = "PRE_RUPTURE_SHEAR"
    elif delta_jump >= 1.0 or sat_jump >= 0.35:
        warning = "ACTIVE_TRANSITION"
    else:
        warning = "STABLE"

    return {
        "status": "OK",
        "qualification":"RETROSPECTIVE_DESCRIPTIVE_NOT_EARLY_WARNING",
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

    y_sorted = np.asarray(y_sorted, dtype=float)
    c_sorted = np.asarray(c_sorted, dtype=float)
    if n != len(c_sorted) or not np.all(np.isfinite(y_sorted)) or not np.all(np.isfinite(c_sorted)):
        return 0., -1, float("nan")
    shifted = y_sorted-y_sorted[0]
    scale = float(np.max(np.abs(shifted)))
    if not np.isfinite(scale) or scale <= 0:
        return 0., -1, float("nan")
    z = shifted/scale
    z -= z.mean()
    csum = np.cumsum(z)
    csum2 = np.cumsum(z * z)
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
    # A degenerate pooled variance is not an infinite effect or a finite
    # evidence score. The exact group-level contrast is outside this statistic.
    valid = pooled_var > 64*np.finfo(float).eps
    if not np.any(valid):
        return 0., -1, float("nan")
    d_vals = np.divide(np.abs(mean_r-mean_l), np.sqrt(np.maximum(pooled_var, 0)),
                       out=np.full_like(pooled_var,-np.inf), where=valid)

    best_pos = int(np.argmax(d_vals))
    best_k = int(ks[best_pos])
    best_d = float(d_vals[best_pos])
    thresh = float(c_sorted[best_k-1] / 2 + c_sorted[best_k] / 2)
    return best_d, best_k, thresh


def _smooth_reference(y: np.ndarray, c: np.ndarray) -> np.ndarray:
    """Quadratic or continuous sigmoid, frozen relative-control grid.
    The same selection is applied to real & null samples; no universal null.
    """
    q = np.polyval(np.polyfit(c, y, 2), c)
    best = q
    best_sse = float(np.sum((y-q)**2))
    # widths are relative to full domain [-1, 1]; not tuned on holdout.
    for width in (0.04, 0.08, 0.16, 0.32, 0.64):
        for center in np.linspace(-0.8,0.8,17):
            shape = np.tanh((c-center)/width)
            u = shape-shape.mean()
            den = float(np.dot(u,u))
            if den <= EPS:
                continue
            pred = y.mean()+u*(float(np.dot(u,y-y.mean()))/den)
            sse = float(np.sum((y-pred)**2))
            if sse < best_sse:
                best_sse,best = sse,pred
    return best


def _piecewise_step_vs_smooth_stat(
    y_sorted: np.ndarray, c_sorted: np.ndarray, min_frac: float = 0.12,
) -> Tuple[float, int, float, float]:
    raw_d,best_k,thresh = _max_cohen_d_tie_safe(y_sorted,c_sorted,min_frac)
    if best_k < 0:
        return 0., -1, float("nan"), 0.
    y = y_sorted-y_sorted[0]
    c_span = float(c_sorted[-1]-c_sorted[0])
    c_norm = 2*(c_sorted-c_sorted[0])/c_span-1
    trend = _smooth_reference(y,c_norm)
    sse_smooth = float(np.sum((y-trend)**2))
    y_l,y_r = y[:best_k],y[best_k:]
    sse_step = float(np.sum((y_l-y_l.mean())**2)+np.sum((y_r-y_r.mean())**2))
    step_gain = (sse_smooth-sse_step)/max(sse_smooth, EPS)
    return raw_d,best_k,thresh,float(step_gain)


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
    # A missing observation is a gap, not permission to join two blocks.
    edges = np.diff(np.r_[False, finite_rows, False].astype(np.int8))
    starts, ends = np.where(edges==1)[0], np.where(edges==-1)[0]
    if not len(starts):
        return {"status":"INSUFFICIENT_DATA","verdict":"INCONCLUSIVE","n_used":0}
    k_run = int(np.argmax(ends-starts))
    start,end = int(starts[k_run]),int(ends[k_run])
    ctrl_f = ctrl[start:end]
    mat_f = mat[start:end]
    same = [str(target_names[j]) for j in range(mat_f.shape[1]) if np.array_equal(ctrl_f,mat_f[:,j])]
    if same:
        return {"status":"CONTROL_EQUALS_TARGET","verdict":"INCONCLUSIVE","targets":same,"n_used":len(ctrl_f),"support":[start,end]}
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
    dc = np.diff(c_norm)
    uniform_axis = bool(np.all(dc>0) and np.allclose(dc, np.median(dc), rtol=1e-4, atol=1e-12))

    rng = np.random.default_rng(seed)
    n_null_eff = max(30, int(n_null))
    per_target: List[Dict[str, Any]] = []
    raw_pvals_level: List[float] = []
    raw_pvals_dyn: List[float] = []

    for j, name in enumerate(kept_names):
        y = m_work[:, j]-m_work[0, j]
        quality_errors = []
        raw_d, best_k, thresh, step_gain = _piecewise_step_vs_smooth_stat(
            y, c_sorted, min_frac=min_frac
        )

        trend_q = _smooth_reference(y, c_norm)
        resid_q = y - trend_q

        dyn_d, dyn_k, dyn_thresh, dyn_kind = _dynamical_shift_stat(
            resid_q, c_sorted, min_frac=min_frac
        )

        if not uniform_axis or float(np.std(resid_q)) < 1e-6 * max(float(np.std(y)), EPS):
            p_level = 1.0
            p_dyn = 1.0
            null_gain_95 = 0.0
            null_dyn_95 = 0.0
        else:
            null_gains = np.empty(n_null_eff, dtype=np.float64)
            null_dyns = np.empty(n_null_eff, dtype=np.float64)
            for b in range(n_null_eff):
                r_surr = iaaft_surrogate(resid_q, rng, max_iter=40)
                quality_errors.append(iaaft_quality(resid_q,r_surr))
                y_surr = trend_q + r_surr
                _, _, _, g_surr = _piecewise_step_vs_smooth_stat(
                    y_surr, c_sorted, min_frac=min_frac
                )
                # Same smooth fit and residual construction on every surrogate.
                res_surr = y_surr-_smooth_reference(y_surr,c_norm)
                dd_surr, _, _, _ = _dynamical_shift_stat(res_surr,c_sorted,min_frac=min_frac)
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
                "null_status": ("UNQUALIFIED_AXIS" if not uniform_axis else
                                "UNQUALIFIED_DEGENERATE" if not quality_errors else
                                "APPROXIMATE" if max(quality_errors)<=0.10 else "UNQUALIFIED_SPECTRUM"),
                "null_max_relative_spectrum_error": max(quality_errors) if quality_errors else None,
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

    # One family, both statistics, arbitrary dependence (Bonferroni).
    m_tests = len(raw_pvals_level) + len(raw_pvals_dyn)
    fdr_level = [min(1.,m_tests*p) for p in raw_pvals_level]
    fdr_dyn = [min(1.,m_tests*p) for p in raw_pvals_dyn]

    for item, ql, qd in zip(per_target, fdr_level, fdr_dyn):
        item["p_fdr_level"] = _safe_float(ql)
        item["p_fdr_dynamical"] = _safe_float(qd)
        item["multiplicity"] = "BONFERRONI_UNION"
        sig_lvl = bool(
            item["null_status"] == "APPROXIMATE"
            and (item["cohen_d_raw"] or 0.0) >= sep_threshold
            and (item["step_gain_over_smooth"] or -1.0) > 0.15
            and ql <= null_alpha
        )
        sig_dyn = bool(
            item["null_status"] == "APPROXIMATE"
            and (item["dynamical_d"] or 0.0) >= dyn_threshold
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
    verdict = "REGIME_CHANGE" if sig_targets else ("NO_EVIDENCE" if all(t["null_status"]=="APPROXIMATE" for t in per_target) else "INCONCLUSIVE")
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
        "support": [start,end],
        "n_original": len(ctrl),
        "n_discarded": len(ctrl)-n,
        "scan_mode": "RETROSPECTIVE_CONTROL_SORTED_NOT_CAUSAL",
        "null_scope": "APPROXIMATE_SPECTRAL_ON_UNIFORM_SORTED_CONTROL",
        "p_minimum": 1/(n_null_eff+1),
        "multiplicity": "BONFERRONI_UNION",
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

def _prediction_contract(embed_m: int, tau: int, theiler: int) -> Tuple[int,int,int]:
    span = (embed_m-1)*tau+1
    purge = max(theiler, span)
    first = span + purge + max(24,2*embed_m+8)
    return span,purge,first


def _takens_ar_vs_geom_predict(
    x: np.ndarray, embed_m: int = 4, tau: int = 1, k_neighbors: int = 8,
    theiler: int = 8, ridge: float = 1e-2,
) -> Tuple[np.ndarray,np.ndarray,np.ndarray,float,float]:
    """One-step causal prediction with fixed prefix normalization, past-only
    training and purging of overlapping embeddings. Never resamples by total n.
    Outputs in units of fixed (first 32 samples) normalization.
    """
    x = np.asarray(x,dtype=float).ravel()
    bad = np.flatnonzero(~np.isfinite(x))
    if len(bad): x=x[:bad[0]]
    span,purge,first = _prediction_contract(embed_m,tau,theiler)
    first = max(32,first)
    if len(x)<=first or embed_m<1 or tau<1:
        z=np.zeros(0)
        return z,z,z,float("nan"),float("nan")
    cal = x[:32]-x[0]
    mu,sd=float(cal.mean()),float(cal.std())
    if sd<=EPS:
        z=np.zeros(0)
        return z,z,z,float("nan"),float("nan")
    xs=((x-x[0])-mu)/sd
    X=xs[np.arange(len(x)-span)[:,None]+np.arange(embed_m)[None,:]*tau]
    Y=xs[span:]
    lin,geom=[],[]
    reg=np.eye(embed_m+1)*ridge
    reg[-1,-1]=0.
    # Fixed 512 most recent admissible training points, bounded runtime.
    for t in range(first,len(x)):
        i=t-span
        stop=i-purge+1
        start=max(0,stop-512)
        Xt,Yt=X[start:stop],Y[start:stop]
        A=np.column_stack((Xt,np.ones(len(Xt))))
        if ridge<=0:
            beta=np.linalg.lstsq(A,Yt,rcond=None)[0]
        else:
            beta=np.linalg.solve(A.T@A+reg,A.T@Yt)
        lin.append(float(np.r_[X[i],1.]@beta))
        d2=np.sum((Xt-X[i])**2,axis=1)
        k=min(k_neighbors,len(d2))
        nn=np.argsort(d2,kind="stable")[:k]
        d=np.sqrt(d2[nn])
        scale=max(float(np.median(d)),1e-6)
        w=np.exp(-.5*(d/scale)**2)
        geom.append(float(np.dot(w,Yt[nn])/w.sum()))
    y_true=xs[first:]
    y_pred_lin=np.asarray(lin)
    y_pred_geom=np.asarray(geom)
    denom=float(np.sum((y_true-y_true.mean())**2))
    r2=lambda yh: 1-float(np.sum((y_true-yh)**2))/denom if denom>EPS else float("nan")
    return y_true,y_pred_lin,y_pred_geom,r2(y_pred_lin),r2(y_pred_geom)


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

    # Delay is estimated exclusively from the fixed calibration prefix.
    tau = max(1, min(estimate_delay_lag(x[:32], max_lag=8), 8))
    theiler = max(4, tau * 3)

    y_true, y_lin, y_geom, r2_lin, r2_geom = _takens_ar_vs_geom_predict(
        x, embed_m=embed_m, tau=tau, k_neighbors=8, theiler=theiler
    )
    if len(y_true) < 30 or not (np.isfinite(r2_lin) and np.isfinite(r2_geom)):
        return {"status": "INSUFFICIENT_LENGTH", "verdict": "NO_PHANTOM_SIGNAL"}

    gain_real = r2_geom - r2_lin
    phantom_series = y_geom - y_lin
    phantom_energy = float(np.var(phantom_series) / max(float(np.var(y_true)), EPS))

    # Validate against IAAFT surrogates (exact linear spectrum + amplitude distribution)
    rng = np.random.default_rng(seed + 7103)
    null_gains: List[float] = []
    null_errors: List[float] = []
    for _ in range(max(6, n_surrogates)):
        surr = iaaft_surrogate(x, rng=rng, max_iter=40)
        null_errors.append(iaaft_quality(x,surr))
        _, _, _, r2_l_s, r2_g_s = _takens_ar_vs_geom_predict(
            surr, embed_m=embed_m, tau=tau, k_neighbors=8, theiler=theiler
        )
        null_gains.append(r2_g_s - r2_l_s)

    null_arr = np.asarray(null_gains, dtype=np.float64)
    if not np.all(np.isfinite(null_arr)):
        return {"status":"UNQUALIFIED_NULL","verdict":"INDETERMINATE_NULL","nonlinear_predictability_gain":_safe_float(gain_real)}
    null_qualified = max(null_errors)<=0.10
    null_mean = float(np.mean(null_arr))
    null_std = float(np.std(null_arr))
    z_phantom = float((gain_real - null_mean) / max(null_std, 1e-4))
    p_phantom = float((1 + int(np.sum(null_arr >= gain_real))) / (len(null_arr) + 1))

    # Local nonlinear predictability envelope (rolling window of 15 points)
    w_loc = min(15, max(5, len(y_true) // 10))
    err_lin = (y_true - y_lin) ** 2
    err_geom = (y_true - y_geom) ** 2
    kernel = np.ones(w_loc, dtype=np.float64) / w_loc
    # Trailing, not centered: no future residuals in a local score.
    dif = err_lin-err_geom
    loc_gain = np.array([np.mean(dif[max(0,i-w_loc+1):i+1]) for i in range(len(dif))])

    extracted = bool(gain_real > 0.03 and z_phantom >= 2.0 and p_phantom <= 0.12)
    verdict = "PHANTOM_EXTRACTED" if extracted else "NO_PHANTOM_SIGNAL"
    if not null_qualified:
        verdict = "INDETERMINATE_NULL"

    return {
        "status": "OK",
        "verdict": verdict,
        "tau": int(tau),
        "embed_m": int(embed_m),
        "prediction_contract": "CAUSAL_PAST_ONLY_FIXED_CALIBRATION_ROLLING_TRAIN",
        "first_prediction_index": max(32,_prediction_contract(embed_m,tau,theiler)[2]),
        "normalization_prefix": 32,
        "null_scope": "RETROSPECTIVE_APPROXIMATE_IAAFT_NOT_ONLINE_CONFIRMED",
        "null_qualification": "APPROXIMATE" if null_qualified else "FAILED_SPECTRAL_TOLERANCE",
        "null_max_relative_spectrum_error": max(null_errors),
        "p_minimum": 1/(len(null_arr)+1),
        "score_semantics": "INCREMENTAL_PREDICTIVE_SCORE_NOT_HIDDEN_PHYSICAL_OBSERVABLE",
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
    x: np.ndarray, control: Optional[np.ndarray] = None, cloud: Optional[np.ndarray] = None,
    window: Optional[int] = None, step: Optional[int] = None, z_thresh: float = 3.0,
    baseline_windows: int = 8,
) -> Dict[str,Any]:
    """Prefix-invariant exploratory comparison of first sustained alerts.
    Row order must be time order; no sorting. Stops at first gap/control reversal.
    Fixed defaults and baseline; reported alert time is its confirmation time.
    No calibrated false-alarm guarantee or physical-event lead claim.
    """
    x=np.asarray(x,dtype=float).ravel()
    n=len(x)
    w=64 if window is None else int(window)
    st=8 if step is None else int(step)
    nb=int(baseline_windows)
    if w<32 or st<1 or nb<4 or z_thresh<=0:
        raise ValueError("window>=32, step>=1, baseline_windows>=4, z_threshold>0")
    c=None if control is None else np.asarray(control,dtype=float).ravel()
    if c is not None and len(c)!=n:
        return {"status":"CONTROL_LENGTH_MISMATCH","verdict":"INCONCLUSIVE"}
    if cloud is not None:
        cloud=np.asarray(cloud,dtype=float)
        if cloud.ndim!=2 or len(cloud)!=n:
            return {"status":"CLOUD_LENGTH_MISMATCH","verdict":"INCONCLUSIVE"}
    finite=np.isfinite(x)
    if cloud is not None: finite &= np.all(np.isfinite(cloud),axis=1)
    if c is not None: finite &= np.isfinite(c)
    bad=np.flatnonzero(~finite)
    stop=int(bad[0]) if len(bad) else n
    reason="GAP" if stop<n else None
    if c is not None and stop>1:
        reversed_or_tied=np.flatnonzero(np.diff(c[:stop])<=0)
        if len(reversed_or_tied):
            stop=int(reversed_or_tied[0]+1);reason="NONINCREASING_CONTROL"
    ends=list(range(w,stop+1,st))
    base={"window_size":w,"step":st,"baseline_windows":nb,"z_threshold":z_thresh,
          "n_windows":len(ends),"support":[0,stop],"n_original":n,
          "stop_reason":reason,"warning_qualification":"EXPLORATORY_UNCALIBRATED_ALERTS",
          "time_basis":"ROW_ORDER_CONTROL_METADATA" if c is not None else "ROW_ORDER_TIME_ASSUMED",
          "lead_semantics":"RELATIVE_CONFIRMED_ALERTS_ONLY_NOT_PHYSICAL_EVENT_PREDICTION"}
    if len(ends)<nb+2:
        return {**base,"status":"INSUFFICIENT_LENGTH","verdict":"INCONCLUSIVE"}
    means=[];stds=[];dsats=[];ddivs=[]
    offset=x[0]
    for end in ends:
        seg=x[end-w:end]
        means.append(float(np.mean(seg-offset)));stds.append(float(np.std(seg-offset)))
        ds=higuchi_fd(seg)
        if cloud is not None and cloud.shape[1]>=2:
            dd=levina_bickel_mle(cloud[end-w:end],k=min(8,max(3,w//12)),theiler=2)
        else:
            tau=max(1,min(estimate_delay_lag(seg,max_lag=max(2,w//12)),4))
            emb,_,tau_eff=takens_embed(seg,m=4,tau=tau)
            dd=levina_bickel_mle(emb,k=min(8,max(3,len(emb)//10)),theiler=max(2,tau_eff*2)) if len(emb)>=20 else np.nan
        dsats.append(ds);ddivs.append(dd)
    deltas=np.asarray(ddivs)-np.asarray(dsats)
    def robust_z(a):
        a=np.asarray(a,dtype=float)
        ref=a[:nb]
        # Unqualified baseline or zero scale remains missing (not forced to small scale).
        if not np.all(np.isfinite(ref)):
            return np.full_like(a,np.nan)
        med=float(np.median(ref))
        scale=max(float(np.median(np.abs(ref-med)))*1.4826,float(np.std(ref))*.75)
        if scale<=1e-12:
            return np.full_like(a,np.nan)
        return np.abs(a-med)/scale
    z_s=np.maximum(robust_z(means),robust_z(stds))
    z_h=np.maximum(robust_z(deltas),robust_z(ddivs))
    def first(z):
        for i in range(nb,len(z)-1):
            if np.isfinite(z[i]) and np.isfinite(z[i+1]) and z[i]>z_thresh and z[i+1]>z_thresh:
                return ends[i]-1,ends[i+1]-1
        return None,None
    onset_h,t_h=first(z_h);onset_s,t_s=first(z_s)
    lead=None if t_h is None or t_s is None else t_s-t_h
    h_qualified=bool(np.any(np.isfinite(z_h[nb:])))
    s_qualified=bool(np.any(np.isfinite(z_s[nb:])))
    if lead is not None:
        verdict="HOLOGRAPHIC_LEAD_CONFIRMED" if lead>0 else "SIMULTANEOUS_ALERT" if lead==0 else "SURFACE_FIRST"
    elif t_h is not None: verdict="HOLOGRAPHIC_ONLY_ALERT" if s_qualified else "HOLOGRAPHIC_ALERT_SURFACE_UNQUALIFIED"
    elif t_s is not None: verdict="SURFACE_ONLY_ALERT" if h_qualified else "SURFACE_ALERT_HOLOGRAPHIC_UNQUALIFIED"
    else: verdict="NO_CAUSAL_ALERT" if h_qualified and s_qualified else "INCONCLUSIVE"
    cs=None if c is None or t_s is None else float(c[t_s])
    ch=None if c is None or t_h is None else float(c[t_h])
    def maximum(z):
        f=z[nb:][np.isfinite(z[nb:])]
        return float(np.max(f)) if len(f) else None
    return _sanitize_for_json({**base,"status":"OK" if h_qualified and s_qualified else "PARTIAL_UNQUALIFIED",
        "verdict":verdict,"t_holographic_onset":onset_h,"t_surface_onset":onset_s,
        "t_holographic_alert":t_h,"t_surface_alert":t_s,
        "control_holographic_alert":ch,"control_surface_alert":cs,
        "lead_steps":lead,"lead_control":None if cs is None or ch is None else cs-ch,
        "max_z_holographic":maximum(z_h),"max_z_surface":maximum(z_s),
        "n_valid_holographic_windows":int(np.isfinite(z_h).sum()),
        "n_valid_surface_windows":int(np.isfinite(z_s).sum()),
        "trajectory":[{"end_index":e-1,"d_sat":ds,"d_div":dd,"delta":d,"z_holographic":zh,"z_surface":zs}
                    for e,ds,dd,d,zh,zs in zip(ends,dsats,ddivs,deltas,z_h,z_s)]})


def universal_fingerprint(res: Dict[str,Any]) -> Dict[str,Any]:
    """8 descriptive fields; missing entries stay missing. Delta is redundant."""
    holo=res.get("holographic") or {}
    anc=holo.get("anchors") or {}
    ic=res.get("information_chaos") or {}
    tomo=res.get("scale_tomography") or {}
    ph=res.get("phantom_observable") or {}
    values=[(anc.get("saturation") or {}).get("primary"),
            (anc.get("criticality") or {}).get("primary"),
            (anc.get("divergence") or {}).get("primary"),
            (holo.get("non_convergence") or {}).get("spectral_gap_delta"),
            ic.get("nonlinear_information_ratio"),ic.get("linear_structure_ratio"),
            ph.get("nonlinear_predictability_gain"),
            (tomo.get("gradients") or {}).get("dDelta_dlogn")]
    vec=[_safe_float(v) for v in values]
    return {"axes":["d_sat","d_crit","d_div","delta","nl_ratio","lin_ratio","phantom_gain","tomo_slope"],
            "vector":vec,"available":[v is not None for v in vec],
            "redundant_axes":["delta"],"qualification":"DESCRIPTIVE_NO_IMPUTATION",
            "holographic_state":(res.get("verdict") or {}).get("holographic_state"),
            "information_regime":(res.get("verdict") or {}).get("information_regime")}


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
    cols = np.array([0,1,2,4,5,6,7])
    if not np.all(np.isfinite(V[:,cols])):
        return {"status":"UNQUALIFIED_INCOMPLETE_FINGERPRINT","n_systems":k,
                "fingerprints":{nm:fp for nm,fp in zip(names,fps)}}
    # Fixed descriptive scales, no query-collection dependent normalization.
    scale = np.array([1.,4.,4.,1.,1.,1.,1.,1.])
    Z = V[:,cols]/scale[cols]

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
        "qualification":"DESCRIPTIVE_CLUSTERING_NOT_PHYSICAL_UNIVERSALITY",
        "distance_axes":[fps[0]["axes"][i] for i in cols],
        "fixed_scales":scale[cols].tolist(),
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
            f"Scores heuristiques historiques : {reg} "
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
    phantom = (extract_phantom_observable(x_1d,n_surrogates=9 if fast else 15,seed=seed)
               if not is_multivariate and not hygiene.fragmented else {})
    # Never use full-record SVD, deduplication, or longest-run selection
    # in chronological outputs. For multivariate data use the fixed first
    # recorded channel as pilot and raw columns for geometry; no global SVD.
    raw_causal = arr[:,0] if arr.ndim==2 else arr.ravel()
    causal_ew = causal_early_warning(raw_causal, control=control,
                                    cloud=arr if is_multivariate else None)
    causal_ew["pilot"] = "FIRST_RECORDED_CHANNEL" if is_multivariate else "UNIVARIATE"
    if is_multivariate:
        phantom = {"status":"UNQUALIFIED_RETROSPECTIVE_SVD","verdict":"INCONCLUSIVE",
                   "reason":"No frozen causal multivariate projection yet"}
    elif hygiene.fragmented:
        phantom = {"status":"UNQUALIFIED_FRAGMENTED_SERIES","verdict":"INCONCLUSIVE"}
    summary_fr = _build_french_summary(holo, info_chaos, tomo, shear, ctrl_res, attr_res, rob)
    if phantom.get("verdict") == "PHANTOM_EXTRACTED":
        summary_fr += (
            f" Observable fantôme extraite (gain ΔR²_NL={phantom['nonlinear_predictability_gain']:+.3f}, "
            f"z={phantom['z_phantom']:.2f})."
        )
    if causal_ew.get("verdict") == "HOLOGRAPHIC_LEAD_CONFIRMED":
        summary_fr += f" Écart exploratoire entre confirmations (+{causal_ew['lead_steps']} pas), pas d'avance physique prouvée."
    summary_fr += " Prototype S40 : scores descriptifs, taux d'alerte non validés."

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
        "analysis_scope":"RETROSPECTIVE_PROFILES_AND_SEPARATE_PREFIX_ALERTS",
        "holographic": holo,
        "scale_tomography": tomo,
        "information_chaos": info_chaos,
        "inter_anchor_shear": shear,
        "control_transition": ctrl_res,
        "variable_attribution": attr_res,
        "phantom_observable": phantom,
        "causal_early_warning": causal_ew,
        "robustness_audit": rob,
        "elapsed_ms": round((time.perf_counter() - t0) * 1000.0, 2),
    }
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
        reader = csv.reader(f, dialect=dialect)
        header = next(reader, [])
        headers = [h.strip() for h in header]
        if not headers or not all(headers) or len(set(headers))!=len(headers):
            raise ValueError("En-tête CSV vide ou dupliqué.")
        rows=[]
        for number,row in enumerate(reader,start=2):
            if len(row)>len(headers):
                raise ValueError(f"Ligne CSV {number} : trop de colonnes")
            rows.append(dict(zip(headers,row+[""]*(len(headers)-len(row)))))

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
    if control_col is not None and control_col in chosen:
        raise ValueError("Colonne contrôle identique à une cible.")
    cols_data: List[np.ndarray] = []
    cols_names: List[str] = []
    for name in chosen:
        if name not in headers:
            raise ValueError(f"Colonne cible introuvable : '{name}'.")
        parsed = _parse_col(name)
        if parsed is None:
            if target_cols is not None:
                raise ValueError(f"Colonne cible non numérique ou entièrement manquante : '{name}'.")
            continue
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


def run_historical_selftest(verbose: bool = True) -> bool:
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
    checks.append(("13. Cartographie d'universalité inter-domaines", umap["status"] == "OK" and len(umap["top_cross_domain_isomorphisms"]) >= 1, f"status={umap['status']}"))

    all_ok = all(ok for _, ok, _ in checks)
    if verbose:
        print("=" * 72)
        print(f"  SELFTEST TLOG BLACKBOX ({VERSION})")
        print("=" * 72)
        for label, ok, detail in checks:
            print(f"  [{'PASS' if ok else 'FAIL'}] {label} :: {detail}")
        print("-" * 72)
        print(f"  RÉSULTAT GLOBAL : {'SUCCÈS (13/13)' if all_ok else 'ÉCHEC'}")
        print("=" * 72)
    return all_ok


def run_selftest(verbose: bool = True) -> bool:
    """Software contracts only, separate from unachieved scientific criteria."""
    checks=[]
    def record(name,condition):
        checks.append((name,bool(condition)))
    rng=np.random.default_rng(403101)
    x=rng.normal(size=336)
    y=x.copy();y[150:]+=100
    record("historical formula", tlog_value(2,3)==-math.log(2) and tlog_value(2,4)==0 and tlog_value(2,5)==math.log(2))
    a=_takens_ar_vs_geom_predict(x,tau=1)
    b=_takens_ar_vs_geom_predict(y,tau=1)
    first=max(32,_prediction_contract(4,1,8)[2])
    count=150-first
    record("prefix predictions unchanged (linear)", np.array_equal(a[1][:count],b[1][:count]))
    record("prefix predictions unchanged (geometry)", np.array_equal(a[2][:count],b[2][:count]))
    c=causal_early_warning(x[:200])
    d=causal_early_warning(y)
    record("causal defaults frozen", c["window_size"]==d["window_size"] and c["step"]==d["step"] and c["baseline_windows"]==d["baseline_windows"])
    e=causal_early_warning(x)
    record("deep estimator not silently replaced", any(t["delta"] is not None and abs(t["delta"])>1e-8 for t in e["trajectory"]))
    record("prefix trajectories exact on extension", c["trajectory"]==e["trajectory"][:len(c["trajectory"])])
    record("confirmation dates", all(e.get("t_"+name+"_alert") is None or e["t_"+name+"_alert"]==e["t_"+name+"_onset"]+e["step"] for name in ("holographic","surface")))
    control=np.arange(len(x),dtype=float)
    g=x.copy();g[100:120]=np.nan
    rr=scan_control_transition(control,g,["target"],n_null=30)
    record("scan continuous support", rr["n_used"]==216 and rr["support"]==[120,336])
    record("scan control is not target",scan_control_transition(control,control,["ctrl"])["status"]=="CONTROL_EQUALS_TARGET")
    rr=causal_early_warning(g)
    record("chronological stop at gap",rr["support"]==[0,100])
    rr=causal_early_warning(x,control=control[::-1])
    record("no chronology from sorting",rr["stop_reason"]=="NONINCREASING_CONTROL")
    z=x.copy();z[168:]+=2
    a0,k0,_=_max_cohen_d_tie_safe(z,control);a1,k1,_=_max_cohen_d_tie_safe(z+1e8,control)
    record("stable Cohen d under offset",abs(a0-a1)<1e-6 and k0==k1)
    f=universal_fingerprint({"scale_tomography":{"gradients":{"dDelta_dlogn":1.5}}})
    record("fingerprint uses true slope and missing mask",f["vector"][-1]==1.5 and f["vector"][:7]==[None]*7)
    surr=iaaft_surrogate(z,rng,max_iter=40)
    record("IAAFT exact order statistics, reported spectrum error",np.array_equal(np.sort(z),np.sort(surr)) and np.isfinite(iaaft_quality(z,surr)))
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        f=os.path.join(td,"test.csv")
        with open(f,"w",encoding="utf-8") as fh: fh.write(" time , x \n0,1\n\n2,3\n")
        m,names,ct=load_csv_file(f,"time",["x"])
        record("CSV blank row retained and headers stripped",m.shape==(3,1) and np.isnan(m[1,0]) and np.isnan(ct[1]))
    if verbose:
        print("SELFTEST S40 (software contracts, not scientific validation)")
        for name,ok in checks:
            print(f"[{'PASS' if ok else 'FAIL'}] {name}")
        print(f"{sum(ok for _,ok in checks)}/{len(checks)} PASS")
    return all(ok for _,ok in checks)


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="TLog BlackBox 3.1.0 S40 — candidate Voie 3 distincte, exploratoire."
    )
    parser.add_argument("input", nargs="?", help="Chemin vers un fichier CSV numérique.")
    parser.add_argument("--control", default=None, help="Nom de la colonne d'axe de contrôle (CSV).")
    parser.add_argument("--targets", default=None, help="Colonnes cibles séparées par des virgules.")
    parser.add_argument("--fast", action="store_true", help="Mode rapide (moins de substituts).")
    parser.add_argument("--seed", type=int, default=0, help="Graine aléatoire déterministe.")
    parser.add_argument("--json", action="store_true", help="Affiche la sortie complète en JSON.")
    parser.add_argument("--report", default=None, help="Chemin de sortie pour un rapport visuel HTML/SVG autonome.")
    parser.add_argument("--selftest", action="store_true", help="Exécute les contrats logiciels S40.")
    parser.add_argument("--historical-selftest", action="store_true", help="Rejoue les critères scientifiques historiques, non garantis.")
    parser.add_argument("--demo", action="store_true", help="Exécute une démonstration sur l'attracteur de Hénon.")

    args = parser.parse_args(argv)

    if args.selftest:
        return 0 if run_selftest(verbose=True) else 1
    if args.historical_selftest:
        return 0 if run_historical_selftest(verbose=True) else 1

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