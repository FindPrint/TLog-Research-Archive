"""Reproducible report figure from reserved aggregate outputs. No field averaging."""
import json, argparse
from pathlib import Path
import os
os.environ.setdefault("MPLCONFIGDIR","/tmp/tlog-s119-plot")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
def main():
 p=argparse.ArgumentParser();p.add_argument("timing",type=Path);p.add_argument("diffusion",type=Path);p.add_argument("out",type=Path);a=p.parse_args()
 timing=json.loads(a.timing.read_text());e=json.loads(a.diffusion.read_text())["isotropic_reference_duel_equal_condition_weight"]
 fig,ax=plt.subplots(1,2,figsize=(11,5.25))
 fig.patch.set_facecolor("#f4f7fb")
 fig.subplots_adjust(left=.09,right=.985,bottom=.16,top=.82,wspace=.30)
 x=np.arange(2); width=.34
 modes=["EXACT","FAST_ROBUST"]; colors=["#566a85","#168273"]
 for i,m in enumerate(modes):
  vals=[next(z["wall_ms_median"] for z in timing["summary"] if z["budget"]=="0.5" and z["method"]==m and z["generator"]==g) for g in ["G1","G2"]]
  bars=ax[0].bar(x+(i-.5)*width,vals,width,label="Exhaustif" if i==0 else "Fast/Robust",color=colors[i]);ax[0].bar_label(bars,fmt="%.1f",padding=3,fontsize=9)
 ax[0].set_title("A · Temps réel : Fast plafond 50 % vs exhaustif");ax[0].set_xticks(x,["Oscillations","Convolution"]);ax[0].set_ylabel("Millisecondes, 24 répétitions/condition");ax[0].set_ylim(0,135);ax[0].legend(frameon=False,loc="upper left")
 refs=list(range(2,7))
 for obs,c,label in [("S_sync","#b75b4c","Rencontre synchrone"),("O_async","#168273","Intersection asynchrone")]:
  v=[e[obs+":declared_spatial"][f"R{r}"] for r in refs];ax[1].plot(refs,v,marker="o",lw=2,color=c,label=label)
 ax[1].set_title("E · Référence selon l’observable");ax[1].set_xlabel("Référence R");ax[1].set_ylabel("Erreur absolue sur logarithme (HELD)");ax[1].set_xticks(refs);ax[1].legend(frameon=False,loc="upper left")
 for z in ax:
  z.spines[["top","right"]].set_visible(False);z.grid(axis="y",alpha=.2);z.set_axisbelow(True)
 fig.suptitle("S119 | Méthode de calcul et interprétation physique distinctes",fontsize=16,fontweight="bold")
 fig.text(.5,.025,"Bancs simulés indépendants • coûts et temps propres à cet environnement • V3.6.0 gelée • aucune référence universelle démontrée",ha="center",fontsize=9,color="#41566d")
 fig.savefig(a.out,dpi=160,metadata={"Software":"TLog S119 reproducible data plot"});plt.close(fig)
if __name__=="__main__":main()
