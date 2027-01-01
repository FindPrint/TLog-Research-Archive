"""Generate the data-native S106-C summary figure."""
from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
matplotlib.rcParams['svg.hashsalt']='s106c'
import matplotlib.pyplot as plt
import numpy as np
p=Path(__file__).resolve().parent
a=json.loads((p/'results.json').read_text())['summary'];b=json.loads((p/'results_R1.json').read_text())['summary']
fig,axs=plt.subplots(1,3,figsize=(14,4.8),layout='constrained')
green='#216c64';red='#b64b46';grey='#a6b4c6'
labels=['Répétition','Géométrie','Étalonnage','Conjoint']
ss=[a['NOMINAL']['strategies'][k] for k in ('REPEAT','GEOMETRY_ONLY','CALIBRATION_ONLY','JOINT')]
x=np.arange(4);y=[s['unique_true'] for s in ss]
axs[0].bar(x,y,color=green);axs[0].set_xticks(x,labels,rotation=25,ha='right');axs[0].set_ylim(0,265);axs[0].set_title('A. Décisions uniques correctes\nNominal, 240 mondes / stratégie')
for i,v in enumerate(y):axs[0].text(i,v+5,f'{v}/240',ha='center',fontsize=9)
ss=[a[k]['strategies']['JOINT'] for k in ('HIDDEN_COMPLEMENT_LOSS','HIDDEN_STANDARD_BIAS','HIDDEN_PHYSICAL_SCALE_STRETCH','HIDDEN_SHEAR')]
x=np.arange(4);y=[s['unique_wrong'] for s in ss];z=[s['refused'] for s in ss]
axs[1].bar(x,y,color=red,label='Fausse décision unique');axs[1].bar(x,z,bottom=y,color=grey,label='Refus')
axs[1].set_xticks(x,['Perte d’axes','Étalon biaisé','Échelle fausse','Cisaillement'],rotation=25,ha='right');axs[1].set_ylim(0,265);axs[1].set_title('B. Contrats cachés erronés\n240 mondes / bras');axs[1].legend(fontsize=8,loc='upper center')
ss=[b['COARSE_DECLARED'][k] for k in ('R0_rule','R1_union')]
x=np.arange(2);y=[s['unique_true'] for s in ss];z=[s['ambiguous'] for s in ss];w=[s['empty'] for s in ss]
axs[2].bar(x,y,color=green,label='Unique correcte');axs[2].bar(x,z,bottom=y,color='#e1ba68',label='Ambiguë');axs[2].bar(x,w,bottom=np.array(y)+z,color=grey,label='Refus')
axs[2].set_xticks(x,['Règle R0','Union R1']);axs[2].set_ylim(0,390);axs[2].set_title('C. Résolution grossière déclarée\nNouvelle réserve, 360 mondes');axs[2].legend(fontsize=8,loc='lower center')
for ax in axs:
    ax.spines[['top','right']].set_visible(False);ax.grid(axis='y',alpha=.18);ax.set_axisbelow(True);ax.set_ylabel('Nombre de mondes')
fig.suptitle('S106-C • Identifiabilité dimensionnelle sous contrat explicite',fontsize=16,fontweight='bold')
fig.savefig(p/'S106_C_identifiabilite.svg',metadata={'Date':None});fig.savefig(p/'S106_C_identifiabilite.png',dpi=140,metadata={'Software':'Matplotlib, S106-C'})
