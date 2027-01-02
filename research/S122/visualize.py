from pathlib import Path
import json, sys
from fractions import Fraction
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
root=Path(__file__).resolve().parent.parent
def read(s):return json.loads((root/s).read_text())
fig,axes=plt.subplots(3,2,figsize=(11,11.7),layout='constrained')
fig.suptitle("S122 • Calibration, orientation et acquisition\nV3.6.1 figée — bancs distincts, pas de loi physique universelle",fontsize=15,fontweight='bold')
c=read('root/cadence_results.json')['rows']
ax=axes[0,0]
for k in (2,3,4):
    rows=[r for r in c if r['k']==k and r['p']=='uniform']
    x=[float(Fraction(r['rho'])) for r in rows]; y=[float(Fraction(r['irregular_risk'])) for r in rows]
    ax.plot(x,y,'o-',label=f'K={k}')
ax.axhline(.5,ls='--',color='gray',label='cadence régulière (alias)')
ax.set(xlabel='Probabilité de copie r',ylabel='Erreur Bayes exacte',title='Cadence : même N et durée, information différente',ylim=(0,.55));ax.legend(fontsize=8)
a=read('A/public/result.json')['model_results']
ax=axes[0,1];x=np.arange(3); names=['OLD_Q','C9_Q','C9_CATEGORY']; labels=['IQR seul','Support C9','Catégorie C9']
for i,(model,col) in enumerate([('LR','#2878b5'),('ET','#ef8e28')]):
    ax.bar(x+(i-.5)*.35,[a[n+'|'+model]['by_context']['nominal']['brier'] for n in names],.35,label=model,color=col)
ax.set_xticks(x,labels);ax.set(ylabel='Brier (↓)',title='A — nominal réservé (6 groupes)',ylim=(0,.13));ax.legend()
ax.text(.02,.96,'Sous biais caché : règle directe 0/48 correct',transform=ax.transAxes,va='top',fontsize=8)
m=read('C/public/audit.json')['nominal_high_budget'];ax=axes[1,0]
for n,v in m.items():
    ax.scatter(v['mean_cost'],v['correct']/v['n'],s=80,label=n)
ax.set(xlabel='Coût moyen déclaré (unités)',ylabel='Fraction correcte (n=80)',title='C — inverse, même plafond nominal',ylim=(.93,.99));ax.legend(fontsize=8)
d=read('D/public/results.json')['prediction_evaluation']['summary']
ax=axes[1,1];methods=['DEV_group_mean','Gaussian_iso','Gaussian_full','empirical'];x=np.arange(4)
for i,(k,label,col) in enumerate([('radial','Retour radial','#2878b5'),('signed','Événements signés','#ef8e28')]):
    ax.bar(x+(i-.5)*.35,[d[k]['MAE'][n] for n in methods],.35,label=label,color=col)
ax.set_xticks(x,['DEV seul','Gauss. iso','Gauss. complète','Empirique'],rotation=12);ax.set(ylabel='MAE (↓)',title='D — membranes, 15 GUV réservées');ax.legend(fontsize=8)
b=read('B/public/results.json')['prediction']
ax=axes[2,0];keys=['shape_power','all29','all29_signed','direct_phase'];x=np.arange(4)
for i,(k,col) in enumerate([('drift','#2878b5'),('vortex','#ef8e28')]):
    ax.bar(x+(i-.5)*.35,[b[k+':256:Qdir'][m]['models']['ET']['clean']['brier'] for m in keys],.35,label=k,color=col)
ax.set_xticks(x,['Forme+puiss.','+29','+signés','Courant+phase'],rotation=12);ax.set(ylabel='Brier ET (↓)',title='B — direction, réserve nominale, n=256');ax.legend(fontsize=8)
dx=read('DX/public/results.json')['summary'];ax=axes[2,1]
keys=['iso_centered','anisotropy_only','drift_only','full','empirical'];x=np.arange(len(keys))
for i,(k,label,col) in enumerate([('radial','Retour radial','#2878b5'),('signed','Événements signés','#ef8e28')]):
    ax.bar(x+(i-.5)*.35,[dx[k]['MAE'][n] for n in keys],.35,label=label,color=col)
ax.set_xticks(x,['Centrée','Aniso seule','Dérive seule','Complète','Empirique'],rotation=13);ax.set(ylabel='MAE (↓)',title='DX — exploration : rôle du déplacement moyen');ax.legend(fontsize=8)
fig.savefig(sys.argv[1],dpi=150,metadata={'Software':'S122 reproducible summary'})
