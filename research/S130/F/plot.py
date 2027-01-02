import pathlib,json,sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
p=pathlib.Path(__file__).resolve().parent
s=json.loads((p/'results.json').read_text())['summary']
fig,ax=plt.subplots(1,2,figsize=(11,4.7),layout='constrained')
lab={'paired':'Appariées qualifiées','separate':'Séparées qualifiées','hidden_unpaired':'Appariement caché invalide','hidden_bias':'Biais caché'}
for key,label in lab.items():
 rows=[r for r in s if r['scope']=='family16' and r['method']==key]; k=[r['k'] for r in rows]
 ax[0].plot(k,[r['sign_certified'] for r in rows],marker='o',label=label)
 ax[1].plot(k,[r['wrong'] for r in rows],marker='o',label=label)
for a,title in zip(ax,['Certifications de signe (correctes ou fausses)','Certifications de signe fausses']):
 a.set_xscale('log',base=2);a.set_xticks([8,32,128,512],labels=['8','32','128','512']);a.set_ylim(-5,260);a.set_xlabel('Sondes par contexte');a.set_ylabel('Sur 256 mondes');a.set_title(title);a.grid(alpha=.2)
ax[0].legend(fontsize=8)
fig.suptitle('S130-F • L’appariement n’aide que si son contrat est vrai')
fig.savefig(sys.argv[1],dpi=140,metadata={'Software':'S130-F'})
