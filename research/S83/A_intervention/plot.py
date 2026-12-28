"""Deterministic report visual from stored HELD summaries."""
import json,os
from pathlib import Path
os.environ.setdefault('MPLCONFIGDIR','/tmp/mpl-s83-a')
import matplotlib
matplotlib.use('Agg');matplotlib.rcParams['svg.hashsalt']='S83A'
import matplotlib.pyplot as plt
import numpy as np
R=Path(__file__).resolve().parent;s=json.loads((R/'held/summary.json').read_text())['stats'];modes=['O','I','OP','IP'];labels=['Répéter','Intervenir','Répéter + proxy','Intervenir + proxy'];colors=['#698293','#2366a0','#999c53','#287a53']
fig,ax=plt.subplots(2,2,figsize=(13.4,9),layout='constrained');families=['nominal_equilibrium','nominal_active','frozen_hard','frozen_reset','hidden_offset','common_offset','cubic','multicoupling','new_contract'];name=['Éq. nominal','Actif nominal','Gel total','Gel après reset','Biais flot','Biais commun','Cubique','Multicouplage','Autre contrat'];x=np.arange(len(families));w=.19
for j,m in enumerate(modes):ax[0,0].bar(x+(j-1.5)*w,[s[f][m]['admission'] for f in families],w,color=colors[j],label=labels[j])
ax[0,0].axhline(.2,ls='--',color='grey',lw=1);ax[0,0].set_title('A. Admission globale (falses concordances pour les stress)');ax[0,0].set_ylabel('Fraction admise');ax[0,0].set_xticks(x,name,rotation=30,ha='right');ax[0,0].set_ylim(0,1.05);ax[0,0].legend(fontsize=8)
for j,m in enumerate(modes):ax[0,1].bar(x+(j-1.5)*w,[s[f][m]['D_interval_coverage'] for f in families],w,color=colors[j],label=labels[j])
ax[0,1].axhline(.95,ls='--',color='grey',lw=1);ax[0,1].set_title('B. Couverture des intervalles D (CAL nominal)');ax[0,1].set_ylabel('Fraction couverte');ax[0,1].set_xticks(x,name,rotation=30,ha='right');ax[0,1].set_ylim(0,1.05)
for j,m in enumerate(modes):ax[1,0].bar(x+(j-1.5)*w,[s[f][m]['D_MAE'] for f in families],w,color=colors[j],label=labels[j])
ax[1,0].set_xticks(x,name,rotation=30,ha='right');ax[1,0].set_title('C. MAE D inversée (tous groupes, indépendamment du refus)');ax[1,0].set_ylabel('Erreur absolue moyenne')
sel=['frozen_hard','frozen_reset','hidden_offset','common_offset'];xx=np.arange(len(sel));v=[1-s[f]['I']['admission'] for f in sel];p=[1-s[f]['IP']['admission'] for f in sel];n=[1-s[f]['I']['anchor_admission'] for f in sel]
ax[1,1].bar(xx-.25,n,.25,color='#bbb',label='Ancre seule I');ax[1,1].bar(xx,v,.25,color='#2366a0',label='Test global I');ax[1,1].bar(xx+.25,p,.25,color='#287a53',label='Test global IP');ax[1,1].axhline(.8,ls='--',color='grey',lw=1,label='cible de rejet');ax[1,1].set_xticks(xx,['Gel total','Gel après reset','Biais flot','Biais commun'],rotation=20);ax[1,1].set_ylim(0,1.05);ax[1,1].set_title('D. Contrôle d’intervention et biais non observable');ax[1,1].set_ylabel('Fraction rejetée');ax[1,1].legend(fontsize=8)
fig.suptitle('S83-A — 12 scalaires par mode, simulation prospective',fontsize=16);fig.savefig(R/'intervention.svg',metadata={'Date':None});plt.close(fig)
