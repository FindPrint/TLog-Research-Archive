"""Dashboard of separate experimental metrics; no common scalar or physical claim."""
from pathlib import Path
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
p=Path(__file__).resolve().parent
fig,axs=plt.subplots(2,2,figsize=(14,9),layout='constrained')
a=axs[0,0];x=np.array([64,96,128,144,192]);a.plot(x,[.4849,.3603,.3280,.1394,.1149],'-o',label='BASE ET');a.plot(x,[.4808,.3827,.3074,.1449,.1203],'-o',label='+29 ET');a.axvline(128,ls='--',c='k',label='événement (cutoff exclusif)');a.axvspan(128,192,color='#ddd',alpha=.35);a.set(title='A — Avant et après, scores non comparables en anticipation',xlabel='Cutoff exclusif',ylabel='Brier somme binaire');a.legend()
a=axs[0,1];labs=['CSD','BASE','+29','Signés','Cascade'];x=np.arange(5);w=.38;a.bar(x-w/2,[20,17,21,18,19],w,label='Détections /24',color='#0072b2');a.bar(x+w/2,[4,3,2,1,2],w,label='Fausses alertes /96',color='#e69f00');a.set(xticks=x,xticklabels=labs,title='B — HELD ExtraTrees, seuils CAL gelés');a.legend();a.set_ylim(0,25)
a=axs[1,0];labs=['EXACT U','JOINT EXACT','MC8 JOINT','FIX MAIN','FIX AUX'];a.bar(labs,[1134,1134,1134,972,648],color=['#999','#56b4e9','#0072b2','#009e73','#e69f00']);a.set(ylabel='K uniques corrects /1296',title='C — Contenance conditionnelle, coûts déclarés');a.tick_params(axis='x',rotation=16)
a=axs[1,1];labs=['BASE Y','29 Y/Z','JOINT','JOINT+29'];x=np.arange(len(labs));a.bar(x-w/2,[.25,.26334,.12497,.13747],w,label='LR',color='#0072b2');a.bar(x+w/2,[.25,.26049,.04260,.12239],w,label='ET',color='#e69f00');a.set(xticks=x,xticklabels=labs,ylabel='Brier binaire scalaire',title='G — Alias exact du flux, seconde mesure indépendante');a.legend()
fig.suptitle('S128 — Timing, signes et limites de l’information acquise',fontsize=18,fontweight='bold');fig.savefig(p/'comparison.png',dpi=155);plt.close(fig)
