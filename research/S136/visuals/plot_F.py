import sys,json
from pathlib import Path
import numpy as np
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
x=json.loads(Path(sys.argv[1]).read_text())['summary'];ps=[3,6,9,12,16]
fig,axs=plt.subplots(1,2,figsize=(11,4.1),layout='constrained');fig.suptitle('S136-F — Le manque d’information dépend de la résolution',fontweight='bold',fontsize=14)
for n,c in [(48,'#207b82'),(96,'#c55b32')]:
 v=[x[f'{n}|{p}'] for p in ps]
 axs[0].plot(ps,[z['nominal']['strict_certified']/z['rows']*100 for z in v],'-o',label=f'{n} points',color=c)
 axs[1].plot(ps,[z['hidden']['radii_cover']/z['rows']*100 for z in v],'-o',label=f'{n} points, erreur cachée',color=c)
axs[1].axhline(100,color='#4a5365',ls='--',label='contrat nominal')
for a in axs:
 a.spines[['top','right']].set_visible(False);a.set_ylim(-3,105);a.set_xticks(ps,[f'2⁻{p}' if p in (3,6,9) else f'2^-{p}' for p in ps]);a.set_xlabel('Pas de quantification');a.set_ylabel('% des lignes (descriptif)');a.legend(fontsize=9,frameon=False);a.grid(alpha=.2)
axs[0].set_title('Premier voisin certifié\nsous contrat de résolution vrai');axs[1].set_title('Deux rayons réellement couverts\nsous perturbation cachée')
fig.savefig(sys.argv[2],dpi=160,facecolor='white')
