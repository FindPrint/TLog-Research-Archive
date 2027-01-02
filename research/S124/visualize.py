import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path
r=Path(__file__).parent
plt.rcParams.update({"font.size":10,"axes.spines.top":False,"axes.spines.right":False})
fig,axs=plt.subplots(2,2,figsize=(11.2,7.5),layout="constrained")
fig.suptitle("S124 | Référentiel et acquisition : des gains conditionnels",fontsize=17,weight="bold")
a=axs[0,0]; labels=["Natif LB","F3 LB","F3 TwoNN"];vals=[80,23,28]
a.barh(labels,vals,color=["#216869","#b95c32","#b95c32"]);a.set_xlim(0,90);a.set_xlabel("Groupes stables / 80");a.set_title("A · Rotation : stabilité à tolérance fixée")
for i,v in enumerate(vals):a.text(v+1,i,str(v),va="center")
a=axs[0,1]; labels=["Acquisition","Ajout 29","Signes"];vals=[1,0,0];a.barh(labels,vals,color=["#216869","#b95c32","#b95c32"]);a.set_xlim(0,1.2);a.set_xticks([0,1]);a.set_xlabel("Porte confirmatoire franchie");a.set_title("B · Trois portes pré-déclarées")
a=axs[1,0]; labels=["Répéter cible","Cible + repère","Catalogue fixe","Adaptatif exact"];vals=[10.499,1.124,1.242,1.232];a.bar(labels,vals,color=["#b95c32","#216869","#8196a5","#8196a5"]);a.tick_params(axis="x",rotation=18);a.set_ylabel("MSE · absolu P, macro");a.set_title("C · Même coût : pas de gain adaptatif général")
a=axs[1,1];x=[.98,3.92,15.68];a.plot(x,[1.47986,1.76355,3.51281],"o-",label="Gyro dense",color="#b95c32");a.plot(x,[1.94233,2.13590,2.81091],"s-",label="Gyro + acc",color="#216869");a.set_xscale("log");a.set_xticks(x,["0,98","3,92","15,68"]);a.set_xlabel("Horizon (s)");a.set_ylabel("RMSE tilt (°)");a.legend(frameon=False);a.set_title("D · BROAD : 19 / 19 / 16 essais admissibles")
fig.savefig(r/"comparison.png",dpi=165)
