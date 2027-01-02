import argparse,json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
matplotlib.rcParams['svg.hashsalt']='s124-a'
import matplotlib.pyplot as plt
p=argparse.ArgumentParser();p.add_argument('--results',required=True);p.add_argument('--directory',required=True);a=p.parse_args()
j=json.loads(Path(a.results).read_text());s=j['summary_held']['both']
fig,ax=plt.subplots(1,2,figsize=(12,5),layout='constrained')
methods=['native_twonn','native_lb','f3_twonn','f3_lb']
labels=['TwoNN natif','LB natif','TwoNN F3','LB F3']
x=np.arange(4);width=.24
for i,v in enumerate(['raw','rotate','standardize']):
    ax[0].bar(x+(i-1)*width,[s[v][m]['observed_abs_difference'] for m in methods],width,label={'raw':'Brut','rotate':'Rotation','standardize':'Standardisé'}[v])
ax[0].set_xticks(x,labels,rotation=20);ax[0].set_ylabel('Erreur absolue moyenne vs d intrinsèque');ax[0].set_title('Même nuage, métrique différente');ax[0].legend(frameon=False)
rows=[r for r in j['rows'] if r['split']=='HELD' and r['view']=='noise_low']
for i,m in enumerate(methods):
    med=[np.median([r['fields'][m]['value'] for r in rows if r['d_latent']==d]) for d in range(1,11)]
    ax[1].plot(range(1,11),med,'o-',label=labels[i])
ax[1].plot(range(1,11),range(1,11),'--',color='grey',label='Dimension latente nominale')
ax[1].axhline(4,color='black',ls=':',label='Référence 4 descriptive')
ax[1].set(xlabel='d intrinsèque avant bruit',ylabel='Médiane estimée',title='Bruit σ=.002 (support observé probabiliste R20)')
ax[1].legend(frameon=False,fontsize=8)
fig.suptitle('S124-A — 80 nuages réservés · affine et graphe lisse · simulation')
out=Path(a.directory)
fig.savefig(out/'geometry_diagnostics.svg',metadata={'Date':None})
fig.savefig(out/'geometry_diagnostics.png',dpi=170)
