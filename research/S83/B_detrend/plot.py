"""Visualization of frozen held results and a preselected structural alias pair."""
import os,json,pathlib,gzip,importlib.util
os.environ.setdefault("MPLCONFIGDIR","/tmp/mpl-s83b")
import matplotlib
matplotlib.use("Agg");matplotlib.rcParams["svg.hashsalt"]="S83-B"
import matplotlib.pyplot as plt
import numpy as np
P=pathlib.Path(__file__).parent
summary=json.loads((P/"held/summary.json").read_text());models=summary["models"];q="meso/meso/"
H=("micro","meso","macro")
names=("raw/29","ols_residual/29","robust_residual/29","ols_pair/29","robust_pair/29")
labels=("Brut","Résidu OLS","Résidu robuste","OLS paire","Robuste paire")
C=("#64748b","#2563eb","#7c3aed","#0f766e","#b45309")
fig,ax=plt.subplots(1,3,figsize=(14,4.8),constrained_layout=True)
x=np.arange(len(names));a=ax[0];a.bar(x-.18,[models[q+k]["all"]["Brier"] for k in names],.36,color="#64748b",label="Toutes décisions")
a.bar(x+.18,[models[q+k]["PH_trend/occurred"]["Brier"] for k in names],.36,color="#2563eb",label="Pente physique déjà apparue")
a.set_xticks(x,labels,rotation=28,ha="right");a.set_ylabel("Brier (plus petit = meilleur)");a.set_title("A. Détection au méso");a.set_ylim(0,.62);a.legend(frameon=False,fontsize=8)
a=ax[1];a.bar(x-.18,[models[q+k]["negative"]["FPR"] for k in names],.36,color="#dc2626",label="Fausses alertes")
a.bar(x+.18,[models[q+k]["physical_occurred"]["TPR"] for k in names],.36,color="#16a34a",label="Puissance")
a.set_xticks(x,labels,rotation=28,ha="right");a.set_ylabel("Proportion sur groupes");a.set_title("B. Seuils négatifs CAL");a.legend(frameon=False,fontsize=8);a.set_ylim(0,1)
a=ax[2];v=np.array([[models[h+"/"+t+"/raw/29"]["all"]["Brier"]-models[h+"/"+t+"/robust_pair/29"]["all"]["Brier"] for t in H] for h in H]);lim=max(.001,float(np.max(abs(v))))
im=a.imshow(v,cmap="RdBu",vmin=-lim,vmax=lim)
for i in range(3):
 for j in range(3):a.text(j,i,f"{v[i,j]:+.3f}",ha="center",va="center",color="white" if abs(v[i,j])>.55*lim else "black")
a.set_xticks(range(3),H);a.set_yticks(range(3),H);a.set_xlabel("Cible");a.set_ylabel("Support");a.set_title("C. Gain paire robuste − brut");fig.colorbar(im,ax=a,shrink=.7,label="Brier brut − paire")
fig.suptitle("S83-B — Décomposition causale, réserve synthétique\nMêmes observations, tendances et résidus ne sont pas de nouveaux capteurs",fontsize=13)
fig.savefig(P/"S83_B_summary.svg",metadata={"Date":None});fig.savefig(P/"S83_B_summary.png",dpi=170,metadata={"Software":"Matplotlib S83-B"})
# First (fixed) structural alias of the trend type.
with gzip.open(P/"held/aliases.json.gz","rt") as f:aliases=json.load(f)
z=next(x for x in aliases if x["physical_family"]=="PH_trend")
spec=importlib.util.spec_from_file_location("s83b_run_plot",P/"run.py");module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
a=module.decompose(z["shared_observed"]);t=np.arange(len(z["shared_observed"]))
fig,ax=plt.subplots(3,1,figsize=(10,7),sharex=True,constrained_layout=True)
for j,(v,lab) in enumerate([("raw","Observation x"),("robust_trend","Tendance Theil–Sen (passé strict)"),("robust_residual","Résidu (x − tendance)")]):
 ax[j].plot(t,a[v],lw=1.2,color=C[j]);ax[j].axvline(z["onset"],ls="--",color="#111827",lw=1,label="Intervention connue du simulateur");ax[j].axvspan(0,32,color="#e5e7eb",alpha=.6,label="Warmup commun exclu")
 ax[j].set_ylabel(lab);ax[j].legend(frameon=False,fontsize=8,loc="upper left")
ax[-1].set_xlabel("Emplacement d'acquisition")
fig.suptitle("Une trajectoire, deux vérités opposées : pente physique ou dérive instrumentale\nToutes les valeurs observées et prédictions sont identiques",fontsize=13)
fig.savefig(P/"S83_B_alias.svg",metadata={"Date":None});fig.savefig(P/"S83_B_alias.png",dpi=160,metadata={"Software":"Matplotlib S83-B"})
