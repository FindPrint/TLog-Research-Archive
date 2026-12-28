#!/usr/bin/env python3
"""Standalone replay from compact extracts, and synthetic visualization-only fixtures."""
import argparse,json
from pathlib import Path
import numpy as np
from visualize import plt,render,savefig,caption

P=Path(__file__).resolve().parent
def load(p):return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n")

def main():
    p=argparse.ArgumentParser();p.add_argument("--inputs",type=Path,default=P/"inputs");p.add_argument("--out",type=Path,default=P/"gallery");a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    def file(n):return load(a.inputs/n)
    def publish(fig,name):savefig(fig,a.out/name)
    summary={}
    A=file("A_boundary.json");fig,ax=plt.subplots(1,2,figsize=(12,5.8),layout="constrained")
    x=np.arange(5);n=[419,420,421,422,768]
    for i,g in enumerate(A):
        rows=g["views"]
        ax[0].plot(x,[v["hist"]["used"] for v in rows],color="#b5651d",alpha=.22)
        ax[0].plot(x,[v["canon"]["used"] for v in rows],color="#264653",alpha=.22)
        for name,col in [("hist","#b5651d"),("canon","#264653")]:
            vals=[abs(v[name]["value"]-v["rev" if name=="hist" else "canon_rev"]["value"]) if isinstance(v[name]["value"],(float,int)) and isinstance(v["rev" if name=="hist" else "canon_rev"]["value"],(float,int)) else np.nan for v in rows]
            ax[1].plot(x,vals,alpha=.23,color=col,marker=".",markersize=2)
    for a0 in ax:
        a0.set_xticks(x,n);a0.set_xlabel("nominal observations n (discrete tested budgets)")
        a0.plot([],[],color="#b5651d",label="historical F3 stride");a0.plot([],[],color="#264653",label="A canonical hash support")
        a0.legend()
    ax[0].set(ylabel="retained observations",title="Sampling support at the cap\n40 DEV groups (overlap visible)")
    ax[1].set(ylabel="|LB reversal change| (dimensionless)",title="Reversal sensitivity\nEach trace is one group, not an average")
    caption(fig,{"source":"S80-A • DEV geometry boundary"});publish(fig,"A_boundary")
    summary["A"]={"groups":len(A),"budgets":n}
    for name in ("B_scale","C_signed","C_conditional"):
        d=file(name+".json");fig,m=render(d)
        if name.startswith("C_"):
            fig.axes[0].set_title(f"Gray = unavailable; C8 probe: {d['C8_status']['provided']}; C7 not calculated")
        publish(fig,name);summary[name]=m
    D=file("D_flow.json");fig,axes=plt.subplots(2,2,figsize=(12,9),layout="constrained")
    for col,fam in enumerate(["weak","finite"]):
        for g in [z for z in D if z["family"]==fam]:
            s=g["scales"];b=np.array([v["b"] for v in s]);meas=[v["measured_tension"] for v in s]
            hue=plt.get_cmap("viridis")((g["D"]-2)/4)
            axes[0,col].plot(np.r_[1,b],np.r_[0,meas],"o-",color=hue,label=f"D={g['D']}")
            if g["D"]==4:axes[0,col].plot(b,np.zeros(len(b)),"--",color=hue,label="D=4 canonical zero")
            axes[1,col].errorbar(b,[v["fluctuation"]["mean"] for v in s],yerr=[v["fluctuation"]["se"] for v in s],fmt="o-",color=hue,label=f"D={g['D']}")
        axes[0,col].set(title=f"{fam}: measured log-coupling contrast",ylabel="log g(1) − log g(b)",xlabel="scale ratio b")
        axes[0,col].legend(ncols=2,fontsize=8);axes[0,col].axhline(0,color="#999",lw=.6)
        axes[1,col].set(title=f"{fam}: independent local fluctuation assay",ylabel="sample mean x² ± 1 MC SE",xlabel="scale ratio b")
    caption(fig,{"source":"S80-D • DEV synthetic controlled flow (not laboratory)"});publish(fig,"D_flow");summary["D"]={"groups_displayed":len(D),"rule":"first group per family and dimension; DEV only"}
    rng=np.random.default_rng(800500)
    x=np.linspace(0,15,180);z=np.sin(x)+rng.normal(0,.08,len(x));z[79:83]=np.nan
    o={"order":"ordered","source":"S80-F synthetic visualization fixture • seed 800500","units":"arbitrary","time_unit":"s","interpretation":"DESCRIPTIVE_ONLY","t":x.tolist(),"values":[float(v) if np.isfinite(v) else None for v in z],"windows":[24,48,96],"step":8}
    ang=rng.uniform(0,2*np.pi,768);rad=rng.uniform(.8,1.2,768)
    u={"order":"unordered","source":"S80-F synthetic ring fixture • seed 800500","units":"arbitrary","interpretation":"DESCRIPTIVE_ONLY","values":np.c_[rad*np.cos(ang),rad*np.sin(ang)].tolist(),"seed":800500,"max_points":420}
    for name,d in [("fixture_ordered",o),("fixture_unordered",u)]:
        dump(a.out/(name+"_input.json"),d);fig,m=render(d);publish(fig,name);summary[name]=m
    # French overview of actual DEV records, no HELD observations or target labels.
    fig,ax=plt.subplots(3,1,figsize=(9,10),layout="constrained")
    for g in A:
        ax[0].plot(range(5),[v["hist"]["used"] for v in g["views"]],color="#b5651d",alpha=.2)
        ax[0].plot(range(5),[v["canon"]["used"] for v in g["views"]],color="#264653",alpha=.2)
    ax[0].set_xticks(range(5),n);ax[0].set(xlabel="Nombre de points disponibles",ylabel="Points retenus",title="A. Support effectif : rupture de convention au plafond de 420")
    ax[0].plot([],[],color="#b5651d",label="Sélection historique");ax[0].plot([],[],color="#264653",label="Sélection canonique S80-A");ax[0].legend(loc="best")
    b=file("B_scale.json"); L=np.asarray(b["L"]);dd=np.array(b["local"])-b["reference"];cum=np.r_[0,np.cumsum((dd[:-1]+dd[1:])*np.diff(np.log(L))/2)];obs=np.array(b["log_Q_over_R"])
    ax[1].plot(L,cum,"o-",label="Intégrale trapézoïdale locale");ax[1].plot(L,obs-obs[0],"s--",label="Contraste mesuré du log-ratio")
    ax[1].set(xscale="log",xlabel="Rapport d’échelle L/L₀",ylabel="Tension sans unité",title="B. Échelles : intégrale et contraste mesuré (premier groupe DEV)");ax[1].legend();ax[1].axhline(0,color="#999",lw=.5)
    for family, color in [("weak","#457b9d"),("finite","#b5651d")]:
        g=next(x for x in D if x["D"]==4 and x["family"]==family); ss=g["scales"]
        ax[2].plot([1]+[s["b"] for s in ss],[0]+[s["measured_tension"] for s in ss],"o-",label="Couplage faible" if family=="weak" else "Couplage fini",color=color)
    ax[2].axhline(0,color="#777",ls="--",label="Terme canonique (D−4) ln(b) = 0")
    ax[2].set(xlabel="Rapport d’échelle b",ylabel="log g(1) − log g(b)",title="D. À D=4 : flot mesuré dans la simulation contrôlée");ax[2].legend()
    fig.suptitle("TLog S80-F — Trois lectures des données de développement\nVisualisation descriptive, aucune validation physique",fontsize=15,fontweight="bold")
    publish(fig,"Apercu_S80_F_DEV")
    dump(a.out/"summary.json",summary)
if __name__=="__main__":main()
