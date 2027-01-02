import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
p=Path(__file__).parent
x=json.loads((p/'evidence/results.json').read_text());r0=json.loads((p/'R0/evidence/results.json').read_text());d=json.loads((p/'diagnostic_dx.json').read_text());e=json.loads((p/'diagnostic_dx2.json').read_text());g=json.loads((p/'evidence/geometry.json').read_text())
fig,ax=plt.subplots(1,2,figsize=(12,4.6))
labels=['BASE R0','29 R0','BASE R1','29 R1','DX R1','SIGN R1*','RAW BOTH R1*']
for i,k in enumerate(('LR','ET')):
 v=[r0['models'][k+'_BASE']['HELD']['Brier'],r0['models'][k+'_ALL29']['HELD']['Brier'],x['models'][k+'_BASE']['HELD']['Brier'],x['models'][k+'_ALL29']['HELD']['Brier'],d['models'][k]['scores']['HELD']['Brier'],x['models'][k+'_SIGN']['HELD']['Brier'],e['models'][k]['scores']['HELD']['Brier']]
 ax[0].bar(np.arange(len(v))+(i-.5)*.36,v,width=.36,label=k)
ax[0].set_xticks(range(len(labels)),labels,rotation=30,ha='right');ax[0].set_ylabel('Brier / 3 (réservé)');ax[0].set_title('R0 invalide : répétition modulo 31\nR1 corrigé ; *deux flux');ax[0].legend()
for k,marker in [('TwoNN','o'),('LevinaBickel','x')]:
 ax[1].scatter([z['D'] for z in g],[z[k] for z in g],alpha=.65,marker=marker,label=k)
ax[1].plot([0,11],[0,11],'k--',label='identité D');ax[1].axhline(4,color='grey',ls=':');ax[1].legend();ax[1].set_title('Snapshots du tore complet (R1)');ax[1].set_xlabel('Dimension D construite');ax[1].set_ylabel('Dimension locale F3 descriptive')
fig.tight_layout();fig.savefig(p/'comparison.png',dpi=150,metadata={'Software':'S129-C'})
