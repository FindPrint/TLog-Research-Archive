"""Visual atlas, theoretical and synthetic only."""
from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
R=Path(__file__).resolve().parent.parent.parent
F=json.loads((R/'root/F/results.json').read_text());C=json.loads((R/'C/public/summary.json').read_text())['tables']['HELD']
fig,axs=plt.subplots(1,3,figsize=(14.5,5.2))
fig.subplots_adjust(left=.065,right=.98,bottom=.18,top=.82,wspace=.34)
fig.suptitle('S132 | Références conditionnelles et qualification de la mesure',fontsize=15,fontweight='bold')
ax=axs[0];ps=np.array([3,4,5,6,8,10]);xx=np.arange(len(ps))
for a,col in [(1,'#a3682e'),(1.5,'#bb9b33'),(2,'#227b5e'),(4,'#276e9c')]:
 ax.plot(xx,ps*a/(ps-2),marker='o',label=f'a={a:g}',color=col)
ax.axhline(4,ls='--',color='#555',label='référence historique 4');ax.set_xticks(xx,ps);ax.set_xlabel('Ordre de l’interaction p');ax.set_ylabel('R = pa/(p−2)');ax.set_title('A | Atlas canonique');ax.legend(fontsize=8);ax.grid(alpha=.22)
ax=axs[1];labels=['φ³','φ⁴','φ⁶','φ⁸'];p=[3,4,6,8];q=[2,1,.5,1/3];v=[6,4,3,8/3];colors=['#276e9c','#227b5e','#a3682e','#bb9b33']
bars=ax.bar(labels,v,color=colors)
for i,(b,y,t) in enumerate(zip(bars,v,q)):
 ax.text(b.get_x()+b.get_width()/2,y+.12,f'q={["2","1","1/2","1/3"][i]}',ha='center',fontsize=10)
ax.set_ylim(0,7.4);ax.set_ylabel('Référence (a=2, β=0)');ax.set_title('F | Moments compatibles');ax.grid(axis='y',alpha=.2);ax.text(.5,-.12,'q = 2/(p−2)',transform=ax.transAxes,ha='center',fontsize=11)
ax=axs[2]
for k,name,dx,dy in [('FIX_DASH','Fixe 4 mesures',-45,-20),('FIX_DSH','Fixe 3 mesures',-45,12),('MC8','MC8',-10,12),('GREEDY','Greedy',-26,-20),('OBS','Passif',6,6)]:
 x=C[k];ax.scatter(x['total'] if 'total' in x else x['cost'],x['correct'][-1],s=75,color='#276e9c' if k!='FIX_DSH' else '#227b5e');ax.annotate(name,(x['total'] if 'total' in x else x['cost'],x['correct'][-1]),xytext=(dx,dy),textcoords='offset points',fontsize=8)
ax.set_xlabel('Coût déclaré, planification comprise');ax.set_ylabel('Questions conjointes correctes / 1152');ax.set_title('C | Complémentarité');ax.grid(alpha=.2)
fig.text(.5,.035,'A/F : comptage canonique et intégrale de retour conditionnels. C : catalogue synthétique. Pas de validation physique universelle.',ha='center',fontsize=8,color='#555')
fig.savefig(Path(__file__).with_name('S132_atlas.png'),dpi=150)
