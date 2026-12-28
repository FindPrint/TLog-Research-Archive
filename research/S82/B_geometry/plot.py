"""Public readable summary of held results, no refit or selection."""
import pathlib,json,os
os.environ.setdefault("MPLCONFIGDIR","/tmp/mpl-s82b")
import matplotlib
matplotlib.use("Agg");matplotlib.rcParams["svg.hashsalt"]="S82-B"
import matplotlib.pyplot as plt
import numpy as np
P=pathlib.Path(__file__).parent;s=json.loads((P/"held/summary.json").read_text());f=json.loads((P/"dev/fit.json").read_text())
H=["micro","meso","macro"];C=["canonical3","canonical4","canonical5","nonlinear4","disconnected"]
fig,axes=plt.subplots(1,3,figsize=(14,4.5),constrained_layout=True)
a=axes[0];raw=[];cal=[]
for h in H:
 name=f["directfit"]["selected"][h];raw.append(s["geometry_scores"][h]["raw"][name]["all"]["MAE"]);cal.append(s["geometry_scores"][h]["calibrated"][name]["all"]["MAE"])
x=np.arange(3);a.bar(x-.18,raw,.36,color="#64748b",label="Brut");a.bar(x+.18,cal,.36,color="#2563eb",label="Calibré DEV");a.set_xticks(x,H);a.set_ylabel("Erreur absolue moyenne de D");a.set_title("A. Géométrie indépendante");a.legend(frameon=False)
a=axes[1];x=np.arange(5)
for j,k in enumerate(["3","4","5","free","family_mean"]):
 yy=[s["reference_scores"]["meso"][k][c]["MAE"] for c in C]
 a.bar(x+(j-2)*.15,yy,.15,label=k.replace("free","libre").replace("family_mean","moyenne"))
a.set_xticks(x,["r3","r4","r5","nonlin.","déconnecté"],rotation=30,ha="right");a.set_ylabel("MAE pente de flot");a.set_title("B. Une référence ne suffit pas");a.legend(ncols=2,fontsize=8,frameon=False)
a=axes[2];v=np.asarray([[s["model_scores"][h+"/"+t+"/geo"]["all"]["MAE"]-s["model_scores"][h+"/"+t+"/geo+29"]["all"]["MAE"] for t in H] for h in H]);lim=max(np.max(abs(v)),.001);im=a.imshow(v,cmap="RdBu",vmin=-lim,vmax=lim)
for i in range(3):
 for j in range(3):a.text(j,i,f"{v[i,j]:+.3f}",ha="center",va="center",color="white" if abs(v[i,j])>0.55*lim else "black")
a.set_xticks(x[:3],H);a.set_yticks(x[:3],H);a.set_xlabel("Intervalle de ln b cible");a.set_ylabel("Support de la série");a.set_title("C. Gain ajout des 29");fig.colorbar(im,ax=a,shrink=.75,label="MAE géo − MAE géo+29")
fig.suptitle("S82-B — Réserve synthétique, D={3,5}, géométrie et couplage séparés\nGains positifs = meilleures prédictions ; aucune validation physique",fontsize=13)
fig.savefig(P/"S82_B_summary.svg",metadata={"Date":None})
fig.savefig(P/"S82_B_summary.png",dpi=170,metadata={"Software":"Matplotlib, S82-B"})
