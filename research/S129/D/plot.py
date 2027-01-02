import argparse,json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg');matplotlib.rcParams['svg.hashsalt']='s129-d'
import matplotlib.pyplot as plt
p=argparse.ArgumentParser();p.add_argument('--results',required=True);p.add_argument('--descriptive',required=True);p.add_argument('--directory',required=True);a=p.parse_args()
r=json.loads(Path(a.results).read_text());d=json.loads(Path(a.descriptive).read_text());fig,ax=plt.subplots(1,3,figsize=(13,4.4),layout='constrained')
worlds=['PRE','SYNC','POST','CANCEL','GEOM_ONLY','NULL'];colors=plt.cm.tab10(np.arange(6))
for name,c in zip(worlds,colors):
    x=d['direct']['HELD|'+name];la=np.array(x['return_lambda_mean_by_epoch']);el=np.array(x['return_length_mean_by_epoch'])
    ax[0].plot(range(4),la/la[0],'o-',color=c,label=name,alpha=.8);ax[1].plot(range(4),el/el[0],'o-',color=c,label=name,alpha=.8)
for aa,title,lab in [(ax[0],'Retour physique','λ/λ₀'),(ax[1],'Longueur de Green','ℓ/ℓ₀')]:
    aa.set_title(title);aa.set_xlabel('Epoch conditionnelle');aa.set_xticks(range(4));aa.set_ylabel(lab);aa.axvline(2,color='grey',ls=':',lw=1)
ax[1].legend(loc='center left',bbox_to_anchor=(0,.5),fontsize=8,frameon=False)
modes=['BASE_TIME','BASE_SPACE','BASE_MIX','BASE_MIX+29','BASE_MIX+SIGN'];lab=['Temps','Espace','Mix','Mix+29','Mix+signes'];x=np.arange(4);width=.15
for i,(m,l) in enumerate(zip(modes,lab)):
    vals=[r['models'][m][t][s]['brier'] for s in ('HELD','TRANSFER') for t in ('LR','ET')]
    ax[2].bar(x+(i-2)*width,vals,width,label=l)
ax[2].set_xticks(x,['H LR','H ET','T LR','T ET']);ax[2].set_ylabel('Brier multiclasse');ax[2].set_title('128 lectures par epoch');ax[2].legend(fontsize=7)
fig.suptitle('S129-D — géométrie avant/avec/après ralentissement (simulation)')
o=Path(a.directory);fig.savefig(o/'S129_D_diagnostics.svg',metadata={'Date':None});fig.savefig(o/'S129_D_diagnostics.png',dpi=170)
