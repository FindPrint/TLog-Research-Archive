"""Descriptive HELD plot; no inference or fit selection."""
import json, math, os
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
R=Path(__file__).resolve().parent
audit=json.loads((R/'audit.json').read_text())
rows=json.loads((R/'results.json').read_text())['held']
plt.rcParams['svg.hashsalt']='s108a'
fig,ax=plt.subplots(1,3,figsize=(13.4,4.4),layout='constrained')
colors={'uniform_binary':'#0072B2','cantor_ternary':'#D55E00','anisotropic_binary':'#009E73'}
names={'uniform_binary':'Uniforme','cantor_ternary':'Cantor','anisotropic_binary':'Anisotrope'}
for f in colors:
    a=[x for x in rows if x['family']==f and x['D']==6 and x['n']==512][0]
    for s,ls in [('continuous_proxy','-'),('lattice_observed','--')]:
        ax[0].plot(range(1,8),[x['population_slope'] for x in a[s][1:]],ls,color=colors[f],label=names[f]+(' latent' if ls=='-' else ' réseau'))
    for n,ls in [(128,'--'),(512,'-')]:
        a=audit['summary'][f'{f}/{n}/continuous_proxy']
        ax[1].plot([x['k'] for x in a],[x['eligible']/x['total'] for x in a],ls,marker='o',color=colors[f],label=f'{names[f]} n={n}')
    for m,mark in [('LB','o'),('TwoNN','s')]:
        a=audit['core'][f'{f}/core_observed'][m]
        ax[2].scatter(m,a['eligible']/a['total'],color=colors[f],marker=mark,label=names[f] if m=='LB' else None,s=80)
ax[0].set(title='D=6 : pente de masse exacte',xlabel='Niveau k (taille décroissante)',ylabel='Dimension locale')
ax[0].axvline(3,color='gray',alpha=.6)
ax[1].set(title='Pentes empiriques estimables',xlabel='Niveau k',ylabel='Fraction de groupes HELD',ylim=(0,1.05))
ax[2].set(title='Estimabilité après quantification',ylabel='Fraction HELD',ylim=(0,1.05))
for a in ax:
    a.grid(alpha=.2);a.legend(fontsize=7,loc='best')
fig.suptitle('S108-A — résolution, masse et support ne sont pas interchangeables')
fig.savefig(R/'metrologie.png',dpi=150,metadata={'Software':'S108-A'})
fig.savefig(R/'metrologie.svg',metadata={'Date':None})
