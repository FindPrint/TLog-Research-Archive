#!/usr/bin/env python3
import json, pathlib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
here=pathlib.Path(__file__).parent
data=json.loads((here/'results.json').read_text())
plt.rcParams['svg.hashsalt']='s105_d_v1'
fig, ax=plt.subplots(1,3,figsize=(14,4.1),constrained_layout=True)
colors=['#3378B5','#E27D24','#20906B']
for j,c in zip([1,2,3],colors):
    D=np.arange(1,11); ax[0].plot(D,2*j-D,color=c,lw=1.1,alpha=.6)
    for fam,marker in [('continuum fresh','o'),('anisotropic lattice dispersion','x')]:
        vals=np.array([[r['slope'] for r in data['held'] if r['D']==d and r['p']==j and r['family']==fam] for d in D])
        ax[0].plot(D,vals.mean(axis=1),linestyle='none',marker=marker,ms=4,color=c,label=f'p={j}, {fam}' if marker=='x' else None)
ax[0].axhline(0,color='black',lw=.7)
ax[0].set(xlabel='Dimension spatiale déclarée D',ylabel='Pente de ln(Q) vs ln(b)',title='A. Seuil de fluctuations par opérateur')
ax[0].legend(fontsize=6)
for j,c in zip([1,2,3],colors):
    b=np.array([4,8,16,32]); rows=[r for r in data['cumulative'] if r['p']==j and r['split']=='held']
    q=np.array([r['q'] for r in rows])
    ax[1].plot(b,q.mean(axis=0),'o',color=c,label=f'D=2p={2*j}')
ax[1].plot(b,np.log(b),'k--',lw=1,label='ln b (exact)')
ax[1].set(xscale='log',xlabel='Rapport d’échelles b',ylabel='Variance intégrée',title='B. Au seuil : logarithme persistant')
ax[1].legend(fontsize=7)
x=np.array([0,1]);width=.24
keys=['observed_true_R_mae','observed_wrong_R_mae','corrected_true_R_mae']
labels=['R physique','R apparent','R corrigé si filtre connu']
for i,(k,l) in enumerate(zip(keys,labels)):
    ax[2].bar(x+(i-1)*width,[data['assessment']['challenge'][str(j)][k] for j in [1,2]],width,label=l)
ax[2].set(xticks=x,xticklabels=['2 → 4','4 → 6'],ylabel='MAE des pentes',title='C. Filtre caché : référence déplacée')
ax[2].legend(fontsize=7)
fig.suptitle('S105-D — Modèle gaussien spectral simulé, non validation physique réelle',fontsize=11)
fig.savefig(here/'S105_D_atlas.svg',metadata={'Date':None})
fig.savefig(here/'S105_D_atlas.png',dpi=170,metadata={'Software':'Matplotlib'})
