#!/usr/bin/env python3
"""Visualisation des seuls résultats agrégés; aucun recalcul d'estimateur."""
import argparse,csv,math
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def read(p):
    return list(csv.DictReader(p.open()))
def plot(results,out):
    d=read(results/"isf_scale_intervals.csv")
    m=read(results/"msd_intervals.csv")
    f,ax=plt.subplots(1,2,figsize=(10.5,4.3),constrained_layout=True)
    cols={"1a_DDM":"#126782","1d_DDM":"#9467bd","1d_tracking":"#257d2b","2_tracking":"#bc382b"}
    for name,c in cols.items():
        rows=[r for r in d if r["curve"]==name and r["z_local"]]
        x=[math.sqrt(float(r["L1_um"])*float(r["L2_um"])) for r in rows]
        z=[float(r["z_local"]) for r in rows]
        ax[0].plot(x,z,"o-",ms=3,lw=1,label=name,color=c)
        witherr=[r for r in rows if r["z_cond_lo"]]
        for r in witherr:
            xm=math.sqrt(float(r["L1_um"])*float(r["L2_um"]))
            ax[0].vlines(xm,float(r["z_cond_lo"]),float(r["z_cond_hi"]),lw=.8,color=c,alpha=.6)
    for y, ls in ((1,":"),(2,"--"),(4,"-.")):
        ax[0].axhline(y,color="#777777",linestyle=ls,lw=.75)
    ax[0].set(xscale="log",xlabel="Échelle spatiale (µm), milieu géométrique",ylabel="Exposant local z du temps caractéristique",ylim=(.4,4.2),title="ISF : quatre lectures, pas quatre acquisitions")
    ax[0].legend(fontsize=7,loc="upper right")
    eligible=[r for r in m if r["alpha_local"]]
    x=[math.sqrt(float(r["lag1_s"])*float(r["lag2_s"])) for r in eligible]
    y=[float(r["alpha_local"]) for r in eligible]
    ax[1].plot(x,y,"o-",color="#126782",ms=4,lw=1.5)
    ax[1].axhline(1,color="#777777",linestyle="--",lw=.75)
    ax[1].axhline(2,color="#777777",linestyle=":",lw=.75)
    ax[1].set(xscale="log",xlabel="Retard temporel (s), milieu géométrique",ylabel="Exposant local α du MSD",ylim=(.9,2.05),title="Fig. 2 : un seul trajet (27 156 positions)")
    f.suptitle("Janus : changements d'échelle descriptifs (S109-B)",fontsize=13)
    f.savefig(out,dpi=160,metadata={"Title":"S109-B, derived descriptive Janus measurements, CC BY 4.0", "Source":"DOI 10.7488/ds/2373, Kurzthaler et al. (2018)"})
    plt.close(f)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--results",type=Path,required=True);p.add_argument("--out",type=Path,required=True)
    a=p.parse_args();plot(a.results,a.out)
