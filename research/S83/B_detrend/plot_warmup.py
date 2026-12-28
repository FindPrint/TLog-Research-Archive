import os,json,pathlib
os.environ.setdefault("MPLCONFIGDIR","/tmp/mpl-s83b")
import matplotlib
matplotlib.use("Agg");matplotlib.rcParams["svg.hashsalt"]="S83-B-warmup"
import matplotlib.pyplot as plt
import numpy as np
P=pathlib.Path(__file__).parent;full=json.loads((P/"supplement_held/scores.json").read_text());m=json.loads((P/"held/summary.json").read_text())["models"];H=["micro","meso","macro"]
fig,ax=plt.subplots(1,2,figsize=(10,4.4),constrained_layout=True);q="meso/meso/"
vals=[m[q+"raw/29"]["all"]["Brier"],full[q+"29"]["Brier"],m[q+"ols_residual/29"]["all"]["Brier"],m[q+"robust_residual/29"]["all"]["Brier"],m[q+"robust_pair/29"]["all"]["Brier"]]
a=ax[0];x=np.arange(5);bars=a.bar(x,vals,color=["#64748b","#f59e0b","#2563eb","#7c3aed","#b45309"])
for v,b in zip(vals,bars):a.text(b.get_x()+b.get_width()/2,v+.006,f"{v:.3f}",ha="center",fontsize=9)
a.set_xticks(x,["Brut [32,end)","Brut intégral","Résidu OLS","Résidu robuste","Paire robuste"],rotation=27,ha="right");a.set_ylim(0,.3);a.set_ylabel("Brier");a.set_title("A. Détection méso")
a=ax[1];z=np.array([[full[h+"/"+t+"/29"]["Brier"]-m[h+"/"+t+"/robust_residual/29"]["all"]["Brier"] for t in H] for h in H]);lim=max(.001,np.max(abs(z)));im=a.imshow(z,cmap="RdBu",vmin=-lim,vmax=lim)
for i in range(3):
 for j in range(3):a.text(j,i,f"{z[i,j]:+.3f}",ha="center",va="center",color="white" if abs(z[i,j])>.5*lim else "black")
a.set_xticks(range(3),H);a.set_yticks(range(3),H);a.set_xlabel("Cible");a.set_ylabel("Support");a.set_title("B. Gain du résidu robuste sur brut intégral");fig.colorbar(im,ax=a,shrink=.75,label="Brier intégral − résidu")
fig.suptitle("S83-B — Contrôle du warmup, acquisitions totales identiques\nSensibilité pré-gel séparée, non adoptée, sans modification de porte",fontsize=12)
fig.savefig(P/"S83_B_warmup.svg",metadata={"Date":None});fig.savefig(P/"S83_B_warmup.png",dpi=170,metadata={"Software":"Matplotlib S83-B"})
