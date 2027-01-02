import argparse,json
from pathlib import Path
import matplotlib
matplotlib.use('Agg');matplotlib.rcParams['svg.hashsalt']='s127-c'
import matplotlib.pyplot as plt
import numpy as np
p=argparse.ArgumentParser();p.add_argument('--summary',required=True);p.add_argument('--timing',required=True);p.add_argument('--directory',required=True);a=p.parse_args()
j=json.loads(Path(a.summary).read_text());t=json.loads(Path(a.timing).read_text())['timings'];r=j['contexts'];fig,ax=plt.subplots(1,3,figsize=(13,4.5),layout='constrained')
contexts=('nominal','wide_aux','outer','missing');names=['Nominal','Aux. bruité','Enveloppe','Support manquant'];p=['EXACT','MC8','FIX_MAIN','FIX_AUX'];labels=['Exact U','MC8','Fixe principal','Fixe auxiliaire'];x=np.arange(4);w=.18
for k,pol in enumerate(p):
    ax[0].bar(x+(k-1.5)*w,[100*r[f'HELD|{cx}|{pol}']['correct_unique']/300 for cx in contexts],w,label=labels[k])
ax[0].set_xticks(x,names,rotation=20);ax[0].set_ylabel('% label unique correct');ax[0].set_ylim(0,104);ax[0].legend(fontsize=8);ax[0].set_title('Même coût : 24 paires')
for k,pol in enumerate(p):
    ax[1].bar(x+(k-1.5)*w,[100*r[f'HELD|{cx}|{pol}']['no_witness']/300 for cx in contexts],w,label=labels[k])
ax[1].set_xticks(x,names,rotation=20);ax[1].set_ylabel('% sans témoin L');ax[1].set_ylim(0,104);ax[1].set_title('Ambiguïté réduite ≠ témoin exact')
pols=['EXACT','MC8','MC_PRIOR8','FIX_MAIN','FIX_AUX'];y=np.arange(len(pols))
ax[2].bar(y,[t[p]['planning_ms_median'] for p in pols]);ax[2].set_yscale('log');ax[2].set_xticks(y,['Exact','MC8','MC prior','Fixe princ.','Fixe aux.'],rotation=25);ax[2].set_ylabel('ms, médiane (échelle log)');ax[2].set_title('Coût planification mesuré')
fig.suptitle('S127-C — ensembles possibles, témoins d’intersection et acquisition simulée')
out=Path(a.directory);fig.savefig(out/'S127_C_diagnostics.svg',metadata={'Date':None});fig.savefig(out/'S127_C_diagnostics.png',dpi=170)
