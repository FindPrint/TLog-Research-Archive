#!/usr/bin/env python3
"""Reanalyse descriptive de données Janus publiées ; numpy, Python >=3.10."""
import argparse
import csv
import hashlib
import io
import json
import math
from pathlib import Path
from zipfile import ZipFile

import numpy as np

SOURCES = {
    "data_figure_1.zip": ("590ccad7-8447-4db6-ba61-a951c5bd4e18", "1c2243d35a0ba9c855caf27dbde3c85eadba42553ca36d7ae8e2f453ac27c5ca"),
    "data_figure_2.zip": ("1d153dba-8cf4-48ae-8298-91b1ff2a0107", "9df9667ae12ae8742ea53841995245822b1223c9af011fea1fdc5d8198d3c6e6"),
    "Data_trajectory_Figure2.txt": ("ecce2429-85cf-4b41-8615-3919d55995e8", "89fc825f4f2704174c94adad7155b0ffc5630809e2e25a5e36597a340cf5b886"),
    "readme_part_1.txt": ("25f39ab0-737b-4976-ac8f-b70ed523aed9", "a566f6aeb1016092bb2ccfe6f17dbdded1c22a37faee77a5293f06f99f2c466b"),
    "license_text": ("03c588d1-31f4-4931-bacc-b885890a277e", "b34e17103bfb246f2549fc82a279e6ba28834e0cb42f76a92efc14b72e3a3723"),
}
CURVES = (
    ("1a_DDM", "data_figure_1.zip", "data_figure_1/fig_1a_experimental_data.txt", 8, True),
    ("1d_DDM", "data_figure_1.zip", "data_figure_1/fig_1d_experimental_data_DDM.txt", 8, False),
    ("1d_tracking", "data_figure_1.zip", "data_figure_1/fig_1d_experimental_data_tracking.txt", 8, False),
    ("2_tracking", "data_figure_2.zip", "data_figure_2/fig_2_experimental_data.txt", 12, True),
)
REFS = tuple(range(1, 7))
LAGS = (0.05, 0.1, 0.2, 0.4, 0.8, 1.6, 3.2, 6.4, 12.8, 25.6)

def source_check(source):
    records = {}
    for fn, (uuid, h) in SOURCES.items():
        p = source / fn
        data = p.read_bytes()
        assert hashlib.sha256(data).hexdigest() == h, fn
        records[fn] = {"sha256": h, "bytes": len(data), "md5": hashlib.md5(data).hexdigest(),
                       "url": f"https://datashare.ed.ac.uk/bitstreams/{uuid}/download"}
        if p.suffix == ".zip":
            with ZipFile(p) as z:
                assert z.testzip() is None
                records[fn]["zip_members_crc_checked"] = len(z.namelist())
    return records

def read_curves(source, spec):
    name, archive, member, n, has_error = spec
    with ZipFile(source / archive) as z:
        lines = z.read(member).decode("ascii").splitlines()
    fields = lines[0].split()
    assert fields[:3] == ["t", "ISF", "k"]
    k = np.array([float(v) for v in fields[3:3+n]])
    assert len(k) == n and np.all(k > 0) and np.all(np.diff(k) > 0)
    if has_error:
        assert fields[3+n] == "error"
        assert [float(v) for v in fields[-n:]] == k.tolist()
    else:
        assert len(fields) == 3 + n
    rows = []
    missing_suffix = 0
    for line in lines[1:]:
        v = line.split()
        if v == ["NaN"]:
            # Entire, explicitly absent tail row; never infer or compact the time.
            assert name == "1d_tracking"
            missing_suffix += 1
        else:
            assert missing_suffix == 0, "missing internal rows"
            assert len(v) == 1 + n * (2 if has_error else 1)
            rows.append([float(x) for x in v])
    a = np.asarray(rows)
    assert a.shape[0] > 2 and np.all(np.isfinite(a))
    t = a[:, 0]
    assert np.all(t > 0) and np.all(np.diff(t) > 0)
    err = a[:, 1+n:] if has_error else None
    if err is not None:
        assert np.all(err >= 0)
    return k, t, a[:, 1:1+n], err, missing_suffix

def first_leq(v, threshold=0.5):
    ids = np.flatnonzero(v <= threshold)
    return int(ids[0]) if len(ids) else None

def raw_bracket(t, f):
    i = first_leq(f)
    if i is None:
        return None, "NO_OBSERVED_CROSSING"
    if i == 0:
        return None, "LEFT_CENSORED"
    assert f[i-1] > .5 >= f[i]
    return [float(t[i-1]), float(t[i])], "DESCRIPTIVE_SAMPLED_BRACKET"

def err_bracket(t, f, e):
    if e is None:
        return None, "NO_ERRORS_PROVIDED"
    lo, hi = first_leq(f-e), first_leq(f+e)
    if lo is None:
        return None, "NO_POSSIBLE_SAMPLED_CROSSING"
    if lo == 0:
        return None, "POSSIBLY_LEFT_CENSORED"
    if hi is None:
        return None, "NO_CERTAIN_SAMPLED_CROSSING"
    assert 0 < lo <= hi
    assert np.all(f[:lo]-e[:lo] > .5) and f[hi]+e[hi] <= .5
    return [float(t[lo-1]), float(t[hi])], "CONDITIONAL_ERROR_ENVELOPE"

def slope_interval(b1, b2, dl):
    if b1 is None or b2 is None:
        return None
    assert dl > 0
    return [math.log(b2[0]/b1[1])/dl, math.log(b2[1]/b1[0])/dl]

def classify_interval(interval, reference):
    if interval is None:
        return "UNAVAILABLE"
    if interval[0] > reference:
        return "ABOVE"
    if interval[1] < reference:
        return "BELOW"
    return "INDETERMINATE"

def half_rows(source):
    result, data, descriptors, pairrows = [], {}, {}, []
    for spec in CURVES:
        name = spec[0]
        k, t, f, e, missing = read_curves(source, spec)
        data[name] = (k, t, f)
        descriptors[name] = {"n_observed_lags": len(t), "explicit_absent_rows_suffix": missing,
                             "count_k": len(k), "lag_range_s": [float(t[0]), float(t[-1])],
                             "error_columns": e is not None, "physical_replicates": "NOT_IDENTIFIED"}
        rr = []
        for i, ki in enumerate(k):
            ee = e[:, i] if e is not None else None
            r, status = raw_bracket(t, f[:,i])
            c, cstatus = err_bracket(t, f[:,i], ee)
            row = {"curve":name, "k_um_inv":float(ki), "L_um":float(1/ki), "sampled_status": status,
                   "bracket_lo_s": r[0] if r else None, "bracket_hi_s": r[1] if r else None,
                   "tauhalf_rep_s": math.sqrt(r[0]*r[1]) if r else None,
                   "conditional_status":cstatus, "cond_lo_s":c[0] if c else None, "cond_hi_s":c[1] if c else None,
                   "minimum_ISF":float(np.min(f[:,i])), "n_negative":int(np.sum(f[:,i] < 0)),
                   "n_conditionally_negative":int(np.sum(f[:,i]+ee < 0)) if ee is not None else None}
            rr.append(row)
            result.append(row)
        # increasing L requires decreasing k. Never traverse a rejected endpoint.
        for a,b in zip(rr[::-1][:-1], rr[::-1][1:]):
            assert b["L_um"] > a["L_um"]
            dl=math.log(b["L_um"]/a["L_um"])
            low,high = (0.14,1.45) if name=="2_tracking" else (.24,.47)
            band="small_k" if max(a["k_um_inv"],b["k_um_inv"])<=low else ("large_k" if min(a["k_um_inv"],b["k_um_inv"])>=high else "intermediate_or_crossband")
            row={"curve": name,"band":band,"k1_um_inv":a["k_um_inv"],"k2_um_inv":b["k_um_inv"],"L1_um":a["L_um"],"L2_um":b["L_um"],"delta_logL":dl}
            if a["tauhalf_rep_s"] is None or b["tauhalf_rep_s"] is None:
                dt=z=interval=cond=None
            else:
                dt=math.log(b["tauhalf_rep_s"]/a["tauhalf_rep_s"])
                z=dt/dl
                interval=slope_interval([a["bracket_lo_s"],a["bracket_hi_s"]],[b["bracket_lo_s"],b["bracket_hi_s"]],dl)
                assert interval[0]-1e-12<=z<=interval[1]+1e-12
                ac=[a["cond_lo_s"],a["cond_hi_s"]] if a["cond_lo_s"] is not None else None
                bc=[b["cond_lo_s"],b["cond_hi_s"]] if b["cond_lo_s"] is not None else None
                cond=slope_interval(ac,bc,dl)
            row.update({"status":"DESCRIPTIVE" if z is not None else "REFUSED_ENDPOINT", "delta_log_tauhalf":dt,"z_local":z,
                        "z_sampled_lo":interval[0] if interval else None,"z_sampled_hi":interval[1] if interval else None,
                        "z_cond_lo":cond[0] if cond else None,"z_cond_hi":cond[1] if cond else None})
            for r in REFS:
                row[f"T_r{r}"]=None if dt is None else dt-r*dl
                row[f"abs_err_r{r}"]=None if dt is None else abs(dt-r*dl)
                row[f"sampled_sign_r{r}"]=classify_interval(interval,r)
                row[f"conditional_sign_r{r}"]=classify_interval(cond,r)
            pairrows.append(row)
    return result,data,descriptors,pairrows

def paired_agreement(half, data):
    k1,t1,f1=data["1d_DDM"]
    k2,t2,f2=data["1d_tracking"]
    assert np.array_equal(k1,k2)
    common,i1,i2=np.intersect1d(t1,t2,return_indices=True)
    assert len(common)>0
    r1={r["k_um_inv"]:r for r in half if r["curve"]=="1d_DDM"}
    r2={r["k_um_inv"]:r for r in half if r["curve"]=="1d_tracking"}
    out=[]
    for i,k in enumerate(k1):
        a,b=r1[k]["tauhalf_rep_s"],r2[k]["tauhalf_rep_s"]
        out.append({"k_um_inv":float(k),"n_matched_exact_lags":len(common),
                    "n_DDM":len(t1),"n_tracking":len(t2),
                    "MAE_ISF_matched":float(np.mean(np.abs(f1[i1,i]-f2[i2,i]))),
                    "ddm_tauhalf_rep_s":a,"tracking_tauhalf_rep_s":b,
                    "log_tauhalf_ratio_tracking_over_ddm":math.log(b/a) if a and b else None})
    return out

def msd_bands(source):
    arr=np.loadtxt(source/"Data_trajectory_Figure2.txt",delimiter=",",skiprows=1)
    assert arr.ndim==2 and arr.shape[1]==3 and np.all(np.isfinite(arr))
    t,xy=arr[:,0],arr[:,1:]
    # Require the complete original consecutive uniform grid, not just median cadence.
    steps=np.diff(t)
    assert np.all(steps>0)
    cadence=float(np.median(steps))
    assert np.max(np.abs(t-(t[0]+np.arange(len(t))*cadence))) <= 1e-6*cadence
    rows=[]
    for lag in LAGS:
        m=round(lag/cadence)
        status="DESCRIPTIVE"
        val=n=None
        if m<1 or abs(m*cadence-lag)>1e-6*lag:
            status="REFUSED_OFF_GRID"
        elif len(t)-m<100:
            status="REFUSED_TOO_FEW_DISPLACEMENTS"
        else:
            d=xy[m:]-xy[:-m]
            n=len(d)
            val=float(np.mean(np.einsum("ij,ij->i",d,d)))
            assert val>0
        rows.append({"lag_s":lag,"step_count":m if status=="DESCRIPTIVE" else None,
                     "n_overlapping_displacements":n,"MSD_um2":val,"status":status})
    pairrows=[]
    for a,b in zip(rows[:-1],rows[1:]):
        if a["MSD_um2"] is None or b["MSD_um2"] is None:
            alpha=None
        else:
            alpha=math.log(b["MSD_um2"]/a["MSD_um2"])/math.log(b["lag_s"]/a["lag_s"])
        band="between_bands"
        for low,high in ((.05,.4),(.8,3.2),(6.4,25.6)):
            if a["lag_s"]>=low and b["lag_s"]<=high:
                band=f"{low:g}-{high:g}s"
        pairrows.append({"lag1_s":a["lag_s"],"lag2_s":b["lag_s"],"band":band,"alpha_local":alpha,
                         "status":"DESCRIPTIVE" if alpha is not None else "REFUSED_ENDPOINT"})
    return rows,pairrows,{"n_positions":len(t),"duration_s":float(t[-1]-t[0]),"cadence_s":round(cadence,12),
                          "max_grid_discrepancy_s":float(np.max(np.abs(t-(t[0]+np.arange(len(t))*cadence))))}

def write_csv(path,rows):
    assert rows
    with path.open("w",newline="",encoding="utf8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader();w.writerows(rows)

def run(source, out):
    out.mkdir(parents=True,exist_ok=True)
    sources=source_check(source)
    half,data,desc,pairs=half_rows(source)
    agreement=paired_agreement(half,data)
    msd,msdp,track=msd_bands(source)
    for fname,rows in (("isf_half_decay.csv",half),("isf_scale_intervals.csv",pairs),("matched_modalities.csv",agreement),("msd_lags.csv",msd),("msd_intervals.csv",msdp)):
        write_csv(out/fname,rows)
    agg=[]
    for name, *other in CURVES:
        for band in ("small_k","large_k","intermediate_or_crossband","ALL"):
            subset=[p for p in pairs if p["curve"]==name and (band=="ALL" or p["band"]==band) and p["z_local"] is not None]
            if not subset:
                continue
            vals=[x["z_local"] for x in subset]
            agg.append({"curve":name,"band":band,"n_adjacent_intervals":len(vals),
                        "z_min":min(vals),"z_max":max(vals),"z_median":float(np.median(vals)),
                        **{f"mean_abs_error_r{r}":float(np.mean([x[f"abs_err_r{r}"] for x in subset])) for r in REFS}})
    write_csv(out/"reference_competition.csv",agg)
    summary={"status":"DESCRIPTIVE_PUBLISHED_PHYSICAL_DATA_NO_INDEPENDENT_VALIDATION",
             "source_records":sources,"curves":desc,"trajectory":track,"half_counts":{
                 "all":len(half),"sampled_bracket":sum(r["tauhalf_rep_s"] is not None for r in half),
                 "conditional_error_bracket":sum(r["cond_lo_s"] is not None for r in half)},
             "adjacent_intervals":{"all":len(pairs),"descriptive":sum(r["z_local"] is not None for r in pairs),
                                   "conditional":sum(r["z_cond_lo"] is not None for r in pairs)},
             "total_isf_samples":sum(d["count_k"]*d["n_observed_lags"] for d in desc.values()),
             "agreement_pairs":len(agreement),"msd_qualified":sum(r["MSD_um2"] is not None for r in msd),
             "reference4_universal_demonstrated":False, "reference4_physical_identification":"NOT_IDENTIFIABLE_FIXED_SAMPLE_GEOMETRY",
             "independent_validation_groups":0, "granik_status":"REFUSED_SOURCE_QUALIFICATION"}
    (out/"summary.json").write_text(json.dumps(summary,indent=2,sort_keys=True,allow_nan=False)+"\n")
    return summary

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--source",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    print(json.dumps(run(a.source,a.out),sort_keys=True,allow_nan=False))
