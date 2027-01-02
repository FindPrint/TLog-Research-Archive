"""Produce the S127 dashboard using the consolidated evidence values.
Different experimental metrics remain on separate axes; no cross-bench scalar score.
"""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
P=Path(__file__).resolve().parent
fig,axs=plt.subplots(2,2,figsize=(14,9),layout='constrained')
colors=['#0072b2','#e69f00']
ax=axs[0,0];labs=['Nominal','Transfert\nrégime','Biais\ncaché','Marge ×2','Macro\nabsente'];p=[199,82,49,200,200];r=[191,19,0,149,0];x=np.arange(5);w=.37;ax.bar(x-w/2,p,w,label='Possible',color=colors[0]);ax.bar(x+w/2,r,w,label='Contenu (boîte)',color=colors[1]);ax.set(xticks=x,xticklabels=labs,ylim=(0,220),ylabel='Groupes vrais / 200',title='A — Couverture simultanée synthétique');ax.legend(loc='lower left');ax.text(.02,.96,'Calibrage X, α=0,10',transform=ax.transAxes,va='top')
ax=axs[0,1];labs=['BASE→+29','BASE+probe\n→+29'];p=[.14337,.00000566];r=[.02921,.06470];x=np.arange(2);ax.bar(x-w/2,p,w,label='LR',color=colors[0]);ax.bar(x+w/2,r,w,label='ExtraTrees',color=colors[1]);ax.axhline(0,color='k',lw=.7);ax.set(xticks=x,xticklabels=labs,ylabel='Gain de Brier (positif favorable)',title='B — Gains locaux, 0/5 portes conjointes');ax.legend()
ax=axs[1,0];labs=['Nominal','Outer','Missing'];vals=[[300,108,0],[300,126,110],[300,150,150]];x=np.arange(3);w=.26;cols=['#999999','#0072b2','#009e73'];
for i,(name,v,col) in enumerate(zip(['Exact U','MC8','Fixe principal'],vals,cols)):ax.bar(x+(i-1)*w,v,w,label=name,color=col)
ax.set(xticks=x,xticklabels=labs,ylim=(0,330),ylabel='Labels uniques corrects avec témoin / 300',title='C — Acquisition conditionnelle, budget égal déclaré');ax.legend()
ax=axs[1,1];x=np.arange(2);w=.37;ax.bar(x-w/2,[.04150,.04825],w,label='Classique',color=colors[0]);ax.bar(x+w/2,[.05574,.08388],w,label='+29',color=colors[1]);ax.set(xticks=x,xticklabels=['LR','ExtraTrees'],ylabel='Brier binaire (plus bas = meilleur)',title='D — Pression réelle, 9 essais réservés');ax.legend();ax.text(.02,.96,'Discrimination rétrospective, pas CSD physique',transform=ax.transAxes,va='top',fontsize=9)
fig.suptitle('S127 — Des signatures aux limites de l’identification',fontweight='bold',fontsize=17)
fig.savefig(P/'comparison.png',dpi=155);plt.close(fig)
