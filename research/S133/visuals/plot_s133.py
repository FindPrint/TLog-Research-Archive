"""Generate scientific overview from archived aggregate data; no new fit."""
import json,csv,sys
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
base=Path(sys.argv[1] if len(sys.argv)>1 else Path(__file__).resolve().parents[2])
# Use local campaign structure or public release structure.
def source(code,name):
 p=base/code/name
 return p if p.exists() else base/code/'public'/name
a=json.loads(source('A','audit.json').read_text())
c=json.loads(source('C','summary.json').read_text())
d_path=source('D','aggregate.json')
d=json.loads(d_path.read_text())
models=d['all_modes']
fig,ax=plt.subplots(1,3,figsize=(14,4.7))
s=a['certified_finite_sign']
names=['Directe','Monotone','Optimale'];vals=[s['simple'],s['mono'],s['sharp']]
ax[0].bar(names,vals,color=['#8693A3','#5A87A8','#217346'])
ax[0].set_ylim(0,298);ax[0].set_title('A · Signes finis certifiés');ax[0].set_ylabel('Cas / 288')
for j,v in enumerate(vals):ax[0].text(j,v+4,str(v),ha='center',fontsize=10)
for j,(key,lab,col) in enumerate([('FIX_RED','Répétition','#8693A3'),('FIX_CAL','Étalon','#2C63AB'),('MC8','MC8','#9367B3'),('GREEDY','Greedy','#217346')]):
 v=c['tables']['HELD'][key]['correct'][-1]
 ax[1].bar(j,v,color=col);ax[1].text(j,v+14,f'{v}',ha='center',fontsize=10)
ax[1].set_xticks(range(4),['Répétition','Étalon','MC8','Greedy'],rotation=18)
ax[1].set_ylim(0,960);ax[1].set_title('C · Réponses conjointes');ax[1].set_ylabel('Cas HELD / 960')
# D aggregate data schema checked below
keys=['RED_BASE','PULSE_BASE','PULSE_BASE29','PULSE_SIGN']
labels=['Redondant','Complément','+29','+signes']
for j,m in enumerate(('LR','ET')):
 v=[models[k][m]['HELD']['Brier'] for k in keys]
 ax[2].bar(np.arange(4)+(j-.5)*.35,v,width=.35,label=m,color=['#2C63AB','#DA8B29'][j])
ax[2].set_xticks(range(4),labels,rotation=18);ax[2].set_title('D · Cible synthétique réservée');ax[2].set_ylabel('Brier (plus bas = mieux)');ax[2].legend(fontsize=8)
for aa in ax:aa.grid(axis='y',alpha=.18);aa.spines[['top','right']].set_visible(False)
fig.suptitle('S133 — Qualifier la mesure avant d’interpréter les régimes',fontweight='bold',fontsize=15)
fig.text(.5,.015,'Trois bancs synthétiques distincts. Les résultats conditionnels ne prouvent pas une loi physique universelle.',ha='center',color='#555555',fontsize=10)
fig.tight_layout(rect=(0,.045,1,.94));out=Path(sys.argv[2] if len(sys.argv)>2 else Path(__file__).parent/'S133_synthesis.png')
fig.savefig(out,dpi=150)
