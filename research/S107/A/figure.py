"""Plot predeclared direct-geometry additions and removals, no model fitting."""
import os
os.environ.setdefault('MPLBACKEND','Agg')
import json
from pathlib import Path
import numpy as np
import matplotlib as mpl
mpl.rcParams['svg.hashsalt']='S107-A'
import matplotlib.pyplot as plt
p=Path(__file__).resolve().parent;r=json.loads((p/'results.json').read_text());c=r['comparisons']
names=['geometry_all']+[k for k in sorted(c) if k.startswith('geo_add_')]+[k for k in sorted(c) if k.startswith('geo_drop_')]
labels=[x.replace('geo_add_','+ ').replace('geo_drop_','− ').replace('geometry_all','Géométrie complète') for x in names]
fig,ax=plt.subplots(figsize=(11,8),layout='constrained'); y=np.arange(len(names));colors=['#116c9b','#c74f12']
for j,k in enumerate(('LR','ET')):
    vals=np.array([c[n]['models'][k]['gain'] for n in names])
    lo=np.array([c[n]['models'][k]['CI99_mean_descriptive'][0] for n in names]);hi=np.array([c[n]['models'][k]['CI99_mean_descriptive'][1] for n in names])
    ax.errorbar(vals,y+(j-.5)*.23,xerr=[np.maximum(vals-lo,0),np.maximum(hi-vals,0)],fmt='o',capsize=2,color=colors[j],label=k)
ax.axvline(0,color='#333333',lw=1);ax.set_yticks(y,labels);ax.invert_yaxis();ax.set_xlabel('Gain Brier absolu (positif = bénéfice)');ax.set_title('S107-A : ajouts/retraits géométriques, 40 groupes non linéaires réservés\nIC99 de moyenne descriptifs ; multiplicité Holm dans les résultats');ax.legend();ax.grid(axis='x',alpha=.22)
fig.savefig(p/'S107_A_ablations.svg',metadata={'Date':None});fig.savefig(p/'S107_A_ablations.png',dpi=150,metadata={'Software':'S107-A'})
