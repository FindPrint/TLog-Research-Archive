import json,sys
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
base=Path(sys.argv[1])
p=base/'F'/'summary.json'
if not p.exists():p=base/'root'/'F'/'summary.json'
d=json.loads(p.read_text())['changes']
trans=['global2','relative_units','rotation','permute','duplicate_col']
names=['Unité ×2','Échelles relatives','Rotation orthogonale','Ordre des lignes','Colonne dupliquée']
keygroups=[['native_two','native_lb','native_pca'],['f3_two','f3_lb','f3_pca','f3_d2']]
vals=np.array([[sum(d[f'{a}|{k}']['above_005'] for k in ks)/sum(d[f'{a}|{k}']['comparable'] for k in ks) for a in trans] for ks in keygroups])
signs=np.array([[sum(d[f'{a}|{k}']['sign4_changes'] for k in ks) for a in trans] for ks in keygroups])
fig,ax=plt.subplots(1,2,figsize=(11.5,4.7),sharey=True)
x=np.arange(len(trans))
for j,(label,color) in enumerate([('Natif','#24678D'),('F3','#C47A26')]):
 ax[0].barh(x+(j-.5)*.33,vals[j]*100,height=.33,label=label,color=color)
 ax[1].barh(x+(j-.5)*.33,signs[j],height=.33,label=label,color=color)
ax[0].set_yticks(x,names);ax[0].invert_yaxis();ax[0].set_xlim(0,100)
ax[0].set_xlabel('Comparaisons avec écart > 0,05 (%)');ax[0].set_title('Sensibilité du résultat')
ax[1].set_xlabel('Changements du signe vis-à-vis de 4');ax[1].set_title('Franchissements descriptifs')
ax[1].legend(loc='lower right')
for a in ax:a.grid(axis='x',alpha=.2);a.spines[['top','right']].set_visible(False)
fig.suptitle('Même rang de construction, conventions de mesure différentes',fontweight='bold',fontsize=15)
fig.text(.5,.015,'18 nuages synthétiques ; 3 champs natifs et 4 champs F3. Aucun seuil physique validé.',ha='center',fontsize=10,color='#555')
fig.tight_layout(rect=(0,.05,1,.92))
fig.savefig(Path(sys.argv[2]),dpi=150)
