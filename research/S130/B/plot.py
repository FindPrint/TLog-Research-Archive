import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
p=Path(__file__).parent;r=json.loads((p/'evidence/results.json').read_text());d=json.loads((p/'diagnostic.json').read_text())
fig,ax=plt.subplots(1,3,figsize=(15,4.8))
for q in d['analytic']:
 if not q['split'].startswith('HELD'):continue
 x=[q['theory'][s]['tau'] for s in ('DOWN','SAME','UP')]
 for j,k in enumerate(('rho1','rho2')):ax[j].plot(x,[q['theory'][s][k] for s in ('DOWN','SAME','UP')],'.-',alpha=.65)
for j,k in enumerate(('rho1','rho2')):
 ax[j].set_xlabel('Temps de retour τ (pas)');ax[j].set_ylabel(k);ax[j].set_title('AR2 théorique : '+k)
labs=['BASE','ALL29','BASE_RED','BASE_COR','ALL29_RED','ALL29_COR','SIGN_COR']
for i,m in enumerate(('LR','ET')):
 ax[2].bar(np.arange(len(labs))+(i-.5)*.36,[r['models'][m+'_'+k]['HELD']['Brier'] for k in labs],width=.36,label=m)
ax[2].set_xticks(range(len(labs)),labs,rotation=35,ha='right');ax[2].legend();ax[2].set_ylabel('Brier /3');ax[2].set_title('Acquisition et profils (HELD)')
fig.tight_layout();fig.savefig(p/'comparison.png',dpi=150,metadata={'Software':'S130-B'})
