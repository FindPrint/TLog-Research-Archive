"""Plot exact witnesses. Numerical rendering does not add independent data."""
from pathlib import Path
import json, csv
from fractions import Fraction
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent
rows=list(csv.DictReader((P/'atlas_exact.csv').open()))
ds=json.loads((P/'results.json').read_text())['dimensions']
fig,axs=plt.subplots(1,3,figsize=(13,7),constrained_layout=True,sharey=True)
for ax,h in zip(axs,['micro','meso','macro']):
    z=np.array([[float(Fraction(r['T_over_ln2'])) for r in rows if r['D']==d and r['horizon']==h] for d in ds])
    im=ax.imshow(z,cmap='coolwarm',vmin=-36,vmax=36,aspect='auto',origin='lower')
    ax.set_xticks(range(10),range(1,11));ax.set_yticks(range(len(ds)),[str(float(Fraction(d))).rstrip('0').rstrip('.') if '.' in str(float(Fraction(d))) else d for d in ds])
    ax.set_xlabel('Référence r');ax.set_title(h.capitalize())
    ax.axvline(3,color='black',lw=.8,ls='--')
axs[0].set_ylabel('Dimension D (connue analytiquement)')
fig.colorbar(im,ax=axs,shrink=.75,label='T / ln(2)')
fig.suptitle('S86-E — Cartographie analytique (1D–10D et voisinage de 4)\nAucun régime physique inféré par la couleur',fontsize=14)
fig.savefig(P/'atlas_tension.png',dpi=150,metadata={'Software':'S86-E'})
plt.close(fig)
results=json.loads((P/'results.json').read_text())['paths']
fig,axs=plt.subplots(2,1,figsize=(10,7),sharex=True,constrained_layout=True)
for name,row in results.items():
    axs[0].step(range(1,5),[float(Fraction(d)) for d in row['D']],label=name,where='mid')
    axs[1].plot(range(5),[0]+[float(Fraction(d)) for d in row['cumulative_tension']],marker='o',label=name)
axs[0].axhline(4,color='k',ls=':',lw=1);axs[0].set_ylabel('D par intervalle');axs[0].legend(ncol=2)
axs[1].axhline(0,color='k',ls=':',lw=1);axs[1].set_ylabel('Tension cumulée / ln(2)');axs[1].set_xlabel('Nombre d’intervalles logarithmiques')
fig.suptitle('Même tension intégrale finale, chemins différents — témoins exacts')
fig.savefig(P/'atlas_paths.png',dpi=150,metadata={'Software':'S86-E'})
