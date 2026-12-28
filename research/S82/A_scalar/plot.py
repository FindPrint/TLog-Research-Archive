"""Deterministic report visualization from archived results (not new analysis)."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
matplotlib.rcParams['svg.hashsalt']='S82A'
R=Path(__file__).resolve().parent
fit=json.loads((R/'dev/fit.json').read_text());s=json.loads((R/'held/summary.json').read_text())['summary']
fig, axs=plt.subplots(2,2,figsize=(12,8),layout='constrained')
colors=['#2366a0','#c37720']
ax=axs[0,0]
for i,(fam,truth) in enumerate([('F4',4),('F335',3.35)]):
    p=fit[fam]['models']['free']['theta'][1];lo,hi=[row[1] for row in fit[fam]['ci95']]
    ax.errorbar(p,i,xerr=[[p-lo],[hi-p]],fmt='o',color=colors[i],capsize=5,label=f'{fam} ajusté')
    ax.scatter(truth,i,marker='x',s=80,color='black')
ax.set_yticks([0,1],['F4','F335']);ax.set_xlabel('Référence d_c (IC95 bootstrap, croix = vérité)');ax.set_title('A. Calibration sur étalons DEV')
ax=axs[0,1];names=['r2','r3','r4','r5','r8','free','linear'];x=np.arange(len(names))
for i,f in enumerate(['F4','F335']):ax.bar(x+(.36*i-.18),[s[f]['forward_MAE'][n] for n in names],.36,color=colors[i],label=f)
ax.set_xticks(x,['2','3','4','5','8','Libre','Linéaire']);ax.set_ylabel('MAE log(u), HELD');ax.legend();ax.set_title('B. Référence libre vs fixes')
ax=axs[1,0];names=['F4','F335','F_CUBIC','F_MULTI','F_NULL'];x=np.arange(len(names));values=[s[n]['coverage'] for n in names];ax.bar(x,values,color=['#2366a0','#c37720','#a04e62','#a04e62','#a04e62']);ax.axhline(.95,color='black',linestyle='--',label='nominal 95%');ax.set_xticks(x,['F4','F335','Cubique','Multicouplage','Constant'],rotation=15);ax.set_ylim(0,1.05);ax.set_ylabel('Couverture D');ax.set_title('C. Inversion et intervalle CAL');ax.legend()
ax=axs[1,1];names=['F_CUBIC','F_MULTI','F_NULL'];x=np.arange(len(names));values=[1-s[n]['admissibility'] for n in names];ax.bar(x,values,color='#a04e62');ax.axhline(.8,color='black',linestyle='--',label='porte 80%');ax.set_xticks(x,['Cubique','Multicouplage','Constant']);ax.set_ylim(0,1.05);ax.set_ylabel('Fraction rejetée');ax.set_title('D. Le test hors modèle échoue');ax.legend()
fig.suptitle('S82-A — simulation conditionnelle, réserves indépendantes',fontsize=16)
fig.savefig(R/'calibration.svg',metadata={'Date':None});plt.close(fig)
