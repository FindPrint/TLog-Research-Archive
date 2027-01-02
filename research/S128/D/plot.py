#!/usr/bin/env python3
"""Plot synthetic group counts, no smoothing or confidence inference."""
import argparse,json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
p=argparse.ArgumentParser();p.add_argument('--results',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
j=json.loads(a.results.read_text());g=j['aggregate']
fig,axes=plt.subplots(1,2,figsize=(13,5),layout='constrained')
sc=['nominal','frame_shift','misaligned','hidden_alias','hidden_swap','declared_swap']
labels=['Nominal','Déplacement\ncommun','Marqueur\ndésaligné','Alias\ncaché','Permutation\ncachée','Permutation\ndéclarée']
x=np.arange(len(sc));width=.25
for i,(method,mode,name) in enumerate([('RAW_ALL','joint','Brut + repères'),('CORRECTED','joint','Corrigé · groupes'),('CORRECTED','marginal','Corrigé · marginal')]):
 ax=axes[0];ax.bar(x+(i-1)*width,[g[f'{s}:{method}:{mode}']['truth_possible']/160 for s in sc],width,label=name)
ax.set_xticks(x,labels,fontsize=8);ax.set_ylim(0,1.05);ax.set_ylabel('Vraie hypothèse non exclue /160');ax.legend(fontsize=8);ax.set_title('Possibilité ≠ identification')
ax=axes[1]
s=['nominal','hidden_alias','hidden_swap','declared_swap'];y=np.arange(len(s));w=.28
ax.bar(y-w/2,[g[f'{k}:CORRECTED:fixed']['truth_robust']/160 for k in s],w,label='Vraie contenance robuste')
ax.bar(y+w/2,[g[f'{k}:CORRECTED:fixed']['wrong_robust']/160 for k in s],w,label='Contenance robuste d’une mauvaise hypothèse')
ax.set_xticks(y,[labels[sc.index(k)] for k in s],fontsize=8);ax.set_ylim(0,1.05);ax.set_ylabel('Fraction des 160 groupes appariés');ax.set_title('Contenance géométrique ≠ vérité physique');ax.legend(fontsize=8)
fig.suptitle('S128-D · Incertitude déclarée et référentiels · simulation, V3.6.4 inchangée',fontsize=13,fontweight='bold')
fig.savefig(a.out,dpi=140)
