import json,sys
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
P=Path(__file__).resolve().parent.parent
read=lambda f:json.loads((P/f).read_text())
f,axs=plt.subplots(3,2,figsize=(11,11.5),layout='constrained')
f.suptitle('S123 • Système, mouvement collectif et référentiel\nV3.6.1 figée — bancs indépendants, résultats conditionnels',fontsize=15,fontweight='bold')
x=np.arange(5);d=read('root/inverse_summary.json')['rows']; ax=axs[0,0]
for i,(k,col) in enumerate([('redundant','#c0c0c0'),('simple','#2878b5'),('mc','#ef8e28')]):
 ax.bar(x+(i-1)*.25,[d[f'nominal:{q}:2'][k]['correct'] for q in ('A','C','I','common','joint')],.25,label=k,color=col)
ax.set_xticks(x,['Intrinsèque','Collectif','Instrument','Commun','Triplet'],rotation=13);ax.set(ylabel='Réponses correctes /54',title='Inverse : même plafond de deux acquisitions',ylim=(0,59));ax.legend(fontsize=8)
ax=axs[0,1]; b=read('B/public/results.json')['results'];keys=['ALL_BASE','ALL29','ALL29_SIGNED'];x=np.arange(3)
for i,(m,col) in enumerate([('LR','#2878b5'),('ET','#ef8e28')]):
 ax.bar(x+(i-.5)*.35,[b[k]['models'][m]['HELD']['brier'] for k in keys],.35,label=m,color=col)
ax.axhline(2/3,ls='--',color='gray',label='alias brut, 2/3');ax.set_xticks(x,['Base conjointe','+29','+signés']);ax.set(ylabel='Brier multiclasses (↓)',title='B — tous contextes réservés');ax.legend(fontsize=8)
c=read('C/public/results.json');ax=axs[1,0];g=c['geometry_summary']['rotate'];keys=['native_twonn','native_lb','f3_twonn','f3_lb']
ax.bar(np.arange(4),[g[k]['median_abs_delta'] for k in keys],color=['#2878b5','#2878b5','#ef8e28','#ef8e28']);ax.set_xticks(np.arange(4),['TwoNN natif','LB natif','TwoNN F3','LB F3'],rotation=10);ax.set(ylabel='|Δ| médian apparié',title='C — rotation, métriques distinctes')
ax=axs[1,1];p=c['physical_summary']['HELD'];refs=[2,4,6];x=np.arange(3)
ax.bar(x-.17,[p[str(q)]['ref_mae'][str(refs[q])] for q in range(3)],.34,label='R propre 2/4/6',color='#2878b5');ax.bar(x+.17,[p[str(q)]['ref_mae']['4'] for q in range(3)],.34,label='R=4',color='#ef8e28');ax.set_xticks(x,['Moment q=0','q=1','q=2']);ax.set(ylabel='MAE pente (↓)',title='C — référence selon observable');ax.legend(fontsize=8)
d=read('D/public/results.json');a=d['aggregates'];ax=axs[2,0];lags=['2','10','60','240'];x=np.arange(4)
for k,col,label in [('raw','#c0c0c0','Brut'),('relative','#2878b5','Relatif'),('redundant','#ef8e28','Répétition cible')]:
 ax.plot(x,[a[n]['macro_rmse_nm'][k] for n in lags],'o-',color=col,label=label)
ax.set_xticks(x,lags);ax.set(xlabel='Lag (images)',ylabel='Macro RMSE nm (↓)',title='D — marqueurs, seulement trois blocs qualifiés');ax.legend(fontsize=8)
ax=axs[2,1];cov=[int(a[n]['qualified_blocks']) for n in lags];ax.bar(x,cov,color='#2878b5',label='qualifiés');ax.bar(x,[10-i for i in cov],bottom=cov,color='#dedede',label='refusés');ax.set_xticks(x,lags);ax.set(xlabel='Lag (images)',ylabel='Nombre de blocs',title='D — support de référence');ax.legend(fontsize=8)
f.savefig(sys.argv[1],dpi=145,metadata={'Software':'S123 reproducible summary'})
