import argparse,json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg');matplotlib.rcParams['svg.hashsalt']='s126-c'
import matplotlib.pyplot as plt
p=argparse.ArgumentParser();p.add_argument('--summary',required=True);p.add_argument('--directory',required=True);a=p.parse_args()
j=json.loads(Path(a.summary).read_text());r=j['policy_results'];fig,ax=plt.subplots(1,3,figsize=(13,4.5),layout='constrained')
pol=['EXACT','MC4','MC16','FIX_PAIR','FIX_VAR','RANDOM'];names=['Exact','MC4','MC16','Paires','Var.','Aléat.'];x=np.arange(len(pol))
for i,c in enumerate(('nominal','wide_variable')):
 vals=[100*r[f'HELD|{c}|{p}']['correct_unique']/108 for p in pol]
 ax[0].bar(x+(i-.5)*.37,vals,.37,label=['Nominal','Bruit VAR'][i])
ax[0].set_xticks(x,names,rotation=25);ax[0].set_ylim(0,105);ax[0].set_ylabel('% uniques corrects');ax[0].set_title('Coût de mesure égal');ax[0].legend(fontsize=8)
p=['EXACT','MC4','MC16','FIX_VAR'];x=np.arange(4)
for i,c in enumerate(('hidden_swap','outside_delay2','invalid_declared')):
 vals=[r[f'STRESS|{c}|{z}']['false_unique'] for z in p];ax[1].bar(x+(i-1)*.24,vals,.24,label=['Sens caché','Hors catalogue','Refus déclaré'][i])
ax[1].set_xticks(x,p,rotation=20);ax[1].set_ylabel('Fausses unicités (sur 36)');ax[1].set_title('Erreur de déclaration');ax[1].legend(fontsize=8)
modes=['DIRECT','OBS29','RESP29','DIRECT+29','DIRECT+SIGN'];x=np.arange(5)
for i,t in enumerate(('LR','ET')):
 ax[2].bar(x+(i-.5)*.36,[j['model_results'][q][t]['brier'] for q in modes],.36,label=t)
ax[2].set_xticks(x,['Direct','Obs29','Resp29','Direct+29','+signes'],rotation=25);ax[2].set_ylabel('Brier multiclasse');ax[2].set_title('Classifieurs HELD');ax[2].legend(fontsize=8)
fig.suptitle('S126-C — intervention conditionnelle, ambiguïté et métrologie (simulation)')
out=Path(a.directory);fig.savefig(out/'S126_C_diagnostics.svg',metadata={'Date':None});fig.savefig(out/'S126_C_diagnostics.png',dpi=160)
