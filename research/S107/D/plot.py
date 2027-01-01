"""Aggregate participant-level scores only."""
import json,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
r=json.load(open('results.json'));names=['RAW_U','U_GEO','RAW_T','T_GEO','T_29','T_29_GEO','MOTION_T'];x=np.arange(len(names))
fig,ax=plt.subplots(1,2,figsize=(12,4.8),layout='constrained')
for k,algo in enumerate(('LR','ET')):
    v=[r['models'][n+'|'+algo]['brier'] for n in names]
    ax[0].bar(x+(k-.5)*.34,v,.34,label=algo); v=[r['models'][n+'|'+algo]['accuracy'] for n in names];ax[1].bar(x+(k-.5)*.34,v,.34,label=algo)
for a in ax:
    a.set_xticks(x,names,rotation=30,ha='right');a.legend();a.grid(axis='y',alpha=.2)
ax[0].set_ylabel('Brier multiclasses (plus bas mieux)');ax[1].set_ylabel('Exactitude');ax[0].axhline(2/3,color='grey',ls='--',label='uniforme');ax[1].axhline(1/3,color='grey',ls='--')
fig.suptitle('S107-D : tâche enregistrée, résultats agrégés sur sujets réservés')
from matplotlib import rcParams
rcParams['svg.hashsalt']='s107-d'
fig.savefig('S107_D_scores.svg',metadata={'Date':None})
fig.savefig('S107_D_scores.png',dpi=130)
