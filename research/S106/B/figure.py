"""Generate deterministic evidence graphic, no additional fitting."""
import json,os
from pathlib import Path
import gzip
import matplotlib
matplotlib.use('Agg');matplotlib.rcParams['svg.hashsalt']='s106b';import matplotlib.pyplot as plt
import numpy as np
p=Path(__file__).resolve().parent;r=json.loads((p/'results.json').read_text());r=r['held_models']
fig=plt.figure(figsize=(11,6.8),layout='constrained');fig.suptitle('S106-B — Le temps et le nuage portent des informations distinctes',fontweight='bold',fontsize=14)
gs=fig.add_gridspec(2,3,width_ratios=[1,1,1.6]);blue='#2166ac';red='#b2182b';green='#238b45';greys='#888888'
for row,(i,mech,label) in enumerate([(0,'GRAPH','Graphe plié'),(1,'LAG','Flèche de retard')]):
    g=json.load(gzip.open(p/'worlds'/'HELD'/f'{i:03}.json.gz','rt'))
    for col,arm in enumerate(('0','1')):
        ax=fig.add_subplot(gs[row,col]);z=np.asarray(g['signals'][arm]);ax.scatter(z[:,0],z[:,1],s=11,c=blue if arm=='0' else red,alpha=.65,linewidths=0);ax.set_title(f'{label} — label {arm}',fontsize=10);ax.set_xlabel('Flux 1');ax.set_ylabel('Flux 2');ax.grid(alpha=.12)
    if row==1:
        ax=fig.add_subplot(gs[row,2]);names=('U_LINEAR','U_NONLINEAR','U_GEOMETRY','T_SIMPLE','T_29','T_SIGNED','J_FULL');y=np.arange(len(names));a=[r[n+'|LR']['by_mechanism'][mech]['Brier'] for n in names];b=[r[n+'|ET']['by_mechanism'][mech]['Brier'] for n in names];ax.barh(y-.18,a,.32,label='LR',color=blue);ax.barh(y+.18,b,.32,label='ExtraTrees',color=red);ax.set_yticks(y,names,fontsize=8);ax.invert_yaxis();ax.axvline(.25,color=greys,ls='--',lw=1,label='constante équilibrée');ax.set_xlim(0,max(.28,max(a+b)*1.1));ax.set_title('LAG : erreurs Brier HELD',fontsize=10);ax.legend(fontsize=7,loc='lower right');ax.set_xlabel('Erreur (↓)');ax.grid(axis='x',alpha=.14)
    else:
        ax=fig.add_subplot(gs[row,2]);names=('U_LINEAR','U_NONLINEAR','U_GEOMETRY','T_SIMPLE','T_29','T_SIGNED','J_FULL');y=np.arange(len(names));a=[r[n+'|LR']['by_mechanism'][mech]['Brier'] for n in names];b=[r[n+'|ET']['by_mechanism'][mech]['Brier'] for n in names];ax.barh(y-.18,a,.32,color=blue);ax.barh(y+.18,b,.32,color=red);ax.set_yticks(y,names,fontsize=8);ax.invert_yaxis();ax.axvline(.25,color=greys,ls='--',lw=1);ax.set_xlim(0,max(.28,max(a+b)*1.1));ax.set_title('GRAPH : erreurs Brier HELD',fontsize=10);ax.set_xlabel('Erreur (↓)');ax.grid(axis='x',alpha=.14)
fig.savefig(p/'S106_B_trois_vues.svg',metadata={'Date':None,'Creator':'S106-B study'});plt.close(fig)
