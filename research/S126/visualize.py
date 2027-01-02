import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path
import json
r=Path(__file__).parent
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
fig,ax=plt.subplots(2,2,figsize=(11.4,7.8),layout='constrained')
fig.suptitle('S126 | Identification, incertitude et acquisition',fontsize=17,weight='bold')
a=ax[0,0]; n=[10,20,40];a.plot(n,[.9]*3,'o-',label='Rang par groupe',color='#216869');a.plot(n,[.6,.65,.675],'s-',label='Fenêtres dupliquées',color='#b95c32');a.axhline(.9,ls=':',color='#8196a5');a.set_ylim(.5,1.02);a.set_xticks(n);a.set_xlabel('Nombre de groupes');a.set_ylabel('Couverture exacte');a.set_title('Racine · Pseudo-réplication à 90 % nominal');a.legend(frameon=False)
x=json.load(open(r/'margin_catalogue.json'))['results']['TRANSFER'];rad=[float(k) for k in x];a=ax[0,1];a.plot(rad,[v['mean_possible'] for v in x.values()],'o-',label='Possible',color='#216869');a.plot(rad,[v['mean_robust'] for v in x.values()],'s-',label='Robuste compatibilité',color='#b95c32');a.set_ylim(0,7);a.set_xlabel('Marge hypothétique (fraction du range DEV)');a.set_ylabel('Labels moyens /7 (32 qualifiés)');a.set_title('A-X · Élargir la marge : compromis');a.legend(frameon=False)
a=ax[1,0];names=['Groupes équilibrés','Duplication M0/M2','Duplication M1/M3'];vals=[.338,.591,.577];a.barh(names,vals,color=['#216869','#b95c32','#b95c32']);a.set_xlim(0,.7);a.set_xlabel('Brier multiclasses heuristique');a.set_title('B · Même catalogue, fréquences biaisées')
for i,v in enumerate(vals):a.text(v+.008,i,f'{v:.3f}',va='center')
a=ax[1,1];labels=['Exact adaptatif','MC4','MC16','VAR fixe'];xloc=list(range(4));w=.34;a.bar([i-w/2 for i in xloc],[108,53,95,108],w,label='Nominal',color='#216869');a.bar([i+w/2 for i in xloc],[12,22,20,108],w,label='Contexte VAR bruité',color='#b95c32');a.set_xticks(xloc,labels,rotation=14);a.set_ylim(0,118);a.set_ylabel('Unicités correctes /108');a.set_title('C · Intervention à budget identique');a.legend(frameon=False,fontsize=9)
fig.savefig(r/'comparison.png',dpi=165)
