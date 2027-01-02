import argparse,json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg');matplotlib.rcParams['svg.hashsalt']='s125-c'
import matplotlib.pyplot as plt
p=argparse.ArgumentParser();p.add_argument('--results',required=True);p.add_argument('--diagnostics',required=True);p.add_argument('--directory',required=True);a=p.parse_args()
j=json.loads(Path(a.results).read_text());d=json.loads(Path(a.diagnostics).read_text())
fig,ax=plt.subplots(1,3,figsize=(13,4.7),layout='constrained')
width=.17
modes=['BASE','29','SIGN','FAM_C3+C5'];labels=['Classique','+29','+signes','+C3/C5']
for i,(m,l) in enumerate(zip(modes,labels)):
    vals=[j['models'][m][t][s]['brier'] for s in ('HELD','TRANSFER') for t in ('LR','ET')]
    ax[0].bar(np.arange(4)+(i-1.5)*width,vals,width,label=l)
ax[0].set_xticks(np.arange(4),['H LR','H ET','T LR','T ET']);ax[0].set_title('Brier (plus bas = mieux)');ax[0].legend(fontsize=8);ax[0].set_ylabel('Erreur')
worlds=['CSD_FIXED_INNOV','CSD_FIXED_VAR','NOISE_ONLY','MEAN_OR_FREQ']
names=['CSD bruit fixe','CSD variance fixe','Bruit seul','Moy./fréq.']
for i,w in enumerate(worlds):
    vals=[j['response_diagnostics'][f'{m}|{s}|{w}|2']['return_mean_ticks'] for m,s in [('OU','HELD'),('OSC','HELD'),('MIX','TRANSFER')]]
    ax[1].bar(np.arange(3)+(i-1.5)*width,vals,width,label=names[i])
ax[1].set_xticks(np.arange(3),['OU','Oscillateur','Mélange']);ax[1].set_ylabel('Ticks physiques');ax[1].set_title('Retour durable à 1/e');ax[1].legend(fontsize=7)
for i,w in enumerate(worlds):
    vals=[d['direct_comparison'][f'{m}|{w}']['lag1']['median_change'] for m in ('OU','OSC','MIX')]
    ax[2].bar(np.arange(3)+(i-1.5)*width,vals,width,label=names[i])
ax[2].axhline(0,color='grey',lw=.8);ax[2].set_xticks(np.arange(3),['OU','Oscillateur','Mélange']);ax[2].set_ylabel('Variation médiane lag-1');ax[2].set_title('Indicateur passif non spécifique')
fig.suptitle('S125-C : ralentissement mesuré vs témoins d’observation — simulation')
out=Path(a.directory)
fig.savefig(out/'S125_C_diagnostics.svg',metadata={'Date':None});fig.savefig(out/'S125_C_diagnostics.png',dpi=170)
