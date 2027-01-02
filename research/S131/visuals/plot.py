"""Visual synthesis of frozen S131-A/C/F synthetic evidence, not physical validation."""
from pathlib import Path
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
ROOT=Path(__file__).resolve().parent.parent.parent
A=json.loads((ROOT/'A/public/results.json').read_text())['summary']
C=json.loads((ROOT/'C/public/R1/summary.json').read_text())['tables']['HELD']
fig,axes=plt.subplots(1,3,figsize=(15,5.2))
fig.subplots_adjust(left=.065,right=.98,bottom=.18,top=.82,wspace=.31)
fig.suptitle('S131 | Trois conditions pour interpréter une mesure',fontsize=16,fontweight='bold')
ax=axes[0]
labels=['Pur','Coupure','Deux bandes'];keys=['HELD_PURE','HELD_FINITE','HELD_BROKEN']
colors=['#a05a2c','#26729c','#2d855d']
for j,(k,n) in enumerate([('REF4','Réf. 4'),('FREE','Forme libre'),('FORWARD','Métrologie indépendante')]):
    a=[A[s]['model'][k]['MAE_late'] for s in keys]
    ax.bar(np.arange(3)+(j-1)*.25,a,width=.24,label=n,color=colors[j])
ax.set_xticks(range(3),labels);ax.set_yscale('log');ax.set_ylabel('MAE du log-moment (log)');ax.set_title('A | Modèle et support')
ax.legend(fontsize=8);ax.grid(axis='y',alpha=.23)
ax=axes[1]
for k,n,dx,dy in [('FIX_MAIN','Fixe initial',-10,-25),('FIX_PAIR','Paire',-10,8),('MC8','MC8',-35,12),('GREEDY','Greedy',-35,-18),('FIX_SIMPLE','Auxiliaires',-20,-20),('OBS','Passif',6,6)]:
    v=C[k];ax.scatter(v['total'],v['correct'][-1],s=70,color='#26729c' if k!='FIX_PAIR' else '#2d855d')
    ax.annotate(n,(v['total'],v['correct'][-1]),xytext=(dx,dy),textcoords='offset points',fontsize=8)
ax.set_xlabel('Coût déclaré, planification comprise');ax.set_ylabel('Certificats conjoints corrects / 576');ax.set_title('C | Acquisition complémentaire')
ax.set_ylim(-15,260);ax.set_xlim(65,825);ax.grid(alpha=.2)
ax=axes[2]
ax.set_xlim(0,1);ax.set_ylim(0,1);ax.axis('off');ax.set_title('F | Même retour, références différentes')
for i,(d,a,b,r) in enumerate([(1,1,1,1),(4,2,0,4),(6,3,0,6),(10,6,2,10)]):
    y=.78-i*.17
    ax.text(.03,y,f'D={d}, a={a}, β={b}',ha='left',va='center',fontsize=10,bbox=dict(boxstyle='round,pad=.25',fc='#eef4f7',ec='none'))
    ax.annotate('',xy=(.64,.53),xytext=(.46,y),arrowprops=dict(arrowstyle='->',color='#777',lw=1.2))
    ax.text(.76,y,f'R₁={r}',fontsize=10,color='#2d855d',ha='left',va='center')
ax.text(.65,.53,'P(t)',ha='center',va='center',fontsize=12,bbox=dict(boxstyle='round,pad=.2',fc='white',ec='#26729c'))
ax.text(.03,.06,'Exemple exact : ν=(D+β)/a=2.\nLe retour entier ne distingue pas ces cas.',fontsize=9)
fig.text(.5,.035,'Bancs synthétiques et identité algébrique conditionnelle. Ne démontrent ni loi physique universelle ni causalité observée.',ha='center',fontsize=8,color='#555')
fig.savefig(Path(__file__).with_name('S131_synthese.png'),dpi=150)
plt.close(fig)
