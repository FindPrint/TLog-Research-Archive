import argparse,json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg');matplotlib.rcParams['svg.hashsalt']='s128-c'
import matplotlib.pyplot as plt
p=argparse.ArgumentParser();p.add_argument('--summary',required=True);p.add_argument('--timing',required=True);p.add_argument('--directory',required=True);a=p.parse_args()
j=json.loads(Path(a.summary).read_text());t=json.loads(Path(a.timing).read_text())['timings'];r=j['context_results']
fig,ax=plt.subplots(1,3,figsize=(13,4.4),layout='constrained');contexts=['nominal','wide_aux','outer','missing'];labels=['Nominal','Aux. bruité','Externe','Manquant'];pols=['EXACT_U','JOINT_EXACT','MC8_JOINT','FIX_MAIN','FIX_AUX'];names=['Exact U','Joint exact','MC joint','Fixe princ.','Fixe aux.'];x=np.arange(4);w=.15
for i,p in enumerate(pols):
    ax[0].bar(x+(i-2)*w,[100*r[f'HELD|{c}|{p}']['correct_K']/324 for c in contexts],w,label=names[i])
ax[0].set_xticks(x,labels,rotation=25);ax[0].set_ylim(0,104);ax[0].set_ylabel('% K + étiquette unique correcte');ax[0].set_title('Même coût : 32 lectures');ax[0].legend(fontsize=7)
for i,p in enumerate(pols):
    ax[1].bar(x+(i-2)*w,[100*(r[f'HELD|{c}|{p}']['correct_L']-r[f'HELD|{c}|{p}']['correct_K'])/324 for c in contexts],w)
ax[1].set_xticks(x,labels,rotation=25);ax[1].set_ylim(0,105);ax[1].set_ylabel('% uniques via L mais pas K');ax[1].set_title('Intersection ≠ contenance')
y=np.arange(len(pols));ax[2].bar(y,[t[p]['planning_ms_median'] for p in pols]);ax[2].set_yscale('log');ax[2].set_xticks(y,names,rotation=25);ax[2].set_ylabel('ms médiane (log)');ax[2].set_title('Temps planification mesuré')
fig.suptitle('S128-C — planification, contenance, ambiguïté (simulation)')
out=Path(a.directory);fig.savefig(out/'S128_C_diagnostics.svg',metadata={'Date':None});fig.savefig(out/'S128_C_diagnostics.png',dpi=170)
