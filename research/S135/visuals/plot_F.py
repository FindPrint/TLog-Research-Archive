from pathlib import Path
import json,sys
import numpy as np
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
p=Path(sys.argv[1]);data=json.loads(p.read_text());rows=data['rows']
fig,axs=plt.subplots(1,3,figsize=(13.5,4.3),layout='constrained')
fig.suptitle('S135-F — même géométrie, plan de sélection différent',fontweight='bold',fontsize=16)
ns=[192,512,1024];colors=['#126779','#C65A2E']
for j,n in enumerate(ns):
 rr=[r for r in rows if r['n']==n];xx=j+np.linspace(-.09,.09,len(rr));axs[0].scatter(xx,[r['selected_jaccard'] for r in rr],alpha=.8,s=22,color='#126779');
 for k,name in enumerate(('TwoNN','LevinaBickel')):
  a=[abs(r['original'][name]-r['transformed'][name]) for r in rr]
  b=[abs(r['matched_original'][name]-r['matched_transformed'][name]) for r in rr]
  axs[1].scatter(xx+(-.14+.28*k),a,alpha=.7,s=22,color=colors[k],label=name if j==0 else None)
  axs[2].scatter(xx+(-.14+.28*k),np.maximum(b,1e-16),alpha=.7,s=22,color=colors[k],label=name if j==0 else None)
for ax in axs:
 ax.spines[['top','right']].set_visible(False);ax.set_xticks(range(3),[str(n) for n in ns]);ax.set_xlabel('Points reçus (cap = 420)');ax.grid(axis='y',alpha=.2)
axs[0].set_title('Jaccard des identifiants retenus');axs[0].set_ylim(0,1.06);axs[0].set_ylabel('Intersection / union')
axs[1].set_title('Écart avec sous-échantillons différents');axs[1].set_ylabel('|Δ estimateur|');axs[1].legend(loc='upper left',frameon=False)
axs[2].set_title('Écart sur exactement les mêmes points');axs[2].set_yscale('log');axs[2].set_ylabel('|Δ estimateur| (zéro affiché à 10⁻¹⁶)');axs[2].legend(loc='upper left',frameon=False)
fig.savefig(sys.argv[2],dpi=165,facecolor='white')
