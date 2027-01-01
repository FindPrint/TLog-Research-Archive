import json,pathlib,numpy as np,matplotlib.pyplot as plt
from matplotlib import rcParams
R=pathlib.Path(__file__).resolve().parent
rcParams['svg.hashsalt']='s106A'
r=json.loads((R/'results.json').read_text());he=json.loads((R/'held_rows.json').read_text())
families=['linear','torus','density','anisotropic','full'];labels=['linéaire','tore','densité','anisotrope','plein']
methods=['native_LB','native_TwoNN','F3_unordered_LB','F3_unordered_TwoNN'];names=['LB natif','TwoNN natif','LB F3','TwoNN F3']
fig,ax=plt.subplots(1,2,figsize=(12,5),layout='constrained')
a=np.array([[r['metrics'][f'{f}:768:{m}']['latent_D_discrepancy_MAE'] for m in methods] for f in families]);b=np.array([[r['metrics'][f'{f}:768:{m}']['calibrated_latent_D_discrepancy_MAE'] for m in methods] for f in families])
im=ax[0].imshow(np.vstack([a,b]),vmin=0,vmax=3,cmap='YlOrRd',aspect='auto');ax[0].set_title('Erreur absolue |d estimée – D|\nn=768, TRAIN puis HELD')
ax[0].set_xticks(range(4),names,rotation=30,ha='right');ax[0].set_yticks(range(10),[f'{x} (brut)' for x in labels]+[f'{x} (cal.)' for x in labels]);ax[0].axhline(4.5,color='black',lw=1)
for i,row in enumerate(np.vstack([a,b])):
 for j,v in enumerate(row):ax[0].text(j,i,f'{v:.2f}',ha='center',va='center',color='white' if v>2 else 'black')
fig.colorbar(im,ax=ax[0],shrink=.8)
for m,title in zip(methods,names):
 arr=[np.median([v['value'][m] for v in he if v['family']=='anisotropic' and v['n']==768 and v['D']==d]) for d in range(1,11)]
 ax[1].plot(range(1,11),arr,'o-',label=title)
ax[1].plot(range(1,11),range(1,11),'--',color='black',label='D physique simulée')
ax[1].axhline(4,ls=':',color='gray');ax[1].set_title('Sous-espace anisotrope (1:1000)\nSupport D, métriques et résolution finie');ax[1].set_xlabel('Dimension latente D');ax[1].set_ylabel('Valeur de l’estimateur');ax[1].set_xticks(range(1,11));ax[1].legend(loc='upper left')
fig.suptitle('S106-A — Atlas de nuages non ordonnés, résultats synthétiques (V3.4.6 gelée)',fontsize=12)
fig.savefig(R/'S106_A_atlas.svg',metadata={'Date':None});fig.savefig(R/'S106_A_atlas.png',dpi=150,metadata={'Software':'S106-A'})
