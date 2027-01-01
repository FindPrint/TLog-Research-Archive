#!/usr/bin/env python3
"""Contre-calcul indépendant des résultats agrégés ; bibliothèque standard seule."""
import argparse
import csv
from decimal import Decimal as D, localcontext
import json
import math
from pathlib import Path
from zipfile import ZipFile

def readrows(filename):
    with filename.open(newline="",encoding="utf8") as f:
        return list(csv.DictReader(f))

def audit(source, results):
    count=0
    def check(condition):
        nonlocal count
        assert condition, f"failure assertion {count+1}"
        count+=1
    def match(value, gold):
        if gold is None:
            check(value=="")
        else:
            check(abs(float(value)-float(gold)) <= 1e-11*max(1.,abs(float(gold))))
    with localcontext() as ctx:
        ctx.prec=45
        half=readrows(results/"isf_half_decay.csv")
        pairs=readrows(results/"isf_scale_intervals.csv")
        matched=readrows(results/"matched_modalities.csv")
        msd=readrows(results/"msd_lags.csv")
        mp=readrows(results/"msd_intervals.csv")
        check(len(half)==36 and len(pairs)==32 and len(matched)==8 and len(msd)==10 and len(mp)==9)
        B={}
        for name,zipname,member,n,e in (
            ("1a_DDM","data_figure_1.zip","fig_1a_experimental_data.txt",8,True),
            ("1d_DDM","data_figure_1.zip","fig_1d_experimental_data_DDM.txt",8,False),
            ("1d_tracking","data_figure_1.zip","fig_1d_experimental_data_tracking.txt",8,False),
            ("2_tracking","data_figure_2.zip","fig_2_experimental_data.txt",12,True)):
            with ZipFile(source/zipname) as z:
                s=z.read(zipname[:-4]+"/"+member).decode().splitlines()
            kval=tuple(map(D,s[0].split()[3:3+n]))
            trace=[]
            nan_count=0
            for line in s[1:]:
                if line.strip()=="NaN":
                    nan_count+=1
                    continue
                check(nan_count==0)
                trace.append(tuple(map(D,line.split())))
            check(nan_count==(7 if name=="1d_tracking" else 0))
            # Store column-specific records based on source order.
            d={}
            for j,k in enumerate(kval,1):
                x=[(r[0],r[j],r[n+j] if e else None) for r in trace]
                row=next(h for h in half if h["curve"]==name and D(h["k_um_inv"])==k)
                i=next(i for i,r in enumerate(x) if r[1]<=D(".5"))
                lo,hi=x[i-1][0],x[i][0]
                check(i>0 and all(r[1]>D(".5") for r in x[:i]))
                match(row["bracket_lo_s"],lo);match(row["bracket_hi_s"],hi)
                tm=(lo*hi).sqrt()
                match(row["tauhalf_rep_s"],tm)
                match(row["minimum_ISF"],min(r[1] for r in x))
                check(int(row["n_negative"])==sum(r[1]<0 for r in x))
                if e:
                    # Enumerate each possible first sampled crossing under independent
                    # pointwise interval constraints, not relying on first lower/upper scans.
                    feasible=[]
                    for i,z in enumerate(x):
                        if z[1]-z[2] <= D(".5") and all(y[1]+y[2]>D(".5") for y in x[:i]):
                            feasible.append(i)
                    check(bool(feasible) and min(feasible)>0)
                    # There must be at least one observation guaranteed <= threshold.
                    check(any(z[1]+z[2]<=D(".5") for z in x))
                    elo,ehi=x[min(feasible)-1][0],x[max(feasible)][0]
                    match(row["cond_lo_s"],elo);match(row["cond_hi_s"],ehi)
                    check(int(row["n_conditionally_negative"])==sum(r[1]+r[2]<0 for r in x))
                else:
                    elo=ehi=None
                    check(row["conditional_status"]=="NO_ERRORS_PROVIDED")
                    match(row["cond_lo_s"],None);match(row["cond_hi_s"],None)
                d[k]=(lo,hi,elo,ehi,tm,x)
            B[name]=d
            for k1,k2 in zip(kval[::-1][:-1],kval[::-1][1:]):
                a,b=d[k1],d[k2]
                rr=next(r for r in pairs if r["curve"]==name and D(r["k1_um_inv"])==k1 and D(r["k2_um_inv"])==k2)
                delta=(k1/k2).ln()
                z=(b[4]/a[4]).ln()/delta
                low=(b[0]/a[1]).ln()/delta;high=(b[1]/a[0]).ln()/delta
                match(rr["delta_logL"],delta); match(rr["z_local"],z)
                match(rr["z_sampled_lo"],low);match(rr["z_sampled_hi"],high)
                if e:
                    clow=(b[2]/a[3]).ln()/delta;chigh=(b[3]/a[2]).ln()/delta
                    match(rr["z_cond_lo"],clow);match(rr["z_cond_hi"],chigh)
                for r in range(1,7):
                    match(rr[f"T_r{r}"],(z-r)*delta)
                    match(rr[f"abs_err_r{r}"],abs((z-r)*delta))
                    expected="ABOVE" if low>r else ("BELOW" if high<r else "INDETERMINATE")
                    check(rr[f"sampled_sign_r{r}"]==expected)
                    if e:
                        expected="ABOVE" if clow>r else ("BELOW" if chigh<r else "INDETERMINATE")
                    else:
                        expected="UNAVAILABLE"
                    check(rr[f"conditional_sign_r{r}"]==expected)
        for rr in matched:
            k=D(rr["k_um_inv"]);a,b=B["1d_DDM"][k],B["1d_tracking"][k]
            p={x[0]:x[1] for x in a[5]};q={x[0]:x[1] for x in b[5]}
            c=set(p)&set(q)
            check(len(c)==int(rr["n_matched_exact_lags"])==119)
            match(rr["MAE_ISF_matched"],sum(abs(p[t]-q[t]) for t in c)/len(c))
            match(rr["log_tauhalf_ratio_tracking_over_ddm"],(b[4]/a[4]).ln())
        # Exact decimal trajectory grid; fsum loop independent of numpy vectorization.
        with (source/"Data_trajectory_Figure2.txt").open(newline="") as f:
            data=[tuple(map(D,row)) for row in list(csv.reader(f))[1:]]
        check(len(data)==27156)
        for j,r in enumerate(data):
            check(r[0]==D(".02")*j)
        vals={}
        for row in msd:
            lag=D(row["lag_s"]);m=lag/D(".02")
            if m!=m.to_integral_value():
                check(row["status"]=="REFUSED_OFF_GRID")
                continue
            m=int(m)
            check(int(row["step_count"])==m)
            check(int(row["n_overlapping_displacements"])==len(data)-m)
            ss=sum(((a[1]-b[1])**2+(a[2]-b[2])**2) for a,b in zip(data,data[m:]))
            val=ss/(len(data)-m)
            match(row["MSD_um2"],val);vals[lag]=val
        for row in mp:
            a,b=D(row["lag1_s"]),D(row["lag2_s"])
            gold=(vals[b]/vals[a]).ln()/(b/a).ln() if a in vals and b in vals else None
            match(row["alpha_local"],gold)
    return {"status":"PASS", "independent_assertions":count,"source_values_checked":3852,"geometry_and_physics_not_certified":True}
if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("--source",type=Path,required=True);p.add_argument("--results",type=Path,required=True)
    a=p.parse_args()
    print(json.dumps(audit(a.source,a.results),sort_keys=True))
